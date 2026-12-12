"""Draw plain, axis-labelled figures from the public tables and model paths."""

import matplotlib as mpl
from matplotlib.figure import Figure
from matplotlib.ticker import PercentFormatter
import numpy as np

from scripts.adolescent_use import ROOT, read_table, scenarios

OUT = ROOT / "results" / "figures" / "adolescent-use"
MONTHS = np.arange(1, 31)
INK = "#182635"
TEAL = "#184e64"
STYLE = {
    "font.family": "DejaVu Sans",
    "font.size": 11,
    "text.color": INK,
    "axes.labelcolor": INK,
    "axes.labelpad": 8,
    "axes.titlepad": 12,
    "axes.titlesize": 12,
    "axes.spines.right": False,
    "axes.spines.left": False,
    "axes.spines.top": False,
    "axes.edgecolor": "#828b91",
    "axes.axisbelow": True,
    "xtick.major.size": 0,
    "ytick.major.size": 0,
    "xtick.major.pad": 7,
    "ytick.major.pad": 7,
    "grid.color": "#e1e5e8",
    "grid.linewidth": 0.65,
    "lines.linewidth": 1.8,
}


def panels(n=1, height=3.6, share=True):
    fig = Figure(figsize=(11, height), layout="constrained", facecolor="white")
    fig.get_layout_engine().set(w_pad=0.18, h_pad=0.16, wspace=0.05)
    axes = fig.subplots(1, n, sharey=share, squeeze=False)[0]
    return fig, axes


def export(fig, name):
    fig.savefig(OUT / (name + ".png"), dpi=155)


def first_use():
    rows = read_table("reported-onset.csv")
    fig, (ax,) = panels(height=2.95)
    positions = [2, 1, 0]
    ax.set_yticks(positions, [r["product"] for r in rows])
    ax.set(
        xlim=(10, 17),
        ylim=(-0.5, 2.7),
        xlabel="Reported age at first use (years, mean ± 1 SD)",
    )
    ax.grid(axis="x")
    for y, r in zip(positions, rows):
        x = float(r["mean_age_years"])
        ax.errorbar(x, y, xerr=float(r["sd_years"]), fmt="o", color=TEAL, capsize=4)
        ax.annotate(
            f"{x:.1f}", (x, y), xytext=(0, 9), textcoords="offset points", ha="center"
        )
    export(fig, "01-first-use")


def national_survey():
    data = read_table("us-2025.csv")
    ages = ["12–13", "14–15", "16–17"]
    fields = [
        "first_use_past_year_percent_all_in_age_group",
        "past_month_percent_all_in_age_group",
    ]
    fig, axes = panels(3)
    for i, (ax, product) in enumerate(
        zip(axes, dict.fromkeys(r["product"] for r in data))
    ):
        rows = {r["age_at_interview"]: r for r in data if r["product"] == product}
        for j, (field, label) in enumerate(
            zip(fields, ["First use in past year", "Any use in past month"])
        ):
            ax.bar(
                np.arange(3) + (j - 0.5) * 0.35,
                [float(rows[a][field]) for a in ages],
                width=0.32,
                color=(TEAL, "#abbac4")[j],
                label=label,
            )
        ax.set_title(product)
        ax.set_xticks(range(3), ages)
        ax.set_ylim(0, 12)
        ax.set_yticks(range(0, 13, 3))
        ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
        ax.grid(axis="y")
        if i == 0:
            ax.legend(frameon=False, loc="upper left", fontsize=10)
    fig.supxlabel("Age at interview (years), U.S. survey, 2025", fontsize=11)
    export(fig, "02-us-age-groups")


def high_schools():
    rows = read_table("los-angeles-high-schools.csv")
    fig, (ax,) = panels(height=4.0)
    terms = list(dict.fromkeys(r["term"] for r in rows))
    for product, color, marker in zip(
        dict.fromkeys(r["product"] for r in rows),
        ("#666971", TEAL, "#8a4d2c"),
        ("s", "o", "^"),
    ):
        values = {
            r["term"]: float(r["published_past_month_percent"])
            for r in rows
            if r["product"] == product
        }
        ax.plot(
            range(4),
            [values[t] for t in terms],
            color=color,
            marker=marker,
            label=product,
        )
    ax.set_xticks(range(4), terms)
    ax.set_ylim(0, 26)
    ax.set_ylabel("Reported use in past month")
    ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
    ax.grid(axis="y")
    ax.legend(frameon=False, loc="lower left", bbox_to_anchor=(0, 1), ncol=3, fontsize=10)
    export(fig, "03-high-school-trends")


def vaping_follow_up():
    rows = read_table("bay-area-ecigarettes.csv")
    fig, axes = panels(2, share=False)
    for ax, field, label in zip(
        axes,
        ["mean_days_per_typical_month", "published_daily_percent"],
        ["Mean days of use per typical month", "Participants reporting daily use"],
    ):
        y = [float(r[field]) for r in rows]
        ax.set_title(label)
        ax.set_xticks(range(3), ["Enrollment", "6 months", "12 months"])
        ax.set(ylim=(0, 35), xlim=(-0.28, 2.28))
        ax.set_yticks([0, 10, 20, 30])
        ax.grid(axis="y")
        ax.plot(range(3), y, "o-", color=TEAL)
        unit = "%" if field.endswith("percent") else ""
        if unit:
            ax.yaxis.set_major_formatter(PercentFormatter(100, decimals=0))
        for j, v in enumerate(y):
            ax.annotate(
                f"{v:.1f}{unit}",
                (j, v),
                xytext=(0, 10),
                textcoords="offset points",
                ha="center",
            )
    export(fig, "04-vaping-follow-up")


def model_axes(axes):
    axes[0].set_ylabel("Days of use per 30 days")
    for ax in axes:
        ax.set_ylim(-1, 30)
        ax.set_yticks([0, 10, 20, 30])
        ax.grid(axis="y")


def age_simulation():
    fig, axes = panels(3)
    model_axes(axes)
    for ax, row in zip(axes, read_table("reported-onset.csv")):
        ax.set_title(row["product"])
        age = float(row["mean_age_years"]) + (MONTHS - 1) / 12
        ax.plot(age, scenarios()["rebound"], color=TEAL)
        ax.set_xlim(12.9, 17.1)
        ax.set_xticks(range(13, 18))
    fig.supxlabel("Illustrative age (years)", fontsize=11)
    export(fig, "05-age-simulation")


def three_paths():
    fig, axes = panels(3)
    model_axes(axes)
    paths = scenarios()
    for ax, key, label in zip(
        axes,
        ["no_dip", "rebound", "sustained_reduction"],
        ["Steady", "Rebound", "Drop to zero"],
    ):
        days = paths[key]
        ax.set_title(f"{label} ({sum(days)} days)")
        ax.set_xticks([1, 6, 12, 18, 24, 30])
        ax.set_xlim(0, 31)
        ax.plot(MONTHS, days, ".-", color=TEAL, markersize=4.5)
    fig.supxlabel("Simulated month since first use", fontsize=11)
    export(fig, "06-three-paths")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    with mpl.rc_context(STYLE):
        first_use()
        national_survey()
        high_schools()
        vaping_follow_up()
        age_simulation()
        three_paths()
