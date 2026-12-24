"""Duplicate copies, measure type and distinct-value figures for the retest (post hoc, after REVIEW_2)."""
import json, math, sys
from collections import defaultdict
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "code")]; sys.dont_write_bytecode = True
from lib import score_triplet
load = lambda p: json.loads((ROOT / p).read_text(encoding="utf-8"))
T, D = load("retest/data/reference.json"), load("retest/data/records.json")
dev = load("data/records.json")
O = {k: load(f"retest/results/outputs_{k}.json") for k in ("old", "new")}
truth = {(t["pmid"], tuple(map(float, t["printed"]))) for t in T}
out = {}
for k, o in O.items():
    groups = defaultdict(list)
    for p, L in o.items():
        for e in L:
            if None not in (e["est"], e["lo"], e["hi"]):
                groups[(p, (float(e["est"]), float(e["lo"]), float(e["hi"])))].append(e["type"])
    any_ok = all_ok = matched = 0
    md_total = md_rd = md_rd_only = 0
    for t in T:
        types = [e["type"] for e in o[t["pmid"]] if score_triplet(t["class"], t["printed"], [e])["outcome"] == "match"]
        if not types:
            continue
        flags = [bool(score_triplet(t["class"], t["printed"], [e])["class_ok"]) for e in o[t["pmid"]]
                 if score_triplet(t["class"], t["printed"], [e])["outcome"] == "match"]
        matched += 1; any_ok += any(flags); all_ok += all(flags)
        if t["class"] == "MD":
            md_total += 1; md_rd += "RD" in types or "ARD" in types; md_rd_only += set(types) <= {"RD", "ARD"}
    out[k] = {"returned": sum(map(len, groups.values())), "distinct": len(groups),
              "extra_copies": sum(len(v) - 1 for v in groups.values()),
              "distinct_with_two_types": sum(len(set(v)) > 1 for v in groups.values()),
              "two_types_in_reference": sum(len(set(v)) > 1 and key in truth for key, v in groups.items()),
              "distinct_in_reference": sum(key in truth for key in groups),
              "matched": matched, "type_right_any_copy": any_ok, "type_right_all_copies": all_ok,
              "md_recovered": md_total, "md_labelled_rd": md_rd, "md_labelled_rd_only": md_rd_only,
              "types_seen": sorted({x for v in groups.values() for x in v})}
dev_nct = {n for r in dev for n in r["ncts"]}
keep = [t for t in T if t["nct"] not in dev_nct]
hit = lambda k, t: score_triplet(t["class"], t["printed"], O[k][t["pmid"]])["outcome"] == "match"
out["no_trial_in_development_records"] = {"trials_removed": len({t["nct"] for t in T} & dev_nct), "values": len(keep),
    "old": sum(hit("old", t) for t in keep), "new": sum(hit("new", t) for t in keep)}
(ROOT / "results" / "retest_duplicates.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out, indent=1))
