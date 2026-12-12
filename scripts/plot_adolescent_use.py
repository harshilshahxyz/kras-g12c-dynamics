"""Rebuild the six adolescent-use figures from published summaries and model paths."""

import matplotlib as mpl
import numpy as np
from matplotlib import font_manager
from matplotlib.figure import Figure
from matplotlib.lines import Line2D
from matplotlib.patches import Rectangle
from matplotlib.ticker import FuncFormatter

from scripts.adolescent_use import ROOT, read_table, scenarios

OUT = ROOT / "results" / "figures" / "adolescent-use"
products = ["Cigarettes", "Smoked cannabis", "Nicotine vaping"]
national = ["Cigarettes", "Cannabis, any form", "Nicotine vaping"]
months = np.arange(1, 31)

ink, muted, grid, paper = "#102C40", "#42596B", "#D3DFE4", "#F8FAF9"
colors = ["#B14D27", "#007870", "#4159AC"]
font = "DejaVu Sans"
if "Avenir Next" in {f.name for f in font_manager.fontManager.ttflist}:
    font = "Avenir Next"

style = {
    "font.family": font,
    "axes.unicode_minus": False,
    "text.color": ink,
    "axes.facecolor": paper,
    "axes.edgecolor": grid,
    "axes.labelcolor": muted,
    "xtick.color": muted,
    "ytick.color": muted,
    "axes.spines.top": False,
    "axes.spines.left": False,
    "axes.spines.right": False,
}


def page(n, tag, title, description, h=9.1):
    f = Figure(figsize=(15, h), facecolor=paper)
    f.text(0.055, 0.938, tag, fontsize=13, weight="bold", color="#006F68")
    f.text(
        0.945,
        0.938,
        f"ADOLESCENT HEALTH     /     {n:02d}",
        ha="right",
        fontsize=12,
        weight="bold",
        color=muted,
    )
    f.text(0.053, 0.852, title, fontsize=31, weight="bold")
    f.text(0.055, 0.79, description, fontsize=16, color=muted, va="bottom")
    return f


def line(f, y):
    f.add_artist(Line2D([0.055, 0.945], [y, y], color=grid, lw=1, transform=f.transFigure))


def txt(f, x, y, t, size=14, col=ink, bold=False, ha="left"):
    f.text(
        x, y, t, fontsize=size, color=col, weight="bold" if bold else "normal", ha=ha, va="center"
    )


def export(f, name):
    f.savefig(OUT / (name + ".png"), dpi=156, facecolor=paper)


def foot(f, text, src):
    line(f, 0.142)
    txt(f, 0.055, 0.101, text, 13, ink, True)
    txt(f, 0.055, 0.050, src, 11.5, muted)


def first_use():
    onset = {r["product"]: r for r in read_table("reported-onset.csv")}
    means = [float(onset[p]["mean_age_years"]) for p in products]
    sds = [float(onset[p]["sd_years"]) for p in products]
    counts = [int(onset[p]["respondents"]) for p in products]
    f = page(
        1,
        "OBSERVED    /    SELF-REPORTED AGES",
        "When did these teens first try each product?",
        "An online U.S. study included 2,630 adolescents aged 14–18 who had already used cannabis.",
    )
    ax = f.add_axes([0.271, 0.298, 0.545, 0.385])
    ax.set_xlim(10, 17)
    ax.set_ylim(-0.50, 2.50)
    ax.set_xticks(range(10, 18))
    ax.set_xlabel("Age at first use, in years", fontsize=14, labelpad=12)
    ax.set_yticks([])
    ax.grid(axis="x", color=grid, lw=0.9)
    ax.set_axisbelow(True)
    ax.tick_params(axis="x", labelsize=13, length=0, pad=7)
    for i, (p, m, sd, n, c) in enumerate(zip(products, means, sds, counts, colors)):
        y = 2 - i
        ax.plot([m - sd, m + sd], [y, y], color=c, lw=5, solid_capstyle="round")
        ax.scatter(m, y, s=175, facecolor=c, edgecolor=paper, linewidth=2, zorder=3)
        yy = 0.298 + 0.385 * (y + 0.5) / 3
        txt(f, 0.055, yy + 0.015, p, 17, ink, True)
        txt(f, 0.055, yy - 0.023, f"{n:,} respondents", 13, muted)
        txt(f, 0.94, yy, f"{m:.1f} yrs", 20, c, True, "right")
    txt(f, 0.055, 0.733, "Product", 13, muted, True)
    txt(
        f,
        0.271,
        0.733,
        "Point = mean age      /      Line = one standard deviation on each side",
        13,
        muted,
        True,
    )
    txt(f, 0.94, 0.733, "Mean age", 13, muted, True, "right")
    line(f, 0.701)
    foot(
        f,
        "These ages describe a selected group. They cannot be generalized to all U.S. teens or treated as ages of regular use.",
        "Source   Knapp et al., Journal of Adolescent Health (2019), Table 2. Smoking cannabis was measured separately from vaping or eating it.",
    )
    export(f, "01-first-use")


