"""Added at independent review (17 December 2026, after the results were seen; post hoc). Does the 2019 to 2025
rise depend on which sponsors submit, or on any one sponsor? Frozen functions reused. usage: python posthoc2.py"""
import collections
import csv
import json
import pathlib
import random

import core

ROOT = pathlib.Path(__file__).resolve().parent.parent
rows = list(csv.DictReader(open(ROOT / "data" / "cohort_2019_2025.csv", encoding="utf-8")))
tally = {y: collections.defaultdict(lambda: [0, 0]) for y in ("2019", "2025")}
for r in rows:
    y, f = r["first_submit"][:4], core.not_met_first(r)
    if y in tally and f is not None:
        tally[y][r["sponsor_key"]][0] += f
        tally[y][r["sponsor_key"]][1] += 1
a, b = tally["2019"], tally["2025"]


def within(keys):
    """Each sponsor's own change, weighted by its 2019 submissions."""
    return 100 * sum(a[k][1] * (b[k][0] / b[k][1] - a[k][0] / a[k][1]) for k in keys) / sum(a[k][1] for k in keys)


def mean_share(g, keys):
    v = [g[k][0] / g[k][1] for k in keys if k in g]
    return 100 * sum(v) / len(v)


def boot(keys, stat, reps=2000, seed=65):
    rng = random.Random(seed)
    return list(core.interval([stat(rng.choices(keys, k=len(keys))) for _ in range(reps)]))


both = sorted(set(a) & set(b))
every = sorted(set(a) | set(b))
out = {
    "within_sponsor": {"sponsors": len(both), "records_2019": sum(a[k][1] for k in both),
                       "records_2025": sum(b[k][1] for k in both), "rise_points": within(both),
                       "ci95": boot(both, within)},
    "equal_weight_per_sponsor": {"percent_2019": mean_share(a, a), "percent_2025": mean_share(b, b),
                                 "rise_points": mean_share(b, b) - mean_share(a, a),
                                 "ci95": boot(every, lambda d: mean_share(b, d) - mean_share(a, d))},
}
totals = {y: [sum(v[i] for v in g.values()) for i in (0, 1)] for y, g in tally.items()}
loo = []
for k in every:
    p = {y: (totals[y][0] - tally[y].get(k, [0, 0])[0]) / (totals[y][1] - tally[y].get(k, [0, 0])[1]) for y in tally}
    loo.append(100 * (p["2025"] - p["2019"]))
out["leave_one_sponsor_out"] = {"sponsors": len(every), "min": min(loo), "max": max(loo),
                                "below_10_points": sum(x < 10 for x in loo)}
with open(ROOT / "results" / "posthoc2.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1)
print(json.dumps(out, indent=1))
