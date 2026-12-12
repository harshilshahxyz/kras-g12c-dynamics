import hashlib
from pathlib import Path
import numpy as np
from collect import drugs, plan
from topo import atoms
from mdtraj.formats import DTRTrajectoryFile
from urllib.request import urlopen

refs = ["6OIMA", "6VJJA", "6EPLR", "4OBEA", "4LDJA", "4EPRA", "4OBEB", "5US4A"]


def crystal(key):
    file = Path("pdb") / (key[:4] + ".pdb")
    if not file.exists():
        file.parent.mkdir(exist_ok=True)
        file.write_bytes(
            urlopen("https://files.rcsb.org/download/" + file.name, timeout=90).read()
        )
    ca = np.full((164, 3), np.nan)
    mov = []
    sw = []
    for l in file.read_text().splitlines():
        if (
            l[:6] not in ("ATOM  ", "HETATM")
            or l[21] != key[-1]
            or l[16] not in " A"
            or l[76:78].strip() == "H"
        ):
            continue
        i = int(l[22:26])
        xyz = [float(l[j : j + 8]) for j in (30, 38, 46)]
        if l[17:20] == "MOV":
            mov.append(xyz)
        if l[:4] == "ATOM" and 2 <= i <= 165:
            if l[12:16].strip() == "CA":
                ca[i - 2] = xyz
            if 58 <= i <= 72:
                sw.append(xyz)
    return ca, np.array(mov), np.array(sw)


def frames(drug, rep):
    pre, s, _ = drugs[drug]
    root = Path("runs") / (pre + rep)
    rows = list(atoms(root / "top.cms"))
    assert all(r["index"] == r["i_des_fullsystem_id"] for r in rows)
    protein = []
    ca = {}
    seq = {}
    lig = []
    sg = None
    for r in rows:
        i = int(r["index"]) - 1
        z = int(r["i_m_atomic_number"])
        n = int(r["i_m_residue_number"])
        a = r["s_m_pdb_atom_name"].strip()
        res = r["s_m_pdb_residue_name"].strip()
        if z < 2:
            continue
        if res in ("O5Y", "GDC", "LYX"):
            lig.append(i)
        elif (
            r["s_m_chain_name"].strip() == "A"
            and 2 <= n <= 165
            and res not in ("NMA", "ACE", "GDP", "HOH", "T3P")
        ):
            protein.append((i, z, n - 2))
            if a == "SG" and n == 12:
                sg = i
            if a == "CA":
                assert n not in ca
                ca[n] = i
                seq[n] = "HIS" if res in ["HIE", "HID", "HIP"] else res
    cids = [ca[i] for i in range(2, 166)]
    ids, elems, rids = np.array(protein).T
    assert len(lig) in [41, 43, 36] and sg is not None
    assert set(elems) == {6, 7, 8, 16}
    P = []
    C = []
    info = []
    L = []
    with DTRTrajectoryFile(str(root / "dtr"), "r") as f:
        for j, b in enumerate(plan(s), 1):
            count = 16 if j % 4 == 0 else 1
            path = root / "dtr" / f"frame{b:09d}"
            with path.open("rb") as fh:
                size = int.from_bytes(fh.read(12)[8:12], "big")
            assert path.stat().st_size >= size * count
            f.seek(s * b)
            xyz, ts, boxes, angles = f.read(count)
            assert (
                len(ts) == count
                and np.allclose(angles, 90)
                and np.allclose(np.diff(ts), 1000, atol=0.05)
            )
            assert abs(ts[0] / 1000 - s * b) < 7
            for k, (x, t, box) in enumerate(zip(xyz.astype(float), ts, boxes)):

                def wrap(d):
                    return d - box * np.rint(d / box)

                raw = x[cids]
                d = wrap(np.diff(raw, axis=0))
                chain = np.vstack([np.zeros(3), np.cumsum(d, axis=0)])
                heavy = chain[rids] + wrap(x[ids] - raw[rids])
                bond = np.min(np.linalg.norm(wrap(x[lig] - x[sg]), axis=1))
                steps = np.linalg.norm(d, axis=1)
                assert (
                    1.5 < bond < 2.1
                    and 2.7 < steps.min()
                    and steps.max() < 4.4
                    and np.isfinite(heavy).all()
                )
                info.append(
                    dict(
                        drug=drug,
                        run=rep,
                        anchor=j,
                        lag=k,
                        record=s * b + k,
                        time_ns=t / 1000,
                        cys12_ligand_A=bond,
                        max_ca_step_A=steps.max(),
                    )
                )
                C.append(chain)
                P.append(heavy)
                L.append(chain[10] + wrap(x[lig] - raw[10]))
    assert (np.diff([r["time_ns"] for r in info]) > 0).all()
    return (
        info,
        np.array(C),
        np.array(P),
        elems,
        tuple(seq[i] for i in range(2, 166)),
        np.array(L),
        rids,
    )


def inputs():
    for key in sorted(set(k[:4] for k in refs)):
        yield Path("pdb") / (key + ".pdb")
    for _, (pre, s, runs) in drugs.items():
        for rep in runs:
            root = Path("runs") / (pre + rep)
            yield root / "top.cms"
            for name in ["metadata", "timekeys"] + [
                f"frame{b:09d}" for b in [0] + plan(s)
            ]:
                yield root / "dtr" / name


def hashes():
    return [
        dict(
            path=str(p),
            bytes=p.stat().st_size,
            sha256=hashlib.sha256(p.read_bytes()).hexdigest(),
        )
        for p in inputs()
    ]
