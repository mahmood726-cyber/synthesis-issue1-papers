"""Chance of each verdict for assumed true ratios and expected counts (Poisson). Run before the main run."""
import json
import pathlib

from scipy.stats import poisson

import analyse as A

out = {}
for e in (100, 130, 160):
    for true in (1.0, 1.26, 1.75, 2.0, 3.0):
        acc = {"excess": 0.0, "consistent with chance": 0.0, "inconclusive": 0.0}
        for o in range(0, 1200):
            lo, hi = A.poisson_ci(o)
            acc[A.verdict(lo / e, hi / e)] += poisson.pmf(o, true * e)
        out[f"E={e} true={true}"] = {k: round(float(v), 3) for k, v in acc.items()}
p = pathlib.Path(__file__).resolve().parents[1] / "pilot" / "power.json"
p.write_text(json.dumps(out, indent=1), encoding="utf-8")
for k, v in out.items():
    print(k, v)