def national_survey():
    ages = ["12–13", "14–15", "16–17"]
    survey = {(r["product"], r["age_at_interview"]): r for r in read_table("us-2025.csv")}

    def matrix(field):
        return [[float(survey[p, age][field]) for age in ages] for p in national]

    init = matrix("first_use_past_year_percent_all_in_age_group")
    recent = matrix("past_month_percent_all_in_age_group")
    f = page(
        2,
        "OBSERVED    /    2025 U.S. NATIONAL SURVEY",
        "First use and recent use answer different questions",
        "Percent of everyone in each age group. The survey records age at interview, so first use may have occurred at a younger age.",
        9.8,
    )
    for k, (label, c) in enumerate(zip(national, colors)):
        x = [0.055, 0.303, 0.635][k]
        f.add_artist(Rectangle((x, 0.72), 0.012, 0.018, transform=f.transFigure, facecolor=c))
        txt(f, x + 0.019, 0.729, label, 14, ink, True)
    for panel, (label, ary) in enumerate(
        [("First use in the previous year", init), ("Any use in the past 30 days", recent)]
    ):
        left = 0.104 + 0.468 * panel
        txt(f, left - 0.05, 0.644, label, 17, ink, True)
        ax = f.add_axes([left, 0.24, 0.359, 0.367])
        ax.set_xlim(0, 12.45)
        ax.set_ylim(-0.55, 2.56)
        ax.set_xticks([0, 3, 6, 9, 12])
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:.0f}%"))
        ax.tick_params(length=0, pad=8, labelsize=13)
        ax.set_yticks([2, 1, 0], ages[:3])
        ax.grid(axis="x", color=grid, lw=0.8)
        ax.set_axisbelow(True)
        for k, c in enumerate(colors):
            yy = np.array([2, 1, 0]) + (1 - k) * 0.235
            ax.barh(yy, ary[k][:3], height=0.174, color=c)
            for y, v in zip(yy, ary[k][:3]):
                ax.text(v + 0.15, y, f"{v:.1f}%", fontsize=12.5, weight="bold", va="center")
    foot(
        f,
        "Cannabis includes every method. Of 12–17-year-olds who used it in the past year, 79.5% reported smoking it at least once.",
        "Source   SAMHSA, 2025 NSDUH, Tables 4.1B–4.3B, 1.7B, 2.4B, 2.7B and A.14B. Products overlap. The two panels do not track the same starters over time.",
    )
    export(f, "02-us-age-groups")


def high_schools():
    terms = ["Fall 2015", "Spring 2016", "Fall 2016", "Spring 2017"]
    waves = {(r["product"], r["term"]): r for r in read_table("los-angeles-high-schools.csv")}
    grades = [int(waves[products[0], t]["grade"]) for t in terms]
    n_wave = [int(waves[products[0], t]["respondents"]) for t in terms]
    p_any = [[float(waves[p, t]["published_past_month_percent"]) for t in terms] for p in products]
    f = page(
        3,
        "OBSERVED    /    LOS ANGELES HIGH SCHOOLS",
        "Nicotine vaping dipped, then rose in 12th grade",
        "Students at 10 schools reported whether they used each product at least once in the past 30 days.",
        9.8,
    )
    ax = f.add_axes([0.112, 0.262, 0.612, 0.455])
    ax.set_xlim(-0.06, 3.08)
    ax.set_ylim(0, 25.1)
    ax.set_yticks(range(0, 26, 5))
    ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:.0f}%"))
    ax.set_xticks(
        range(4), [f"{t}\nGrade {g}  ·  n = {n:,}" for t, g, n in zip(terms, grades, n_wave)]
    )
    ax.tick_params(length=0, pad=10, labelsize=12.5)
    ax.grid(axis="y", color=grid, lw=0.85)
    ax.set_axisbelow(True)
    for k, (p, c, d) in enumerate(zip(products, colors, p_any)):
        ax.plot(
            range(4),
            d,
            color=c,
            lw=3.4,
            marker=["s", "D", "o"][k],
            ms=9,
            mec=paper,
            mew=1.3,
            clip_on=False,
        )
        for j, v in enumerate(d):
            ax.annotate(
                f"{v:.1f}%",
                (j, v),
                xytext=(0, -16 if k == 0 else 14),
                textcoords="offset points",
                ha="center",
                va="center",
                color=c,
                fontsize=13,
                weight="bold",
                bbox={"facecolor": paper, "alpha": 0.95, "edgecolor": "none", "pad": 0.6},
            )
        y = d[-1] + [-1.45, 0, 1.45][k]
        ax.annotate(
            p,
            (3.065, d[-1]),
            xytext=(3.34, y),
            xycoords="data",
            textcoords="data",
            ha="left",
            va="center",
            fontsize=15,
            color=c,
            weight="bold",
            annotation_clip=False,
            arrowprops={"arrowstyle": "-", "lw": 1.4, "color": c},
        )
    foot(
        f,
        "Each point is a percentage of that term’s respondents. These changes cannot show whether individual students stopped and restarted.",
        "Source   Lanza et al., Preventive Medicine (2021), Table 1. The authors counted combustible cannabis and blunts separately. Participation varied by term.",
    )
    export(f, "03-high-school-trends")


