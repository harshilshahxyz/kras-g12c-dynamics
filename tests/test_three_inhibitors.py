"""Independent, offline checks for the published three-inhibitor tables."""

import csv
from pathlib import Path
import unittest

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "docs/three-inhibitors"
RESULTS = ROOT / "studies/three-inhibitors/results"


def rows(file):
    with file.open(newline="") as source:
        return list(csv.DictReader(source))


class ThreeInhibitorsTest(unittest.TestCase):
    def test_lys16_distances(self):
        data = rows(REPORT / "lys16-distances.csv")
        self.assertEqual(len({(r["drug"], r["run"], r["anchor"]) for r in data}), 180)
        counts = rows(RESULTS / "contact_counts.csv")
        for c in [r for r in counts if r["residue"] == "16"]:
            d = [float(r["min_distance_A"]) for r in data
                 if (r["drug"], r["run"]) == (c["drug"], c["run"])]
            self.assertEqual(len(d), 12)
            for cutoff, key in [(4, "n4"), (4.5, "n45"), (5, "n5")]:
                self.assertEqual(sum(x <= cutoff for x in d), int(c[key]))
        for drug, n in [("sotorasib", 60), ("divarasib", 59), ("olomorasib", 1)]:
            self.assertEqual(sum(float(r["min_distance_A"]) <= 4
                                 for r in data if r["drug"] == drug), n)

    def test_match_and_persistence_counts(self):
        choices = {}
        for r in rows(RESULTS / "nearest.csv"):
            if r["fit"] == "all":
                key = r["drug"], r["run"], r["anchor"]
                choices.setdefault(key, []).append(tuple(r[a + "_choice"]
                                                          for a in ("whole", "I", "II")))
        self.assertEqual(len(choices), 180)
        self.assertEqual(sum(map(len, choices.values())), 855)
        self.assertEqual(sum(len(set(s[0])) > 1 for s in choices.values()), 131)
        windows = [s for s in choices.values() if len(s) == 16]
        started = [s for s in windows if len(set(s[0])) > 1]
        self.assertEqual((len(windows), len(started)), (45, 35))
        self.assertEqual(sum(len(set(s[-1])) > 1 for s in started), 30)
        self.assertEqual(sum(all(len(set(t)) > 1 for t in s) for s in started), 14)
        self.assertEqual(sum(len(set(s)) == 1 for s in started), 1)
        matches = rows(REPORT / "switch-matches.csv")
        self.assertEqual(len(matches), 15)
        self.assertEqual(sum(float(r["either"]) > float(r["control_median"])
                             for r in matches), 1)
        timeline = rows(REPORT / "switch-persistence.csv")
        self.assertEqual(len(timeline), 45)
        self.assertEqual(sum(r["first_agreement"] == "" for r in timeline), 14)
