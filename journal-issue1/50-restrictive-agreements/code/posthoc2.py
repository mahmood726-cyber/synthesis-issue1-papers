"""POST HOC additions 2 (written after the fresh review of 25 December 2026; see DEVIATIONS.md). Frozen files untouched.
usage: python code/posthoc2.py --zip PATH [--out results/posthoc2.json]
1. Heterogeneity: industry-minus-non-industry difference of the sponsor-stratified risk differences, with the same
   sponsor-cluster bootstrap (seed 50, 2000 replicates, all lead sponsors resampled); two-sided bootstrap p.
2. Normalised-sponsor-name sensitivity: primary estimate with sponsor keys that drop punctuation and common company suffixes.
3. Logistic model with sponsor indicators and sponsor-cluster-robust standard errors (same records as the post hoc S12 replacement)."""
import argparse
import json
import os
import re
import sys

import numpy as np
import pandas as pd
import statsmodels.api as sm

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyse as A  # noqa: E402
import common as C  # noqa: E402
import run as RUN  # noqa: E402

SUFFIX = {"inc", "incorporated", "llc", "ltd", "limited", "corp", "corporation", "co", "company", "gmbh", "ag", "sa", "plc",
          "lp", "bv", "nv", "kk", "pty", "the", "and"}


def norm2(name):
    s = (name or "").lower().replace("&", " and ")
    s = re.sub(r"[^a-z0-9 ]+", " ", s)
    toks = [t for t in s.split() if t not in SUFFIX]
    return " ".join(toks) or re.sub(r"\s+", " ", (name or "").strip().lower())


def r6(v):
    return round(float(v), 6)


def heterogeneity(m, outcome="linked_result"):
    universe = pd.Index(m["skey"].unique())
    k = len(universe)
    parts = {}
    for lab, sub in (("industry", m[m.agency_class == "INDUSTRY"]), ("non_industry", m[m.agency_class != "INDUSTRY"])):
        sk = A.strata_counts(sub, outcome, "ex", ("skey",))
        parts[lab] = (sk.n1.values, sk.y1.values, sk.n0.values, sk.y0.values, universe.get_indexer(sk.index))
    f = lambda mult: (A.mh_rd(*parts["industry"][:4], mult=mult[parts["industry"][4]])
                      - A.mh_rd(*parts["non_industry"][:4], mult=mult[parts["non_industry"][4]]))
    est = f(np.ones(k))
    rng = np.random.default_rng(RUN.SEED)
    vals = np.array([f(rng.multinomial(k, np.full(k, 1.0 / k))) for _ in range(RUN.REPS)])
    vals = vals[np.isfinite(vals)]
    lo, hi = np.percentile(vals, [2.5, 97.5])
    p = min(1.0, 2 * min((vals <= 0).mean(), (vals >= 0).mean()))
    return {"diff": r6(est), "lo": r6(lo), "hi": r6(hi), "p_two_sided_bootstrap": r6(p), "reps_ok": int(len(vals)),
            "industry_est": r6(A.mh_rd(*parts["industry"][:4])), "non_industry_est": r6(A.mh_rd(*parts["non_industry"][:4]))}


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", default=os.environ.get("AACT_ZIP"))
    ap.add_argument("--workdir", default=None)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "posthoc2.json"))
    a = ap.parse_args()
    df, flow = C.load_cohort(a.zip, a.workdir)
    df["ex"] = df["restr"]
    m = df[df["main"]].copy()
    R = {}
    R["heterogeneity_industry_vs_non_industry"] = heterogeneity(m)
    # 2. normalised names
    m2 = m.copy()
    m2["skey"] = m2["sponsor"].map(norm2)
    mk = RUN.mixed_keys(m2)
    mm2 = m2[m2.skey.isin(mk)]
    r = RUN.rd(m2, "linked_result")
    R["normalised_names"] = {"est": r["est"], "lo": r["lo"], "hi": r["hi"], "reps_ok": r["reps_ok"],
                             "sponsors_exact": int(m.skey.nunique()), "sponsors_normalised": int(m2.skey.nunique()),
                             "mixed_sponsors": int(len(mk)), "records_in_mixed": int(len(mm2))}
    # 3. cluster-robust logistic with sponsor indicators
    mm = m[m.skey.isin(RUN.mixed_keys(m))]
    d = mm[mm.enrollment > 0].copy()
    g = d.groupby("skey")["linked_result"].agg(["sum", "size"])
    keep = g[(g["sum"] > 0) & (g["sum"] < g["size"])].index
    d = d[d.skey.isin(keep)]
    X = RUN.design(d).iloc[:, :3]
    dum = pd.get_dummies(d["skey"], drop_first=True).astype(float)
    Xf = sm.add_constant(pd.concat([X.reset_index(drop=True), dum.reset_index(drop=True)], axis=1))
    groups = pd.factorize(d["skey"])[0]
    try:
        res = sm.Logit(d["linked_result"].values.astype(float), Xf.values).fit(
            disp=False, maxiter=200, method="newton", cov_type="cluster", cov_kwds={"groups": groups})
        b, s = res.params[1], res.bse[1]
        R["logit_cluster_robust"] = {"or": r6(np.exp(b)), "lo": r6(np.exp(b - 1.959964 * s)), "hi": r6(np.exp(b + 1.959964 * s)),
                                     "studies": int(len(d)), "sponsors": int(len(keep)),
                                     "converged": bool(res.mle_retvals.get("converged", False))}
    except Exception as e:
        R["logit_cluster_robust"] = {"error": "%s: %s" % (type(e).__name__, str(e)[:200])}
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(R, f, indent=1, sort_keys=True)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
