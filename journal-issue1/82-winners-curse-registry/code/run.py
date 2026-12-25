"""Stage 2: analyses.csv -> results/results.json (all estimands, sensitivity analyses, controls).
Usage: python code/run.py <analyses_csv> <flow_json> <out_json>
Definitions are those of PROTOCOL.md; seeds and bootstrap sizes are fixed there."""
import json, pathlib, platform, sys, time
import numpy as np
import pandas as pd
import scipy
from scipy.stats import norm
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common as C

SEED = 20261224
B_MAIN, B_OTHER, B_COLD, N_SIM = 1000, 500, 100, 200
KEYS = ("median_power", "exaggeration_just_sig", "typeS_given_sig", "share_power_lt_80")
NI_TYPES = {"NON_INFERIORITY", "EQUIVALENCE", "NON_INFERIORITY_OR_EQUIVALENCE", "NON_INFERIORITY_OR_EQUIVALENCE_LEGACY"}


def load(path):
    df = pd.read_csv(path, low_memory=False)
    if len(df) == 0:
        raise SystemExit("FAIL CLOSED: empty analyses file")
    for c in ("est", "lo", "hi", "p", "ci_pct", "aid"):
        df[c] = pd.to_numeric(df[c], errors="coerce")
    ratio = df.scale == "ratio"
    le, ll, lh = np.where(ratio, np.log(df.est.clip(lower=1e-300)), df.est), np.where(ratio, np.log(df.lo.clip(lower=1e-300)), df.lo), np.where(ratio, np.log(df.hi.clip(lower=1e-300)), df.hi)
    df["se"] = (lh - ll) / (2 * C.Z975)
    df["z"] = le / df.se
    df["asym"] = np.abs(le - (ll + lh) / 2) / (lh - ll)
    df = df[np.isfinite(df.z) & (df.se > 0)].copy()
    df["ni"] = df.nit.isin(NI_TYPES)
    df["one_sided"] = df.ci_sides.astype(str).str.upper().eq("ONE_SIDED")
    exact = df.p.notna() & (df.p > 0) & (df.p < 1) & (df.pmod.isna() | df.pmod.astype(str).isin(["", "="]))
    df["exact_p"] = exact
    df["pcalc"] = 2 * norm.sf(np.abs(df.z))
    df["sig_ci"] = df.pcalc < 0.05
    df["sig_rep"] = df.p < 0.05
    return df.sort_values("aid").reset_index(drop=True)


def describe(df):
    a = np.abs(df.z.values)
    return dict(n_analyses=int(len(df)), n_trials=int(df.nct_id.nunique()), obs_share_sig=float((a > C.Z975).mean()),
                median_abs_z=float(np.median(a)), share_abs_z_gt_10=float((a > 10).mean()), n_abs_z_gt_400=int((a > 400).sum()),
                abs_z_quantiles={str(q): float(np.quantile(a, q)) for q in (0.1, 0.25, 0.5, 0.75, 0.9, 0.95, 0.99)})


def fit_pop(df, z=None, weights=None, B=B_OTHER, seed=0, extras=False):
    if z is not None:
        df = df.assign(z=z)
    z = df.z.values
    if len(z) < 50:
        return dict(n_analyses=int(len(z)), n_trials=int(df.nct_id.nunique()), note="too few analyses to fit (<50)")
    cnt = C.counts_from(z, weights)
    w = C.fit_em(cnt)
    out = describe(df)
    out["weights"] = {str(s): round(float(x), 4) for s, x in zip(C.GRID, w)}
    out["loglik"] = C.loglik(cnt, w, C.GRID)
    out["estimates"] = C.mixture_summaries(w, C.GRID)
    out["gof"] = C.gof_table(z, w, C.GRID)
    ci, _ = C.cluster_bootstrap(z, df.nct_id.values, weights, B, seed)
    out["ci95"] = {k: list(v) for k, v in ci.items()}
    out["bootstrap_B"] = B
    if extras:
        wa = C.fit_em(cnt, C.GRID_ALT)
        out["alt_grid_25"] = C.mixture_summaries(wa, C.GRID_ALT)
        w3, s3, ll3 = C.fit_free_k(cnt, 3)
        out["free_3_component"] = dict(weights=[float(x) for x in w3], sds=[float(x) for x in s3], loglik=float(ll3),
                                       estimates=C.mixture_summaries(w3, s3))
    return out


