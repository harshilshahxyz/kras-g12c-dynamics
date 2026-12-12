"""Check the published results even when raw inputs are absent."""

import csv
import unittest
from pathlib import Path

try:
    import numpy as np
except ImportError:
    np = None
else:
    from scripts import compare_snapshots as analysis

DOCS = Path(__file__).resolve().parents[1] / "docs"


class PublishedResults(unittest.TestCase):
    def test_rankings_and_counts(self):
        with (DOCS / "sotorasib-rmsd.csv").open(newline="") as f:
            pairs = list(csv.DictReader(f))
        with (DOCS / "closest.csv").open(newline="") as f:
            matches = list(csv.DictReader(f))
        names = sorted({p[key] for p in pairs for key in ("snapshot_a", "snapshot_b")})
        self.assertEqual((len(names), len(pairs), len(matches)), (12, 66, 72))
        for fit, expected in [("all", (5, 8, 3, 10)), ("outside_switches", (5, 10, 4, 11))]:
            changed = {"switch_i": set(), "switch_ii": set()}
            for name in names:
                for region in ("all", "switch_i", "switch_ii"):
                    field = f"fit_{fit}_score_{region}_angstrom"
                    distances = {}
                    for pair in pairs:
                        a, b = pair["snapshot_a"], pair["snapshot_b"]
                        if name in (a, b):
                            distances[b if a == name else a] = float(pair[field])
                    self.assertEqual(len(distances), 11)
                    order = sorted(distances, key=distances.get)
                    if region == "all":
                        baseline = order[0]
                    elif order[0] != baseline:
                        changed[region].add(name)
                    row, = (r for r in matches if r["fit"] == fit and
                            r["snapshot"] == name and r["region"] == region)
                    self.assertEqual(row["closest"], order[0])
                    self.assertEqual(row["different_from_all"], str(order[0] != baseline))
                    self.assertEqual(float(row["rmsd_angstrom"]), distances[order[0]])
                    self.assertAlmostEqual(float(row["gap_to_second_angstrom"]),
                                           distances[order[1]] - distances[order[0]], places=5)
            first, second = changed.values()
            self.assertEqual((len(first), len(second), len(first & second), len(first | second)),
                             expected)


@unittest.skipIf(np is None, "NumPy is optional for inventory-only use")
class GeometryTests(unittest.TestCase):
    def test_rigid_motion_and_reflection(self):
        a = np.array([[0., 0., 0.], [1., 0., 0.], [0., 2., 0.], [0., 0., 3.]])
        b = a @ np.array([[0, -1, 0], [1, 0, 0], [0, 0, 1]]) + 7
        fit = np.ones(4, dtype=bool)
        self.assertTrue(np.allclose(analysis.squared_distances(a, b, fit), 0))
        b[:, 0] *= -1
        self.assertGreater(analysis.squared_distances(a, b, fit).sum(), 0)

    def test_region_masks_and_independent_fit(self):
        self.assertEqual((analysis.SWITCH_I.sum(), analysis.SWITCH_II.sum()), (16, 15))
        fit = analysis.FITS["outside_switches"]
        self.assertEqual(fit.sum(), 134)
        coords = np.random.default_rng(1).normal(size=(165, 3))
        moved = coords.copy()
        moved[analysis.SWITCH_I, 0] += 2
        result = analysis.compare([coords, moved], fit)
        self.assertAlmostEqual(result["switch_i"][0, 1], 2.0)
        self.assertAlmostEqual(result["switch_ii"][0, 1], 0.0)
