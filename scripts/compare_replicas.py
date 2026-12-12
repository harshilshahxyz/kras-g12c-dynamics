"""Compare whole-protein and local nearest matches in five sotorasib runs."""

import csv
from itertools import combinations

import numpy as np

from scripts.compare_snapshots import (
    FITS, RESIDUES, ROOT, SWITCH_I, SWITCH_II, closest, squared_distances,
)

DATA = ROOT / "docs/replicas"
# Each grid has the same number of candidates as the original 12-snapshot set.
GRIDS = {"primary": slice(2, 36, 3), "early": slice(0, 36, 3), "middle": slice(1, 36, 3)}
SWITCHES = {"i": SWITCH_I, "ii": SWITCH_II}


def controls(length):
    """Contiguous stretches of matching length with no switch residues."""
    outside = ~(SWITCH_I | SWITCH_II)
    return [slice(i, i + length) for i in range(len(RESIDUES) - length + 1)
            if outside[i:i + length].all()]


def residuals(xyz, fit):
    """Per-residue squared errors after a single rigid fit for each pair."""
    matrix = np.zeros((len(xyz), len(xyz), len(RESIDUES)))
    for i, j in combinations(range(len(xyz)), 2):
        matrix[i, j] = matrix[j, i] = squared_distances(xyz[i], xyz[j], fit)
    return matrix


def local_scores(errors, selection, global_best):
    """How much does the regional best improve on the whole-protein choice?"""
    rms = np.sqrt(errors[:, :, selection].mean(axis=-1))
    best, margin = closest(rms)
    rows = np.arange(len(rms))
    gain = rms[rows, global_best] - rms[rows, best]
    return best, margin, gain


def reference_windows(errors, global_best):
    """Enumerate controls. Overlapping windows are descriptive, not replicates."""
    stats = {}
    alternatives = {}
    for key, switch in SWITCHES.items():
        stretches = controls(int(switch.sum()))
        changes, improvements = [], []
        for region in stretches:
            best, _, gain = local_scores(errors, region, global_best)
            changes.append(best != global_best)
            improvements.append(gain.mean())
        stats[f"{key}_control_median_A"] = np.median(improvements)
        stats[f"{key}_control_median_changed"] = np.median(np.sum(changes, axis=1))
        alternatives[key] = list(zip(stretches, changes))
    union_counts = [
        np.count_nonzero(first | second)
        for a, first in alternatives["i"] for b, second in alternatives["ii"]
        if a.stop <= b.start or b.stop <= a.start
    ]
    stats["control_pairs"] = len(union_counts)
    stats["control_median_either"] = np.median(union_counts)
    return stats


def analyze(xyz, times, indices, fit_name):
    errors = residuals(xyz, FITS[fit_name])
    overall = np.sqrt(errors.mean(axis=-1))
    global_best, margin = closest(overall)
    rows = [
        dict(frame=int(indices[j]), time_us=times[j], whole_frame=int(indices[w]),
             whole_gap_A=margin[j])
        for j, w in enumerate(global_best)
    ]
    summary, flags = {}, []
    for key, switch in SWITCHES.items():
        best, local_margin, gain = local_scores(errors, switch, global_best)
        changed = best != global_best
        flags.append(changed)
        summary[f"{key}_changed"] = np.count_nonzero(changed)
        summary[f"{key}_mean_gain_A"] = gain.mean()
        for j, choice in enumerate(best):
            rows[j][f"{key}_frame"] = int(indices[choice])
            rows[j][f"{key}_gap_A"] = local_margin[j]
            rows[j][f"{key}_gain_A"] = gain[j]
    summary["either_changed"] = np.count_nonzero(flags[0] | flags[1])
    # For controls and switches to receive the same treatment we use only
    # the all-residue fit when scoring arbitrary non-switch windows.
    if fit_name == "all":
        summary.update(reference_windows(errors, global_best))
    return summary, rows


def calculate(xyz, times):
    if xyz.shape != (5, 36, 165, 3) or times.shape != (5, 36):
        raise ValueError("Unexpected coordinate or time dimensions")
    if not (np.isfinite(xyz).all() and np.isfinite(times).all() and (np.diff(times) > 0).all()):
        raise ValueError("Invalid coordinates or frame order")
    summaries, matches = [], []
    for fit in FITS:
        for grid, cut in GRIDS.items():
            for n in range(5):
                keys = dict(fit=fit, grid=grid, replica=n + 1)
                indices = np.arange(1, 37)[cut] * 260
                summary, rows = analyze(xyz[n, cut], times[n, cut], indices, fit)
                summaries.append({**keys, **summary})
                matches.extend({**keys, **row} for row in rows)
    return summaries, matches


def write_table(path, rows):
    with path.open("w", newline="", encoding="utf-8") as out:
        writer = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        for row in rows:
            writer.writerow({k: f"{v:.7f}" if isinstance(v, (float, np.floating)) else v
                             for k, v in row.items()})


def main():
    with np.load(DATA / "backbones.npz", allow_pickle=False) as data:
        summaries, matches = calculate(data["ca_angstrom"], data["time_us"])
    tables = ROOT / "results/tables"
    tables.mkdir(parents=True, exist_ok=True)
    write_table(tables / "replicas.csv", summaries)
    write_table(tables / "replica-matches.csv", matches)
    for row in summaries:
        if row["fit"] == "all" and row["grid"] == "primary":
            print(f"Replica {row['replica']}: {row['either_changed']}/12 changed")


if __name__ == "__main__":
    main()
