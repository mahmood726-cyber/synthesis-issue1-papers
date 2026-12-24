"""Second implementation of the primary point estimate, independent of psurlib. Run after 'run'."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def primary(records):
    rows = []
    for r in records:
        m = re.match(r"\s*PSUSA\D{0,3}(\d{4,9})\D{0,3}(20(?:1[2-9]|2[0-6])(?:0[1-9]|1[0-2]))\s*$",
                     r["procedure_number"])
        if m:
            o = r["regulatory_outcome"].strip().lower()
            rows.append((int(m[1]), m[2], o if o in ("maintenance", "variation") else ""))
    keys = {}
    for e, d, o in rows:
        keys[e, d] = o if keys.get((e, d), o) == o else ""
    cells = {"maintenance": [0, 0], "variation": [0, 0]}
    last = None
    for (e, d), o in sorted(keys.items()):
        if last and last[0] == e and last[1] and o:
            cells[last[1]][1] += 1
            cells[last[1]][0] += o == "variation"
        last = (e, o)
    return cells


if __name__ == "__main__":
    data = json.loads((ROOT / "data" / "psusa.json").read_text(encoding="utf-8-sig"))["data"]
    c = primary(data)
    res = json.loads((ROOT / "results.json").read_text(encoding="utf-8"))["primary"]
    assert c["maintenance"] == list(res["after_maintenance"]), "mismatch"
    assert c["variation"] == list(res["after_variation"]), "mismatch"
    print("second implementation agrees")
