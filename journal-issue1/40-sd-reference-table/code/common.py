"""Shared loading for the reporting scripts."""
import csv, gzip, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"


def records(wanted):
    """{NCT id: record} for the wanted ids, from the saved pages."""
    found = {}
    for f in sorted((ROOT / "data" / "raw").glob("page_*.json.gz")):
        for s in json.loads(gzip.decompress(f.read_bytes()))["studies"]:
            nct = s["protocolSection"]["identificationModule"]["nctId"]
            if nct in wanted:
                found[nct] = s
    return found


def read_csv(path):
    with open(path, newline="", encoding="utf-8") as fh:
        return list(csv.DictReader(fh))


def write_csv(path, rows):
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, rows[0].keys())
        w.writeheader()
        w.writerows(rows)


def load(path):
    return json.loads(Path(path).read_text(encoding="utf-8"))