def simulations(n, w_fit, seed):
    rng = np.random.default_rng(seed)
    atoms = np.zeros(len(C.MU)); atoms[np.argmin(np.abs(C.MU))] = 0.4
    for m in (-2.8, 2.8):
        atoms[np.argmin(np.abs(C.MU - m))] += 0.3
    lap = np.exp(-np.abs(C.MU) / 1.5)
    scen = {"null_world": np.where(np.abs(C.MU) < 1e-9, 1.0, 0.0), "fitted_world": C.prior_mass(w_fit, C.GRID),
            "two_point": atoms, "heavy_tailed_laplace": lap / lap.sum()}
    res = {}
    for name, mass in scen.items():
        mass = mass / mass.sum()
        truth = C.summaries(mass)
        ests = {k: [] for k in truth}
        for _ in range(N_SIM):
            sig = rng.choice(C.MU, size=n, p=mass)
            z = sig + rng.normal(size=n)
            e = C.mixture_summaries(C.fit_em(C.counts_from(z)), C.GRID)
            for k in ests:
                ests[k].append(e[k])
        row = {}
        for k, v in ests.items():
            v = np.array(v); v = v[np.isfinite(v)]
            row[k] = dict(truth=float(truth[k]) if np.isfinite(truth[k]) else None, mean_estimate=float(v.mean()) if len(v) else None,
                          mc_se=float(v.std(ddof=1) / np.sqrt(len(v))) if len(v) > 1 else None, n_finite=int(len(v)))
        res[name] = row
    return dict(n_per_replicate=int(n), replicates=N_SIM, scenarios=res)


