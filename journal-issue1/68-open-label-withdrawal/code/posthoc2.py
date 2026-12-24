"""Post hoc analyses added in the 18 December 2026 review (not frozen). Writes results/posthoc2.json.
usage: python -B code/posthoc2.py   (run from the paper folder; needs data/ files)
1 tipping point for unexplained non-completion; 2 completeness vs trial features and inverse-probability
weighting; 3 oncology with a combined withdrawal-plus-death outcome."""
import json
import sys

import numpy as np

sys.path.insert(0, str(__import__("pathlib").Path(__file__).resolve().parent))
import analyse as A
import core

S = core.ROOT
design, flow = A.read(S / "data/design.jsonl.gz"), A.read(S / "data/main_flow.jsonl.gz")
rows, _ = A.build(design, flow, "single")
full = [r for r in rows if r["complete"]]
out = {}
X = A.matrix(rows)
op = np.array([r["open"] for r in rows], float)


def point(y, rs=rows, w=None):
    x = A.matrix(rs)
    return A.coef(np.array(y, float), x, np.ones(len(rs)) if w is None else np.asarray(w, float))


# 1. tipping point. Unexplained non-completers in every arm are withdrawals with share q, except the
# control arm of OPEN trials where the share is p (open-control excess). Point estimates only.


def scen(p, q):
    y = []
    for r in rows:
        pc = p if r["open"] else q
        y.append(core.diff(r, "w", r["ctl_unreasoned"] * pc, r["exp_unreasoned"] * q))
    return point(y)


grid = [0, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.8, 1.0]
out["tipping_q0_pointestimates_by_p"] = {str(p): scen(p, 0.0) for p in grid}
out["tipping_q0.1_pointestimates_by_p"] = {str(p): scen(p, 0.1) for p in grid}
# smallest p (q = 0) at which the point estimate reaches +1 point
lo_, hi_ = 0.0, 1.0
if scen(1.0, 0.0) >= 1:
    for _ in range(40):
        m = (lo_ + hi_) / 2
        lo_, hi_ = (lo_, m) if scen(m, 0.0) >= 1 else (m, hi_)
    out["p_needed_for_plus1_when_q0"] = hi_
else:
    out["p_needed_for_plus1_when_q0"] = None
out["scen_p1_q0"] = scen(1.0, 0.0)
out["scen_p0_q1"] = scen(0.0, 1.0)

# 2. completeness
out["complete_share"] = {"open": float(np.mean([r["complete"] for r in rows if r["open"]])),
                         "masked": float(np.mean([r["complete"] for r in rows if not r["open"]]))}
cov = np.column_stack([np.ones(len(rows)), X])  # open first, then covariates
c = np.array([r["complete"] for r in rows], float)
beta = np.zeros(cov.shape[1])
for _ in range(60):  # Newton-Raphson logistic regression with a small ridge for stability
    p = 1 / (1 + np.exp(-cov @ beta))
    g = cov.T @ (c - p) - 1e-4 * beta
    H = cov.T @ (cov * (p * (1 - p))[:, None]) + 1e-4 * np.eye(len(beta))
    beta = beta + np.linalg.solve(H, g)
p = 1 / (1 + np.exp(-cov @ beta))
out["logit_open_coef_completeness"] = float(beta[1])
out["ipw_weight_range"] = [float(np.min(1 / p[c == 1])), float(np.max(1 / p[c == 1]))]
w = 1 / p[c == 1]
w = np.minimum(w, np.percentile(w, 99))
y = [core.diff(r, "w") for r in full]
fullX = A.matrix(full)
out["ipw_primary_point"] = A.coef(np.array(y, float), fullX, w)
out["unweighted_primary_point"] = A.coef(np.array(y, float), fullX, np.ones(len(full)))
# 3. oncology: combined outcome withdrawal + death, and withdrawal adjusted for the death difference
onc = [r for r in full if r["condition"] == "oncology"]
out["oncology_withdrawal_plus_death"] = A.estimate(onc, y=[core.diff(r, "w") + core.diff(r, "death") for r in onc])
xo = A.matrix(onc)
xo2 = np.column_stack([xo, [core.diff(r, "death") for r in onc]])
out["oncology_withdrawal_adj_death_point"] = A.coef(np.array([core.diff(r, "w") for r in onc], float), xo2, np.ones(len(onc)))
out["oncology_n"] = {"open": sum(r["open"] for r in onc), "masked": sum(1 - r["open"] for r in onc)}
with open(S / "results/posthoc2.json", "w", encoding="utf-8", newline="\n") as f:
    json.dump(out, f, indent=1, sort_keys=True)
print(json.dumps(out, indent=1, sort_keys=True))
