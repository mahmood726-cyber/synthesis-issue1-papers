"""Overlap of the gross (p < 1e-4) main-sample measures of the two programs (post hoc, 22 Dec 2026).
Usage: python -I 7_gross_overlap.py SECOND_DIAG2_CSV OUT_JSON   (CSV from 1_second_stage1_with_drop_log.py; aggregate output only).
Measure key = (trial, title, classification, category, units). Rounding rule (u1+u2)/SE <= 0.5 applied to both samples."""
import sys, json, csv, pathlib
ROOT = pathlib.Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "code"))
import numpy as np, analyse as A, common as C
rows = [r for r in A.load_rows(ROOT / "data/measures_main.jsonl") if "main" in A.stratum_of(r)]
Ac = [r for r in A.compute(rows) if r["stats"]["round_ratio"] <= 0.5]
ka = lambda r: (r["nct"], r["title"], r["class"], r["category"], r["units"])
B = [r for r in csv.DictReader(open(sys.argv[1], encoding="utf-8")) if r["stratum"] == "main"]
f = lambda k: np.array([float(r[k]) for r in B])
t, df, p, se = C.pooled_t(f("m1"), f("m2"), f("s1"), f("s2"), f("n1"), f("n2"))
keep = (f("u1") + f("u2")) / se <= 0.5
kb = lambda r: (r["nct"], r["title"], r["cl"], r["ca"], r["un"])
allA = {ka(r) for r in Ac}; allB = {kb(r) for r, k in zip(B, keep) if k}
gA = {ka(r) for r in Ac if r["stats"]["p"] < 1e-4}
gB = {kb(r) for r, k, pp in zip(B, keep, p) if k and pp < 1e-4}
out = {"first_measures": len(allA), "second_measures": len(allB), "shared_measures": len(allA & allB),
       "first_gross": len(gA), "second_gross": len(gB), "shared_gross": len(gA & gB), "union_gross": len(gA | gB),
       "first_only_gross_present_in_second_sample": len([k for k in gA - gB if k in allB]),
       "second_only_gross_present_in_first_sample": len([k for k in gB - gA if k in allA])}
json.dump(out, open(sys.argv[2], "w"), indent=1); print(out)
