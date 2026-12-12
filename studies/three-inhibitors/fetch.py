"""Read selected Desmond records from the public ZIP deposits by HTTP range."""

import csv, io, struct, time, zipfile, zlib
from pathlib import Path
from urllib.request import Request, urlopen
from urllib.error import HTTPError

with (Path(__file__).resolve().parents[2] / "data/manifest.csv").open(newline="") as f:
    manifest = {
        Path(x["path"]).name: (x["doi"].split(".")[-1], int(x["bytes"]))
        for x in csv.DictReader(f)
    }


def get(name, offset, length):
    doi, size = manifest[name]
    target = Path("cache") / name / f"{offset}-{length}"
    if target.exists() and target.stat().st_size == length:
        return target.read_bytes()
    end = offset + length - 1
    assert 0 <= offset <= end < size
    for i in range(6):
        time.sleep(0.65)
        try:
            url = f"https://zenodo.org/api/records/{doi}/files/{name}/content"
            with urlopen(
                Request(url, headers={"Range": f"bytes={offset}-{end}"}), timeout=65
            ) as r:
                if (
                    r.status != 206
                    or r.headers.get("Content-Range") != f"bytes {offset}-{end}/{size}"
                ):
                    raise ValueError((r.status, r.headers.get("Content-Range")))
                data = r.read(length + 1)
                assert len(data) == length
                target.parent.mkdir(exist_ok=True, parents=True)
                target.write_bytes(data)
                return data
        except HTTPError as e:
            if e.code not in (429, 503, 502, 504, 500):
                raise
            pause = int(e.headers.get("Retry-After", "30"))
            print("backoff", pause, e.code, flush=True)
            time.sleep(pause)
        except OSError as e:
            print(e, flush=True)
            time.sleep(10)
    raise RuntimeError(name)


def listing(name):
    offset = manifest[name][1] - 65536
    with zipfile.ZipFile(io.BytesIO(get(name, offset, 65536))) as z:
        items = z.infolist()
        for x in items:
            x.header_offset += offset
        return items


def piece(name, info, records=None):
    op = info.header_offset
    n = min(
        manifest[name][1] - op,
        (info.compress_size + 512) if not records else 490000 * records,
    )
    data = get(name, op, n)
    assert data[:4] == b"PK\x03\x04" and info.compress_type == 8
    a, b = struct.unpack_from("<HH", data, 26)
    assert data[30 : 30 + a].decode() == info.filename
    raw = zlib.decompressobj(-15)
    body = data[30 + a + b :][: info.compress_size]
    if records:
        prefix = raw.decompress(body, 12)
        size = int.from_bytes(prefix[8:12], "big")
        assert prefix[:4] == b"DESM" and 250000 < size < 480000
        out = prefix + raw.decompress(raw.unconsumed_tail, records * size - len(prefix))
        assert len(out) == records * size
        return out
    out = raw.decompress(body, info.file_size + 1)
    assert raw.eof and len(out) == info.file_size and zlib.crc32(out) == info.CRC
    return out


def download(name, blocks):
    root = Path("runs") / name[:-4]
    idx = listing(name)
    for item in idx:
        fn = Path(item.filename).name
        if item.filename.startswith("__MACOSX") or fn.startswith("._"):
            continue
        if fn.endswith(".cms"):
            p = root / "top.cms"
            num = None
        elif fn in ("timekeys", "metadata"):
            p = root / "dtr" / fn
            num = None
        elif fn.startswith("frame") and int(fn[5:]) in blocks:
            p = root / "dtr" / fn
            num = blocks[int(fn[5:])]
        else:
            continue
        if p.exists():
            if not num:
                continue
            with p.open("rb") as current:
                size = int.from_bytes(current.read(12)[8:12], "big")
            if size and p.stat().st_size >= num * size:
                continue
        out = piece(name, item, num)
        p.parent.mkdir(parents=True, exist_ok=True)
        p.write_bytes(out)
    return root
