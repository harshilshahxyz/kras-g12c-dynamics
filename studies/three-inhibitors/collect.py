"""Collect five runs per compound, with three dense windows in each run."""

import time
import traceback
from fetch import download

drugs = {
    "sotorasib": ("Full_replica", 260, "12345"),
    "divarasib": ("GDC-6036_rep", 242, "ABCDE"),
    "olomorasib": ("LY3537982_rep", 259, "ABCDE"),
}


def plan(stride):
    # Round each target time to the nearest archived DTR block start, rounding ties upwards.
    return [int(390 * j / stride + 0.5) for j in range(1, 13)]


if __name__ == "__main__":
    errors = []
    for j in range(5):
        for drug in ["divarasib", "olomorasib", "sotorasib"]:
            prefix, stride, runs = drugs[drug]
            name = prefix + runs[j] + ".zip"
            try:
                print(time.ctime(), name, "start", flush=True)
                B = {i: 1 for i in [0] + plan(stride)}
                for i in [3, 7, 11]:
                    B[plan(stride)[i]] = 16
                download(name, B)
                print(time.ctime(), name, "done", flush=True)
            except Exception:
                traceback.print_exc()
                errors.append(name)
    if errors:
        raise SystemExit("Retry incomplete archives " + str(errors))
