"""Descriptive counts written after the freeze (see DEVIATIONS.md). No rule is changed or added."""
import gzip
import json
from collections import Counter

from common import LOCAL, RESULTS, effect_class, iter_studies, read_num, write_json

out = Counter()
for s in iter_studies():
    res = s.get("resultsSection") or {}
    zero_here = False
    for o in (res.get("outcomeMeasuresModule") or {}).get("outcomeMeasures") or []:
        if o.get("type") != "PRIMARY":
            continue
        for a in o.get("analyses") or []:
            out["analyses"] += 1
            if a.get("paramType") is None:
                out["analyses_without_param_type"] += 1
                continue
            out["class_" + effect_class(a["paramType"])] += 1
            if effect_class(a["paramType"]) == "ratio":
                vals = [read_num(a.get(k)) for k in ("paramValue", "ciLowerLimit", "ciUpperLimit")]
                if any(v is not None and v.v == 0 for v in vals):
                    out["ratio_analyses_with_a_zero"] += 1
                    zero_here = True
    out["trials_with_a_zero_ratio"] += zero_here

with gzip.open(LOCAL / "trials.jsonl.gz", "rt", encoding="utf-8") as fh:
    for line in fh:
        t = json.loads(line)
        for rule in ("R3", "R4", "C3"):
            n = t["tally"]["base"].get(rule, [0, 0])[1]
            out["max_flags_one_trial_" + rule] = max(out["max_flags_one_trial_" + rule], n)

write_json(RESULTS / "extra_counts.json", dict(out))
print(dict(out))
