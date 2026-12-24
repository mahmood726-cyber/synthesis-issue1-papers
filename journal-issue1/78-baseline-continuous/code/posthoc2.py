"""Study 78, POST HOC analyses added on 22 Dec 2026 (after the main results were known; labelled post hoc in the manuscript).
No frozen file (PROTOCOL.md, common.py, analyse.py, build.py, run.py) is changed; this script only imports them.

 (1) Rounding-stratified calibration of the null with SD rounding. Main stratum (randomised), measures from data/measures_main.jsonl.
     Each measure is replaced, REPS times, by a draw from its own null: common true mean (n-weighted reported mean), common true SD
     (pooled reported SD), sample means ~ Normal, sample SDs ~ sigma*sqrt(chi2/(n-1)); then means are rounded to the written
     decimals AND SDs are rounded to the written decimals, and the pooled-variance t-test p is computed from the ROUNDED numbers.
     Output per rounding stratum: observed gross count, plug-in expected count (the frozen exact null, which does not model SD
     rounding), and the simulated expected count with SD rounding (mean over REPS, Monte Carlo SE).
 (2) Cluster-robust test of the industry v non-industry difference in the gross excess rate, clustering by trial and by lead
     sponsor name, plus a cluster permutation test.
Usage: python code/posthoc2.py [--tables DIR_with_sponsors.txt] [--reps 1000]   -> results/posthoc2.json
"""
import argparse
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import analyse as A  # noqa: E402
import common as C  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--tables", default=None, help="folder with sponsors.txt (AACT) for sponsor-name clustering; optional")
ap.add_argument("--reps", type=int, default=1000)
ap.add_argument("--perms", type=int, default=20000)
a = ap.parse_args()

