"""Study 78 stage 2: per-measure two-sided pooled-t p and exact null probabilities, then aggregation by stratum."""
import hashlib
import json
import pathlib
import sys

import numpy as np
from scipy.stats import chi2, kstest

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common as C  # noqa: E402

NEG_MASKING = ("DOUBLE", "TRIPLE", "QUADRUPLE")
ROUND_SENSITIVE = 0.1        # (u1 + u2) / se above this: the rounding of the means matters for that measure


def load_rows(path):
    with open(path, encoding="utf-8") as fh:
        return [json.loads(line) for line in fh if line.strip()]


def stratum_of(r):
    """'main' = randomised parallel two-arm; 'pos' = non-randomised parallel two-arm (positive control);
    'neg' = subset of main: industry lead sponsor, masked (double or more), phase 3, baseline n equals participants started."""
    s = set()
    if r["alloc"] == "RANDOMIZED":
        s.add("main")
        if (r["sponsor"] == "INDUSTRY" and r["masking"] in NEG_MASKING and r["phase"] == "PHASE3"
                and r["base_eq_started"] is True):
            s.add("neg")
    elif r["alloc"] == "NON_RANDOMIZED":
        s.add("pos")
    return s


def compute(rows):
    """Attach stats to each row: p (observed), e (dict edge -> exact null probability of p < edge), round_ratio."""
    if not rows:
        return []
    m1 = np.array([r["m"][0] for r in rows]); m2 = np.array([r["m"][1] for r in rows])
    s1 = np.array([r["sd"][0] for r in rows]); s2 = np.array([r["sd"][1] for r in rows])
    n1 = np.array([r["n"][0] for r in rows], float); n2 = np.array([r["n"][1] for r in rows], float)
    u1 = 10.0 ** -np.array([r["dm"][0] for r in rows], float)
    u2 = 10.0 ** -np.array([r["dm"][1] for r in rows], float)
    t, df, p, se = C.pooled_t(m1, m2, s1, s2, n1, n2)
    E = C.expected_probs(n1, n2, u1, u2, se, s1, s2)
    out = []
    for i, r in enumerate(rows):
        q = dict(r)
        q["stats"] = {"p": float(p[i]), "t": float(t[i]), "e": {a: float(E[i, j]) for j, a in enumerate(C.EDGES)},
                      "round_ratio": float((u1[i] + u2[i]) / se[i])}
        out.append(q)
    return out


def window_vectors(rows, lo, hi, with_obs=True):
    """Per-trial observed/expected counts for measures with lo <= p < hi (lo=0: from the bottom)."""
    o, e = {}, {}
    for r in rows:
        s = r["stats"]
        el = s["e"][lo] if lo > 0 else 0.0
        e[r["nct"]] = e.get(r["nct"], 0.0) + (s["e"][hi] - el)
        if with_obs:
            o[r["nct"]] = o.get(r["nct"], 0.0) + (1.0 if lo <= s["p"] < hi else 0.0)
    ids = sorted(e)
    ev = np.array([e[i] for i in ids])
    ov = np.array([o.get(i, 0.0) for i in ids]) if with_obs else None
    return ids, ov, ev


def tail_rate(rows):
    if not rows:
        return None
    _, ov, ev = window_vectors(rows, 0.0, C.TAIL_ALPHA)
    return C.rate_ci(ov, ev, len(rows))


def body_ratio(rows):
    if not rows:
        return None
    _, ov, ev = window_vectors(rows, C.TAIL_ALPHA, C.BODY_HI)
    if len(ev) == 0 or ev.sum() <= 0:
        return None
    ci = C.ratio_ci(ov, ev)
    ci["trials"] = int(len(ev))
    return ci


def ratio_below(rows, alpha):
    if not rows:
        return None
    _, ov, ev = window_vectors(rows, 0.0, alpha)
    ci = C.ratio_ci(ov, ev)
    if ci:
        ci["trials"] = int(len(ev))
    return ci


