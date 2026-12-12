"""Exercise the inventory and checker without downloading research data."""

import csv
import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

from scripts.check_data import DATA, main


class InventoryTests(unittest.TestCase):
    def test_inventory_records(self):
        with (DATA / "manifest.csv").open(encoding="utf-8", newline="") as source:
            rows = list(csv.DictReader(source))
        self.assertEqual(len(rows), 76)
        self.assertEqual(len({row["path"] for row in rows}), len(rows))
        for row in rows:
            self.assertRegex(row["path"], r"^(sotorasib|divarasib|olomorasib)/[\w.-]+$")
            self.assertRegex(row["md5"], r"^[a-f0-9]{32}$")
            self.assertGreater(int(row["bytes"]), 0)

    def test_partial_downloads_and_corruption(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory)
            (root / "manifest.csv").write_text(
                "path,bytes,md5\n"
                "a.zip,3,900150983cd24fb0d6963f7d28e17f72\n"
                "b.zip,3,900150983cd24fb0d6963f7d28e17f72\n",
                encoding="utf-8",
            )
            (root / "raw").mkdir()
            for contents, code, message in [
                (None, 0, "No files were verified"),
                (b"abc", 0, "Verified 1 of 1"),
                (b"ab", 1, "size mismatch"),
                (b"def", 1, "MD5 mismatch"),
            ]:
                with self.subTest(contents=contents):
                    if contents is not None:
                        (root / "raw" / "a.zip").write_bytes(contents)
                    log = io.StringIO()
                    with redirect_stderr(log), redirect_stdout(log):
                        self.assertEqual(main(root), code)
                    self.assertIn(message, log.getvalue())
