"""Shared helpers for study 46 (post hoc analysis)."""
import math
import numpy as np

HORIZON = 24
THRESHOLDS = (0.85, 0.80, 0.90)
SEED = 20261225
NBOOT = 2000


def month_idx(s):
    """'YYYY-MM-DD' or 'YYYY-MM' (or date) -> year*12+month-1; None/empty -> None."""
    if s is None:
        return None
    s = str(s)
    if len(s) < 7 or s in ("None", "NaT", "nan"):
        return None
    return int(s[:4]) * 12 + int(s[5:7]) - 1


def idx_label(i):
    return "%04d-%02d" % (i // 12, i % 12 + 1)


def aj(time, kind, horizon=HORIZON, w=None):
    """Aalen-Johansen cumulative incidence of event 1 (kind==1) with competing event 2.
    time: integer months >= 0; kind: 0 censored, 1 event, 2 competing. Events beyond horizon count as
    censored at the horizon. Returns CIF at the horizon (float). Ties: events before censoring."""
    time = np.asarray(time, dtype=np.int64)
    kind = np.asarray(kind, dtype=np.int64).copy()
    w = np.ones(len(time)) if w is None else np.asarray(w, dtype=float)
    beyond = time > horizon
    kind[beyond] = 0
    time = np.minimum(time, horizon)
    n1 = np.bincount(time, weights=w * (kind == 1), minlength=horizon + 1)
    n2 = np.bincount(time, weights=w * (kind == 2), minlength=horizon + 1)
    nc = np.bincount(time, weights=w * (kind == 0), minlength=horizon + 1)
    total = n1 + n2 + nc
    atrisk = total[::-1].cumsum()[::-1]
    surv, cif = 1.0, 0.0
    for t in range(horizon + 1):
        if atrisk[t] <= 0:
            break
        cif += surv * n1[t] / atrisk[t]
        surv *= 1.0 - (n1[t] + n2[t]) / atrisk[t]
    return cif


def aj_curve(time, kind, horizon=HORIZON):
    out = []
    for h in range(horizon + 1):
        out.append(aj(time, kind, h))
    return out


def boot_aj(time, kind, nboot=NBOOT, seed=SEED, horizon=HORIZON, groups=None):
    """Bootstrap AJ at the horizon by resampling trials with multinomial weights.
    groups: optional int array; returns dict group-> array of estimates (resampling over all trials once)."""
    rng = np.random.default_rng(seed)
    n = len(time)
    res = {}
    keys = [None] if groups is None else sorted(set(groups.tolist()))
    for k in keys:
        res[k] = np.empty(nboot)
    time = np.asarray(time); kind = np.asarray(kind)
    for b in range(nboot):
        w = np.bincount(rng.integers(0, n, n), minlength=n).astype(float)
        for k in keys:
            if k is None:
                res[k][b] = aj(time, kind, horizon, w)
            else:
                m = groups == k
                res[k][b] = aj(time[m], kind[m], horizon, w[m])
    return res


def pct_ci(x):
    return [float(np.percentile(x, 2.5)), float(np.percentile(x, 97.5))]


def wilson(x, n, z=1.959964):
    if n <= 0:
        return [float("nan"), float("nan")]
    p = x / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [c - h, c + h]


def holm(pvals):
    order = sorted(range(len(pvals)), key=lambda i: pvals[i])
    adj = [0.0] * len(pvals)
    run = 0.0
    for r, i in enumerate(order):
        run = max(run, min(1.0, (len(pvals) - r) * pvals[i]))
        adj[i] = run
    return adj
