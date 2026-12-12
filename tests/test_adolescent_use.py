"""Keep the illustrative histories reproducible independently of the KRAS inputs."""

import tempfile
import unittest
from pathlib import Path

from scripts import adolescent_use as model


class AdolescentUseTests(unittest.TestCase):
    def test_reference_table(self):
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "scenarios.csv"
            model.write_scenarios(output)
            reference = model.TABLES / "scenarios.csv"
            self.assertEqual(
                output.read_text(encoding="utf-8"), reference.read_text(encoding="utf-8")
            )

    def test_scenario_assumptions(self):
        paths = model.scenarios()
        totals = {"no_dip": 486, "rebound": 461, "sustained_reduction": 242}
        self.assertEqual({name: sum(d) for name, d in paths.items()}, totals)
        for days in paths.values():
            self.assertEqual(len(days), 30)
            self.assertTrue(all(isinstance(d, int) and 0 <= d <= 30 for d in days))
            self.assertEqual(days[:16], paths["no_dip"][:16])
            self.assertEqual(days[10:16], [20] * 6)
        self.assertEqual(paths["rebound"][16:22], [15, 7, 7, 24, 22, 20])
        self.assertEqual(paths["sustained_reduction"][22:], [0] * 8)

    def test_age_alignment_and_cumulative_days(self):
        ages = {"Cigarettes": 13.1, "Smoked cannabis": 13.8, "Nicotine vaping": 14.5}
        paths = model.scenarios()
        months = {(p, name): [] for p in ages for name in paths}
        for product, name, month, age, days, total in model.monthly_rows():
            months[product, name].append(month)
            self.assertAlmostEqual(float(age), ages[product] + (month - 1) / 12, places=3)
            self.assertEqual(days, paths[name][month - 1])
            self.assertEqual(total, sum(paths[name][:month]))
        for values in months.values():
            self.assertEqual(values, list(range(1, 31)))
