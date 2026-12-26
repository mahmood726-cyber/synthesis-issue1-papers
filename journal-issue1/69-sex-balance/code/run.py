"""Main run. Frozen. Usage: python code/run.py --run  (refuses otherwise, or if frozen files changed)."""
import collections
import csv
import hashlib
import json
import pathlib
import sys
import urllib.request

import analyse as A
import common as C
from pilot import RP

ROOT = pathlib.Path(__file__).resolve().parents[1]
FLAGS = ("industry", "word_cluster", "baseline_equals_started")


def verify_freeze():
    for line in (ROOT / "PROTOCOL.sha256").read_text(encoding="utf-8").splitlines():
        digest, name = line.split(maxsplit=1)
        data = (ROOT / name.lstrip("*")).read_bytes().replace(b"\r\n", b"\n")
        if hashlib.sha256(data).hexdigest() != digest:
            raise SystemExit(f"frozen file changed: {name}")


def make_row(s):
    """(row, None) for a primary-sample trial, else (None, reason)."""
    why = C.exclusion(s)
    if why:
        return None, why
    row, why = C.extract(s)
    if row is None:
        return None, why
    p = s.get("protocolSection", {})
    row["nct"] = p.get("identificationModule", {}).get("nctId")
    row["industry"] = p.get("sponsorCollaboratorsModule", {}).get("leadSponsor", {}).get("class") == "INDUSTRY"
    row["word_cluster"] = "cluster" in C.study_text(s).lower()
    return row, None


def main():
    if sys.argv[1:] != ["--run"]:
        raise SystemExit("Main run is not started without --run.")
    verify_freeze()
    with urllib.request.urlopen("https://clinicaltrials.gov/api/v2/version", timeout=60) as r:
        version = json.load(r)
    rows, flow = [], collections.Counter()
    for s in C.fetch(RP):
        flow["fetched"] += 1
        row, why = make_row(s)
        if row is None:
            flow["excluded_" + why] += 1
        else:
            rows.append(row)
    rows.sort(key=lambda r: r["nct"])
    (ROOT / "data").mkdir(exist_ok=True)
    (ROOT / "results").mkdir(exist_ok=True)
    with open(ROOT / "data" / "rows_private.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, ["nct", "f1", "m1", "f2", "m2", *FLAGS])
        w.writeheader()
        w.writerows(rows)
    out = {"registry_version": version, "flow": dict(flow, analysed=len(rows)), **A.analyse(rows)}
    (ROOT / "results" / "results.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out["primary"]))


if __name__ == "__main__":
    main()
