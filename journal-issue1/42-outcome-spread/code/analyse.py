"""Multilevel random-effects analysis (PROTOCOL.md). Runs on real data only when FREEZE.md matches the files.

  python extract.py --values   then   python analyse.py
"""
import csv
import hashlib
import json
import math
import random
import re
from pathlib import Path

import numpy as np
from scipy import optimize, stats

ROOT = Path(__file__).resolve().parents[1]
LOW, HIGH = 0.90, 1.10
MIN_TRIALS, MIN_SPONSORS = 10, 5
SEED = "n4-2026-12"


def require_freeze():
    text = (ROOT / "FREEZE.md").read_text(encoding="utf-8")
    listed = re.findall(r"^([0-9a-f]{64})  (\S+)$", text, re.M)
    assert len(listed) >= 6, "FREEZE.md lists too few files"
    for digest, name in listed:
        assert hashlib.sha256((ROOT / name).read_bytes()).hexdigest() == digest, "changed since freeze: " + name


# ---------------------------------------------------------------- effect sizes
def ln_vr(r):
    y = math.log(r["st"] / r["sp"]) + 1 / (2 * (r["nt"] - 1)) - 1 / (2 * (r["np"] - 1))
    return y, 1 / (2 * (r["nt"] - 1)) + 1 / (2 * (r["np"] - 1))


def ln_cvr(r):
    """Nakagawa et al. 2015; needs positive means."""
    assert r["mt"] > 0 and r["mp"] > 0
    y = math.log((r["st"] / r["mt"]) / (r["sp"] / r["mp"])) + 1 / (2 * (r["nt"] - 1)) - 1 / (2 * (r["np"] - 1))
    v = sum(s * s / (n * m * m) + 1 / (2 * (n - 1))
            for n, m, s in ((r["nt"], r["mt"], r["st"]), (r["np"], r["mp"], r["sp"])))
    return y, v


# ---------------------------------------------------------------- model
def arrange(y, v, cluster, X):
    """Rows sorted by cluster: (y, v, X, start index of each cluster)."""
    cluster = np.asarray(cluster, dtype=str)
    order = np.argsort(cluster, kind="stable")
    c = cluster[order]
    starts = np.flatnonzero(np.r_[True, c[1:] != c[:-1]])
    return y[order], v[order], X[order], starts


def gls(data, ts, tt):
    """(beta, M, -2 restricted log likelihood) for V_j = diag(v + tt) + ts * J (Sherman-Morrison, all clusters at once)."""
    y, v, X, starts = data
    d = 1 / (v + tt)
    s = np.add.reduceat(d, starts)
    k = ts / (1 + ts * s)
    dx = np.add.reduceat(X * d[:, None], starts, axis=0)
    dy = np.add.reduceat(d * y, starts)
    xx = (X * d[:, None]).T @ X - (dx * k[:, None]).T @ dx
    xy = X.T @ (d * y) - dx.T @ (k * dy)
    yy = (d * y) @ y - k @ (dy * dy)
    logdet = -np.log(d).sum() + np.log1p(ts * s).sum()
    M = np.linalg.inv(xx)
    beta = M @ xy
    return beta, M, logdet + np.linalg.slogdet(xx)[1] + yy - xy @ beta


def reml(data):
    best = None
    for start in ((0.01, 0.01), (0.001, 0.05), (0.05, 0.001)):
        res = optimize.minimize(lambda t: gls(data, t[0], t[1])[2], start, method="L-BFGS-B",
                                bounds=[(0, 10), (0, 10)], options={"ftol": 1e-12, "gtol": 1e-7})
        if best is None or res.fun < best.fun:
            best = res
    return float(best.x[0]), float(best.x[1])


def fit(y, v, cluster, X=None):
    """REML estimates with CR2 cluster-robust standard errors and Satterthwaite degrees of freedom."""
    y, v = np.asarray(y, float), np.asarray(v, float)
    X = np.ones((len(y), 1)) if X is None else np.asarray(X, float)
    data = arrange(y, v, cluster, X)
    ts, tt = reml(data)
    beta, M, _ = gls(data, ts, tt)
    parts = []
    ends = np.r_[data[3][1:], len(y)]
    for a, b in zip(data[3], ends):
        yj, vj, Xj = data[0][a:b], data[1][a:b], data[2][a:b]
        V = np.diag(vj + tt) + ts
        W = np.linalg.inv(V)
        D = np.linalg.cholesky(V).T  # D'D = V
        B = D @ (V - Xj @ M @ Xj.T) @ D.T
        val, vec = np.linalg.eigh((B + B.T) / 2)
        root = np.where(val > 1e-10 * val.max(), 1 / np.sqrt(np.clip(val, 1e-300, None)), 0.0)
        A = D.T @ (vec * root) @ vec.T @ D
        AWX = A @ W @ Xj  # A is symmetric
        parts.append((V, Xj, AWX, yj - Xj @ beta))
    U = np.array([AWX.T @ e for _, _, AWX, e in parts])
    cov = M @ (U.T @ U) @ M
    se = np.sqrt(np.diag(cov))
    df = []
    for c in range(len(beta)):
        s, R = [], []
        for V, Xj, AWX, _ in parts:
            q = AWX @ M[:, c]
            s.append(q @ V @ q)
            R.append(Xj.T @ q)
        s, R = np.array(s), np.array(R)
        t = np.einsum("ij,jk,ik->i", R, M, R)
        C = M @ (R.T @ R)
        df.append((s.sum() - t.sum()) ** 2 / (s @ s - 2 * s @ t + np.trace(C @ C)))
    return {"beta": beta, "se": se, "df": np.array(df), "tau2_sponsor": ts, "tau2_trial": tt,
            "k": len(y), "sponsors": len(data[3])}


