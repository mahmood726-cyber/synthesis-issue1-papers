"""Statistical functions for study 50 (frozen with PROTOCOL_POSTHOC_V2.md). Pure functions; no file access."""
import numpy as np
import pandas as pd


def strata_counts(df, outcome, exposure="restr", by=("skey",)):
    """One row per stratum: n1, y1 (exposed), n0, y0 (unexposed)."""
    g = df.groupby(list(by))
    t = pd.DataFrame({
        "n1": g[exposure].sum().astype(float),
        "n": g[exposure].size().astype(float),
        "y1": df[df[exposure]].groupby(list(by))[outcome].sum(),
        "y": g[outcome].sum().astype(float),
    })
    t["y1"] = t["y1"].fillna(0.0)
    t["n0"] = t["n"] - t["n1"]
    t["y0"] = t["y"] - t["y1"]
    return t[["n1", "y1", "n0", "y0"]]


def mh_rd(n1, y1, n0, y0, mult=None):
    """Mantel-Haenszel risk difference over strata with both arms present. mult = stratum multiplicities (bootstrap)."""
    n1, y1, n0, y0 = (np.asarray(a, float) for a in (n1, y1, n0, y0))
    mult = np.ones_like(n1) if mult is None else np.asarray(mult, float)
    ok = (n1 > 0) & (n0 > 0)
    N = n1 + n0
    with np.errstate(divide="ignore", invalid="ignore"):
        w = np.where(ok, n1 * n0 / N, 0.0)
        num = np.where(ok, (y1 * n0 - y0 * n1) / N, 0.0)
    den = float((mult * w).sum())
    if den <= 0:
        return float("nan")
    return float((mult * num).sum() / den)


def crude_rd(n1, y1, n0, y0, mult=None):
    n1, y1, n0, y0 = (np.asarray(a, float) for a in (n1, y1, n0, y0))
    mult = np.ones_like(n1) if mult is None else np.asarray(mult, float)
    a, b, c, d = (mult * n1).sum(), (mult * y1).sum(), (mult * n0).sum(), (mult * y0).sum()
    if a <= 0 or c <= 0:
        return float("nan")
    return float(b / a - d / c)


def boot_ci(stat, k, reps, seed, alpha=0.05):
    """Sponsor-cluster bootstrap: stat(mult) with multinomial multiplicities over k clusters; percentile interval."""
    rng = np.random.default_rng(seed)
    vals = np.empty(reps)
    for i in range(reps):
        vals[i] = stat(rng.multinomial(k, np.full(k, 1.0 / k)))
    vals = vals[np.isfinite(vals)]
    lo, hi = np.percentile(vals, [100 * alpha / 2, 100 * (1 - alpha / 2)])
    return float(lo), float(hi), int(len(vals))


def rd_with_ci(df_all, df_use, outcome, exposure="restr", by=("skey",), reps=2000, seed=50, mh=True):
    """Point estimate on df_use; the bootstrap resamples every lead sponsor of df_all (so the number of mixed
    sponsors varies between replicates); strata nested in a sponsor are resampled with it."""
    universe = pd.Index(df_all["skey"].unique())
    k = len(universe)
    sk = strata_counts(df_use, outcome, exposure, by)
    sponsors = sk.index.get_level_values(0) if len(by) > 1 else sk.index
    codes = universe.get_indexer(sponsors)
    if (codes < 0).any():
        raise ValueError("df_use has sponsors outside df_all")
    f = mh_rd if mh else crude_rd
    a = (sk.n1.values, sk.y1.values, sk.n0.values, sk.y0.values)
    est = f(*a)
    lo, hi, nv = boot_ci(lambda mult: f(*a, mult=mult[codes]), k, reps, seed)
    return {"est": est, "lo": lo, "hi": hi, "reps_ok": nv,
            "strata_mixed": int(((sk.n1 > 0) & (sk.n0 > 0)).sum()),
            "studies": int(len(df_use)), "studies_in_mixed_strata": int(sk.loc[(sk.n1 > 0) & (sk.n0 > 0), ["n1", "n0"]].sum().sum()),
            "clusters": int(k)}


def permutation_null(df, outcome, exposure="restr", reps=1000, seed=50):
    """Permute the exposure label within sponsor (counts kept); MH RD each time."""
    rng = np.random.default_rng(seed)
    d = df[["skey", exposure, outcome]].reset_index(drop=True)
    groups = [g.index.values for _, g in d.groupby("skey")]
    x = d[exposure].values.copy()
    y = d[outcome].values.astype(float)
    null = np.empty(reps)
    for r in range(reps):
        xp = x.copy()
        for ix in groups:
            if len(ix) > 1:
                xp[ix] = rng.permutation(x[ix])
        dd = pd.DataFrame({"skey": d["skey"].values, "e": xp, "o": y})
        s = strata_counts(dd, "o", "e")
        null[r] = mh_rd(s.n1, s.y1, s.n0, s.y0)
    return null


def fe_lpm(y, X, groups):
    """Within-cluster (fixed-effect) linear probability model with CR1 cluster-robust covariance.
    y: (n,), X: (n,p) without intercept, groups: (n,) labels. Returns (beta, se)."""
    y = np.asarray(y, float)
    X = np.asarray(X, float)
    g = pd.factorize(np.asarray(groups))[0]
    G = g.max() + 1
    cnt = np.bincount(g, minlength=G).astype(float)
    ym = y - (np.bincount(g, weights=y, minlength=G) / cnt)[g]
    Xm = X - np.column_stack([np.bincount(g, weights=X[:, j], minlength=G) / cnt for j in range(X.shape[1])])[g]
    XtX = Xm.T @ Xm
    beta = np.linalg.solve(XtX, Xm.T @ ym)
    u = ym - Xm @ beta
    meat = np.zeros((X.shape[1], X.shape[1]))
    S = np.zeros((G, X.shape[1]))
    for j in range(X.shape[1]):
        S[:, j] = np.bincount(g, weights=Xm[:, j] * u, minlength=G)
    meat = S.T @ S
    inv = np.linalg.inv(XtX)
    n, p = X.shape
    corr = (G / (G - 1.0)) * ((n - 1.0) / max(n - p, 1.0))
    V = corr * inv @ meat @ inv
    return beta, np.sqrt(np.diag(V))


def wilson(x, n, z=1.959964):
    if n <= 0:
        return (float("nan"), float("nan"))
    p = x / n
    den = 1 + z * z / n
    c = (p + z * z / (2 * n)) / den
    h = z * np.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / den
    return float(c - h), float(c + h)