rows = [r for r in A.load_rows(ROOT / "data" / "measures_main.jsonl") if r["split"] == "main" and r["alloc"] == "RANDOMIZED"]
rows = A.compute(rows)
T = len(rows)
p_obs = np.array([r["stats"]["p"] for r in rows])
E_plug = np.array([r["stats"]["e"][C.TAIL_ALPHA] for r in rows])
rr = np.array([r["stats"]["round_ratio"] for r in rows])
m1 = np.array([r["m"][0] for r in rows]); m2 = np.array([r["m"][1] for r in rows])
s1 = np.array([r["sd"][0] for r in rows]); s2 = np.array([r["sd"][1] for r in rows])
n1 = np.array([r["n"][0] for r in rows], float); n2 = np.array([r["n"][1] for r in rows], float)
dm1 = np.array([r["dm"][0] for r in rows], float); dm2 = np.array([r["dm"][1] for r in rows], float)
ds1 = np.array([r["dsd"][0] for r in rows], float); ds2 = np.array([r["dsd"][1] for r in rows], float)
sd_units = np.minimum(s1 * 10.0 ** ds1, s2 * 10.0 ** ds2)      # smaller SD expressed in units of its own last decimal (>= 10 by rule)
sp = np.sqrt(((n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2) / (n1 + n2 - 2.0))
mu = (n1 * m1 + n2 * m2) / (n1 + n2)
f_m1, f_m2, f_s1, f_s2 = 10.0 ** dm1, 10.0 ** dm2, 10.0 ** ds1, 10.0 ** ds2

STRATA = {
    "all": np.ones(T, bool),
    "rounding_insensitive (round_ratio <= 0.1)": rr <= A.ROUND_SENSITIVE,
    "rounding_sensitive (round_ratio > 0.1)": rr > A.ROUND_SENSITIVE,
    "round_ratio 0.1-0.25": (rr > 0.1) & (rr <= 0.25),
    "round_ratio 0.25-0.5": rr > 0.25,
    "smaller SD < 30 units of its last decimal": sd_units < 30,
    "smaller SD >= 30 units": sd_units >= 30,
    "rounding_sensitive AND smaller SD < 30 units": (rr > A.ROUND_SENSITIVE) & (sd_units < 30),
    "rounding_sensitive AND smaller SD >= 30 units": (rr > A.ROUND_SENSITIVE) & (sd_units >= 30),
}

rng = np.random.default_rng(78_22)
sim_count = np.zeros(T)           # per-measure count of simulated gross events over all reps (SD rounding on)
sim_count_nosd = np.zeros(T)      # same, but SDs NOT rounded (isolates the SD-rounding contribution)
per_rep_all = []
per_rep_sens = []
CH = 50
done = 0
while done < a.reps:
    R = min(CH, a.reps - done)
    sh = (R, T)
    z1 = rng.standard_normal(sh); z2 = rng.standard_normal(sh)
    x1 = mu + sp / np.sqrt(n1) * z1
    x2 = mu + sp / np.sqrt(n2) * z2
    c1 = sp * np.sqrt(rng.chisquare(n1 - 1, size=sh) / (n1 - 1))
    c2 = sp * np.sqrt(rng.chisquare(n2 - 1, size=sh) / (n2 - 1))
    mr1 = np.round(x1 * f_m1) / f_m1; mr2 = np.round(x2 * f_m2) / f_m2
    sr1 = np.maximum(np.round(c1 * f_s1) / f_s1, 1.0 / f_s1); sr2 = np.maximum(np.round(c2 * f_s2) / f_s2, 1.0 / f_s2)
    _, _, p_r, _ = C.pooled_t(mr1, mr2, sr1, sr2, n1, n2)
    _, _, p_n, _ = C.pooled_t(mr1, mr2, c1, c2, n1, n2)
    g = p_r < C.TAIL_ALPHA
    sim_count += g.sum(axis=0)
    sim_count_nosd += (p_n < C.TAIL_ALPHA).sum(axis=0)
    per_rep_all.append(g.sum(axis=1))
    per_rep_sens.append(g[:, rr > A.ROUND_SENSITIVE].sum(axis=1))
    done += R

per_rep_all = np.concatenate(per_rep_all); per_rep_sens = np.concatenate(per_rep_sens)
reps = a.reps
res = {"note": "POST HOC (after the main results were known). Null simulated per measure with SD rounding; the frozen exact null does not model SD rounding.",
       "reps": reps, "measures": T, "strata": {}}
for name, msk in STRATA.items():
    O = int((p_obs[msk] < C.TAIL_ALPHA).sum())
    Ep = float(E_plug[msk].sum())
    Es = float(sim_count[msk].sum() / reps)
    En = float(sim_count_nosd[msk].sum() / reps)
    # Monte Carlo SE of the simulated mean: per-measure Bernoulli counts over reps, treated as independent
    q = sim_count[msk] / reps
    mc_se = float(np.sqrt((q * (1 - q) / reps).sum()))
    lo = float(__import__("scipy.stats", fromlist=["chi2"]).chi2.ppf(0.025, 2 * O) / 2) if O > 0 else 0.0
    hi = float(__import__("scipy.stats", fromlist=["chi2"]).chi2.ppf(0.975, 2 * (O + 1)) / 2)
    res["strata"][name] = {"measures": int(msk.sum()), "gross_observed": O, "gross_expected_plug_in_exact": Ep,
                           "gross_expected_simulated_with_SD_rounding": Es, "gross_expected_simulated_SD_unrounded": En,
                           "mc_se_of_simulated_expected": mc_se,
                           "ratio_observed_to_sim_expected": (O / Es if Es > 0 else None),
                           "observed_poisson_95ci_lo_hi": [lo, hi],
                           "excess_per_1000_vs_sim": (O - Es) / int(msk.sum()) * 1000,
                           "excess_per_1000_vs_plug_in": (O - Ep) / int(msk.sum()) * 1000}
res["simulated_gross_count_all_per_rep_mean_sd"] = [float(per_rep_all.mean()), float(per_rep_all.std(ddof=1))]
res["simulated_gross_count_rounding_sensitive_per_rep_mean_sd"] = [float(per_rep_sens.mean()), float(per_rep_sens.std(ddof=1))]
O_sens = int((p_obs[rr > A.ROUND_SENSITIVE] < C.TAIL_ALPHA).sum())
res["simulated_P_count_rounding_sensitive_ge_observed"] = float((per_rep_sens >= O_sens).mean())
res["observed_rounding_sensitive"] = O_sens

# ------------------------------------------------------------------ (2) sponsor difference, cluster-robust
nct = np.array([r["nct"] for r in rows])
ind = np.array([r["sponsor"] == "INDUSTRY" for r in rows])
gross = (p_obs < C.TAIL_ALPHA).astype(float)
E_g = E_plug


def group_stats(mask, cluster):
    ids, inv = np.unique(cluster[mask], return_inverse=True)
    t = np.bincount(inv).astype(float)
    o = np.bincount(inv, weights=gross[mask]); e = np.bincount(inv, weights=E_g[mask])
    Tm = t.sum()
    d = (o.sum() - e.sum()) / Tm
    resid = (o - e) - d * t
    var = (resid ** 2).sum() / Tm ** 2 * (len(ids) / max(len(ids) - 1, 1))
    return d, var, len(ids), int(o.sum()), float(e.sum()), int(Tm)


def contrast(cluster, label):
    di, vi, ki, oi, ei, ti = group_stats(ind, cluster)
    dn, vn, kn, on, en, tn = group_stats(~ind, cluster)
    diff = dn - di
    se = float(np.sqrt(vi + vn))
    z = diff / se if se > 0 else float("nan")
    from scipy.stats import norm, t as tdist
    kdf = max(min(ki, kn) - 1, 1)
    return {"cluster": label, "clusters_industry": ki, "clusters_non_industry": kn,
            "industry": {"O": oi, "E": ei, "T": ti, "excess_per_1000": di * 1000, "cluster_se_per_1000": float(np.sqrt(vi) * 1000)},
            "non_industry": {"O": on, "E": en, "T": tn, "excess_per_1000": dn * 1000, "cluster_se_per_1000": float(np.sqrt(vn) * 1000)},
            "difference_non_industry_minus_industry_per_1000": diff * 1000,
            "cluster_robust_se_per_1000": se * 1000, "z": float(z), "p_normal": float(2 * norm.sf(abs(z))),
            "p_t_conservative_df_min_clusters_minus_1": float(2 * tdist.sf(abs(z), kdf)),
            "ci95_normal_per_1000": [float((diff - 1.959964 * se) * 1000), float((diff + 1.959964 * se) * 1000)]}


def perm_p(cluster, label, B=a.perms, seed=7822):
    ids, inv = np.unique(cluster, return_inverse=True)
    k = len(ids)
    ind_c = np.bincount(inv, weights=ind.astype(float)) > 0.5      # cluster-level label (industry if the cluster's lead is industry)
    # a cluster with mixed labels (cannot happen for sponsor-name clusters; can for none for trials) keeps the majority label
    t = np.bincount(inv).astype(float); o = np.bincount(inv, weights=gross); e = np.bincount(inv, weights=E_g)

    def stat(lab):
        Ti, Tn = t[lab].sum(), t[~lab].sum()
        if Ti == 0 or Tn == 0:
            return 0.0
        return (o[~lab].sum() - e[~lab].sum()) / Tn - (o[lab].sum() - e[lab].sum()) / Ti
    s0 = stat(ind_c)
    g = np.random.default_rng(seed)
    cnt = 0
    for _ in range(B):
        if abs(stat(g.permutation(ind_c))) >= abs(s0) - 1e-15:
            cnt += 1
    return {"cluster": label, "observed_difference_per_1000": s0 * 1000, "permutations": B, "p_two_sided": (cnt + 1) / (B + 1)}


out2 = {"note": "POST HOC. Gross tail = p < 1e-4; E = frozen exact null expected count (plug-in). Difference = non-industry minus industry excess rate.",
        "by_trial": contrast(nct, "trial"), "permutation_by_trial": perm_p(nct, "trial")}
if a.tables:
    import duckdb
    con = duckdb.connect()
    sp_path = (pathlib.Path(a.tables) / "sponsors.txt").as_posix()
    q = con.execute("select nct_id, name, agency_class from read_csv('%s',delim='|',quote='\"',escape='\"',all_varchar=true,ignore_errors=true,null_padding=true) "
                    "where lead_or_collaborator='lead'" % sp_path).fetchall()
    lead = {}
    for n, nm, cl in q:
        lead.setdefault(n, (nm or "", cl or ""))
    sp_name = np.array([lead.get(n, ("(unknown)", ""))[0] or "(unknown)" for n in nct])
    out2["sponsor_name_coverage"] = float(np.mean([n in lead for n in nct]))
    out2["by_lead_sponsor_name"] = contrast(sp_name, "lead sponsor name")
    out2["permutation_by_lead_sponsor_name"] = perm_p(sp_name, "lead sponsor name")
res["industry_vs_non_industry"] = out2

# Concentration of the non-industry gross excess: share of gross measures in the single largest trial
tr = {}
for n, g_ in zip(nct, gross):
    tr[n] = tr.get(n, 0) + g_
res["gross_measures_per_trial_top5"] = sorted([int(v) for v in tr.values() if v > 0], reverse=True)[:5]
(ROOT / "results" / "posthoc2.json").write_text(json.dumps(res, indent=1, sort_keys=True, default=float) + "\n", encoding="utf-8")
print(json.dumps({k: v for k, v in res.items() if k != "strata"}, indent=1, default=float)[:4000])
for k, v in res["strata"].items():
    print(k, v["measures"], "O", v["gross_observed"], "plug", round(v["gross_expected_plug_in_exact"], 2), "simSD", round(v["gross_expected_simulated_with_SD_rounding"], 2),
          "simNoSD", round(v["gross_expected_simulated_SD_unrounded"], 2), "+-", round(v["mc_se_of_simulated_expected"], 2))
