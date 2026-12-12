from pathlib import Path
from validate import read
import json
from base64 import b64encode

files = [
    "summary",
    "run_stats",
    "reference_medians",
    "contact_totals",
    "geometry",
    "variants",
    "clusters",
    "persistence",
    "nearest",
    "medoids",
]


def shrink(name, r):
    keys = {
        "geometry": "drug run anchor lag time_ns volume_A3 elongation group_main3",
        "nearest": "drug run anchor lag either whole_choice I_choice II_choice",
    }
    return {k: r[k] for k in keys[name].split()} if name in keys else r


data = {
    name: [
        shrink(name, r) for r in read(name) if name != "nearest" or r["fit"] == "all"
    ]
    for name in files
}
# Embed the site masthead so the offline report can still open without an HTTP server.
logo = "data:image/svg+xml;base64," + b64encode(Path("logo.svg").read_bytes()).decode()
header = (
    Path("header.html")
    .read_text()
    .replace('href="/', 'href="https://vogrolabs.com/')
    .replace("/favicon.svg?v=blue", logo)
)
html = (
    Path("design.html")
    .read_text()
    .replace("@@HEADER@@", header)
    .replace("@@HEADER_CSS@@", Path("header.css").read_text())
    .replace("@@DATA@@", json.dumps(data, separators=(",", ":")))
)
Path("KRAS-three-inhibitors.html").write_text(html)
