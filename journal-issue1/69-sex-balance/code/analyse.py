"""Primary and secondary analyses from a rows table (dicts with f1, m1, f2, m2 and flags)."""
import numpy as np
from scipy.stats import chi2

import common as C

EXCESS_LOWER = 1.5
CHANCE_UPPER = 1.2


def poisson_ci(o, level=0.95):
    a = 1 - level
    lo = 0.0 if o == 0 else chi2.ppf(a / 2, 2 * o) / 2
    return float(lo), float(chi2.ppf(1 - a / 2, 2 * o + 2) / 2)


def upper_tail(probs, observed):
    """P(O >= observed) for a sum of independent Bernoulli(probs): exact convolution, tail capped."""
    if observed <= 0:
        return 1.0
    dist = np.zeros(observed + 1)  # last cell collects >= observed
    dist[0] = 1.0
    for p in probs:
        moved = dist[:-1] * p
        dist[:-1] -= moved
        dist[1:] += moved
    return float(dist[-1])


def verdict(lo, hi):
    if lo > EXCESS_LOWER:
        return "excess"
    if hi < CHANCE_UPPER:
        return "consistent with chance"
    return "inconclusive"


def screen(rows, alpha=C.ALPHA, drop_below=None):
    """Observed/expected count of p < alpha. drop_below removes p < drop_below from BOTH sides."""
    obs, probs = 0, []
    for r in rows:
        p, e = C.evaluate(r, alpha)
        if drop_below is not None:
            p0, e0 = C.evaluate(r, drop_below)
            if p0 < drop_below:
                continue
            e = e - e0
        obs += p < alpha
        probs.append(e)
    exp = float(sum(probs))
    lo, hi = poisson_ci(obs)
    return {"trials": len(probs), "informative_trials": sum(e > 0 for e in probs), "observed": int(obs),
            "expected": exp, "ratio": obs / exp, "lower95": lo / exp, "upper95": hi / exp,
            "p_excess": upper_tail(probs, int(obs))}


def analyse(rows):
    primary = screen(rows)
    primary["verdict"] = verdict(primary["lower95"], primary["upper95"])
    sec = {f"alpha_{a}": screen(rows, a) for a in (0.05, 0.001, 1e-6)}
    sec["without_p_below_1e-6"] = screen(rows, drop_below=1e-6)
    subsets = {
        "baseline_equals_started": lambda r: r["baseline_equals_started"] is True,
        "baseline_differs_from_started": lambda r: r["baseline_equals_started"] is False,
        "no_word_cluster": lambda r: not r["word_cluster"],
        "industry": lambda r: r["industry"],
        "not_industry": lambda r: not r["industry"],
        "n_under_100": lambda r: r["f1"] + r["m1"] + r["f2"] + r["m2"] < 100,
        "n_100_plus": lambda r: r["f1"] + r["m1"] + r["f2"] + r["m2"] >= 100,
    }
    for name, keep in subsets.items():
        sub = [r for r in rows if keep(r)]
        if sub:
            sec[name] = screen(sub)
    return {"primary": primary, "secondary": sec}
