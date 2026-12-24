"""Per-trial comparison of the second implementation (second/trials.csv) with the frozen program.
Writes results/compare_second.json."""
import csv
import json

import analyse as A
import core

S = core.ROOT
rows, _ = A.build(A.read(S / "data/design.jsonl.gz"), A.read(S / "data/main_flow.jsonl.gz"), "single")
one = {r["nct_id"]: r for r in rows}
two = {r["nct_id"]: r for r in csv.DictReader(open(S / "second/trials.csv", encoding="utf-8"))}
both = sorted(set(one) & set(two))
true = lambda v: str(v).strip().lower() in ("1", "true")
out = {"first_parsed": len(one), "second_parsed": len(two), "both": len(both),
       "first_only": len(set(one) - set(two)), "second_only": len(set(two) - set(one))}
for f in ("ctl_n", "exp_n", "ctl_w", "exp_w", "ctl_unreasoned", "exp_unreasoned", "complete"):
    out["differ_" + f] = sum(int(one[k][f]) != (int(true(two[k][f])) if f == "complete" else int(float(two[k][f])))
                             for k in both)
out["agree_counts"] = sum(all(one[k][f] == int(float(two[k][f])) for f in ("ctl_n", "exp_n", "ctl_w", "exp_w"))
                          for k in both)
out["agree_counts_pct"] = 100 * out["agree_counts"] / len(both)
with open(S / "results/compare_second.json", "w", encoding="utf-8", newline="\n") as fh:
    json.dump(out, fh, indent=1, sort_keys=True)
print(out)
