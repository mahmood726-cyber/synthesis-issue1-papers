"""Post hoc helpers (PROTOCOL_POSTHOC.md). A second implementation of the Fisher p-value and of the exact probability of
a p-value band, using scipy.stats.hypergeom. Does not import code/common.py."""
import numpy as np
from scipy.stats import chi2, fisher_exact, hypergeom

TOL = 1 + 1e-7


def table_pmf(f1, m1, f2, m2):
    r1, r2, females = f1 + m1, f2 + m2, f1 + f2
    lo, hi = max(0, females - r2), min(r1, females)
    x = np.arange(lo, hi + 1)
    return x, hypergeom.pmf(x, r1 + r2, females, r1)


def p_and_cum(f1, m1, f2, m2, thresholds):
    """Observed two-sided Fisher p from scipy.stats.fisher_exact, and for each threshold t the exact null P(p < t)
    over the support (p-value of each support point from the sorted cumulative pmf, minimum-likelihood rule)."""
    x, pm = table_pmf(f1, m1, f2, m2)
    pm = pm / pm.sum()
    order = np.argsort(pm)
    cs = np.cumsum(pm[order])
    pv = np.minimum(1.0, cs[np.searchsorted(pm[order], pm * TOL, side="right") - 1])
    pobs = float(fisher_exact([[f1, m1], [f2, m2]])[1])
    return pobs, [float(pm[pv < t].sum()) for t in thresholds]


def poisson_ci(o, level=0.95):
    a = 1 - level
    lo = 0.0 if o == 0 else chi2.ppf(a / 2, 2 * o) / 2
    return float(lo), float(chi2.ppf(1 - a / 2, 2 * o + 2) / 2)
