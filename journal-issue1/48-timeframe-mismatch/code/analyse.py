"""Step 2: main analysis, sensitivity analyses, strata, controls. usage: python code/analyse.py [--n-perm 200]
Reads data/{st,po,ro}.csv (code/extract.py), writes results/results.json and data/study_flags.csv (private, not shipped)."""
import argparse
import json
import math
import pathlib

import numpy as np
import pandas as pd

import common as C

ROOT = pathlib.Path(__file__).resolve().parents[1]
SEED = 48


def load(d):
    st = pd.read_csv(d / "st.csv", parse_dates=["start_date", "pcd", "first_submitted"], dtype={"nct_id": str})
    po = pd.read_csv(d / "po.csv", dtype={"nct_id": str, "time_frame": str})
    ro = pd.read_csv(d / "ro.csv", dtype={"nct_id": str, "time_frame": str})
    st["interval"] = (st["pcd"] - st["start_date"]).dt.days.astype(float)
    return st, po, ro


def parse_outcomes(df, **kw):
    """Parse every unique time-frame text once; returns df with columns cat, U."""
    uniq = df["time_frame"].drop_duplicates()
    m = {t: C.parse_time_frame(t, **kw) for t in uniq}
    out = df.copy()
    out["cat"] = out["time_frame"].map(lambda t: m[t][0])
    out["U"] = out["time_frame"].map(lambda t: m[t][1])
    return out


def study_agg(po_parsed, st_sub):
    """One row per study in st_sub with at least one parseable primary outcome: Umax, text of that outcome, first-listed U."""
    p = po_parsed[po_parsed["nct_id"].isin(st_sub["nct_id"])]
    pp = p[p["cat"] == "parseable"].copy()
    if pp.empty:
        return st_sub.iloc[0:0].assign(Umax=[], text=[], n_parseable=[], first_U=[], n_primary=[])
    pp = pp.sort_values(["nct_id", "U", "id"], ascending=[True, False, True])
    top = pp.groupby("nct_id", sort=False).first()[["U", "time_frame"]].rename(columns={"U": "Umax", "time_frame": "text"})
    npar = pp.groupby("nct_id").size().rename("n_parseable")
    nprim = p.groupby("nct_id").size().rename("n_primary")
    first = p.sort_values(["nct_id", "id"]).groupby("nct_id").first()["U"].rename("first_U")  # NaN if first-listed outcome unparseable
    a = top.join(npar).join(nprim).join(first)
    return st_sub.merge(a, left_on="nct_id", right_index=True, how="inner")


def rate(k, n):
    lo, hi = C.wilson(k, n)
    return {"n": int(n), "flagged": int(k), "prop": (k / n) if n else None, "lo": lo if n else None, "hi": hi if n else None}


def flag_rate(agg, tol=C.TOLERANCE_DAYS, col="Umax", interval="interval"):
    a = agg.dropna(subset=[col, interval])
    k = int((a[col] > a[interval] + tol).sum())
    return rate(k, len(a))


def outcome_rate(po_parsed, st_sub, tol=C.TOLERANCE_DAYS):
    p = po_parsed[(po_parsed["cat"] == "parseable") & po_parsed["nct_id"].isin(st_sub["nct_id"])]
    p = p.merge(st_sub[["nct_id", "interval"]], on="nct_id")
    return rate(int((p["U"] > p["interval"] + tol).sum()), len(p))


