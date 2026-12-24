"""Analyses added after the fresh review of 22/23 Dec 2026 (items F2, F4, F5, F8).
All are POST HOC. Inputs are the committed reference, outputs and records; nothing is re-extracted.
Writes results/post_review.json. Run from anywhere: python code/post_review_analyses.py"""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "code")]; sys.dont_write_bytecode = True
import baseline
from lib import score_triplet, traceable
from score import cluster_interval, mcnemar_exact, prop

load = lambda p: json.loads((ROOT / p).read_text(encoding="utf-8"))
out = {}

# ---- first evaluation: cluster-aware intervals for Table 1 and Table A1 (F5)
T1, O1, R1 = load("data/reference.json"), load("results/outputs.json"), {r["pmid"]: r for r in load("data/records.json")}
ext = [int(score_triplet(t["class"], t["printed"], O1[t["pmid"]]["extractor"])["outcome"] == "match") for t in T1]
exp = [int(score_triplet(t["class"], t["printed"], O1[t["pmid"]]["baseline"])["outcome"] == "match") for t in T1]
raw = [int(score_triplet(t["class"], t["printed"],
        [{"type": None, "est": float(a), "lo": float(b), "hi": float(c)} for a, b, c in baseline.PATTERN.findall(R1[t["pmid"]]["text"])])["outcome"] == "match") for t in T1]
out["first_totals"] = {"n": len(T1), "extractor": sum(ext), "expression": sum(exp), "expression_unaltered": sum(raw)}
for name, h in (("extractor", ext), ("expression", exp), ("expression_unaltered", raw)):
    out["first_totals"][name + "_cluster95"] = cluster_interval([(t["pmid"], x) for t, x in zip(T1, h)])

def rows(key):
    res = {}
    for v in sorted({key(t) for t in T1}, key=str):
        idx = [i for i, t in enumerate(T1) if key(t) == v]
        cell = {"n": len(idx)}
        for name, h in (("extractor", ext), ("expression", exp)):
            cell[name] = {"k": sum(h[i] for i in idx),
                          "cluster95": cluster_interval([(T1[i]["pmid"], h[i]) for i in idx])}
        res[str(v)] = cell
    return res
out["table1_by_class"] = rows(lambda t: t["class"])
out["tableA1_structured"] = rows(lambda t: R1[t["pmid"]]["structured"])
out["tableA1_orientation"] = rows(lambda t: t["orientation"])

# ---- retest: overlap-excluded sensitivity for four methods (F8)
T2, R2 = load("retest/data/reference.json"), {r["pmid"]: r for r in load("retest/data/records.json")}
O2 = {k: load(f"retest/results/outputs_{k}.json") for k in ("old", "new")}
dev_nct = {x for r in load("data/records.json") for x in r["ncts"]}
def hits(sub):
    h = {}
    for k in ("old", "new"):
        h[k] = [int(score_triplet(t["class"], t["printed"], O2[k][t["pmid"]])["outcome"] == "match") for t in sub]
    h["regex_cleaned"] = [int(score_triplet(t["class"], t["printed"], baseline.extract(R2[t["pmid"]]["text"]))["outcome"] == "match") for t in sub]
    h["regex_raw"] = [int(score_triplet(t["class"], t["printed"],
        [{"type": None, "est": float(a), "lo": float(b), "hi": float(c)} for a, b, c in baseline.PATTERN.findall(R2[t["pmid"]]["text"])])["outcome"] == "match") for t in sub]
    return h
def block(sub):
    h = hits(sub); n = len(sub)
    res = {"n": n, "abstracts": len({t["pmid"] for t in sub}), "recall": {k: sum(v) for k, v in h.items()}, "recall_cluster95": {}, "diffs": {}}
    for k, v in h.items():
        res["recall_cluster95"][k] = cluster_interval([(t["pmid"], x) for t, x in zip(sub, v)], seed=20261219)
    for a, b in (("new", "old"), ("new", "regex_cleaned"), ("new", "regex_raw")):
        d = [x - y for x, y in zip(h[a], h[b])]
        res["diffs"][f"{a}_minus_{b}"] = {"diff": sum(d) / n, "cluster95": cluster_interval([(t["pmid"], x) for t, x in zip(sub, d)], seed=20261219),
                                           "only_first": sum(x == 1 for x in d), "only_second": sum(x == -1 for x in d),
                                           "mcnemar_exact_p": mcnemar_exact(sum(x == 1 for x in d), sum(x == -1 for x in d))}
    return res
keep = [t for t in T2 if t["nct"] not in dev_nct]
out["retest_all"] = block(T2)
out["retest_no_dev_trials"] = block(keep)
out["retest_no_dev_trials"]["trials_removed"] = len({t["nct"] for t in T2} & dev_nct)

# ---- F2: distinct values, with and without the scorer correction
truth = {(t["pmid"], tuple(map(float, t["printed"]))) for t in T2}
P = sorted({t["pmid"] for t in T2}, key=int)
def entries(k):
    if k in ("old", "new"):
        return [(p, e) for p in P for e in O2[k][p] if None not in (e["est"], e["lo"], e["hi"])]
    if k == "regex_cleaned":
        return [(p, e) for p in P for e in baseline.extract(R2[p]["text"])]
    return [(p, {"est": float(a), "lo": float(b), "hi": float(c)}) for p in P for a, b, c in baseline.PATTERN.findall(R2[p]["text"])]
dd = {}
for k in ("old", "new", "regex_cleaned", "regex_raw"):
    e = entries(k)
    distinct = {(p, (float(x["est"]), float(x["lo"]), float(x["hi"]))) for p, x in e}
    bad_entries = [(p, x) for p, x in e if not traceable(x, R2[p]["text"])]
    bad_distinct = {(p, (float(x["est"]), float(x["lo"]), float(x["hi"]))) for p, x in bad_entries}
    dd[k] = {"entries_returned_with_interval": len(e), "distinct": len(distinct), "distinct_in_reference": len(distinct & truth),
             "untraceable_entries_uncorrected": len(bad_entries), "untraceable_distinct_uncorrected": len(bad_distinct)}
out["retest_distinct"] = dd

# ---- F4: denominators of the reference rule
f1, f2 = load("data/flow.json"), load("retest/data/flow.json")
out["denominators"] = {"first": {"eligible_analyses": f1["analyses_eligible"], "reference_values": f1["reference_triplets"],
                                 "eligible_without_reference_value": f1["analyses_eligible"] - f1["reference_triplets"]},
                       "retest": {"eligible_analyses": f2["analyses_eligible"], "reference_values": f2["reference_triplets"],
                                  "repeated_values_counted_once": f2["duplicate_triplet"],
                                  "eligible_without_reference_value": f2["analyses_eligible"] - f2["reference_triplets"]}}
(ROOT / "results" / "post_review.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out, indent=1))
