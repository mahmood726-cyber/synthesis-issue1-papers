"""Kill test for study 82: winner's curse / signal-to-noise of CT.gov primary analyses.

Usage:  python -I kill_test.py <aact_zip> <scratch_dir> <out_json>
Reads outcome_analyses.txt and outcomes.txt (id, nct_id, outcome_type) from the AACT
flat-file zip. No Cochrane data. Fails closed on missing columns / zero rows.
"""
import sys, json, zipfile, os
import numpy as np
import duckdb
from scipy.stats import norm

zip_path, scratch, out_json = sys.argv[1], sys.argv[2], sys.argv[3]
os.makedirs(scratch, exist_ok=True)
Z975 = 1.959963984540054
res = {}

need = {'outcome_analyses.txt': ['id', 'nct_id', 'outcome_id', 'param_type', 'param_value',
                                 'p_value_modifier', 'p_value', 'ci_n_sides', 'ci_percent',
                                 'ci_lower_limit', 'ci_upper_limit', 'non_inferiority_type'],
        'outcomes.txt': ['id', 'nct_id', 'outcome_type']}
z = zipfile.ZipFile(zip_path)
for name, cols in need.items():
    z.extract(name, scratch)
    p = os.path.join(scratch, name).replace('\\', '/')
    hdr = open(p, encoding='utf-8', errors='replace').readline().rstrip('\n').split('|')
    missing = [c for c in cols if c not in hdr]
    if missing:
        raise SystemExit(f'FAIL CLOSED: {name} missing columns {missing}')
    print(name, 'columns verified')

con = duckdb.connect()
def rd(name, cols):
    p = os.path.join(scratch, name).replace('\\', '/')
    sel = ', '.join(cols)
    return (f"(select {sel} from read_csv('{p}', delim='|', quote='\"', escape='\"', header=true, "
            f"all_varchar=true, ignore_errors=true, strict_mode=false))")
oa_cols = need['outcome_analyses.txt']
oc_cols = need['outcomes.txt']
con.execute(f"create table oa as select * from {rd('outcome_analyses.txt', oa_cols)}")
con.execute(f"create table oc as select * from {rd('outcomes.txt', oc_cols)}")
res['rows_outcome_analyses'] = con.execute('select count(*) from oa').fetchone()[0]
res['rows_outcomes'] = con.execute('select count(*) from oc').fetchone()[0]
res['outcome_type_values'] = dict(con.execute('select outcome_type,count(*) from oc group by 1 order by 2 desc').fetchall())
res['param_type_top25'] = con.execute(
    "select param_type,count(*) from oa group by 1 order by 2 desc limit 25").fetchall()
if res['rows_outcome_analyses'] == 0 or res['rows_outcomes'] == 0:
    raise SystemExit('FAIL CLOSED: zero rows')

con.execute("""create table j as
 select oa.id::bigint aid, oa.nct_id, oa.outcome_id, oa.param_type, try_cast(oa.param_value as double) est,
        oa.p_value_modifier pm, try_cast(oa.p_value as double) p, oa.ci_n_sides, try_cast(oa.ci_percent as double) ci_pct,
        try_cast(oa.ci_lower_limit as double) lo, try_cast(oa.ci_upper_limit as double) hi,
        oa.non_inferiority_type nit, oc.outcome_type
 from oa left join oc on oa.outcome_id = oc.id""")
res['rows_joined'] = con.execute('select count(*) from j').fetchone()[0]
res['joined_without_outcome_match'] = con.execute('select count(*) from j where outcome_type is null').fetchone()[0]
res['joined_outcome_type'] = dict(con.execute('select outcome_type,count(*) from j group by 1 order by 2 desc').fetchall())

# ratio scale: param types
ratio_sql = "(lower(param_type) like '%hazard ratio%' or lower(param_type) like '%odds ratio%' or lower(param_type) like '%risk ratio%' or lower(param_type) like '%relative risk%' or lower(param_type) like '%rate ratio%')"
con.execute(f"""create table r as select *, ln(est) l_est, ln(lo) l_lo, ln(hi) l_hi from j
  where {ratio_sql} and est>0 and lo>0 and hi>lo and ci_pct=95 and upper(outcome_type)='PRIMARY'""")
res['ratio_primary_95ci_analyses'] = con.execute('select count(*) from r').fetchone()[0]
res['ratio_primary_95ci_trials'] = con.execute('select count(distinct nct_id) from r').fetchone()[0]
res['ratio_param_types_used'] = con.execute('select param_type,count(*) from r group by 1 order by 2 desc').fetchall()

