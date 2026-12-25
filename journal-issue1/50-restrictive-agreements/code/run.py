"""Study 50 main run (frozen with PROTOCOL_POSTHOC_V2.md). usage: python code/run.py --zip PATH [--out results/results.json]
Reads only the AACT tables result_agreements, studies, sponsors, study_references. Writes aggregate results only."""
import argparse
import json
import os
import sys
import time

import numpy as np
import pandas as pd
import statsmodels.api as sm

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyse as A  # noqa: E402
import common as C  # noqa: E402

REPS, PERM, SEED = 2000, 1000, 50


def mixed_keys(df, ex="ex", by=("skey",)):
    g = df.groupby(list(by))[ex].agg(["sum", "size"])
    return g[(g["sum"] > 0) & (g["sum"] < g["size"])].index


def mixed_frame(df, ex="ex"):
    k = mixed_keys(df, ex)
    return df[df["skey"].isin(k)]


def era(y):
    for i, (a, b) in enumerate(C.ERAS):
        if y <= b:
            return i
    return len(C.ERAS) - 1


def rd(df, outcome, ex="ex", by=("skey",), mh=True, universe=None):
    r = A.rd_with_ci(universe if universe is not None else df, df, outcome, ex, by, REPS, SEED, mh)
    return {k: (round(v, 6) if isinstance(v, float) else v) for k, v in r.items()}


