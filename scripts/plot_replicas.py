"""Render the primary-grid comparison directly from the exported tables."""

import csv
from pathlib import Path

from matplotlib.figure import Figure
from matplotlib.patches import FancyBboxPatch

ROOT = Path(__file__).resolve().parents[1]


def primary(table):
    with (ROOT / "results/tables" / table).open(newline="") as source:
        return [r for r in csv.DictReader(source)
                if r["grid"] == "primary" and r["fit"] == "all"]


def plot(rows, matches, path):
    ink, subdued = "#0b273e", "#445c6e"
    colors = ["#dae4e9", "#08796f", "#3554a6", "#e9a246"]
    fig = Figure(figsize=(11.6, 5.28), facecolor="#f5f9fb")
    ax = fig.add_axes([0, 0, 1, 1])
    ax.set_xlim(0, 1160)
    ax.set_ylim(528, 0)
    ax.axis("off")

    def text(x, y, label, size, color=ink, weight="normal", align="left"):
        ax.text(x, y, label, fontsize=size, color=color, va="center",
                ha=align, weight=weight)

    def cell(x, y, flag, size):
        ax.add_patch(FancyBboxPatch(
            (x - size / 2, y - size / 2), size, size,
            boxstyle="round,pad=0,rounding_size=5", linewidth=0,
            facecolor=colors[flag],
        ))
        if flag:
            text(x, y, ["", "I", "II", "I+II"][flag], 10.5,
                 ink if flag == 3 else "white", "bold", "center")

    text(33, 44, "Which region picks a different closest match?", 21, weight="bold")
    text(34, 86, "Each square represents one sampled frame of sotorasib-bound KRAS.",
         13.5, subdued)
    for x, label, color in zip((35, 243, 465, 690),
                               ("No change", "Switch I only", "Switch II only", "Both switches"),
                               colors):
        ax.add_patch(FancyBboxPatch((x, 125), 18, 18, boxstyle="round,pad=0,rounding_size=3",
                                    linewidth=0, facecolor=color))
        text(x + 29, 134, label, 12.5)
    text(34, 191, "Run", 12, subdued, "bold")
    text(161, 191, "Samples in time order, 0.78–9.35 µs", 12, subdued, "bold")
    for x, h1, h2 in ((884, "Either", "switch"), (1044, "Control pairs", "median")):
        text(x, 188, h1, 12, subdued, "bold", "center")
        text(x, 211, h2, 12, subdued, "bold", "center")
    for n, row in enumerate(rows):
        sub = [m for m in matches if m["replica"] == row["replica"]]
        y = 256 + n * 48
        text(35, y, "Replica " + row["replica"], 13, weight="bold")
        changed = 0
        for j, m in enumerate(sub):
            x = 179 + j * 53
            if n == 0:
                text(x, 217, f"{j + 1:02d}", 10, subdued, align="center")
            flag = int(m["i_frame"] != m["whole_frame"]) + 2 * int(m["ii_frame"] != m["whole_frame"])
            cell(x, y, flag, 39)
            changed += flag != 0
        if len(sub) != 12 or changed != int(row["either_changed"]):
            raise ValueError("Frame count disagrees with summary")
        text(884, y, f"{changed} / 12", 13, ink, "bold", "center")
        text(1044, y, f"{float(row['control_median_either']):g} / 12",
             13, subdued, align="center")
    text(34, 500, "The 5,950 control pairs match both region lengths and exclude the switches.",
         12, subdued)
    fig.savefig(path, dpi=165)


if __name__ == "__main__":
    path = ROOT / "results/figures/replicas.png"
    path.parent.mkdir(exist_ok=True, parents=True)
    plot(primary("replicas.csv"), primary("replica-matches.csv"), path)