import pandas as pd
df = con.execute('select * from r order by aid').df()
df['se'] = (df.l_hi - df.l_lo) / (2 * Z975)
df['z'] = df.l_est / df.se
df['asym'] = np.abs(df.l_est - (df.l_lo + df.l_hi) / 2) / (df.l_hi - df.l_lo)   # 0 for symmetric log CI
df = df[np.isfinite(df.z) & (df.se > 0)].copy()
res['ratio_primary_usable'] = int(len(df))
res['ratio_primary_asym_gt_0.1'] = float((df.asym > 0.1).mean())

# consistency CI vs reported p
d = df[df.p.notna() & ((df.pm.isna()) | (df.pm == '') | (df.pm == '='))].copy()
d['pcalc'] = 2 * norm.sf(np.abs(d.z))
sig_rep, sig_ci = d.p < 0.05, d.pcalc < 0.05
res['consistency_n'] = int(len(d))
res['consistency_sigclass_disagree'] = float((sig_rep != sig_ci).mean())
# disagreement excluding borderline rounding zone (pcalc in 0.04-0.06)
nb = (d.pcalc < 0.04) | (d.pcalc > 0.06)
res['consistency_sigclass_disagree_nonborderline'] = float((sig_rep != sig_ci)[nb].mean())
ok = (d.p > 0) & (d.pcalc > 0)
lr = np.abs(np.log10(d.p[ok] / d.pcalc[ok]))
res['consistency_p_factor_gt3_share'] = float((lr > np.log10(3)).mean())
res['consistency_p_factor_gt10_share'] = float((lr > 1).mean())

# --- deconvolution: z = mu + N(0,1), mu ~ sum w_k N(0, s_k^2) (van Zwet-style zero-mean normal mixture)
GRID = np.array([0.1, 0.5, 1, 1.5, 2, 3, 4, 6, 8, 12, 16, 24, 40])
def fit(zv, iters=3000):
    zv = np.asarray(zv)
    sd = np.sqrt(1 + GRID ** 2)
    L = norm.pdf(zv[:, None], 0, sd[None, :]) / 1.0
    L = np.maximum(L, 1e-300)
    w = np.ones(len(GRID)) / len(GRID)
    for _ in range(iters):
        P = L * w
        P /= P.sum(1, keepdims=True)
        w2 = P.mean(0)
        if np.abs(w2 - w).max() < 1e-9:
            w = w2; break
        w = w2
    return w, float(np.log((L * w).sum(1)).sum())

def mu_quantities(w):
    """Power, Type S, Type M under prior; mu grid integration."""
    mu = np.linspace(-80, 80, 32001)
    dm = mu[1] - mu[0]
    prior = sum(wk * norm.pdf(mu, 0, s) for wk, s in zip(w, GRID))
    psig = norm.sf(Z975 - mu) + norm.cdf(-Z975 - mu)         # P(|z|>1.96 | mu)
    power = psig
    P_sig = (prior * psig).sum() * dm
    # sign error: significant with sign opposite to mu
    wrong = np.where(mu > 0, norm.cdf(-Z975 - mu), norm.sf(Z975 - mu))
    typeS = (prior * wrong).sum() * dm / P_sig
    # exaggeration: E[|z| | sig] / E[|mu| | sig]  (E|z| given sig, mu = truncated normal means)
    # E[|z| 1{|z|>c} | mu] = integral; compute by quadrature over z
    zz = np.linspace(-120, 120, 48001)
    dz = zz[1] - zz[0]
    # use mixture marginal of z directly
    pz = sum(wk * norm.pdf(zz, 0, np.sqrt(1 + s ** 2)) for wk, s in zip(w, GRID))
    sigz = np.abs(zz) > Z975
    num = (np.abs(zz) * pz * sigz).sum() * dz
    den = (pz * sigz).sum() * dz
    Ez = num / den
    Emu = (prior * np.abs(mu) * psig).sum() * dm / P_sig
    # median power: quantile of power under prior
    order = np.argsort(power)
    cw = np.cumsum((prior * dm)[order]); cw /= cw[-1]
    med_power = float(power[order][np.searchsorted(cw, 0.5)])
    # share of prior mass with power<0.5 and <0.8
    pw = lambda t: float((prior * dm)[power < t].sum() / (prior * dm).sum())
    return dict(median_power=med_power, share_power_lt_50=pw(0.5), share_power_lt_80=pw(0.8),
                share_significant=float(P_sig), typeS_given_sig=float(typeS),
                exaggeration_ratio=float(Ez / Emu), E_abs_z_sig=float(Ez), E_abs_mu_sig=float(Emu))