def verdict(lo, hi):
    if lo >= LOW and hi <= HIGH:
        return "no material change"
    if hi < LOW or lo > HIGH:
        return "material"
    return "inconclusive"


def pooled(rows, effect):
    """Summary on the ratio scale, or None when the subset is too small to report."""
    if len(rows) < MIN_TRIALS or len({r["sponsor"] for r in rows}) < MIN_SPONSORS:
        return None
    y, v = zip(*(effect(r) for r in rows))
    f = fit(y, v, [r["sponsor"] for r in rows])
    b, se, df = f["beta"][0], f["se"][0], f["df"][0]
    q = stats.t.ppf(0.975, df)
    spread = q * math.sqrt(f["tau2_sponsor"] + f["tau2_trial"] + se * se)
    lo, hi = math.exp(b - q * se), math.exp(b + q * se)
    return {"trials": f["k"], "sponsors": f["sponsors"], "ratio": math.exp(b), "low": lo, "high": hi, "df": df,
            "se_log": se, "pi_low": math.exp(b - spread), "pi_high": math.exp(b + spread),
            "tau2_sponsor": f["tau2_sponsor"], "tau2_trial": f["tau2_trial"], "verdict": verdict(lo, hi)}


def regression(rows):
    """lnVR on ln mean ratio, for trials whose two means are non-zero with the same sign."""
    rows = [r for r in rows if r["mt"] * r["mp"] > 0]
    if len(rows) < MIN_TRIALS:
        return None
    y, v = zip(*(ln_vr(r) for r in rows))
    X = [[1.0, math.log(r["mt"] / r["mp"])] for r in rows]
    f = fit(y, v, [r["sponsor"] for r in rows], X)
    out = {"trials": f["k"], "sponsors": f["sponsors"]}
    for i, name in enumerate(("intercept", "slope_on_ln_mean_ratio")):
        q = stats.t.ppf(0.975, f["df"][i])
        out[name] = {"estimate": f["beta"][i], "low": f["beta"][i] - q * f["se"][i],
                     "high": f["beta"][i] + q * f["se"][i], "df": f["df"][i]}
    return out


def skewed(r):
    return r["mt"] < 2 * r["st"] or r["mp"] < 2 * r["sp"]


def analyse(pairs):
    main = [r for r in pairs if r["kind"] == "main"]
    final = [r for r in main if r["vtype"] == "final"]
    cv = [r for r in final if r["ratio_unit"] and r["mt"] > 0 and r["mp"] > 0]
    change = [r for r in main if r["vtype"] == "change"]
    primary = {"CV ratio, final values": (cv, ln_cvr), "variability ratio, change from baseline": (change, ln_vr)}
    out = {"primary": {}, "secondary": {}, "sensitivity": {}, "negative_control": {}}
    for name, (rows, effect) in primary.items():
        out["primary"][name] = pooled(rows, effect)
        sens = {"bounded scales excluded": [r for r in rows if not r["bounded"]],
                "standard errors excluded": [r for r in rows if not r["se"]],
                "groups matched by exact arm label only": [r for r in rows if r["matched_by_label"]],
                "placebo or vehicle wording only": [r for r in rows if r["placebo_word"]],
                "ratios beyond 3-fold excluded": [r for r in rows if abs(effect(r)[0]) <= math.log(3)]}
        if effect is ln_cvr:
            sens["skewed outcomes excluded"] = [r for r in rows if not skewed(r)]
        out["sensitivity"][name] = {k: pooled(v, effect) for k, v in sens.items()}
        for by in ("area", "family", "drugs"):
            keys = sorted({k for r in rows for k in (r[by] if by == "drugs" else [r[by]])})
            found = {k: pooled([r for r in rows if (k in r[by] if by == "drugs" else r[by] == k)], effect) for k in keys}
            out["secondary"][f"{name}, by {by}"] = {k: v for k, v in found.items() if v}
    out["secondary"]["variability ratio, final values"] = pooled(final, ln_vr)
    out["secondary"]["variability ratio on mean ratio, final values"] = regression(final)
    out["secondary"]["variability ratio on mean ratio, change"] = regression(change)
    for kind in ("placebo-placebo", "same-treatment"):
        rows = [r for r in pairs if r["kind"] == kind]
        out["negative_control"][kind] = {"pairs": len(rows), "variability ratio": pooled(rows, ln_vr)}
    return out


def human_check(pairs, path):
    arms = [(r["nct"], r["outcome_index"], r["outcome_title"], r["row"], r["unit"], r["vtype"], role, r[g], r[n], r[m], r[s],
             "SE converted to SD" if r["se"] else "SD")
            for r in sorted((x for x in pairs if x["kind"] == "main"), key=lambda x: x["nct"])
            for role, g, n, m, s in (("treatment", "treatment_group", "nt", "mt", "st"),
                                     ("placebo", "placebo_group", "np", "mp", "sp"))]
    with open(path, "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow("nct outcome_index outcome row unit value_type role group n mean sd dispersion_as_posted".split())
        for a in random.Random(SEED).sample(arms, min(80, len(arms))):
            w.writerow(["'" + x if isinstance(x, str) and x[:1] in "=+@\t\r" else x for x in a])


def main():
    require_freeze()
    pairs = json.loads((ROOT / "data" / "pairs.json").read_text(encoding="utf-8"))
    out = analyse(pairs)
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results" / "results.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    human_check(pairs, ROOT / "results" / "human_check_80.csv")
    print(json.dumps(out["primary"], indent=1, default=float))


if __name__ == "__main__":
    main()
