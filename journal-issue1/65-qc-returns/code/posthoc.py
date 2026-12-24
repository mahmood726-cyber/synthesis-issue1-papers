"""Additions not fixed by the protocol (17 December 2026, after the results were seen): flow by year, and
95% intervals and decision-rule labels for the sensitivity analyses, using the frozen functions unchanged.
usage: python posthoc.py"""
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

flow = {}
for y, rs in sorted(years.items()):
    c = collections.Counter()
    for r in rs:
        f = core.not_met_first(r)
        if int(r["posted"]):
            c["posted_unknown" if f is None else "posted_not_met" if f else "posted_met"] += 1
        else:
            c["unposted_" + r["first_cycle"]] += 1
    flow[y] = dict(c, total=len(rs))

variants = {
    "primary": (lambda r: True, core.not_met_first),
    "unknown_as_met": (lambda r: True, lambda r: bool(core.not_met_first(r))),
    "unknown_as_not_met": (lambda r: True, lambda r: core.not_met_first(r) is not False),
    "posted_only": (lambda r: int(r["posted"]) == 1, core.not_met_first),
    "without_unposted_cancelled": (lambda r: r["first_cycle"] != "cancelled", core.not_met_first),
    "industry": (lambda r: r["sponsor_class"] == "INDUSTRY", core.not_met_first),
    "not_industry": (lambda r: r["sponsor_class"] != "INDUSTRY", core.not_met_first),
}
sens = {}
for name, (keep, flag) in variants.items():
    a, b = ([r for r in years[y] if keep(r)] for y in ("2019", "2025"))
    fall, lo, hi = analyse.contrast(a, b, flag)
    sens[name] = {"fall_points": fall, "ci95": [lo, hi], "label": core.verdict(fall, lo, hi)}

quarters = collections.defaultdict(list)
for r in rows:
    quarters["%sQ%d" % (r["first_submit"][:4], (int(r["first_submit"][5:7]) - 1) // 3 + 1)].append(r)
by_quarter = {q: analyse.table(rs, core.not_met_first) for q, rs in sorted(quarters.items())}

with open(ROOT / "results" / "posthoc.json", "w", encoding="utf-8") as f:
    json.dump({"flow_by_year": flow, "contrasts": sens, "by_quarter": by_quarter}, f, indent=1)
print(json.dumps(sens, indent=1))
print(json.dumps(flow))
