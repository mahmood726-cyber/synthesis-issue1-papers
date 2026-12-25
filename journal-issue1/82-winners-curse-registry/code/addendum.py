"""Post hoc addendum (25 December 2026), written after the independent review of the main run. NOT part of the frozen files.
Adds, without changing any frozen result:
 F2  a second, independent estimator: direct (unbinned) maximum likelihood of the same zero-mean normal-mixture model by L-BFGS,
     with exact (closed-form or root-found) read-outs instead of the 0.05 signal grid; compared with the frozen estimator;
 F3  sensitivity to extreme z (truncated likelihood, |z| <= 10), to rounding of the registry limits (Monte Carlo), degenerate-interval counts;
 F4  one-analysis-per-outcome sensitivity and a description of trials with four or more analyses;
 F5  share of analyses flagged as adjusted / stratified by parameter type or free-text method fields, and a sensitivity without them;
 F6  exact read-out of median power for every population in Tables 2 and 3 (the frozen grid resolves it only to about 0.02);
 n4  the filter arithmetic of the difference-scale population D1.
Usage: python code/addendum.py <analyses_csv> <aact_zip> <scratch_dir> <out_json>
Open registry data only. Fails closed on missing columns, empty inputs or unmatched rows."""
import json, os, pathlib, sys, zipfile
import numpy as np
import pandas as pd
from scipy.optimize import minimize, brentq
from scipy.integrate import quad
from scipy.special import logsumexp
from scipy.stats import norm

sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common as C
import run as RUN

Z = C.Z975
SEED = 20261225
SDS = np.asarray(C.GRID, float)


# ------------------------------------------------------------------ independent estimator
def fit_direct(absz, sds=SDS, weights=None, trunc=None):
    """ML weights of a zero-mean normal mixture for signal, observed |z| = |signal + N(0,1)|, unbinned.
    trunc=c fits the likelihood of |z| conditional on |z| <= c (the signal distribution is still the untruncated one)."""
    a = np.abs(np.asarray(absz, float))
    wt = np.ones(len(a)) if weights is None else np.asarray(weights, float)
    if trunc is not None:
        keep = a <= trunc
        a, wt = a[keep], wt[keep]
    if len(a) == 0 or wt.sum() <= 0:
        raise ValueError("empty fit")
    sig = np.sqrt(1.0 + sds ** 2)
    logd = norm.logpdf(a[:, None], 0, sig[None, :]) + np.log(2.0)          # density of |z| under each component
    if trunc is not None:
        logd = logd - np.log(2 * norm.cdf(trunc / sig) - 1)[None, :]
    n = wt.sum()

    def nll(p):
        lw = p - logsumexp(p)
        lt = logd + lw[None, :]
        tot = logsumexp(lt, axis=1)
        r = np.exp(lt - tot[:, None])
        w = np.exp(lw)
        return -float((wt * tot).sum() / n), -((wt[:, None] * (r - w[None, :])).sum(0)) / n

    p0 = np.zeros(len(sds))
    res = minimize(nll, p0, jac=True, method="L-BFGS-B", options=dict(maxiter=20000, maxfun=40000, ftol=1e-14, gtol=1e-10))
    w = np.exp(res.x - logsumexp(res.x))
    return w, float(-res.fun * n), bool(res.success)


def power_abs(m):
    return norm.sf(Z - m) + norm.cdf(-Z - m)


def readouts(w, sds=SDS):
    """Exact read-outs for the mixture prior N(0, s_k^2) with weights w. No signal grid."""
    w = np.asarray(w, float) / np.sum(w)
    absmass = lambda m: float((w * (2 * norm.cdf(m / sds) - 1)).sum())       # P(|signal| <= m)
    m_med = brentq(lambda m: absmass(m) - 0.5, 0.0, 2000.0, xtol=1e-12)
    m80 = brentq(lambda m: power_abs(m) - 0.8, 0.0, 20.0)
    p_sig = float((w * 2 * norm.sf(Z / np.sqrt(1 + sds ** 2))).sum())
    wrong = 0.0
    for wk, s in zip(w, sds):
        wrong += wk * 2 * quad(lambda t: norm.pdf(t) * norm.cdf(-Z - s * t), 0, 12.0, limit=200)[0]   # m = s t
    post = w * norm.pdf(Z, 0, np.sqrt(1 + sds ** 2))
    mk = Z * sds ** 2 / (1 + sds ** 2)
    sk = sds / np.sqrt(1 + sds ** 2)
    fold = sk * np.sqrt(2 / np.pi) * np.exp(-mk ** 2 / (2 * sk ** 2)) + mk * (1 - 2 * norm.cdf(-mk / sk))
    emu = float((post * fold).sum() / post.sum())
    return dict(median_power=float(power_abs(m_med)), share_power_lt_80=absmass(m80), share_significant=p_sig,
                typeS_given_sig=float(wrong / p_sig), exaggeration_just_sig=float(Z / emu))


