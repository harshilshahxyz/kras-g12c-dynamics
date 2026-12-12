"""Compare the 12 representative KRAS backbones from Zenodo 3711537."""

import argparse
import csv
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory
from urllib.request import urlopen

import numpy as np

from scripts.check_data import DATA, check_file

ROOT = DATA.parent
NAMES = [f"S{state}_{i:02d}" for state in range(1, 5) for i in range(1, 4)]


def load_samples(fetch=False):
    """Read only the named snapshots. Keep the raw archive downloads optional."""
    with (DATA / "manifest.csv").open(encoding="utf-8", newline="") as source:
        records = {row["path"]: row for row in csv.DictReader(source)}
    samples = []
    for name in NAMES:
        key = f"sotorasib/{name}.pdb"
        row = records[key]
        path = DATA / "raw" / key
        size = int(row["bytes"])
        if fetch and not path.exists():
            path.parent.mkdir(parents=True, exist_ok=True)
            url = f"https://zenodo.org/api/records/3711537/files/{name}.pdb/content"
            with TemporaryDirectory(dir=path.parent) as tmp:
                candidate = Path(tmp) / path.name
                with urlopen(url, timeout=30) as response:
                    candidate.write_bytes(response.read(size + 1))
                if check_file(candidate, size, row["md5"]):
                    raise ValueError(f"Download failed verification for {name}")
                candidate.rename(path)
        if not path.is_file():
            raise FileNotFoundError(f"{key} missing. The --fetch option downloads the 12 PDBs.")
        error = check_file(path, size, row["md5"])
        if error:
            raise ValueError(f"{key} failed verification ({error})")
        samples.append(read_ca(path))
    return np.stack(samples)


def read_ca(path):
    """Extract one alpha carbon per residue in chain A, in residue order."""
    coords = []
    numbers = []
    for line in path.read_text(encoding="ascii").splitlines():
        if line.startswith("ATOM  ") and line[12:16].strip() == "CA" and line[21] == "A":
            numbers.append(int(line[22:26]))
            coords.append([float(line[i:i+8]) for i in (30, 38, 46)])
    if numbers != list(range(2, 167)):
        raise ValueError(f"Unexpected residue numbering in {path.name}")
    return np.asarray(coords)


RESIDUES = np.arange(2, 167)
ALL = np.ones(len(RESIDUES), dtype=bool)
SWITCH_I = (RESIDUES >= 25) & (RESIDUES <= 40)
SWITCH_II = (RESIDUES >= 58) & (RESIDUES <= 72)
FITS = {"all": ALL, "outside_switches": ~(SWITCH_I | SWITCH_II)}
REGIONS = {"all": ALL, "switch_i": SWITCH_I, "switch_ii": SWITCH_II}


def squared_distances(a, b, fit):
    """Fit on the selected atoms and return squared residuals for every atom."""
    x, y = a - a[fit].mean(axis=0), b - b[fit].mean(axis=0)
    u, _, vt = np.linalg.svd(x[fit].T @ y[fit])
    # Only proper rotations preserve the handedness of the input coordinates.
    if np.linalg.det(u @ vt) < 0:
        u[:, -1] *= -1
    delta = x @ u @ vt - y
    return np.sum(delta**2, axis=1)


def compare(coords, fit):
    """Score all three regions after the same fit for each pair."""
    scores = {region: np.zeros((len(coords), len(coords))) for region in REGIONS}
    for i, j in combinations(range(len(coords)), 2):
        distances = squared_distances(coords[i], coords[j], fit)
        for region, mask in REGIONS.items():
            value = np.sqrt(distances[mask].mean())
            scores[region][i, j] = scores[region][j, i] = value
    return scores


def closest(matrix):
    # Exclude self-matches. Report the gap to the runner-up to expose near ties.
    candidates = matrix.copy()
    np.fill_diagonal(candidates, np.inf)
    order = np.argsort(candidates, axis=1, kind="stable")
    first, second = order[:, 0], order[:, 1]
    rows = np.arange(len(candidates))
    return first, candidates[rows, second] - candidates[rows, first]


def report(results, tables):
    with (tables / "sotorasib-rmsd.csv").open("w", newline="", encoding="utf-8") as f:
        rows = csv.writer(f, lineterminator="\n")
        columns = [(fit, region) for fit in FITS for region in REGIONS]
        rows.writerow(["snapshot_a", "snapshot_b"] +
                      [f"fit_{fit}_score_{region}_angstrom" for fit, region in columns])
        for i, j in combinations(range(len(NAMES)), 2):
            rows.writerow([NAMES[i], NAMES[j]] +
                          [f"{results[fit][r][i, j]:.6f}" for fit, r in columns])
    with (tables / "closest.csv").open("w", newline="", encoding="utf-8") as f:
        rows = csv.writer(f, lineterminator="\n")
        rows.writerow(["fit", "snapshot", "region", "closest", "rmsd_angstrom",
                       "gap_to_second_angstrom", "different_from_all"])
        for fit, scores in results.items():
            baseline, _ = closest(scores["all"])
            changes = []
            for region, matrix in scores.items():
                best, gaps = closest(matrix)
                changes.append(best != baseline)
                for i, j in enumerate(best):
                    rows.writerow([fit, NAMES[i], region, NAMES[j], f"{matrix[i,j]:.6f}",
                                   f"{gaps[i]:.6f}", bool(best[i] != baseline[i])])
            print(f"{fit} fit: switch I {sum(changes[1])}, switch II {sum(changes[2])}, "
                  f"either {sum(changes[1] | changes[2])} of {len(baseline)} changed")