def isolated_tail(rows):
    by = {}
    for r in rows:
        by.setdefault(r["nct"], []).append(r["stats"]["p"])
    tail = iso = 0
    for ps in by.values():
        if len(ps) < 2:
            continue
        for i, p in enumerate(ps):
            if p < C.TAIL_ALPHA:
                tail += 1
                if all(q >= 0.05 for j, q in enumerate(ps) if j != i):
                    iso += 1
    return {"tail_measures_in_multi_measure_trials": tail, "isolated": iso, "isolated_share": (iso / tail if tail else None)}


def log_contrast(a, b):
    if a is None or b is None or a["ratio"] <= 0 or b["ratio"] <= 0:
        return None
    d = np.log(a["ratio"]) - np.log(b["ratio"])
    se = np.sqrt((a["se"] / a["ratio"]) ** 2 + (b["se"] / b["ratio"]) ** 2)
    return {"ratio_of_ratios": float(np.exp(d)), "lo": float(np.exp(d - 1.959964 * se)), "hi": float(np.exp(d + 1.959964 * se))}


def poisson_binomial_ge2(q):
    q = np.asarray(q, float)
    if len(q) < 2:
        return 0.0
    p0 = np.prod(1 - q)
    p1 = sum(q[i] * np.prod(np.delete(1 - q, i)) for i in range(len(q)))
    return float(max(0.0, 1 - p0 - p1))


def concordance(rows, alpha=0.01):
    """Trials with low p (< alpha) in >= 2 distinct variable families, versus expectation if families were independent
    (a family counts once: any measure of the family below alpha). Correlated variables (age, weight, BMI) make the
    independence expectation too low; the figure is descriptive, and is compared with the positive control."""
    by = {}
    for r in rows:
        d = by.setdefault(r["nct"], {})
        f = d.setdefault(r["family"], [0, []])
        f[0] = max(f[0], 1 if r["stats"]["p"] < alpha else 0)
        f[1].append(r["stats"]["e"][alpha])
    O = E = n_multi = 0.0
    for fams in by.values():
        if len(fams) < 2:
            continue
        n_multi += 1
        O += 1.0 if sum(v[0] for v in fams.values()) >= 2 else 0.0
        E += poisson_binomial_ge2([1 - np.prod(1 - np.array(v[1])) for v in fams.values()])
    return {"trials_with_2plus_families": int(n_multi), "O": O, "E": E, "ratio": (O / E if E > 0 else None),
            "poisson_lo": (chi2.ppf(0.025, 2 * O) / 2 / E if O > 0 and E > 0 else 0.0),
            "poisson_hi": (chi2.ppf(0.975, 2 * (O + 1)) / 2 / E if E > 0 else None)}


def uniformity(rows):
    """Carlisle-style description of the whole p distribution. DESCRIPTIVE ONLY, no verdict.
    (1) ten equal-width bins of p: observed v exact expected (sum of per-measure null probabilities);
    (2) trial level: for trials with >= 5 measures, a Kolmogorov-Smirnov test of that trial's p values against uniform;
    the share of trials with KS p < 0.01 / < 0.05 and > 0.95 / > 0.99. Measures of one trial are correlated, which
    inflates the low-p shares even for perfect data, so the synthetic-null run is the comparator, not the nominal rate."""
    edges = C.DECILE_EDGES
    obs = [0] * 10
    exp = [0.0] * 10
    for r in rows:
        p = r["stats"]["p"]
        k = min(9, int(p * 10))
        obs[k] += 1
        ev = [0.0] + [r["stats"]["e"][a] for a in edges[1:-1]] + [1.0]
        for b in range(10):
            exp[b] += ev[b + 1] - ev[b]
    bins = [{"lo": edges[b], "hi": edges[b + 1], "O": obs[b], "E": exp[b], "ratio": (obs[b] / exp[b] if exp[b] > 0 else None)}
            for b in range(10)]
    by = {}
    for r in rows:
        by.setdefault(r["nct"], []).append(r["stats"]["p"])
    ks = [kstest(v, "uniform").pvalue for v in by.values() if len(v) >= 5]
    ks = np.array(ks)
    tl = {"trials_with_5plus_measures": int(len(ks))}
    if len(ks):
        tl.update({"share_ks_p_lt_0.01": float((ks < 0.01).mean()), "share_ks_p_lt_0.05": float((ks < 0.05).mean()),
                   "share_ks_p_gt_0.95": float((ks > 0.95).mean()), "share_ks_p_gt_0.99": float((ks > 0.99).mean())})
    top = bins[9]
    return {"bins": bins, "trial_level_ks": tl, "chi2_like_bins": float(sum((b["O"] - b["E"]) ** 2 / b["E"] for b in bins if b["E"] > 0)),
            "upper_decile_ratio": top["ratio"]}


