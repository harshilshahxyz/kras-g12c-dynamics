"""Offline checks for the replica analysis, published tables, and ZIP reader."""

import csv
import io
import tempfile
import unittest
import zipfile
from pathlib import Path

from scripts.replica_frames import extract_member

try:
    import numpy as np
except ImportError:
    np = None
else:
    from scripts import compare_replicas as study
    from scripts.compare_snapshots import compare, closest, SWITCH_I, SWITCH_II


class ArchiveTests(unittest.TestCase):
    def test_member_validation(self):
        raw = io.BytesIO()
        with zipfile.ZipFile(raw, "w", compression=zipfile.ZIP_DEFLATED) as archive:
            archive.writestr("metadata", b"test record")
            info = archive.getinfo("metadata")
        self.assertEqual(extract_member(info, raw.getvalue(), False), b"test record")
        with self.assertRaises(ValueError):
            extract_member(info, raw.getvalue()[:34], False)
        with self.assertRaises(ValueError):
            extract_member(info, raw.getvalue(), True)
        info.CRC ^= 1
        with self.assertRaises(ValueError):
            extract_member(info, raw.getvalue(), False)


@unittest.skipIf(np is None, "Analysis requires NumPy")
class ReplicaTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        with np.load(study.DATA / "backbones.npz", allow_pickle=False) as archive:
            cls.xyz = archive["ca_angstrom"]
            cls.times = archive["time_us"]

    def test_coordinates_and_grids(self):
        self.assertEqual(self.xyz.shape, (5, 36, 165, 3))
        self.assertTrue(np.allclose(self.xyz.mean(axis=2), 0, atol=1e-7))
        step = np.linalg.norm(np.diff(self.xyz, axis=2), axis=3)
        self.assertTrue(np.all((2.8 < step) & (step < 4.5)))
        used = []
        for cut in study.GRIDS.values():
            used.extend(range(36)[cut])
            self.assertEqual(len(range(36)[cut]), 12)
            self.assertTrue(np.allclose(np.diff(self.times[:, cut]), 0.78, atol=0.005))
        self.assertEqual(sorted(used), list(range(36)))

    def test_controls(self):
        outside = ~(SWITCH_I | SWITCH_II)
        windows = [study.controls(n) for n in (16, 15)]
        self.assertEqual([len(w) for w in windows], [89, 92])
        for length, regions in zip((16, 15), windows):
            for region in regions:
                self.assertTrue(outside[region].all())
                self.assertEqual(region.stop - region.start, length)
        pairs = sum(not set(range(a.start, a.stop)).intersection(range(b.start, b.stop))
                    for a in windows[0] for b in windows[1])
        self.assertEqual(pairs, 5950)

    def test_matches_using_original_method(self):
        # Compute nearest matches independently using the original snapshot code.
        with (study.DATA / "replica-matches.csv").open(newline="") as source:
            rows = list(csv.DictReader(source))
        self.assertEqual(len(rows), 360)
        for fit, mask in study.FITS.items():
            for grid, cut in study.GRIDS.items():
                ids = np.arange(260, 9361, 260)[cut]
                for replica, run in enumerate(self.xyz, 1):
                    actual = [r for r in rows if r["fit"] == fit and r["grid"] == grid
                              and int(r["replica"]) == replica]
                    self.assertEqual([int(r["frame"]) for r in actual], ids.tolist())
                    scores = compare(run[cut], mask)
                    for key, column in (("all", "whole"), ("switch_i", "i"), ("switch_ii", "ii")):
                        winner, gap = closest(scores[key])
                        self.assertEqual([int(r[f"{column}_frame"]) for r in actual],
                                         ids[winner].tolist())
                        np.testing.assert_allclose([float(r[f"{column}_gap_A"]) for r in actual],
                                                   gap, atol=1e-7)

    def test_results_reproduce(self):
        summaries, matches = study.calculate(self.xyz, self.times)
        self.assertEqual(len(summaries), 30)
        with tempfile.TemporaryDirectory() as temp:
            for name, data in [("replicas.csv", summaries), ("replica-matches.csv", matches)]:
                out = Path(temp) / name
                study.write_table(out, data)
                self.assertEqual(out.read_text(), (study.DATA / name).read_text())
        for row in matches:
            for key in ("i", "ii"):
                gain = row[f"{key}_gain_A"]
                self.assertGreaterEqual(gain, 0)
                if row["whole_frame"] == row[f"{key}_frame"]:
                    self.assertEqual(gain, 0)
