"""Aggregate pilot counts, pooled over the two arms (no arm or masking contrast).
usage: python pilot_counts.py design.jsonl.gz pilot_flow.jsonl.gz pilot_counts.json"""
import collections
import json
import statistics
import sys

import analyse
import core

design, flow = analyse.read(sys.argv[1]), analyse.read(sys.argv[2])
out = {"candidates": len(design), "pilot_trials": len(flow),
       "main_design_eligible": collections.Counter(core.masking_group(s["protocolSection"]["designModule"])
                                                   for s in design.values() if core.eligible_design(s))}
why, mapping, props, death, unmasked = collections.Counter(), collections.Counter(), [], 0, collections.Counter()
for nct, s in flow.items():
    d = design[nct]
    arms = core.arms_by_type(d)
    if not all(core.drug_only(a) for a in arms) or not core.masking_group(d["protocolSection"]["designModule"]):
        continue
    row, reason = core.parse(s)
    why[reason or "parsed"] += 1
    if row:
        mapping[row["mapping"]] += 1
        why["parsed, all non-completers have a reason"] += row["complete"]
        n = row["ctl_n"] + row["exp_n"]
        props.append(100 * (row["ctl_w"] + row["exp_w"]) / n)
        death += bool(row["ctl_death"] + row["exp_death"])
out.update(pilot_parse=why, pilot_mapping=mapping, pooled_withdrawal_pct_mean=round(statistics.mean(props), 2),
           pooled_withdrawal_pct_sd=round(statistics.stdev(props), 2), pilot_trials_with_any_death=death)
with open(sys.argv[3], "w", encoding="utf-8", newline="\n") as f:
    json.dump(out, f, indent=1, sort_keys=True)
print(json.dumps(out, sort_keys=True))