def design(d, extra_restr=True):
    X = pd.DataFrame({"restr": d["ex"].astype(float), "log2_enroll": np.log2(d["enrollment"]),
                      "year_c": d["year"] - 2015.0})
    ph = pd.get_dummies(d["phase"], prefix="ph", drop_first=True).astype(float)
    return pd.concat([X, ph], axis=1)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", default=os.environ.get("AACT_ZIP"))
    ap.add_argument("--workdir", default=None)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "results.json"))
    a = ap.parse_args()
    t0 = time.time()
    df, flow = C.load_cohort(a.zip, a.workdir)
    df["ex"] = df["restr"]
    R = {"flow": flow, "seed": SEED, "reps": REPS, "perm": PERM}
    # ---- descriptive: exposure fields (all years)
    R["rtype_by_flag_all_years"] = {("%s|%s" % (k[0] or "blank", "t" if k[1] else "f")): int(v)
                                    for k, v in df.groupby([df["rtype"].fillna(""), "restr"]).size().items()}
    m = df[df["main"]].copy()
    R["main"] = {"studies": int(len(m)), "restricted": int(m["restr"].sum()), "not_restricted": int((~m["restr"]).sum()),
                 "sponsors": int(m["skey"].nunique())}
    for nm, col in (("linked_result", "linked_result"), ("linked_result_pmid", "linked_result_pmid"),
                    ("linked_any", "linked_any"), ("has_background", "has_background")):
        R["main"][nm + "_restricted"] = int(m.loc[m.restr, col].sum())
        R["main"][nm + "_not_restricted"] = int(m.loc[~m.restr, col].sum())
    # class table
    cls = {}
    for c, g in m.groupby("agency_class"):
        cls[c] = {"n_r": int(g.restr.sum()), "y_r": int(g.loc[g.restr, "linked_result"].sum()),
                  "n_n": int((~g.restr).sum()), "y_n": int(g.loc[~g.restr, "linked_result"].sum())}
    R["by_class"] = cls
    # sponsor structure
    mk = mixed_keys(m)
    mm = m[m.skey.isin(mk)]
    R["sponsors"] = {"lead_sponsors": int(m.skey.nunique()), "mixed": int(len(mk)), "studies_in_mixed": int(len(mm)),
                     "minority_arm_studies_in_mixed": int(sum(min(g.ex.sum(), (~g.ex).sum()) for _, g in mm.groupby("skey"))),
                     "restricted_studies_top10_sponsors": int(m[m.restr].groupby("skey").size().sort_values(ascending=False).head(10).sum()),
                     "top10_sponsors_all_studies": int(m.groupby("skey").size().sort_values(ascending=False).head(10).sum())}
    # ---- primary and crude
    R["primary"] = rd(m, "linked_result")
    R["crude"] = rd(m, "linked_result", mh=False)
    per = A.strata_counts(mm, "linked_result", "ex")
    d = per.y1 / per.n1 - per.y0 / per.n0
    R["sign_counts_mixed_sponsors"] = {"negative": int((d < -1e-12).sum()), "zero": int((d.abs() <= 1e-12).sum()), "positive": int((d > 1e-12).sum())}
    null = A.permutation_null(mm, "linked_result", "ex", PERM, SEED)
    est = R["primary"]["est"]
    R["permutation"] = {"null_mean": round(float(null.mean()), 6), "null_lo": round(float(np.percentile(null, 2.5)), 6),
                        "null_hi": round(float(np.percentile(null, 97.5)), 6),
                        "p_two_sided": round(float((1 + (np.abs(null) >= abs(est)).sum()) / (1 + len(null))), 6)}
    # ---- sensitivity analyses (S1..S12)
    S = {}
    m["era"] = m["year"].map(era)
    S["S1_sponsor_by_era"] = rd(m, "linked_result", by=("skey", "era"), universe=m)
    d3 = m[(m.rtype.isin(["GT60", "OTHER"])) | (~m.restr)].copy()
    d3["ex"] = d3.rtype.isin(["GT60", "OTHER"])
    S["S2_gt60_or_other_vs_none"] = rd(d3, "linked_result")
    for t in ("LTE60", "GT60", "OTHER"):
        dd = m[(m.rtype == t) | (~m.restr)].copy()
        dd["ex"] = dd.rtype == t
        S["S3_%s_vs_none" % t] = rd(dd, "linked_result")
    S["S4_result_with_pmid"] = rd(m, "linked_result_pmid")
    S["S5_result_or_derived"] = rd(m, "linked_any")
    ind = m[m.agency_class == "INDUSTRY"]
    non = m[m.agency_class != "INDUSTRY"]
    S["S6_industry_sponsors"] = rd(ind, "linked_result")
    S["S7_non_industry_sponsors"] = rd(non, "linked_result")
    top10 = m.groupby("skey").size().sort_values(ascending=False).head(10).index
    S["S8_exclude_top10_sponsors"] = rd(m[~m.skey.isin(top10)], "linked_result")
    S["S9a_posted_to_2015"] = rd(m[m.year <= 2015], "linked_result")
    S["S9b_posted_2016_to_2021"] = rd(m[m.year >= 2016], "linked_result")
    cnt = m.groupby(["skey", "ex"]).size().unstack(fill_value=0)
    big = cnt[(cnt.get(True, 0) >= 5) & (cnt.get(False, 0) >= 5)].index
    S["S10_at_least_5_per_arm"] = rd(m[m.skey.isin(big)], "linked_result")
    S["S10_at_least_5_per_arm"]["sponsors_eligible"] = int(len(big))
    # S11 fixed-effect LPM with covariates
    d11 = mm[(mm.enrollment > 0)].copy()
    X = design(d11)
    beta, se = A.fe_lpm(d11["linked_result"].values, X.values, d11["skey"].values)
    j = list(X.columns).index("restr")
    S["S11_fe_lpm_adjusted"] = {"est": round(float(beta[j]), 6), "lo": round(float(beta[j] - 1.959964 * se[j]), 6),
                                "hi": round(float(beta[j] + 1.959964 * se[j]), 6), "studies": int(len(d11)),
                                "dropped_missing_enrollment": int(len(mm) - len(d11)), "clusters": int(d11.skey.nunique())}
    # S12 conditional logistic regression (model-based interval)
    try:
        from statsmodels.discrete.conditional_models import ConditionalLogit
        X12 = design(d11).iloc[:, :3]
        res = ConditionalLogit(d11["linked_result"].values, X12.values, groups=d11["skey"].values).fit(disp=False)
        b, s_ = res.params[0], res.bse[0]
        S["S12_conditional_logit_OR"] = {"or": round(float(np.exp(b)), 6), "lo": round(float(np.exp(b - 1.959964 * s_)), 6),
                                         "hi": round(float(np.exp(b + 1.959964 * s_)), 6), "studies": int(len(d11))}
    except Exception as e:  # recorded, not hidden
        S["S12_conditional_logit_OR"] = {"error": "%s: %s" % (type(e).__name__, str(e)[:200])}
    R["sensitivity"] = S
    # ---- controls
    NC = {"negative_control_outcome_background_reference": rd(m, "has_background")}
    allm = m[(m.enrollment > 0)].copy()
    ms = allm.groupby("skey").size()
    allm = allm[allm.skey.isin(ms[ms >= 2].index)]
    Xp = design(allm)
    bp, sp_ = A.fe_lpm(allm["linked_result"].values, Xp.values, allm["skey"].values)
    jp = list(Xp.columns).index("log2_enroll")
    NC["positive_control_log2_enrollment_within_sponsor"] = {
        "est": round(float(bp[jp]), 6), "lo": round(float(bp[jp] - 1.959964 * sp_[jp]), 6),
        "hi": round(float(bp[jp] + 1.959964 * sp_[jp]), 6), "studies": int(len(allm)), "clusters": int(allm.skey.nunique())}
    R["controls"] = NC
    # ---- prevalence over time (all years, eligible regardless of cutoff)
    P = {}
    yrs = {}
    for y, g in df.groupby("year"):
        n, x = len(g), int(g.restr.sum())
        lo, hi = A.wilson(x, n)
        gi, gn = g[g.agency_class == "INDUSTRY"], g[g.agency_class != "INDUSTRY"]
        strong = int(g.rtype.isin(["GT60", "OTHER"]).sum())
        yrs[int(y)] = {"n": n, "restricted": x, "lo": round(lo, 6), "hi": round(hi, 6),
                       "n_industry": len(gi), "restricted_industry": int(gi.restr.sum()),
                       "n_non_industry": len(gn), "restricted_non_industry": int(gn.restr.sum()),
                       "gt60_or_other": strong}
    P["by_year"] = yrs
    trend = {}
    codes = pd.factorize(df.skey)[0]
    for nm, mask in (("all", np.ones(len(df), bool)), ("industry", (df.agency_class == "INDUSTRY").values), ("non_industry", (df.agency_class != "INDUSTRY").values)):
        g = df[mask]
        X = sm.add_constant(pd.DataFrame({"year_c": g["year"] - 2015.0}))
        res = sm.GLM(g["restr"].astype(float), X, family=sm.families.Binomial()).fit(cov_type="cluster", cov_kwds={"groups": codes[mask]})
        b, s_ = res.params["year_c"], res.bse["year_c"]
        trend[nm] = {"or_per_year": round(float(np.exp(b)), 6), "lo": round(float(np.exp(b - 1.959964 * s_)), 6),
                     "hi": round(float(np.exp(b + 1.959964 * s_)), 6), "studies": int(len(g))}
    P["trend_logit_cluster_robust"] = trend
    P["overall_all_years"] = {"n": int(len(df)), "restricted": int(df.restr.sum()),
                              "industry_n": int((df.agency_class == "INDUSTRY").sum()),
                              "industry_restricted": int(((df.agency_class == "INDUSTRY") & df.restr).sum())}
    R["prevalence"] = P
    R["runtime_seconds"] = round(time.time() - t0, 1)
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(R, f, indent=1, sort_keys=True)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
