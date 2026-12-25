"""Shared estimator code for study 82 (zero-mean normal-mixture deconvolution of z-values).
Model: observed z = signal + N(0,1); signal ~ sum_k w_k N(0, s_k^2) (van Zwet-style). Everything here is
deterministic given inputs and seeds. No file or network access."""
import numpy as np
from scipy.stats import norm

Z975 = 1.959963984540054
GRID = np.array([0.1, 0.5, 1, 1.5, 2, 3, 4, 6, 8, 12, 16, 24, 40])          # fixed before the main run
GRID_ALT = np.geomspace(0.05, 60, 25)                                         # sensitivity grid
# bins on |z|: width 0.02 up to 10, 0.1 up to 40, 1 up to 400; |z| above 400 is clipped into the last bin
EDGES = np.unique(np.concatenate([np.arange(0, 10, 0.02), np.arange(10, 40, 0.1), np.arange(40, 401, 1.0)]))
CENTERS = (EDGES[:-1] + EDGES[1:]) / 2
MU = np.linspace(-240, 240, 9601)                                            # step 0.05; contains 0 and 2.8
DMU = MU[1] - MU[0]


def bin_index(absz):
    a = np.minimum(np.abs(np.asarray(absz, float)), EDGES[-1] - 1e-9)
    return np.searchsorted(EDGES, a, side="right") - 1


def lik_matrix(sds, centers=CENTERS):
    s = np.sqrt(1.0 + np.asarray(sds, float) ** 2)
    return np.maximum(norm.pdf(centers[:, None], 0, s[None, :]), 1e-300)


_LIK_CACHE = {}


def _lik(sds):
    key = tuple(np.round(sds, 9))
    if key not in _LIK_CACHE:
        _LIK_CACHE[key] = lik_matrix(sds)
    return _LIK_CACHE[key]


def fit_em(counts, sds=GRID, iters=2000, tol=1e-8, w0=None):
    """EM for mixture weights on fixed SDs, from binned |z| counts (weights allowed)."""
    L = _lik(sds)
    counts = np.asarray(counts, float)
    n = counts.sum()
    if n <= 0:
        raise ValueError("empty fit")
    w = np.ones(len(sds)) / len(sds) if w0 is None else np.asarray(w0, float).copy()
    for _ in range(iters):
        P = L * w
        P /= P.sum(1, keepdims=True)
        w2 = (counts[:, None] * P).sum(0) / n
        done = np.abs(w2 - w).max() < tol
        w = w2
        if done:
            break
    return w


def loglik(counts, w, sds):
    return float((np.asarray(counts) * np.log((_lik(sds) * w).sum(1))).sum())


def prior_mass(w, sds):
    """Prior mass of the signal on MU for a zero-mean normal mixture."""
    M = norm.pdf(MU[None, :], 0, np.asarray(sds, float)[:, None])
    M /= M.sum(1, keepdims=True)
    return np.asarray(w) @ M


def power_at(mu):
    return norm.sf(Z975 - mu) + norm.cdf(-Z975 - mu)


def summaries(mass, z0=Z975):
    """Quantities for a discrete prior `mass` on MU (sums to 1). Returns dict of floats."""
    mass = np.asarray(mass, float)
    mass = mass / mass.sum()
    pw = power_at(MU)
    order = np.argsort(pw, kind="stable")
    cw = np.cumsum(mass[order])
    med = float(pw[order][np.searchsorted(cw, 0.5)])
    p_sig = float((mass * pw).sum())
    wrong = np.where(MU > 0, norm.cdf(-Z975 - MU), np.where(MU < 0, norm.sf(Z975 - MU), 0.5 * pw))
    typeS = float((mass * wrong).sum() / p_sig)
    post = mass * norm.pdf(z0 - MU)
    emu = float((post * np.abs(MU)).sum() / post.sum())
    return dict(median_power=med, share_power_lt_80=float(mass[pw < 0.8].sum()),
                share_power_lt_50=float(mass[pw < 0.5].sum()),
                share_significant=p_sig, typeS_given_sig=typeS,
                exaggeration_just_sig=float(z0 / emu) if emu > 0 else float("inf"))


def mixture_summaries(w, sds):
    return summaries(prior_mass(w, sds))


def fit_free_k(counts, k=3, starts=12, seed=1):
    """ML fit of a k-component zero-mean normal mixture with free SDs (sensitivity). Returns (w, sds, loglik)."""
    from scipy.optimize import minimize
    counts = np.asarray(counts, float)
    rng = np.random.default_rng(seed)

    def unpack(p):
        sds = np.exp(p[:k])
        a = np.concatenate([[0.0], p[k:]])
        w = np.exp(a - a.max())
        return w / w.sum(), sds

    def nll(p):
        w, sds = unpack(p)
        if sds.max() > 400 or sds.min() < 0.01:
            return 1e30
        L = lik_matrix(sds)
        return -float((counts * np.log((L * w).sum(1))).sum())

    best = None
    for _ in range(starts):
        p0 = np.concatenate([np.sort(rng.uniform(np.log(0.2), np.log(25), k)), rng.normal(0, 1, k - 1)])
        r = minimize(nll, p0, method="Nelder-Mead", options=dict(maxiter=4000, xatol=1e-4, fatol=1e-6))
        if best is None or r.fun < best.fun:
            best = r
    w, sds = unpack(best.x)
    o = np.argsort(sds)
    return w[o], sds[o], -float(best.fun)


def counts_from(z, weights=None):
    idx = bin_index(np.abs(z))
    return np.bincount(idx, weights=weights, minlength=len(CENTERS))


def gof_table(z, w, sds, edges=(0, 1, 1.96, 3, 5, 10, np.inf)):
    a = np.abs(np.asarray(z))
    cdf = lambda x: 1.0 if np.isinf(x) else float((np.asarray(w) * (2 * norm.cdf(x / np.sqrt(1 + np.asarray(sds) ** 2)) - 1)).sum())
    exp = np.diff([cdf(e) for e in edges]) * len(a)
    obs = np.histogram(a, bins=list(edges))[0]
    return dict(edges=[float(e) if np.isfinite(e) else None for e in edges[:-1]], observed=obs.tolist(),
                expected=[float(x) for x in exp], max_abs_share_diff=float(np.max(np.abs(obs - exp)) / len(a)))


def bin_counts_full(bi, wt):
    return np.bincount(bi, weights=wt, minlength=len(CENTERS))


def cluster_bootstrap(z, trial, weights, B, seed, sds=GRID, keys=("median_power", "exaggeration_just_sig", "typeS_given_sig", "share_power_lt_80")):
    """Trial-level (cluster) bootstrap, percentile 95% intervals; returns dict key -> (lo, hi) and the draws."""
    z = np.asarray(z)
    _, tix = np.unique(trial, return_inverse=True)
    T = tix.max() + 1
    bi = bin_index(np.abs(z))
    wt = np.ones(len(z)) if weights is None else np.asarray(weights, float)
    rng = np.random.default_rng(seed)
    w_full = fit_em(bin_counts_full(bi, wt), sds)
    draws = {k: [] for k in keys}
    for _ in range(B):
        m = np.bincount(rng.integers(0, T, T), minlength=T)
        c = np.bincount(bi, weights=wt * m[tix], minlength=len(CENTERS))
        w = fit_em(c, sds, iters=400, tol=1e-6, w0=w_full)   # warm start from the full-sample fit
        s = mixture_summaries(w, sds)
        for k in keys:
            draws[k].append(s[k])
    out = {k: (float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))) for k, v in draws.items()}
    return out, {k: np.asarray(v) for k, v in draws.items()}
