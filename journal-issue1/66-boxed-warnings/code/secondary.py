"""Secondary, descriptive numbers for study 66 (protocol section 8) and the adjudication tallies.
Usage: python secondary.py DATA_DIR results/main.json adjudication/adjudication.json results/secondary.json
The repackager and discontinued-brand figures use the openFDA boxed-warning section only (no DailyMed
confirmation): they are unconfirmed, descriptive, and are labelled so in the paper.
"""
import collections
import datetime as dt
import json
import statistics
import sys

import boxlib as B
from load import load

data, main_json, adj_json, out = sys.argv[1:5]
res = json.load(open(main_json, encoding="utf-8"))
adj = json.load(open(adj_json, encoding="utf-8"))
groups, index, as_of = load(data, ("main",))
day = dt.datetime.strptime(as_of, "%Y%m%d").date()
rows = res["rows"]
in_a = [r for r in rows if r.get("ref_state") == "box" and r["result"] in ("concordant", "generic lacks")]
lacks = [r for r in in_a if r["result"] == "generic lacks"]

# repackagers (openFDA state only)
rep_labels = rep_lacking = extra_groups = 0
lacking_groups = {tuple(map(str, (tuple(r["group"][0]), r["group"][1], r["group"][2]))) for r in lacks}
for r in in_a:
    key = (tuple(r["group"][0]), r["group"][1], r["group"][2])
    _, gen = B.group_labels(key, groups[key], index)
    rep = [x for x in gen if not x.get("original_packager")]
    bad = [x for x in rep if B.status(x) != "box"]
    rep_labels += len(rep)
    rep_lacking += len(bad)
    if bad and r["result"] != "generic lacks":
        extra_groups += 1

# discontinued-brand groups: do the original-packager generic labels agree with each other (openFDA state)?
disc = collections.Counter()
for key, g in groups.items():
    if not g["anda"] or not g["ref"]:
        continue
    ref, gen = B.group_labels(key, g, index)
    if (B.original_only(ref) or ref) or not B.original_only(gen):
        continue
    states = [B.status(x) == "box" for x in B.original_only(gen)]
    disc["groups"] += 1
    if len(states) < 2:
        disc["single generic label"] += 1
    elif all(states):
        disc["all carry a box section"] += 1
    elif not any(states):
        disc["none carries a box section"] += 1
    else:
        disc["labels disagree"] += 1

# lacking labels: age of the generic label
eff = {g[0]: g[2] for r in lacks for g in r["generic_openfda"]}
ages = sorted((day - dt.datetime.strptime(eff[s], "%Y%m%d").date()).days for r in lacks for s in r["discordant"])
per_group = sorted((len(r["discordant"]), r["n_generic"]) for r in lacks)
reason = collections.Counter(a["reason"] for a in adj)
a_reason = {a["group"]: a["reason"] for a in adj}
lack_by_reason = collections.Counter()
for a in adj:
    if a["direction"] == "A":
        lack_by_reason[a["reason"]] += len(a["set_ids"])
n, k = len(in_a), len(lacks)
n_adj, k_adj = n - reason["A0"], k - reason["A0"]
k_strict = k_adj - reason["A2"]
out_obj = {
    "as_of": as_of,
    "n_groups_total": len(groups),
    "a_groups": n, "a_lacks": k,
    "repackager": {"labels": rep_labels, "lacking_openfda": rep_lacking, "extra_groups": extra_groups},
    "discontinued_brand": dict(disc),
    "lacking_label_age_days": {"n": len(ages), "median": statistics.median(ages), "min": ages[0], "max": ages[-1],
                               "over_730": sum(a > 730 for a in ages), "over_365": sum(a > 365 for a in ages)},
    "lacking_per_group": per_group,
    "groups_with_all_generics_lacking": sum(a == b for a, b in per_group),
    "adjudication": {"A_reasons": {c: sum(1 for a in adj if a["direction"] == "A" and a["reason"] == c) for c in ("A0", "A1", "A2", "A3")},
                     "B_reasons": {c: sum(1 for a in adj if a["direction"] == "B" and a["reason"] == c) for c in ("B0", "B1", "B2")},
                     "lacking_labels_by_reason": dict(lack_by_reason),
                     "n_adjusted": n_adj, "k_adjusted": k_adj, "k_strict_no_A2": k_strict,
                     "wilson_adjusted": B.wilson(k_adj, n_adj), "verdict_adjusted": B.verdict(k_adj, n_adj),
                     "wilson_strict": B.wilson(k_strict, n_adj), "verdict_strict": B.verdict(k_strict, n_adj)},
    "distinct_ingredient_sets_discordant": len({tuple(r["group"][0]) for r in lacks}),
}
json.dump(out_obj, open(out, "w", encoding="utf-8"), indent=1)
print(json.dumps(out_obj, indent=1))
