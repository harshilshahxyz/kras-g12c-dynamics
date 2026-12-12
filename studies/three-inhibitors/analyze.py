"""Recompute contacts, switch comparisons and local pocket shapes."""

import numpy as np
from scipy.spatial import cKDTree
from metrics import (
    R,
    core,
    crystals,
    jaccard,
    pam,
    pocketgrid,
    nearest,
    align,
    pocket,
    measures,
    compare,
)
from readframes import frames, hashes, drugs
from pathlib import Path
import csv
from scipy.spatial.distance import cdist


def write(name, rows, out=Path("results")):
    assert rows
    with (out / (name + ".csv")).open("w", newline="") as f:
        w = csv.DictWriter(f, list(rows[0]), lineterminator="\n")
        w.writeheader()
        for r in rows:
            w.writerow(
                {
                    k: round(float(v), 7) if isinstance(v, (float, np.floating)) else v
                    for k, v in r.items()
                }
            )


def ri(a, b):
    # Adjusted Rand index of two partitions, allowing permutation of labels.
    u, v = np.triu_indices(len(a), 1)
    x = a[u] == a[v]
    y = b[u] == b[v]
    expected = x.mean() * y.mean()
    return ((x & y).mean() - expected) / ((x.mean() + y.mean()) / 2 - expected)


def groups(meta, masks, ids):
    stats = []
    marks = []
    results = {}
    for key, m in masks.items():
        X = m[ids]
        D = jaccard(X, X)
        for k in ([3, 2, 4] if key == "main" else [3]):
            med, sil = pam(D, k)
            med = sorted(ids[med], key=lambda j: m[j].sum())
            d = jaccard(m, m[med])
            label = d.argmin(1) + 1
            results[key + str(k)] = label
            stats.append(
                dict(
                    method=key,
                    k=k,
                    silhouette=sil,
                    ARI_to_main3=ri(results["main3"][ids], label[ids]),
                )
            )
            for a, j in enumerate(med, 1):
                marks.append(
                    dict(
                        method=key,
                        k=k,
                        cluster=a,
                        n=int((label[ids] == a).sum()),
                        drug=meta[j]["drug"],
                        run=meta[j]["run"],
                        anchor=meta[j]["anchor"],
                        time_ns=meta[j]["time_ns"],
                        volume_A3=m[j].sum() * 0.75**3,
                    )
                )
            for i, r in enumerate(meta):
                r["group_" + key + str(k)] = label[i]
                if key == "main" and k == 3:
                    r["distance_to_medoid"] = d[i].min()
    write("clusters", stats)
    write("medoids", marks)


def run():
    Path("results").mkdir(exist_ok=True)
    expected = Path("results/inputs.csv")
    C, valid, variant = crystals()
    sources = hashes()
    with expected.open(newline="") as f:
        if list(csv.DictReader(f)) != [
            {k: str(v) for k, v in row.items()} for row in sources
        ]:
            raise ValueError(
                "Local files do not match the published input fingerprints."
            )
    lys16 = []
    write("variants", variant)
    g = pocketgrid()
    refs = list(C)[:6]
    summaries = []
    nearests = []
    windows = []
    pockets = []
    contact = []
    pairs = []
    dist = []
    lig = []
    seq = None
    for drug, (prefix, stride, reps) in drugs.items():
        for rep in reps:
            print(drug, rep, flush=True)
            info, c, p, z, s, L, rids = frames(drug, rep)
            if seq is None:
                seq = s
            assert s == seq and p.shape == (57, 1307, 3)
            summ, det, win = nearest(c, info)
            summaries.append(dict(drug=drug, run=rep, **summ))
            nearests.extend(det)
            windows.extend(win)
            for j, r in enumerate(info):
                rot, t = align(c[j], C["6OIMA"], valid & core)
                lig.append(L[j] @ rot + t)
                d = pocket(c[j], p[j], z, C["6OIMA"], valid, g)
                dist.append(d)
                pockets.append(
                    dict(
                        **r,
                        **measures(d >= 1.4, g),
                        probe12_A3=(d >= 1.2).sum() * 0.75**3
                    )
                )
                if r["lag"]:
                    continue
                for key in refs:
                    pairs.append(
                        dict(**r, reference=key, **compare(c[j], C[key], valid))
                    )
                mind = np.full(len(R), np.inf)
                np.minimum.at(mind, rids, cdist(p[j], L[j]).min(1))
                assert s[16 - 2] == "LYS"
                lys16.append(
                    dict(
                        drug=drug,
                        run=rep,
                        anchor=r["anchor"],
                        time_ns=r["time_ns"],
                        min_distance_A=mind[16 - 2],
                    )
                )
                for i in np.where(mind <= 5.0)[0]:
                    contact.append(
                        dict(
                            drug=drug,
                            run=rep,
                            anchor=r["anchor"],
                            residue=i + 2,
                            aa=s[i],
                            min_A=mind[i],
                            within4=int(mind[i] <= 4),
                            within45=int(mind[i] <= 4.5),
                        )
                    )
    ids = np.array([j for j, r in enumerate(pockets) if not r["lag"]])
    # Alternative region limited to sites close to an inhibitor in >=50% of anchors.
    consensus = np.mean([cKDTree(lig[j]).query(g)[0] <= 3 for j in ids], axis=0) >= 0.5
    dist = np.array(dist)
    common = (dist >= 1.4) & consensus
    for i, r in enumerate(pockets):
        r["consensus_A3"] = common[i].sum() * 0.75**3
        r["grid_points"] = len(g)
        r["consensus_points"] = consensus.sum()
    groups(pockets, dict(main=dist >= 1.4, probe12=dist >= 1.2, consensus=common), ids)
    for key, data in zip(
        ["replicas", "nearest", "persistence", "geometry", "contacts", "references"],
        [summaries, nearests, windows, pockets, contact, pairs],
    ):
        write(key, data)
    write("lys16-distances", lys16, Path("../../docs/three-inhibitors"))


if __name__ == "__main__":
    run()