def plot_matches(scores, filename):
    from matplotlib.figure import Figure

    fig = Figure(figsize=(11.5, 3.55), facecolor="#f5f9fb")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(-3.6, 14.9)
    ax.set_ylim(-0.9, 4.7)
    ax.axis("off")
    ink, muted, focus = "#0b273e", "#466076", "#007972"
    ax.text(-3.05, 3.81, "Which snapshots change their closest match?",
            weight="bold", color=ink, fontsize=19)
    ax.text(-3.05, 3.20, "Compared with the fit across all 165 Cα atoms", fontsize=13, color=muted)
    for x, label, fill in [(8.12, "Changed", focus), (11.21, "Same", "white")]:
        ax.scatter(x, 3.4, s=130, facecolor=fill, edgecolor=focus if fill==focus else muted)
        ax.text(x+.3, 3.4, label, va="center", color=ink, fontsize=12)
    for group in range(4):
        x = group * 3
        ax.text(x+1, 2.34, f"S{group+1}", ha="center", color=ink, weight="bold", fontsize=14)
        for pos in range(3):
            ax.text(x+pos, 1.85, f"0{pos+1}", ha="center", color=muted, fontsize=11)
        if group:
            ax.plot([x-.5, x-.5], [-.38, 2.64], color="#c8d8e0", lw=1)
    baseline, _ = closest(scores["all"])
    for y, region, label in [(1, "switch_i", "Switch I"), (0, "switch_ii", "Switch II")]:
        changed = closest(scores[region])[0] != baseline
        ax.text(-3.05, y, label, va="center", color=ink, fontsize=15)
        ax.text(14.25, y, f"{sum(changed)} of 12", va="center", ha="right", color=ink,
                weight="bold", fontsize=15)
        for i, flag in enumerate(changed):
            ax.scatter(i, y, s=300, facecolor=focus if flag else "white",
                       edgecolor=focus if flag else "#8ba6b4", linewidth=1.6)
    fig.savefig(filename, dpi=165)



def plot(matrix, filename):
    from matplotlib.colors import LinearSegmentedColormap
    from matplotlib.figure import Figure

    fig = Figure(figsize=(11.4, 7.2), facecolor="#f5f9fb")
    ax = fig.add_axes([0.096, 0.045, 0.88, 0.77])
    colors = LinearSegmentedColormap.from_list(
        "distance", ["#e5f6f4", "#95e2d5", "#238e98", "#125072", "#0b233c"]
    )
    values = matrix.copy()
    np.fill_diagonal(values, np.nan)
    ax.set_facecolor("#e4ebef")
    ax.imshow(values, vmin=1, vmax=3.2, cmap=colors, aspect="auto", interpolation="nearest")
    ax.set_xticks(range(len(NAMES)), NAMES)
    ax.set_yticks(range(len(NAMES)), NAMES)
    ax.xaxis.tick_top()
    ax.tick_params(length=0, pad=9, labelsize=11, colors="#1b384d")
    ax.spines[:].set_visible(False)
    for i in range(1, len(NAMES)):
        width = 3 if i % 3 == 0 else 0.6
        ax.axhline(i - 0.5, color="#f5f9fb", linewidth=width)
        ax.axvline(i - 0.5, color="#f5f9fb", linewidth=width)
    for (i, j), value in np.ndenumerate(matrix):
        ax.text(j, i, f"{value:.2f}" if i != j else "–", ha="center", va="center",
                fontsize=11, color="#09243c" if value < 2.13 else "white")
    fig.text(0.028, 0.927, "Sotorasib-bound KRAS G12C", color="#0b273e",
             fontsize=20, weight="bold")
    fig.text(0.029, 0.88, "Pairwise Cα RMSD (Å)  /  Residues 2–166",
             color="#36566e", fontsize=13)
    scale = fig.add_axes([0.68, 0.918, 0.292, 0.018])
    scale.imshow(np.linspace(1, 3.2, 256)[None, :], aspect="auto", cmap=colors)
    scale.axis("off")
    fig.text(0.68, 0.877, "1.0 Å   Closer", fontsize=11, color="#36566e")
    fig.text(0.972, 0.877, "Farther   3.2 Å", fontsize=11, color="#36566e", ha="right")
    fig.savefig(filename, dpi=165)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--fetch", action="store_true",
                        help="Download missing representative PDB files from Zenodo")
    coords = load_samples(parser.parse_args().fetch)
    results = {name: compare(coords, mask) for name, mask in FITS.items()}
    tables, figures = ROOT / "results/tables", ROOT / "results/figures"
    for folder in (tables, figures):
        folder.mkdir(parents=True, exist_ok=True)
    report(results, tables)
    plot(results["all"]["all"], figures / "sotorasib-rmsd.png")
    plot_matches(results["all"], figures / "closest.png")


if __name__ == "__main__":
    main()