def fit_read(z, weights=None, trunc=None):
    w, ll, ok = fit_direct(np.abs(z), SDS, weights, trunc)
    out = readouts(w)
    out["converged"] = ok
    return out


def frozen_read(z, weights=None):
    return C.mixture_summaries(C.fit_em(C.counts_from(z, weights)), C.GRID)


# ------------------------------------------------------------------ data helpers
def extract_extra(zip_path, scratch):
    import duckdb
    os.makedirs(scratch, exist_ok=True)
    name = "outcome_analyses.txt"
    zf = zipfile.ZipFile(zip_path)
    zf.extract(name, scratch)
    p = os.path.join(scratch, name).replace("\\", "/")
    hdr = open(os.path.join(scratch, name), encoding="utf-8", errors="replace").readline().rstrip("\n").split("|")
    cols = ["id", "outcome_id", "method", "method_description", "estimate_description", "other_analysis_description", "groups_description"]
    miss = [c for c in cols if c not in hdr]
    if miss:
        raise SystemExit("FAIL CLOSED: outcome_analyses.txt missing columns %s" % miss)
    con = duckdb.connect()
    df = con.execute("select %s from read_csv('%s', delim='|', quote='\"', escape='\"', header=true, all_varchar=true, ignore_errors=true, strict_mode=false)"
                     % (", ".join(cols), p)).df()
    if len(df) == 0:
        raise SystemExit("FAIL CLOSED: empty outcome_analyses")
    df["aid"] = pd.to_numeric(df["id"], errors="coerce")
    return df.drop(columns=["id"])


def decimals(s):
    s = s.astype(str)
    return s.str.extract(r"\.(\d+)")[0].fillna("").str.len().astype(int)


def z_of(est, lo, hi):
    le, ll, lh = np.log(est), np.log(lo), np.log(hi)
    se = (lh - ll) / (2 * Z)
    return le / se


def rounding_sensitivity(P, raw, nrep=20, seed=SEED):
    """P: population frame with aid, est, lo, hi; raw: strings of the same columns. Registry values are rounded to d decimals;
    perturb each value uniformly within half a unit of its last digit and refit."""
    r = raw.set_index("aid").loc[P.aid.values]
    d = {c: decimals(r[c]).values for c in ("est", "lo", "hi")}
    h = {c: 0.5 * 10.0 ** (-d[c]) for c in d}
    est, lo, hi = P.est.values, P.lo.values, P.hi.values
    # worst-case corners: can the significance class flip, and does |z| move by more than 10 percent
    zs = []
    for se_ in (-1, 1):
        for sl in (-1, 1):
            for sh in (-1, 1):
                e2, l2, h2 = est + se_ * h["est"], lo + sl * h["lo"], hi + sh * h["hi"]
                bad = (e2 <= 0) | (l2 <= 0) | (h2 <= l2)
                with np.errstate(all="ignore"):
                    zz = np.where(bad, np.nan, z_of(np.where(bad, 1, e2), np.where(bad, 0.5, l2), np.where(bad, 2, h2)))
                zs.append(zz)
    zs = np.abs(np.vstack(zs))
    z0 = np.abs(P.z.values)
    zmin, zmax = np.nanmin(zs, 0), np.nanmax(zs, 0)
    ok = np.isfinite(zmin) & np.isfinite(zmax)
    out = dict(n=int(len(P)), n_corner_undefined=int((~ok).sum()),
               share_class_could_flip=float(((zmin < Z) & (zmax > Z) & ok).mean()),
               share_abs_z_moves_gt_10pct=float((((np.abs(zmax - z0) > 0.1 * z0) | (np.abs(zmin - z0) > 0.1 * z0)) & ok).mean()),
               share_lo_two_or_fewer_decimals=float((d["lo"] <= 2).mean()),
               median_decimals_limit=float(np.median(d["lo"])))
    rng = np.random.default_rng(seed)
    res = {k: [] for k in ("median_power", "exaggeration_just_sig", "typeS_given_sig")}
    for _ in range(nrep):
        e2 = est + rng.uniform(-1, 1, len(est)) * h["est"]
        l2 = lo + rng.uniform(-1, 1, len(est)) * h["lo"]
        h2 = hi + rng.uniform(-1, 1, len(est)) * h["hi"]
        good = (e2 > 0) & (l2 > 0) & (h2 > l2)
        z2 = np.where(good, z_of(np.where(good, e2, 1), np.where(good, l2, 0.5), np.where(good, h2, 2)), z_of(est, lo, hi))
        e = fit_read(z2)
        for k in res:
            res[k].append(e[k])
    out["perturbation_reps"] = nrep
    out["perturbed_range"] = {k: [float(min(v)), float(max(v))] for k, v in res.items()}
    return out


