"""Read regularly spaced frames from five Zenodo 3711537 Full replicas.

Only the first DTR record of each selected ZIP member is needed. HTTP Range
requests keep the transfer under 120 MB. No complete archive is downloaded.
"""

import csv
import hashlib
import io
import struct
import time
import zipfile
import zlib
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
CACHE = ROOT / "data/processed/replica_frames"
BLOCKS = tuple(range(1, 37))
STRIDE = 260
FRAME_BYTES = 405504  # timekeys and DTR headers in these five deposits
REPLICAS = range(1, 6)


def fetch_range(name, size, start, length):
    """Read an exact byte range, refusing a server's full-archive fallback."""
    end = start + length - 1
    if not 0 <= start <= end < size:
        raise ValueError("Invalid archive range")
    url = f"https://zenodo.org/api/records/3711537/files/{name}/content"
    request = Request(url, headers={"Range": f"bytes={start}-{end}"})
    for attempt in range(4):
        time.sleep(0.5)
        try:
            with urlopen(request, timeout=45) as response:
                if (response.status != 206 or
                        response.getheader("Content-Range") != f"bytes {start}-{end}/{size}"):
                    raise ValueError("Zenodo did not return the requested range")
                data = response.read(length + 1)
                if len(data) != length:
                    raise ValueError("Truncated archive range")
                return data
        except HTTPError as error:
            if error.code not in (429, 500, 502, 503, 504) or attempt == 3:
                raise
            time.sleep(int(error.headers.get("Retry-After", 20 * (attempt + 1))))
        except TimeoutError:
            if attempt == 3:
                raise


def extract_member(info, data, partial):
    """Decode a local ZIP record without writing a path from the archive."""
    if data[:4] != b"PK\x03\x04" or info.compress_type != zipfile.ZIP_DEFLATED:
        raise ValueError("Unexpected ZIP layout")
    name_size, extra_size = struct.unpack_from("<HH", data, 26)
    if data[30:30 + name_size].decode() != info.filename:
        raise ValueError("ZIP member name mismatch")
    offset = 30 + name_size + extra_size
    stream = zlib.decompressobj(-15)
    if partial:
        chunk = stream.decompress(data[offset:], FRAME_BYTES)
        if (len(chunk) != FRAME_BYTES or chunk[:4] != b"DESM" or
                int.from_bytes(chunk[8:12], "big") != FRAME_BYTES):
            raise ValueError("Incomplete or unrecognized DTR frame")
        return chunk
    chunk = stream.decompress(data[offset:offset + info.compress_size], info.file_size + 1)
    if not stream.eof or len(chunk) != info.file_size or zlib.crc32(chunk) != info.CRC:
        raise ValueError(f"ZIP size or CRC mismatch for {info.filename}")
    return chunk


def files(replica):
    base = f"Full_replica{replica}_10us"
    return [base + "-out.cms", base + "_trj/timekeys", base + "_trj/metadata"] + [
        f"{base}_trj/frame{block:09d}" for block in (0,) + BLOCKS
    ]


def fetch(replica):
    archive = f"Full_replica{replica}.zip"
    with (ROOT / "data/manifest.csv").open(newline="") as source:
        size = next(int(row["bytes"]) for row in csv.DictReader(source)
                    if row["path"] == f"sotorasib/{archive}")
    missing = [name for name in files(replica) if not (CACHE / name).exists()]
    if not missing:
        return
    # ZipFile reads the directory from this tail. Its offsets are relative
    # to the start of the tail and must be converted back to archive offsets.
    start = size - 65536
    tail = fetch_range(archive, size, start, 65536)
    with zipfile.ZipFile(io.BytesIO(tail)) as directory:
        for number, name in enumerate(missing, start=1):
            info = directory.getinfo(name)
            partial = "/frame" in name
            if not partial and max(info.file_size, info.compress_size) > 16_000_000:
                raise ValueError("Unexpected topology or metadata size")
            length = 450000 if partial else info.compress_size + 512
            offset = start + info.header_offset
            data = fetch_range(archive, size, offset, min(size - offset, length))
            output = extract_member(info, data, partial)
            path = CACHE / name
            path.parent.mkdir(parents=True, exist_ok=True)
            temp = path.with_suffix(".tmp")
            temp.write_bytes(output)
            temp.replace(path)
            if number % 10 == 0 or number == len(missing):
                print(f"{archive}: {number}/{len(missing)} new files", flush=True)


