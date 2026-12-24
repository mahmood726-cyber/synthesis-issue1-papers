"""Post hoc (23 December 2026, after the results were seen): 95% sponsor-cluster bootstrap intervals for each year's
proportion within industry and other lead sponsors (Table 2), using the frozen functions unchanged.
usage: python posthoc3.py"""
import collections
import csv
import json
import pathlib

import analyse
import core

ROOT = pathlib.Path(__file__).resolve().parent.parent
rows = list(csv.DictReader(open(ROOT / "data" / "cohort_2019_2025.csv", encoding="utf-8")))
years = collections.defaultdict(list)
for r in rows:
    years[r["first_submit"][:4]].append(r)

out = {}
for y, rs in sorted(years.items()):
    out[y] = {}
    for name, keep in (("industry", lambda r: r["sponsor_class"] == "INDUSTRY"),
                       ("not_industry", lambda r: r["sponsor_class"] != "INDUSTRY")):
        sub = [r for r in rs if keep(r)]
        t = analyse.table(sub, core.not_met_first)
        boot = core.cluster_bootstrap({"a": analyse.by_cluster(sub, core.not_met_first)})
        lo, hi = core.interval(boot["a"])
        out[y][name] = dict(t, ci95=[lo, hi])
with open(ROOT / "results" / "posthoc3.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1)
for y, v in out.items():
    print(y, {k: (round(100 * d["proportion"], 1), round(100 * d["ci95"][0], 1), round(100 * d["ci95"][1], 1)) for k, d in v.items()})