def shrink(w, zval):
    sd2 = 1 + GRID ** 2
    lik = norm.pdf(zval, 0, np.sqrt(sd2)) * w
    post = lik / lik.sum()
    return float((post * GRID ** 2 / sd2).sum())  # E[mu|z]/z

def gof(zv, w, nb=12):
    a = np.abs(zv)
    edges = np.array([0, 0.5, 1, 1.5, 1.96, 2.5, 3, 4, 5, 7, 10, 20, 1e9])
    cdf = lambda x: sum(wk * (2 * norm.cdf(x / np.sqrt(1 + s ** 2)) - 1) for wk, s in zip(w, GRID)) if np.isfinite(x) and x < 1e8 else 1.0
    cdfs = np.array([cdf(e) for e in edges])
    exp = np.diff(cdfs) * len(a)
    obs = np.histogram(a, bins=edges)[0]
    m = exp > 5
    chi2 = float(((obs[m] - exp[m]) ** 2 / exp[m]).sum())
    from scipy.stats import chi2 as C
    dof = int(m.sum() - 1 - (len(GRID) - 1))  # rough: weights are free params
    return dict(edges=edges[:-1].tolist(), obs=obs.tolist(), exp=[round(float(x), 1) for x in exp],
                chi2=chi2, bins_used=int(m.sum()),
                note='GOF vs fitted mixture; with n this large expect tiny p; see max rel deviation',
                max_rel_dev=float(np.max(np.abs(obs[m] - exp[m]) / exp[m])),
                max_abs_pct_of_n=float(np.max(np.abs(obs - exp)) / len(a)))

def run(zv, label):
    zv = np.asarray(zv)
    w, ll = fit(zv)
    out = {'label': label, 'n': int(len(zv)),
           'obs_share_sig': float((np.abs(zv) > Z975).mean()),
           'obs_median_abs_z': float(np.median(np.abs(zv))),
           'weights': {str(s): round(float(x), 4) for s, x in zip(GRID, w)},
           'loglik': ll}
    out.update(mu_quantities(w))
    out['shrink_factor_at_z2'] = shrink(w, 2.0)
    out['shrink_factor_at_z3'] = shrink(w, 3.0)
    out['gof'] = gof(zv, w)
    return out

# pre-specified kill test: first 5000 primary ratio analyses in file order (by analyses id)
res['KILL_first5000'] = run(df.z.values[:5000], 'first 5000 ratio primary (id order)')
# full set, all analyses
res['FULL_ratio_primary'] = run(df.z.values, 'all ratio primary 95% CI analyses')
# one analysis per trial (first by id) to remove clustering
one = df.sort_values('aid').groupby('nct_id', as_index=False).first()
res['ONE_PER_TRIAL'] = run(one.z.values, 'first primary ratio analysis per trial')
# superiority only
sup = df[df.nit.fillna('').str.upper() == 'SUPERIORITY']
res['SUPERIORITY_only'] = run(sup.z.values, 'superiority only')
# exclude |z|>10 (very large-sample / likely artefact) sensitivity
res['FULL_absz_le_10'] = run(df.z.values[np.abs(df.z.values) <= 10], '|z|<=10 truncated (NOT valid deconvolution; sensitivity only)')
res['abs_z_quantiles_full'] = {str(q): float(np.quantile(np.abs(df.z.values), q)) for q in [.1, .25, .5, .75, .9, .95, .99]}

# secondary: what share of primary analyses overall has any usable 95% CI + estimate, for coverage disclosure
res['primary_analyses_total'] = con.execute("select count(*) from j where upper(outcome_type)='PRIMARY'").fetchone()[0]
res['primary_analyses_with_est_ci95'] = con.execute(
    "select count(*) from j where upper(outcome_type)='PRIMARY' and est is not null and lo is not null and hi is not null and ci_pct=95").fetchone()[0]
res['primary_analyses_with_numeric_p'] = con.execute(
    "select count(*) from j where upper(outcome_type)='PRIMARY' and p is not null").fetchone()[0]

json.dump(res, open(out_json, 'w', encoding='utf-8'), indent=1, default=str)
print(json.dumps(res, indent=1, default=str)[:12000])