def main(csv, zip_path, scratch, out):
    df = RUN.load(csv)
    raw = pd.read_csv(csv, dtype={"est": str, "lo": str, "hi": str}, usecols=["aid", "est", "lo", "hi"], low_memory=False)
    raw["aid"] = pd.to_numeric(raw["aid"])
    prim = df[df.outcome_type.str.upper() == "PRIMARY"]
    ratio_p = prim[prim.scale == "ratio"]
    P = ratio_p[~ratio_p.ni & ~ratio_p.one_sided].copy()
    ex = extract_extra(zip_path, scratch)
    P = P.merge(ex, on="aid", how="left", validate="one_to_one")
    if P.outcome_id.isna().any():
        raise SystemExit("FAIL CLOSED: analyses without outcome_id after merge")
    R = {"note": "post hoc addendum, written after the independent review; frozen files and results unchanged", "seed": SEED}

    # ---- F2 independent estimator vs frozen estimator
    K = ratio_p
    cmp = {}
    for nm, d_ in (("P_primary", P), ("S4_kill_test_replica_incl_NI", K)):
        a = fit_read(d_.z.values)
        b = frozen_read(d_.z.values)
        w_ind, ll_ind, _ = fit_direct(np.abs(d_.z.values))
        w_frz = C.fit_em(C.counts_from(d_.z.values))
        sig_ = np.sqrt(1.0 + SDS ** 2)
        ll_frz = float(np.log((2 * norm.pdf(np.abs(d_.z.values)[:, None], 0, sig_[None, :]) * w_frz).sum(1)).sum())
        cmp[nm] = dict(independent=a, frozen=b, unbinned_loglik_independent=float(ll_ind), unbinned_loglik_frozen_weights=ll_frz, abs_diff={k: abs(a[k] - b[k]) for k in ("median_power", "exaggeration_just_sig", "typeS_given_sig", "share_power_lt_80")})
    R["F2_compare"] = cmp
    # known-truth replicates: both estimators on identical simulated data
    rng = np.random.default_rng(SEED)
    wf = C.fit_em(C.counts_from(P.z.values))
    worlds = {"fitted_world": C.prior_mass(wf, C.GRID)}
    atoms = np.zeros(len(C.MU)); atoms[np.argmin(np.abs(C.MU))] = 0.4
    for m in (-2.8, 2.8):
        atoms[np.argmin(np.abs(C.MU - m))] += 0.3
    worlds["two_point"] = atoms
    sim = {}
    for nm, mass in worlds.items():
        mass = mass / mass.sum(); tr = C.summaries(mass); rows = []
        for _ in range(20):
            z = rng.choice(C.MU, size=len(P), p=mass) + rng.normal(size=len(P))
            rows.append((fit_read(z), frozen_read(z)))
        sim[nm] = dict(replicates=20, truth_grid=dict(median_power=tr["median_power"], exaggeration_just_sig=tr["exaggeration_just_sig"]),
                       mean_independent=dict(median_power=float(np.mean([a["median_power"] for a, _ in rows])), exaggeration_just_sig=float(np.mean([a["exaggeration_just_sig"] for a, _ in rows]))),
                       mean_frozen=dict(median_power=float(np.mean([b["median_power"] for _, b in rows])), exaggeration_just_sig=float(np.mean([b["exaggeration_just_sig"] for _, b in rows]))),
                       max_abs_diff_median_power=float(max(abs(a["median_power"] - b["median_power"]) for a, b in rows)),
                       max_abs_diff_exaggeration=float(max(abs(a["exaggeration_just_sig"] - b["exaggeration_just_sig"]) for a, b in rows)))
    R["F2_simulated_replicates"] = sim

    # ---- F6 exact read-out for all Table 2 and 3 populations
    first = P.sort_values("aid").drop_duplicates("nct_id", keep="first")
    rnd = P.sample(frac=1, random_state=RUN.SEED).drop_duplicates("nct_id", keep="first")
    cnt_tr = P.groupby("nct_id").aid.transform("count")
    E = P[P.exact_p]
    pt = P.param_type.str.lower()
    ind = P.lead_class.eq("INDUSTRY"); ph = P.phase.fillna("MISSING")
    sec = df[(df.outcome_type.str.upper() == "SECONDARY") & (df.scale == "ratio") & ~df.ni & ~df.one_sided]
    Dall = prim[prim.scale == "diff"]
    Dp = Dall[~Dall.ni & ~Dall.one_sided & (Dall.asym <= 0.1)]
    pops = {
        "P_primary": (P.z.values, None), "S1_one_per_trial_first": (first.z.values, None), "S2_one_per_trial_random": (rnd.z.values, None),
        "S3_trial_weighted": (P.z.values, (1.0 / cnt_tr).values), "S4_kill_test_replica_incl_NI": (K.z.values, None),
        "S5_strict_superiority_label": (P[P.nit == "SUPERIORITY"].z.values, None),
        "S6_drop_p_inconsistent": (P[~(P.exact_p & (P.sig_rep != P.sig_ci))].z.values, None),
        "S7a_exact_p_subset_CI_z": (E.z.values, None), "S7b_exact_p_subset_p_z": (norm.isf(E.p.values / 2), None),
        "S8_symmetric_CI_only": (P[P.asym <= 0.1].z.values, None),
        "S9a_hazard_ratio": (P[pt.str.contains("hazard ratio")].z.values, None), "S9b_odds_ratio": (P[pt.str.contains("odds ratio")].z.values, None),
        "S9c_risk_or_rate_ratio": (P[pt.str.contains("risk ratio|relative risk|rate ratio")].z.values, None),
        "G1_industry_lead": (P[ind].z.values, None), "G2_non_industry_lead": (P[~ind & P.lead_class.notna()].z.values, None),
        "G3_phase3": (P[ph.isin(["PHASE3", "PHASE2/PHASE3"])].z.values, None), "G4_phase2": (P[ph.isin(["PHASE2", "PHASE1/PHASE2"])].z.values, None),
        "G5_phase4": (P[ph.eq("PHASE4")].z.values, None),
        "G6_phase_na_early_missing": (P[~ph.isin(["PHASE3", "PHASE2/PHASE3", "PHASE2", "PHASE1/PHASE2", "PHASE4"])].z.values, None),
        "X1_secondary_outcomes_ratio": (sec.z.values, None), "D1_difference_scale_primary": (Dp.z.values, None)}
    R["F6_exact_readout"] = {k: fit_read(z, w) for k, (z, w) in pops.items()}

    # ---- F3 extreme z, rounding, degenerate intervals
    a = np.abs(P.z.values)
    R["F3_extreme_z"] = dict(
        n_abs_z_gt_10=int((a > 10).sum()), share_abs_z_gt_10=float((a > 10).mean()), n_abs_z_gt_400_in_D1=int((np.abs(Dp.z.values) > 400).sum()),
        share_abs_z_gt_10_in_D1=float((np.abs(Dp.z.values) > 10).mean()),
        truncated_at_10_P=fit_read(P.z.values, trunc=10.0), truncated_at_10_D1=fit_read(Dp.z.values, trunc=10.0),
        truncated_at_5_P=fit_read(P.z.values, trunc=5.0))
    R["F3_degenerate_intervals"] = dict(
        n_P=int(len(P)), est_equals_lower_or_upper=int(((P.est == P.lo) | (P.est == P.hi)).sum()),
        zero_width_interval=int((P.hi == P.lo).sum()), nonpositive_limit_or_estimate=int(((P.est <= 0) | (P.lo <= 0)).sum()),
        z_exactly_zero=int((P.z == 0).sum()),
        n_param_type_log_scale=int(pt.str.contains(r"\blog\b|\bln\b|log-|logarithm").sum()),
        n_param_type_one_minus=int(pt.str.contains(r"^\s*1\s*-|one minus|1 minus").sum()))
    bad = pt.str.contains(r"\blog\b|\bln\b|log-|logarithm") | pt.str.contains(r"^\s*1\s*-|one minus|1 minus")
    R["F3_param_type_exclusion"] = dict(n_excluded=int(bad.sum()), estimates=fit_read(P[~bad].z.values))
    R["F3_rounding"] = rounding_sensitivity(P, raw)

    # ---- F4 one row per outcome; trials with four or more analyses
    per_out = P.groupby("outcome_id").aid.transform("count")
    one_out = P.sort_values("aid").drop_duplicates("outcome_id", keep="first")
    R["F4_one_per_outcome"] = dict(n_outcomes=int(P.outcome_id.nunique()), n_analyses=int(len(one_out)), n_trials=int(one_out.nct_id.nunique()),
                                   share_analyses_in_outcomes_with_2plus=float((per_out >= 2).mean()),
                                   max_analyses_per_outcome=int(per_out.max()), obs_share_sig=float((np.abs(one_out.z) > Z).mean()),
                                   estimates=fit_read(one_out.z.values))
    cnt = P.groupby("nct_id").aid.transform("count")
    big = P[cnt >= 4]
    top = big.param_type.str.lower().str.replace(r"\s+", " ", regex=True).value_counts()
    outs_per_trial = big.groupby("nct_id").outcome_id.nunique()
    R["F4_trials_4plus"] = dict(
        n_trials=int(big.nct_id.nunique()), n_analyses=int(len(big)), n_outcomes=int(big.outcome_id.nunique()),
        median_outcomes_per_trial=float(outs_per_trial.median()), share_trials_one_outcome=float((outs_per_trial == 1).mean()),
        share_analyses_in_outcomes_with_2plus=float((big.groupby("outcome_id").aid.transform("count") >= 2).mean()),
        share_industry=float(big.lead_class.eq("INDUSTRY").mean()), share_phase3=float(big.phase.isin(["PHASE3", "PHASE2/PHASE3"]).mean()),
        share_hazard_ratio=float(big.param_type.str.lower().str.contains("hazard ratio").mean()),
        share_odds_ratio=float(big.param_type.str.lower().str.contains("odds ratio").mean()),
        top_param_types=[[k, int(v)] for k, v in top.head(5).items()],
        share_text_mentions_subgroup=float(pd.concat([big.groups_description, big.other_analysis_description, big.estimate_description, big.method_description], axis=1)
                                            .fillna("").agg(" ".join, axis=1).str.lower().str.contains("subgroup").mean()),
        note="analysis titles are not in the extract; text fields searched: groups_description, other_analysis_description, estimate_description, method_description")

    # ---- F5 adjusted / stratified share
    pat = r"adjust|stratif|covariate|ancova|multivariate|multivariable|regression|cox|mixed model|generalized estimating|gee"
    pat_strict = r"adjust|stratif|covariate"
    txt = pd.concat([P.param_type, P.method, P.method_description, P.estimate_description], axis=1).fillna("").agg(" | ".join, axis=1).str.lower()
    by_pt = P.param_type.str.lower().str.contains(pat_strict)
    by_any = txt.str.contains(pat_strict)
    reg = txt.str.contains(r"regression|cox|mixed model|generalized estimating|gee|logistic|ancova")
    R["F5_adjusted_share"] = dict(
        n_P=int(len(P)), share_param_type_adjusted_or_stratified=float(by_pt.mean()),
        share_any_field_adjusted_or_stratified_or_covariate=float(by_any.mean()),
        share_method_is_model_based=float(reg.mean()),
        share_method_field_empty=float(P.method.fillna("").str.strip().eq("").mean()),
        estimates_without_flagged=fit_read(P[~by_any].z.values), n_without_flagged=int((~by_any).sum()),
        note="keyword match on parameter type, method, method_description and estimate_description; a lower bound, since adjustment is often not stated")

    # ---- n4 D1 filter arithmetic
    R["n4_D1_filters"] = dict(diff_primary_all=int(len(Dall)), minus_ni=int(Dall.ni.sum()), minus_one_sided=int((~Dall.ni & Dall.one_sided).sum()),
                              minus_asymmetric=int((~Dall.ni & ~Dall.one_sided & (Dall.asym > 0.1)).sum()), kept=int(len(Dp)))
    R["n4_D1_filters"]["check_sum"] = int(R["n4_D1_filters"]["kept"] + R["n4_D1_filters"]["minus_ni"] + R["n4_D1_filters"]["minus_one_sided"] + R["n4_D1_filters"]["minus_asymmetric"])
    json.dump(R, open(out, "w", encoding="utf-8"), indent=1)
    print("written", out)


if __name__ == "__main__":
    main(*sys.argv[1:5])
