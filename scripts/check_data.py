"""Compare optional local downloads with the Zenodo file inventory, offline."""

import csv
import hashlib
import sys
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"


def check_file(path, expected_size, expected_md5):
    """Return an error message for a mismatched file, or None on success."""
    if path.stat().st_size != expected_size:
        return "size mismatch"

    # Match Zenodo's published checksum without loading whole archives into RAM.
    digest = hashlib.md5(usedforsecurity=False)
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
    if digest.hexdigest() != expected_md5:
        return "MD5 mismatch"
    return None


def main(data_dir=DATA):
    with (data_dir / "manifest.csv").open(encoding="utf-8", newline="") as source:
        records = list(csv.DictReader(source))

    print(f"Zenodo inventory: {len(records)} files, "
          f"{sum(int(r['bytes']) for r in records) / 1e9:.1f} GB")
    checked = failed = 0
    for record in records:
        path = data_dir / "raw" / record["path"]
        if not path.exists():
            continue
        checked += 1
        try:
            error = check_file(path, int(record["bytes"]), record["md5"])
        except OSError as exc:
            error = str(exc)
        if error:
            failed += 1
            print(f"{record['path']}: {error}", file=sys.stderr)

    if checked:
        print(f"Verified {checked - failed} of {checked} local files. "
              f"Skipped {len(records) - checked} absent files.")
    else:
        print("No matching files in data/raw/. No files were verified.")
    return int(failed > 0)


if __name__ == "__main__":
    sys.exit(main())
