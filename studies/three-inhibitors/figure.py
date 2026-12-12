"""Plot all recorded Lys16 distances, including points above the contact cutoffs."""
import csv
from pathlib import Path

from matplotlib.figure import Figure

REPORT = Path(__file__).resolve().parents[2] / "docs/three-inhibitors"


def render():
    with (REPORT / "lys16-distances.csv").open(newline="") as f:
        rows = list(csv.DictReader(f))
    fig = Figure(figsize=(11, 3.6), facecolor="white")
    axes = fig.subplots(1, 3, sharey=True)
    fig.subplots_adjust(left=.082, right=.983, bottom=.18, top=.83, wspace=.115)
    for i, (ax, drug) in enumerate(zip(axes, ("sotorasib", "divarasib", "olomorasib"))):
        group = [r for r in rows if r["drug"] == drug]
        runs = sorted({r["run"] for r in group})
        assert len(runs) == 5
        for j, run in enumerate(runs):
            samples = [r for r in group if r["run"] == run]
            assert [int(r["anchor"]) for r in samples] == list(range(1, 13))
            x = [j + (k - 5.5) * .064 for k in range(12)]
            y = [float(r["min_distance_A"]) for r in samples]
            ax.scatter(x, y, s=14, color="#184e64", lw=0, alpha=.82, zorder=3)
        ax.set_title(drug.capitalize(), fontsize=13, pad=11, color="#182635")
        ax.set_xlim(-.55, 4.55)
        ax.set_ylim(2, 7.15)
        ax.set_xticks(range(5), runs)
        ax.set_yticks(range(2, 8))
        ax.tick_params(axis="both", labelsize=11, colors="#34404a", length=0, pad=7)
        ax.set_axisbelow(True)
        ax.grid(axis="y", color="#e1e5e8", linewidth=.65)
        ax.axhline(4, color="#854523", linestyle=(0, (4, 3)), linewidth=1)
        ax.spines[["top", "left", "right"]].set_visible(False)
        ax.spines["bottom"].set_color("#828b91")
    axes[0].set_ylabel("Lys16 distance (Å)", labelpad=10, fontsize=12)
    fig.text(.532, .025, "Simulation run", fontsize=11, ha="center")
    fig.savefig(REPORT / "lys16.png", dpi=155)


if __name__ == "__main__":
    render()