def year_band(y):
    if y < 2000:
        return "before 2000"
    lo = 2000 + 5 * ((y - 2000) // 5)
    return "%d-%d" % (lo, lo + 4)


def strata(agg, col, tol=C.TOLERANCE_DAYS):
    out = {}
    for key, g in agg.groupby(col, dropna=False):
        out[str(key)] = flag_rate(g, tol)
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-perm", type=int, default=200)
    ap.add_argument("--data-dir", default=str(ROOT / "data"))
    ap.add_argument("--out", default=str(ROOT / "results" / "results.json"))
    a = ap.parse_args()
    data_dir = pathlib.Path(a.data_dir)
    st, po, ro = load(data_dir)
    R = {"parser_version": C.PARSER_VERSION, "seed": SEED, "tolerance_days": C.TOLERANCE_DAYS}

    # ------------------------------------------------------------- funnel (protocol section 3)
    act = st[st["pcd_type"] == "ACTUAL"]
    R["funnel"] = {
        "actual_start_actual_pcd_not_withdrawn": int(len(act)),
        "start_after_pcd": int((act["interval"] < 0).sum()),
        "start_before_or_on_pcd": int((act["interval"] >= 0).sum()),
        "same_day": int((act["interval"] == 0).sum()),
    }
    E = act[act["interval"] >= 0].copy()
    E["start_band"] = E["start_date"].dt.year.map(year_band)
    po_base = parse_outcomes(po)
    E5 = E[E["nct_id"].isin(po["nct_id"])]
    R["funnel"]["eligible_with_primary_time_frame"] = int(len(E5))
    R["funnel"]["eligible_without_primary_time_frame"] = int(len(E) - len(E5))
    pe = po_base[po_base["nct_id"].isin(E["nct_id"])]
    R["outcome_rows"] = {"primary_rows_eligible": int(len(pe)), "by_category": {k: int(v) for k, v in pe["cat"].value_counts().items()}}
    agg = study_agg(po_base, E)
    R["funnel"]["denominator_studies_with_parseable"] = int(len(agg))
    R["funnel"]["studies_without_parseable"] = int(len(E5) - len(agg))
    R["interval_days"] = {"median": float(agg["interval"].median()), "q1": float(agg["interval"].quantile(.25)), "q3": float(agg["interval"].quantile(.75))}

    # ------------------------------------------------------------- primary estimand
    prim = flag_rate(agg)
    R["primary"] = prim
    agg["flag"] = agg["Umax"] > agg["interval"] + C.TOLERANCE_DAYS
    f = agg[agg["flag"]].copy()
    f["band"] = [C.ratio_band(u, i) for u, i in zip(f["Umax"], f["interval"])]
    R["bands"] = {b: int((f["band"] == b).sum()) for b in C.BANDS}
    R["flagged_summary"] = {"median_interval_days": float(f["interval"].median()), "median_upper_bound_days": float(f["Umax"].median()),
                            "share_interval_under_90": float((f["interval"] < 90).mean()), "share_same_day": float((f["interval"] == 0).mean())}
    R["unflagged_summary"] = {"share_interval_under_90": float((agg[~agg["flag"]]["interval"] < 90).mean())}
    R["outcome_level"] = outcome_rate(po_base, E)
    agg.assign(band=lambda d: [C.ratio_band(u, i) if fl else "" for u, i, fl in zip(d["Umax"], d["interval"], d["flag"])]).to_csv(
        data_dir / "study_flags.csv", index=False)

    # ------------------------------------------------------------- sensitivity analyses (protocol section 7)
    S = {}
    for tol in (0, 92, 183):
        S["tol_%d" % tol] = flag_rate(agg, tol)
    S["tol_31"] = prim
    S["first_listed_primary_only"] = flag_rate(agg, col="first_U")
    S["interval_over_90_days"] = flag_rate(agg[agg["interval"] > 90])
    for name, kw in (("parser_extended_unit_first", {"extended": True}), ("parser_strict_event_anchor", {"strict_event": True}),
                     ("units_month30_year365", {"month_days": 30.0, "year_days": 365.0}), ("units_month31_year365", {"month_days": 31.0, "year_days": 365.0})):
        pv = parse_outcomes(po, **kw)
        ag = study_agg(pv, E)
        S[name] = flag_rate(ag)
        S[name]["parseable_denominator"] = int(len(ag))
    # 7.3 estimated primary completion
    est = st[(st["pcd_type"] == "ESTIMATED") & (st["interval"] >= 0)]
    S["estimated_pcd"] = flag_rate(study_agg(po_base, est))
    # 7.4 registration timing
    late = E[E["first_submitted"] > E["pcd"]]
    early = E[E["first_submitted"] <= E["pcd"]]
    S["registered_after_pcd"] = flag_rate(study_agg(po_base, late))
    S["registered_on_or_before_pcd"] = flag_rate(study_agg(po_base, early))
    # 7.5 interval from AACT actual_duration (months, start to completion date)
    ad = agg.dropna(subset=["actual_duration_months"]).copy()
    ad["interval_ad"] = ad["actual_duration_months"] * C.MONTH_DAYS
    S["interval_from_actual_duration"] = flag_rate(ad, interval="interval_ad")
    diff = (ad["interval_ad"] - ad["interval"])
    S["interval_from_actual_duration"]["agreement"] = {
        "n": int(len(ad)), "within_31_days": int((diff.abs() <= 31).sum()),
        "actual_duration_longer_by_over_31": int((diff > 31).sum()), "actual_duration_shorter_by_over_31": int((diff < -31).sum())}
    # 7.6 time frames of results-posted outcomes among studies with results
    ro_p = parse_outcomes(ro)
    Er = E[E["results_reported"] == "t"]
    S["results_posted_time_frames"] = flag_rate(study_agg(ro_p, Er))
    S["design_outcomes_same_studies_with_results"] = flag_rate(study_agg(po_base, Er))
    R["sensitivity"] = S

    # ------------------------------------------------------------- strata (7.7, descriptive)
    ag2 = agg.copy()
    ag2["start_band"] = ag2["start_date"].dt.year.map(year_band)
    ag2["phase"] = ag2["phase"].fillna("(none)")
    R["strata"] = {"sponsor_class": strata(ag2, "sponsor_class"), "start_band": strata(ag2, "start_band"), "phase": strata(ag2, "phase"),
                   "results_reported": strata(ag2, "results_reported"), "masking": strata(ag2, "masking")}

    # ------------------------------------------------------------- controls
    rng = np.random.default_rng(SEED)
    # permutation reference: intervals shuffled among studies within 5-year start bands; keeps each study's time frame
    ag2 = ag2.reset_index(drop=True)
    U = ag2["Umax"].to_numpy()
    I = ag2["interval"].to_numpy()
    groups = [np.flatnonzero((ag2["start_band"] == b).to_numpy()) for b in ag2["start_band"].unique()]
    props = []
    for _ in range(a.n_perm):
        Ip = I.copy()
        for g in groups:
            Ip[g] = rng.permutation(I[g])
        props.append(float((U > Ip + C.TOLERANCE_DAYS).mean()))
    R["control_permutation"] = {"n_perm": a.n_perm, "mean": float(np.mean(props)), "min": float(np.min(props)), "max": float(np.max(props)),
                                "observed": prim["prop"]}
    # synthetic positive and negative controls pushed through parser and flag rule
    n_syn = min(20000, len(ag2))
    pick = rng.choice(len(ag2), size=n_syn, replace=False)
    pos_k = neg_k = neg_n = 0
    for j in pick:
        i = ag2.at[j, "interval"]
        pos_text = "%d months" % (math.ceil((i + 400) / C.MONTH_DAYS))
        cat, u = C.parse_time_frame(pos_text)
        pos_k += int(cat == "parseable" and C.is_flagged(u, i))
        if i >= 1:
            neg_n += 1
            cat, u = C.parse_time_frame("%d days" % int(i))
            neg_k += int(not (cat == "parseable" and C.is_flagged(u, i)))
    R["control_synthetic"] = {"positive_n": int(n_syn), "positive_flagged": int(pos_k), "negative_n": int(neg_n), "negative_not_flagged": int(neg_k)}
    out = pathlib.Path(a.out)
    out.write_text(json.dumps(R, indent=1, sort_keys=True), encoding="utf-8")
    print(json.dumps({k: R[k] for k in ("funnel", "primary", "outcome_rows", "bands", "control_permutation", "control_synthetic")}, indent=1))


if __name__ == "__main__":
    main()
