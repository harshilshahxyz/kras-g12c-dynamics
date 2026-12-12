"""Check the supplied derivatives offline and optionally verify source records."""

from pathlib import Path
import csv, hashlib
import numpy as np
from readframes import frames, hashes
from metrics import core, errors, whole, regions
import sys


def read(name):
    with (Path("results") / (name + ".csv")).open(newline="") as f:
        return list(csv.DictReader(f))


def prior(npz):
    assert (
        hashlib.sha256(Path(npz).read_bytes()).hexdigest()
        == "1d4cf4f1ecde72368aca727e6b78bbb7021013accf2ba90f0fa54acd49d429d7"
    )
    xyz = np.load(npz)["ca_angstrom"]
    for mask in [np.ones(165, bool), np.r_[core, True]]:
        counts = []
        for run in xyz:
            a = run[2::3]
            E = np.array([[errors(x, y, mask) for y in a] for x in a])
            E[np.arange(12), np.arange(12)] = np.inf
            w = E.mean(2).argmin(1)
            counts.append(
                int(
                    (
                        (w != E[:, :, 23:39].mean(2).argmin(1))
                        | (w != E[:, :, 56:71].mean(2).argmin(1))
                    ).sum()
                )
            )
        print(
            "Original 165-site sotorasib check",
            mask.sum(),
            "fit sites",
            counts,
            sum(counts),
        )
        assert sum(counts) == (47 if mask.all() else 49)
    for i, rep in enumerate("12345"):
        info, c, *_ = frames("sotorasib", rep)
        for j, r in enumerate(info):
            if r["lag"] == 0:
                old = xyz[i, r["record"] // 260 - 1, :164]
                assert np.max(errors(c[j], old, whole)) < 1e-6
    print(
        "All 60 resampled sotorasib anchors agree with archived backbone data within 0.001 A."
    )


def verify():
    g = read("geometry")
    a = [r for r in g if r["lag"] == "0"]
    assert (
        len(g) == 855
        and len(set((r["drug"], r["run"], r["record"]) for r in g)) == 855
        and len(a) == 180
    )
    assert (
        len(read("references")) == 180 * 6
        and len(read("replicas")) == 15
        and len(read("persistence")) == 45
    )
    assert all(
        0 < float(r["volume_A3"]) <= float(r["probe12_A3"])
        and 0 < float(r["consensus_A3"]) <= float(r["volume_A3"])
        for r in g
    )
    nearest = read("nearest")
    for r in nearest:
        assert all(
            r[name + "_choice"] != r["anchor"] and float(r[name + "_gain_A"]) >= 0
            for name in regions
        )
        assert int(r["either"]) == (
            len(set(r[name + "_choice"] for name in regions)) > 1
        )
    assert all(int(r["control_pairs"]) == 5800 for r in read("replicas"))
    for w in read("persistence"):
        d = [
            r
            for r in nearest
            if r["fit"] == "all"
            and all(r[k] == w[k] for k in ["drug", "run", "anchor"])
        ]
        assert len(d) == 16 and all(int(r["lag"]) == j for j, r in enumerate(d))
        assert sum(int(r["either"]) for r in d) == int(w["n_disagree"])
        assert (w["first_agreement_lag"] == "") == (int(w["n_disagree"]) == 16)
    print(
        "855 distinct records, 180 anchors, 45 complete windows, 1,080 crystal comparisons. All summary checks passed."
    )
    for key in ("cys12_ligand_A", "max_ca_step_A"):
        v = [float(r[key]) for r in g]
        print(key, min(v), max(v))
    if Path("runs").exists():
        assert [{k: str(v) for k, v in r.items()} for r in hashes()] == read("inputs")
        print("Verified input checksums against results/inputs.csv.")


if __name__ == "__main__":
    if len(sys.argv) > 1:
        prior(sys.argv[1])
    verify()
