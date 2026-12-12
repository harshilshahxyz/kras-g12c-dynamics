"""Generate three illustrative 30-month histories anchored to reported mean ages."""

import csv
from itertools import accumulate
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
TABLES = ROOT / "docs" / "adolescent-use" / "tables"
RESULT = ROOT / "results" / "tables" / "adolescent-use" / "scenarios.csv"
FIELDS = (
    "product",
    "scenario",
    "month_including_first_use",
    "illustrative_age_at_start_of_month",
    "assumed_days_out_of_30",
    "cumulative_use_days",
)


def read_table(filename):
    with (TABLES / filename).open(encoding="utf-8", newline="") as stream:
        return list(csv.DictReader(stream))


def scenarios():
    """The chosen shapes describe possible histories without assigning probabilities."""
    stable = []
    for month in range(1, 31):
        u = min((month - 1) / 11, 1)
        stable.append(round(1 + 19 * (3 * u**2 - 2 * u**3)))

    # Months 17–19 are shared by the two paths with a dip.
    dip = stable[:16] + [15, 7, 7]
    return {
        "rebound": dip + [24, 22] + stable[21:],
        "no_dip": stable,
        "sustained_reduction": dip + [4, 2, 1] + [0] * 8,
    }


def monthly_rows():
    paths = scenarios()
    for record in read_table("reported-onset.csv"):
        start = float(record["mean_age_years"])
        for label, days in paths.items():
            for month, (count, total) in enumerate(zip(days, accumulate(days)), start=1):
                age = start + (month - 1) / 12
                yield record["product"], label, month, f"{age:.3f}", count, total


def write_scenarios(path=RESULT):
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(FIELDS)
        writer.writerows(monthly_rows())


if __name__ == "__main__":
    write_scenarios()