def main(csv, flow, out):
    t0 = time.time()
    df = load(csv)
    R = dict(protocol_seed=SEED, versions=dict(python=platform.python_version(), numpy=np.__version__, scipy=scipy.__version__, pandas=pd.__version__),
             flow=json.load(open(flow, encoding="utf-8")), grid=[float(g) for g in C.GRID])
    prim = df[(df.outcome_type.str.upper() == "PRIMARY")]
    ratio_p = prim[(prim.scale == "ratio")]
    P = ratio_p[~ratio_p.ni & ~ratio_p.one_sided].copy()
    R["population_counts"] = dict(ratio_primary_usable=len(ratio_p), ratio_primary_ni_flagged=int(ratio_p.ni.sum()),
                                  ratio_primary_one_sided=int(ratio_p.one_sided.sum()), ratio_primary_analysed=len(P),
                                  ratio_primary_analysed_trials=int(P.nct_id.nunique()), nit_values_in_P=P.nit.fillna("MISSING").value_counts().to_dict())
    # consistency (CI vs reported p), kill-test definition on P
    d = P[P.exact_p]
    nb = (d.pcalc < 0.04) | (d.pcalc > 0.06)
    lr = np.abs(np.log10(d.p / d.pcalc))
    R["consistency"] = dict(n=int(len(d)), sigclass_disagree=float((d.sig_rep != d.sig_ci).mean()),
                            sigclass_disagree_nonborderline=float((d.sig_rep != d.sig_ci)[nb].mean()),
                            p_factor_gt3=float((lr > np.log10(3)).mean()), p_factor_gt10=float((lr > 1).mean()),
                            asym_gt_0_1=float((P.asym > 0.1).mean()))
    pops = {}
    pops["P_primary"] = fit_pop(P, B=B_MAIN, seed=SEED, extras=True); print("P done", time.time() - t0, flush=True)
    first = P.sort_values("aid").drop_duplicates("nct_id", keep="first")
    pops["S1_one_per_trial_first"] = fit_pop(first, B=B_OTHER, seed=SEED + 1)
    rnd = P.sample(frac=1, random_state=SEED).drop_duplicates("nct_id", keep="first")
    pops["S2_one_per_trial_random"] = fit_pop(rnd, B=B_OTHER, seed=SEED + 2)
    cnt_tr = P.groupby("nct_id").aid.transform("count")
    pops["S3_trial_weighted"] = fit_pop(P, weights=(1.0 / cnt_tr).values, B=B_OTHER, seed=SEED + 3)
    K = ratio_p
    pops["S4_kill_test_replica_incl_NI"] = fit_pop(K, B=B_OTHER, seed=SEED + 4)
    pops["S5_strict_superiority_label"] = fit_pop(P[P.nit == "SUPERIORITY"], B=B_OTHER, seed=SEED + 5)
    keep = ~(P.exact_p & (P.sig_rep != P.sig_ci))
    pops["S6_drop_p_inconsistent"] = fit_pop(P[keep], B=B_OTHER, seed=SEED + 6)
    E = P[P.exact_p]
    pops["S7a_exact_p_subset_CI_z"] = fit_pop(E, B=B_OTHER, seed=SEED + 7)
    zp = norm.isf(E.p.values / 2)
    pops["S7b_exact_p_subset_p_z"] = fit_pop(E, z=zp, B=B_OTHER, seed=SEED + 8)
    pops["S8_symmetric_CI_only"] = fit_pop(P[P.asym <= 0.1], B=B_OTHER, seed=SEED + 9)
    pt = P.param_type.str.lower()
    pops["S9a_hazard_ratio"] = fit_pop(P[pt.str.contains("hazard ratio")], B=B_OTHER, seed=SEED + 10)
    pops["S9b_odds_ratio"] = fit_pop(P[pt.str.contains("odds ratio")], B=B_OTHER, seed=SEED + 11)
    pops["S9c_risk_or_rate_ratio"] = fit_pop(P[pt.str.contains("risk ratio|relative risk|rate ratio")], B=B_OTHER, seed=SEED + 12)
    print("sens done", time.time() - t0, flush=True)
    ind = P.lead_class.eq("INDUSTRY")
    pops["G1_industry_lead"] = fit_pop(P[ind], B=B_OTHER, seed=SEED + 13)
    pops["G2_non_industry_lead"] = fit_pop(P[~ind & P.lead_class.notna()], B=B_OTHER, seed=SEED + 14)
    ph = P.phase.fillna("MISSING")
    for i, (nm, m) in enumerate((("G3_phase3", ph.isin(["PHASE3", "PHASE2/PHASE3"])), ("G4_phase2", ph.isin(["PHASE2", "PHASE1/PHASE2"])),
                                 ("G5_phase4", ph.eq("PHASE4")), ("G6_phase_na_early_missing", ~ph.isin(["PHASE3", "PHASE2/PHASE3", "PHASE2", "PHASE1/PHASE2", "PHASE4"])))):
        pops[nm] = fit_pop(P[m], B=B_OTHER, seed=SEED + 15 + i)
    sec = df[(df.outcome_type.str.upper() == "SECONDARY") & (df.scale == "ratio") & ~df.ni & ~df.one_sided]
    pops["X1_secondary_outcomes_ratio"] = fit_pop(sec, B=B_OTHER, seed=SEED + 20)
    Dp = prim[(prim.scale == "diff") & ~prim.ni & ~prim.one_sided & (prim.asym <= 0.1)]
    pops["D1_difference_scale_primary"] = fit_pop(Dp, B=B_MAIN, seed=SEED + 21)
    print("pops done", time.time() - t0, flush=True)
    R["populations"] = pops
    # bootstrap check: cold-start EM on every replicate (warm start could understate spread)
    ci_c, _ = _cold_bootstrap(P, B_COLD, SEED + 30)
    R["bootstrap_cold_check"] = dict(B=B_COLD, ci95={k: list(v) for k, v in ci_c.items()})
    R["simulation_controls"] = simulations(len(P), C.fit_em(C.counts_from(P.z.values)), SEED + 40)
    R["elapsed_seconds"] = round(time.time() - t0, 1)
    json.dump(R, open(out, "w", encoding="utf-8"), indent=1)
    print("written", out)


def _cold_bootstrap(P, B, seed):
    z = P.z.values; _, tix = np.unique(P.nct_id.values, return_inverse=True); T = tix.max() + 1
    bi = C.bin_index(np.abs(z)); rng = np.random.default_rng(seed); dr = {k: [] for k in KEYS}
    for _ in range(B):
        m = np.bincount(rng.integers(0, T, T), minlength=T)
        s = C.mixture_summaries(C.fit_em(np.bincount(bi, weights=m[tix], minlength=len(C.CENTERS))), C.GRID)
        for k in KEYS:
            dr[k].append(s[k])
    return {k: (float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))) for k, v in dr.items()}, dr


if __name__ == "__main__":
    main(*sys.argv[1:4])
