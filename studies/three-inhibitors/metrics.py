import numpy as np
from scipy.spatial import cKDTree
from itertools import combinations
from readframes import crystal, refs

R = np.arange(2, 166)
I = (R >= 25) & (R <= 40)
II = (R >= 58) & (R <= 72)
core = ~(I | II)
whole = R > 0
regions = {"whole": whole, "I": I, "II": II}


def align(x, y, keep):
    a = x[keep].mean(0)
    b = y[keep].mean(0)
    u, _, v = np.linalg.svd((x[keep] - a).T @ (y[keep] - b))
    if np.linalg.det(u @ v) < 0:
        u[:, -1] *= -1
    rot = u @ v
    return rot, b - a @ rot


def errors(x, y, keep):
    rot, t = align(x, y, keep)
    return ((x @ rot + t - y) ** 2).sum(1)


def controls(E, w):
    def windows(n):
        seq = [j for j in range(len(core) - n + 1) if core[j : j + n].all()]
        rms = np.sqrt(np.array([E[:, :, j : j + n].mean(2) for j in seq]))
        return (
            np.array(seq),
            rms.argmin(2) != w,
            np.median((rms[:, np.arange(len(w)), w] - rms.min(2)).mean(1)),
        )

    a, x, gi = windows(16)
    b, y, gii = windows(15)
    ok = (a[:, None] + 16 <= b) | (b + 15 <= a[:, None])
    counts = (x[:, None, :] | y[None, :, :]).sum(2)[ok]
    return dict(
        control_pairs=len(counts),
        control_median=np.median(counts),
        control_I_gain_A=gi,
        control_II_gain_A=gii,
    )


def nearest(c, info):
    ids = [i for i, r in enumerate(info) if r["lag"] == 0]
    A = c[ids]
    assert len(A) == 12
    summary = {}
    details = []
    windows = []
    for fit, keep in [("all", whole), ("core", core)]:
        targets = c if fit == "all" else A
        points = info if fit == "all" else [info[k] for k in ids]
        E = np.array([[errors(x, y, keep) for y in A] for x in targets])
        selfidx = np.array([r["anchor"] - 1 for r in points])
        drift = E[np.arange(len(E)), selfidx].copy()
        E[np.arange(len(E)), selfidx] = np.inf
        best = {}
        stats = []
        for j, r in enumerate(points):
            stats.append(dict(fit=fit, **r))
        for name, sel in regions.items():
            rms = np.sqrt(E[:, :, sel].mean(2))
            best[name] = pick = rms.argmin(1)
            gaps = np.diff(np.sort(rms)[:, :2], axis=1)[:, 0]
            gain = rms[np.arange(len(E)), best["whole"]] - rms.min(1)
            delta = np.sqrt(drift[:, sel].mean(1))
            for j, r in enumerate(stats):
                r.update(
                    {
                        name + "_choice": pick[j] + 1,
                        name + "_gap_A": gaps[j],
                        name + "_gain_A": gain[j],
                        name + "_drift_A": delta[j],
                    }
                )
            if name != "whole":
                sel0 = [j for j, r in enumerate(points) if not r["lag"]]
                summary[fit + "_" + name + "_changed"] = int(
                    (pick != best["whole"])[sel0].sum()
                )
                summary[fit + "_" + name + "_gain_A"] = gain[sel0].mean()
        changed = (best["I"] != best["whole"]) | (best["II"] != best["whole"])
        for j, r in enumerate(stats):
            r["either"] = int(changed[j])
        details.extend(stats)
        if fit == "all":
            summary.update(controls(E[ids], best["whole"][ids]))
            for k in ids[3::4]:
                span = slice(k, k + 16)
                same = np.all([v[span] == v[k] for v in best.values()], axis=0)

                def lost(x):
                    return int(np.where(~x)[0][0]) if not x.all() else ""

                def stays(key):
                    return (best[key][span] == best[key][k]) & (
                        best[key][span] != best["whole"][span]
                    )

                win = dict(
                    **info[k],
                    start_either=int(changed[k]),
                    end_either=int(changed[k + 15]),
                    n_disagree=int(changed[span].sum()),
                    first_agreement_lag=lost(changed[span]),
                    first_triplet_change_lag=lost(same),
                    first_I_loss_lag=lost(stays("I")),
                    first_II_loss_lag=lost(stays("II"))
                )
                windows.append(win)
        summary[fit + "_either"] = int(
            changed[ids].sum() if fit == "all" else changed.sum()
        )
    return summary, details, windows