def vaping_follow_up():
    visits = sorted(
        read_table("bay-area-ecigarettes.csv"), key=lambda r: int(r["months_from_enrollment"])
    )
    mean_vape = [float(r["mean_days_per_typical_month"]) for r in visits]
    daily_pct = [float(r["published_daily_percent"]) for r in visits]
    f = page(
        4,
        "OBSERVED    /    SAN FRANCISCO BAY AREA",
        "How often did teens who already vaped use e-cigarettes?",
        "At enrollment, 173 teens aged 13–18 had used e-cigarettes at least 10 times in their lives and at least once in the past month.",
        9.6,
    )
    for panel, (label, values) in enumerate(
        [("Mean days in a typical month", mean_vape), ("Share reporting daily use", daily_pct)]
    ):
        left = 0.103 + 0.466 * panel
        txt(f, left - 0.047, 0.693, label, 17, ink, True)
        ax = f.add_axes([left, 0.278, 0.36, 0.375])
        ax.set_ylim(0, 35 if panel else 30)
        ax.set_yticks([0, 10, 20, 30])
        ax.set_xlim(-0.48, 2.48)
        ax.set_xticks(range(3), ["Enrollment", "6 months", "12 months"])
        ax.tick_params(length=0, pad=10, labelsize=13)
        ax.grid(axis="y", color=grid, lw=0.85)
        ax.set_axisbelow(True)
        if panel:
            ax.yaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:.0f}%"))
        ax.bar(range(3), values, width=0.48, color=colors[2])
        for j, h in enumerate(values):
            ax.annotate(
                f"{h:.1f}" + ("%" if panel else ""),
                (j, h),
                xytext=(0, 6),
                textcoords="offset points",
                ha="center",
                va="bottom",
                fontsize=15,
                weight="bold",
                color=ink,
            )
    txt(
        f,
        0.055,
        0.19,
        "The mean rose from enrollment to 12 months. The small change at 6 months was statistically inconclusive.",
        14,
        ink,
        True,
    )
    foot(
        f,
        "The study measured use at three visits. It cannot establish what happened between them or how quickly use changed after first trying.",
        "Source   Vogel et al., Journal of Adolescent Health (2019), Table 1. Follow-up participation varied. The study reports e-cigarette use without a separate nicotine-only figure.",
    )
    export(f, "04-vaping-follow-up")


