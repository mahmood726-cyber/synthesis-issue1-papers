"""Post hoc: the frozen rule also excluded comparators given with a placebo (e.g. "drug + placebo"), because
punctuation such as "+" is removed before looking for the words plus, and, with. The protocol text says only a
comparator that is *only* placebo or sham is excluded. Here those trials are added back.
usage: python -B code/posthoc_comparator.py  (downloads their participant flow once)"""
import json
import re

import analyse as A
import core
from fetch_flow import fetch

FILLER = (r"\b(placebo|sham|comparator|control|arm|group|matching|matched|oral|injection|tablets?|capsules?|the|a|b)\b")
frozen = core.placebo_labelled


def only_placebo(arm):
    if not frozen(arm):
        return False
    t = re.sub(r"[^a-z]+", " ", re.sub(FILLER, " ", core.norm(arm.get("label"))))
    return not t.strip()


S = core.ROOT
design = A.read(S / "data/design.jsonl.gz")
before = {n for n, d in design.items() if core.eligible_design(d)}
core.placebo_labelled = only_placebo
extra = sorted(n for n, d in design.items() if core.eligible_design(d) and n not in before)
path = S / "data/posthoc_flow.jsonl.gz"
if not path.exists():
    fetch(extra, path)
flow = A.read(S / "data/main_flow.jsonl.gz")
flow.update(A.read(path))
rows, _ = A.build(design, flow, "single")
full = [r for r in rows if r["complete"]]
new = [r for r in full if r["nct_id"] in set(extra)]
out = {"added_eligible": len(extra), "added_complete": len(new), "added_complete_open": sum(r["open"] for r in new),
       "added_complete_masked": sum(1 - r["open"] for r in new), "primary_with_added": A.estimate(full),
       "oncology_with_added": A.estimate([r for r in full if r["condition"] == "oncology"])}
with open(S / "results/posthoc_comparator.json", "w", encoding="utf-8", newline="\n") as f:
    json.dump(out, f, indent=1, sort_keys=True)
print(json.dumps(out))