def summarise(rows, margin=None, full=True):
    ok = rows
    res = {"measures": len(ok), "trials": len({r["nct"] for r in ok}), "measures_by_family": {}}
    for r in ok:
        res["measures_by_family"][r["family"]] = res["measures_by_family"].get(r["family"], 0) + 1
    if not full or not ok:
        return res
    res["tail"] = tail_rate(ok)
    res["body"] = body_ratio(ok)
    if margin is not None:
        res["tail_verdict"] = C.verdict_rate(res["tail"])
        res["body_verdict"] = C.verdict(res["body"], margin["body"])
    res["by_threshold"] = {str(a): ratio_below(ok, a) for a in (0.05, 0.01, 0.001, 1e-4, 1e-6)}
    sub = {}
    for fam in ("age", "anthro", "bp", "lab", "score", "other"):
        rs = [r for r in ok if r["family"] == fam]
        sub["tail_rate_family_" + fam] = tail_rate(rs)
        sub["body_ratio_family_" + fam] = body_ratio(rs)
    splits = {
        "n_verified_by_total_row": lambda r: r["n_verified"] is True,
        "n_not_verifiable": lambda r: r["n_verified"] is None,
        "no_generic_stratification_text": lambda r: not r["strat_any"],
        "rounding_insensitive": lambda r: r["stats"]["round_ratio"] <= ROUND_SENSITIVE,
        "rounding_sensitive": lambda r: r["stats"]["round_ratio"] > ROUND_SENSITIVE,
        "sd_ratio_floor_0.02": lambda r: r["cv_min"] is None or r["cv_min"] >= C.CV_FLOOR_SENS,
        "lt100_participants": lambda r: sum(r["n"]) < 100,
        "100plus_participants": lambda r: sum(r["n"]) >= 100,
        "industry_lead": lambda r: r["sponsor"] == "INDUSTRY",
        "non_industry_lead": lambda r: r["sponsor"] != "INDUSTRY",
        "baseline_N_equals_started": lambda r: r["base_eq_started"] is True,
        "baseline_N_differs_from_started": lambda r: r["base_eq_started"] is False,
        "baseline_vs_started_unknown": lambda r: r["base_eq_started"] is None,
    }
    for name, f in splits.items():
        rs = [r for r in ok if f(r)]
        sub["tail_rate_" + name] = tail_rate(rs)
        sub["body_ratio_" + name] = body_ratio(rs)
    res["subgroups"] = sub
    prim_lt = res["by_threshold"]["0.01"]
    res["signatures"] = {
        "isolated_tail": isolated_tail(ok),
        "concordance_2plus_families_p_lt_0.01": concordance(ok),
        "exclusion_body_contrast_differs_vs_equal": log_contrast(sub["body_ratio_baseline_N_differs_from_started"],
                                                                  sub["body_ratio_baseline_N_equals_started"]),
        "ratio_p_lt_0.01": prim_lt,
    }
    res["uniformity_descriptive"] = uniformity(ok)
    return res


def design_only(rows):
    """Expected counts only (no observed p is read)."""
    _, _, et = window_vectors(rows, 0.0, C.TAIL_ALPHA, with_obs=False)
    _, _, eb = window_vectors(rows, C.TAIL_ALPHA, C.BODY_HI, with_obs=False)
    return {"measures": len(rows), "trials": len({r["nct"] for r in rows}), "E_tail": float(et.sum()), "E_body": float(eb.sum()),
            "trial_E_body": eb}
