"""POST HOC additions (written after the frozen main run; see DEVIATIONS.md). Does not change any frozen file or result.
usage: python code/posthoc.py --zip PATH [--out results/posthoc.json]
1. S12 replacement: the frozen S12 (statsmodels ConditionalLogit) failed with RecursionError on large sponsors; here a logistic
   regression with sponsor indicator variables (sponsors with outcome variation only) replaces it. It is not a conditional model.
2. Standardised prevalence: class-specific prevalence by year re-weighted to the 2009 industry share.
3. Timing diagnostic: mean results-first-posted year, restricted minus not, within sponsor (same weights as the primary).
4. Negative-control outcome (background reference) stratified by sponsor x era."""
import argparse
import json
import os
import sys

import numpy as np
import pandas as pd
import statsmodels.api as sm

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyse as A  # noqa: E402
import common as C  # noqa: E402
import run as RUN  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", default=os.environ.get("AACT_ZIP"))
    ap.add_argument("--workdir", default=None)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "posthoc.json"))
    a = ap.parse_args()
    df, flow = C.load_cohort(a.zip, a.workdir)
    df["ex"] = df["restr"]
    m = df[df["main"]].copy()
    mm = m[m.skey.isin(RUN.mixed_keys(m))]
    R = {}
    # 1. sponsor-indicator logistic regression
    d = mm[mm.enrollment > 0].copy()
    g = d.groupby("skey")["linked_result"].agg(["sum", "size"])
    keep = g[(g["sum"] > 0) & (g["sum"] < g["size"])].index
    d = d[d.skey.isin(keep)]
    X = RUN.design(d).iloc[:, :3]
    dum = pd.get_dummies(d["skey"], drop_first=True).astype(float)
    Xf = sm.add_constant(pd.concat([X.reset_index(drop=True), dum.reset_index(drop=True)], axis=1))
    try:
        res = sm.Logit(d["linked_result"].values.astype(float), Xf.values).fit(disp=False, maxiter=200, method="newton")
        b, s = res.params[1], res.bse[1]
        R["s12_sponsor_indicator_logit"] = {"or": round(float(np.exp(b)), 6), "lo": round(float(np.exp(b - 1.959964 * s)), 6),
                                            "hi": round(float(np.exp(b + 1.959964 * s)), 6), "studies": int(len(d)),
                                            "sponsors": int(len(keep)), "converged": bool(res.mle_retvals.get("converged", False))}
    except Exception as e:
        R["s12_sponsor_indicator_logit"] = {"error": "%s: %s" % (type(e).__name__, str(e)[:200])}
    # 2. standardised prevalence
    ind = df.agency_class == "INDUSTRY"
    share09 = float(ind[df.year == 2009].mean())
    out = {}
    for y in sorted(df.year.unique()):
        gy = df[df.year == y]
        pi = float(gy.loc[gy.agency_class == "INDUSTRY", "restr"].mean()) if (gy.agency_class == "INDUSTRY").any() else float("nan")
        pn = float(gy.loc[gy.agency_class != "INDUSTRY", "restr"].mean()) if (gy.agency_class != "INDUSTRY").any() else float("nan")
        out[int(y)] = {"industry_share": round(float((gy.agency_class == "INDUSTRY").mean()), 6),
                       "standardised_to_2009_mix": round(share09 * pi + (1 - share09) * pn, 6)}
    R["standardised_prevalence"] = {"industry_share_2009": round(share09, 6), "by_year": out}
    # 3. timing diagnostic
    sk = mm.groupby(["skey", "ex"])["year"].agg(["mean", "size"]).unstack("ex")
    n1, n0 = sk[("size", True)].values, sk[("size", False)].values
    w = n1 * n0 / (n1 + n0)
    diff = sk[("mean", True)].values - sk[("mean", False)].values
    R["timing_year_gap_restricted_minus_not"] = round(float((w * diff).sum() / w.sum()), 6)
    # 4. negative-control outcome by sponsor x era
    m["era"] = m["year"].map(RUN.era)
    R["nc_background_by_sponsor_era"] = RUN.rd(m, "has_background", by=("skey", "era"), universe=m)
    R["s1_primary_by_sponsor_era_industry_split"] = {
        "industry": RUN.rd(m[m.agency_class == "INDUSTRY"], "linked_result", by=("skey", "era")),
        "non_industry": RUN.rd(m[m.agency_class != "INDUSTRY"], "linked_result", by=("skey", "era"))}
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(R, f, indent=1, sort_keys=True)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
