"""Post hoc (26 Dec 2026): days from first submission to QC-met among first submissions that did not meet QC.
Records with no QC-met version count as longer than any follow-up (all have >=350 days at the snapshot).
usage: python posthoc_rerun_time.py cohort.csv out.json   (cohort.csv from fetch.py)"""
import csv, datetime as dt, json, math, sys, core
D = dt.date.fromisoformat
rows = list(csv.DictReader(open(sys.argv[1], encoding='utf-8')))
out = {}
for y in range(2019, 2026):
    t = []
    for r in rows:
        if r['first_submit'][:4] == str(y) and core.not_met_first(r):
            t.append((D(r['qc_date']) - D(r['first_submit'])).days if r['posted'] == '1' else math.inf)
    t.sort()
    n = len(t)
    q = lambda p: t[math.ceil(p * n) - 1]
    out[y] = {'n': n, 'median': q(.5), 'p25': q(.25), 'p75': q(.75),
              'passed_90d': sum(x <= 90 for x in t) / n, 'passed_330d': sum(x <= 330 for x in t) / n}
    print(y, {k: (round(v, 3) if isinstance(v, float) else v) for k, v in out[y].items()})
json.dump(out, open(sys.argv[2], 'w'), indent=1)