def fingerprints():
    for replica in REPLICAS:
        for name in files(replica):
            yield name, hashlib.sha256((CACHE / name).read_bytes()).hexdigest()


def ca_indices(path):
    """Match chain A, residues 2–166 in the first (full-system) CMS atom table."""
    import shlex

    with path.open() as source:
        for line in source:
            if line.strip().startswith("m_atom["):
                break
        fields = ["index"]
        for line in source:
            if ":::" in line:
                break
            if not line.strip().startswith("#"):
                fields.append(line.strip())
        indices = {}
        for line in source:
            if ":::" in line:
                break
            if " CA " not in line:
                continue
            row = dict(zip(fields, shlex.split(line)))
            if row["s_m_chain_name"] != "A" or row["s_m_pdb_atom_name"].strip() != "CA":
                continue
            residue = int(row["i_m_residue_number"])
            if row["index"] != row["i_des_fullsystem_id"] or residue in indices:
                raise ValueError("Ambiguous full-system mapping")
            if residue == 12 and row["s_m_pdb_residue_name"].strip() != "CYS":
                raise ValueError("Cys12 is missing")
            indices[residue] = int(row["index"]) - 1
    if sorted(indices) != list(range(1, 167)):
        raise ValueError("Incomplete protein mapping")
    return [indices[n] for n in range(2, 167)]


def read_replica(replica):
    """Use MDTraj's low-level DTR reader, which returns Å and ps."""
    import numpy as np
    from mdtraj.formats import DTRTrajectoryFile

    names = files(replica)
    indices = ca_indices(CACHE / names[0])
    directory = (CACHE / names[1]).parent
    positions, times = [], []
    with DTRTrajectoryFile(str(directory), mode="r") as trajectory:
        for block in BLOCKS:
            trajectory.seek(STRIDE * block)
            xyz, time_ps, lengths, angles = trajectory.read(n_frames=1)
            if not np.allclose(angles, 90):
                raise ValueError("Expected an orthorhombic box")
            # Independent byte-order/offset check for this deposit's DTR variant.
            data = (directory / f"frame{block:09d}").read_bytes()
            raw = np.frombuffer(data, dtype="<f4", offset=576, count=33574 * 3)
            if not np.array_equal(raw.reshape(-1, 3), xyz[0]):
                raise ValueError("Frame payload does not match decoded coordinates")
            ca = xyz[0, indices].astype(float)
            steps = np.diff(ca, axis=0)
            steps -= lengths[0] * np.rint(steps / lengths[0])
            distances = np.linalg.norm(steps, axis=1)
            if not np.all((distances > 2.8) & (distances < 4.5)):
                raise ValueError("Nonphysical consecutive alpha-carbon separation")
            # Rebuild a continuous backbone and remove absolute translation.
            backbone = np.vstack([np.zeros(3), np.cumsum(steps, axis=0)])
            positions.append(backbone - backbone.mean(axis=0))
            times.append(time_ps[0] / 1e6)
    if not np.allclose(times, np.array(BLOCKS) * 0.26, atol=0.02):
        raise ValueError("Unexpected times or frame order")
    return np.array(positions), np.array(times)


def reduce_frames():
    import numpy as np

    coords, times = zip(*(read_replica(r) for r in REPLICAS))
    return np.stack(coords), np.stack(times)


def main():
    import numpy as np

    for replica in REPLICAS:
        fetch(replica)
    saved = ROOT / "docs/replicas"
    with (saved / "source-sha256.csv").open(newline="") as source:
        rows = csv.DictReader(source)
        reference = {r["extracted_member"]: r["sha256"] for r in rows}
        if dict(fingerprints()) != reference:
            raise ValueError("A downloaded fragment differs from the reference run")
    xyz, times = reduce_frames()
    with np.load(saved / "backbones.npz", allow_pickle=False) as expected:
        np.testing.assert_allclose(xyz, expected["ca_angstrom"], atol=1e-6, rtol=0)
        np.testing.assert_allclose(times, expected["time_us"], atol=1e-8, rtol=0)
    print("All 180 selected frames reproduce the archived coordinates and times.")


if __name__ == "__main__":
    main()