def compare(x, y, valid):
    e = errors(x, y, valid & core)
    return {
        n + "_A": np.sqrt(e[mask & valid].mean())
        for n, mask in [("core", core), ("I", I), ("II", II)]
    }


def crystals():
    C = {name: crystal(name)[0] for name in refs}
    valid = np.isfinite(list(C.values())[:6]).all(axis=(0, 2))
    results = []
    for group, names in [
        ("GDP", ["4OBEA", "4LDJA", "4EPRA", "4OBEB"]),
        ("reduced", ["4OBEA", "4LDJA", "4EPRA", "4OBEB", "5US4A"]),
    ]:
        ok = np.isfinite([C[k] for k in names]).all(axis=(0, 2))
        for u, v in combinations(names, 2):
            results.append(
                dict(
                    mask=group,
                    first=u,
                    second=v,
                    core_n=int((core & ok).sum()),
                    II_n=int((II & ok).sum()),
                    **compare(C[u], C[v], ok)
                )
            )
    return C, valid, results


def pocketgrid(step=0.75):
    _, ligand, switch = crystal("6OIMA")
    axes = [np.arange(a - 3, b + 3, step) for a, b in zip(ligand.min(0), ligand.max(0))]
    g = np.stack(np.meshgrid(*axes, indexing="ij"), axis=-1).reshape(-1, 3)
    assert len(ligand) == 41
    return g[(cKDTree(ligand).query(g)[0] <= 3) & (cKDTree(switch).query(g)[0] <= 6)]


def pocket(ca, p, z, ref, valid, g):
    rot, t = align(ca, ref, valid & core)
    q = p @ rot + t
    lower = g.min(0) - 4
    upper = g.max(0) + 4
    near = ((q >= lower) & (q <= upper)).all(1)
    d = np.full(len(g), np.inf)
    for elem, r in [(6, 1.70), (7, 1.55), (8, 1.52), (16, 1.80)]:
        subset = q[near & (z == elem)]
        if len(subset):
            d = np.minimum(d, cKDTree(subset).query(g, distance_upper_bound=4)[0] - r)
    return d


def measures(mask, g, step=0.75):
    assert mask.sum() > 3
    axes = np.sqrt(np.linalg.eigvalsh(np.cov(g[mask].T, bias=True)))[::-1]
    return dict(
        volume_A3=mask.sum() * step**3,
        axis1_A=axes[0],
        axis2_A=axes[1],
        axis3_A=axes[2],
        elongation=axes[0] / axes[2],
    )


def jaccard(x, y):
    a = x.astype(float) @ y.astype(float).T
    return 1 - a / (x.sum(1)[:, None] + y.sum(1) - a)


def pam(D, k):
    # Deterministic greedy build followed by best single swaps until convergence.
    med = []
    for i in range(k):
        prev = D[:, med].min(1) if med else np.ones(len(D))
        med.append(int(np.minimum(D, prev[:, None]).sum(0).argmin()))
    while True:
        score = D[:, med].min(1).sum()
        best = score
        trial = med
        for j in range(k):
            rest = med[:j] + med[j + 1 :]
            costs = np.minimum(D, D[:, rest].min(1)[:, None]).sum(0)
            if costs.min() < best - 1e-9:
                best = costs.min()
                trial = rest + [int(costs.argmin())]
        if best == score:
            break
        med = trial
    med = sorted(med)
    labels = D[:, med].argmin(1)
    ss = []
    for i, c in enumerate(labels):
        a = D[i, labels == c].sum() / max(1, (labels == c).sum() - 1)
        b = min(D[i, labels == j].mean() for j in range(k) if j != c)
        ss.append((b - a) / max(a, b) if (labels == c).sum() > 1 else 0.0)
    return med, np.mean(ss)