def age_simulation():
    onset = {r["product"]: float(r["mean_age_years"]) for r in read_table("reported-onset.csv")}
    means = [onset[p] for p in products]
    rebound = np.array(scenarios()["rebound"])
    f = page(
        5,
        "SIMULATION    /    DAYS OF USE PER 30 DAYS",
        "What could a dip and a rebound look like?",
        "Each example follows the same 30-month pattern. Only the starting age changes, using the study averages in Figure 1.",
        10.8,
    )
    for k, (p, c, age) in enumerate(zip(products, colors, means)):
        b = 0.593 - 0.181 * k
        ax = f.add_axes([0.271, b, 0.665, 0.145])
        ax.set_xlim(13, 17)
        ax.set_ylim(-1, 30)
        ax.set_yticks([0, 10, 20, 30])
        ax.set_xticks(np.arange(13, 17.1, 0.5))
        ax.tick_params(length=0, labelsize=12, pad=7, labelbottom=k == 2)
        ax.xaxis.set_major_formatter(FuncFormatter(lambda x, _: f"{x:g}"))
        ax.grid(axis="both", color=grid, lw=0.75)
        ax.set_axisbelow(True)
        txt(f, 0.055, b + 0.091, p, 16.5, ink, True)
        txt(f, 0.055, b + 0.050, f"First use at {age:.1f} years", 13, muted)
        time = age + (months - 1) / 12
        ax.plot(time, rebound, color=c, lw=3.5, solid_capstyle="round")
        ax.plot(
            time[[0, 11, 17, 19, 29]],
            rebound[[0, 11, 17, 19, 29]],
            ls="none",
            marker="o",
            color=c,
            mec=paper,
            ms=8,
            clip_on=False,
        )
        if k == 0:
            for j, label, xoff, yoff in [
                (11, "Plateau at 20", -18, 12),
                (17, "Dip to 7", -43, 0),
                (19, "Spike to 24", 47, 6),
            ]:
                ax.annotate(
                    label,
                    (time[j], rebound[j]),
                    xytext=(xoff, yoff),
                    textcoords="offset points",
                    ha="center",
                    va="center",
                    fontsize=12,
                    weight="bold",
                    color=ink,
                )
    txt(f, 0.605, 0.172, "Illustrative age in years", 13, muted, True, "center")
    foot(
        f,
        "We chose the rise, plateau, dip and rebound for this example. The surveys do not establish this timing or predict an individual’s behavior.",
        "Model   Month 1 includes first use. Each month represents 30 days. A day of use gives no information about dose, dependence or cancer risk.",
    )
    export(f, "05-age-simulation")


def three_paths():
    paths = scenarios()
    rebound = np.array(paths["rebound"])
    stable = np.array(paths["no_dip"])
    decline = np.array(paths["sustained_reduction"])
    f = page(
        6,
        "SIMULATION    /    THREE POSSIBLE PATHS",
        "What happens after a period of frequent use?",
        "The examples start together, then split after month 16. Each line counts days of use for one product in a 30-day month.",
        9.8,
    )
    ax = f.add_axes([0.108, 0.265, 0.565, 0.457])
    ax.set_xlim(0.75, 30.6)
    ax.set_ylim(-1, 30)
    ax.set_yticks(range(0, 31, 5))
    ax.set_xticks([1, 6, 12, 16, 20, 24, 30])
    ax.set_xlabel("Month since first use", labelpad=10, fontsize=14)
    ax.set_ylabel("Days of use per 30 days", labelpad=11, fontsize=14)
    ax.tick_params(length=0, pad=7, labelsize=12.5)
    ax.grid(axis="y", color=grid, lw=0.85)
    ax.set_axisbelow(True)
    ax.plot(months[:16], stable[:16], color=ink, lw=3.5)
    # The reduction and rebound share their first three months following the plateau.
    ax.plot(months[15:19], rebound[15:19], color=ink, lw=3.5)
    for k, (name, d, c, style, j) in enumerate(
        [
            ("No dip", stable, "#657587", "dashed", 15),
            ("Drop to zero", decline, "#007870", "dotted", 18),
            ("Rebound", rebound, "#923F70", "solid", 18),
        ]
    ):
        ax.plot(months[j:], d[j:], color=c, lw=3.4, ls=style)
        y = 0.65 - 0.15 * k
        f.add_artist(
            Line2D([0.704, 0.748], [y, y], color=c, lw=3.4, ls=style, transform=f.transFigure)
        )
        txt(f, 0.762, y, name, 15, ink, True)
        txt(f, 0.762, y - 0.045, f"{d.sum()} use days in total", 13, muted)
    for j, label, xoff, yoff in [
        (11, "Plateau", 0, 16),
        (17, "Dip", -21, -13),
        (19, "Spike", 0, 15),
    ]:
        ax.annotate(
            label,
            (months[j], rebound[j]),
            xytext=(xoff, yoff),
            textcoords="offset points",
            ha="center",
            va="center",
            fontsize=12,
            weight="bold",
            color=ink,
        )
    foot(
        f,
        "The rebound briefly exceeds the plateau. It still adds up to 25 fewer days of use than the path with no dip.",
        "Model   All three scenarios cover 900 days. Each path can illustrate any one product. The model assigns no probability to any outcome.",
    )
    export(f, "06-three-paths")


if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    with mpl.rc_context(style):
        first_use()
        national_survey()
        high_schools()
        vaping_follow_up()
        age_simulation()
        three_paths()
