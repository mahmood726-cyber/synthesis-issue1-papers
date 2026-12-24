"""Study 78, POST HOC (22 Dec 2026): normality / skew sensitivity of the continuous-measure null. No frozen file is changed.
 (1) Observed gross count (p < TAIL_ALPHA) by coefficient of variation (pooled SD / |weighted mean|): measures with CV < 0.5 are unlikely to be strongly skewed.
 (2) Welch t-test p recomputed from the same reported numbers (gross count by Welch).
 (3) Skewed null: each measure redrawn REPS times from its own null with RAW samples from a gamma distribution matched to the
     common mean and pooled SD (shape 1/CV^2; skewness 2*CV; assumes a non-negative variable), n <= NCAP per arm; arms with n > NCAP use the
     normal-theory sampling distribution (skew effect is small there). Means and SDs rounded to the written decimals. p = pooled t from rounded numbers.
     Simulated gross count compared with the observed.
Usage: python code/posthoc3.py [--reps 40]  -> results/posthoc3.json"""
import argparse, json, pathlib, sys
import numpy as np
from scipy import stats

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import analyse as A  # noqa: E402
import common as C  # noqa: E402

ap = argparse.ArgumentParser()
ap.add_argument("--reps", type=int, default=40)
ap.add_argument("--ncap", type=int, default=300)
a = ap.parse_args()

rows = [r for r in A.load_rows(ROOT / "data" / "measures_main.jsonl") if r["split"] == "main" and r["alloc"] == "RANDOMIZED"]
rows = A.compute(rows)
T = len(rows)
p_obs = np.array([r["stats"]["p"] for r in rows])
E_plug = np.array([r["stats"]["e"][C.TAIL_ALPHA] for r in rows])
m1 = np.array([r["m"][0] for r in rows]); m2 = np.array([r["m"][1] for r in rows])
s1 = np.array([r["sd"][0] for r in rows]); s2 = np.array([r["sd"][1] for r in rows])
n1 = np.array([r["n"][0] for r in rows], float); n2 = np.array([r["n"][1] for r in rows], float)
f_m1 = 10.0 ** np.array([r["dm"][0] for r in rows], float); f_m2 = 10.0 ** np.array([r["dm"][1] for r in rows], float)
f_s1 = 10.0 ** np.array([r["dsd"][0] for r in rows], float); f_s2 = 10.0 ** np.array([r["dsd"][1] for r in rows], float)
sp = np.sqrt(((n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2) / (n1 + n2 - 2.0))
mu = (n1 * m1 + n2 * m2) / (n1 + n2)
cv = sp / np.maximum(np.abs(mu), 1e-12)
gross = p_obs < C.TAIL_ALPHA

# (2) Welch
se_w = np.sqrt(s1 ** 2 / n1 + s2 ** 2 / n2)
t_w = (m1 - m2) / se_w
df_w = (s1 ** 2 / n1 + s2 ** 2 / n2) ** 2 / ((s1 ** 2 / n1) ** 2 / (n1 - 1) + (s2 ** 2 / n2) ** 2 / (n2 - 1))
p_w = 2 * stats.t.sf(np.abs(t_w), df_w)
gross_w = p_w < C.TAIL_ALPHA

BINS = [("CV < 0.5", cv < 0.5), ("CV 0.5 to < 1", (cv >= 0.5) & (cv < 1)), ("CV >= 1", cv >= 1)]

# (3) skewed null
rng = np.random.default_rng(78_23)
sim_cnt = np.zeros(T)
for i in range(T):
    R = a.reps
    k = 1.0 / max(cv[i], 1e-6) ** 2
    th = max(cv[i], 1e-6) ** 2 * abs(mu[i])
    sgn = 1.0 if mu[i] >= 0 else -1.0
    out = []
    for n, f_m, f_s in ((n1[i], f_m1[i], f_s1[i]), (n2[i], f_m2[i], f_s2[i])):
        if n <= a.ncap:
            x = rng.gamma(k, th, size=(R, int(n)))
            xm = x.mean(axis=1); xs = x.std(axis=1, ddof=1)
        else:
            xm = abs(mu[i]) + sp[i] / np.sqrt(n) * rng.standard_normal(R)
            xs = sp[i] * np.sqrt(rng.chisquare(n - 1, R) / (n - 1))
        out.append((sgn * np.round(sgn * xm * f_m) / f_m if False else np.round(sgn * xm * f_m) / f_m, np.maximum(np.round(xs * f_s) / f_s, 1.0 / f_s)))
    (ma, sa), (mb, sb) = out
    _, _, pr, _ = C.pooled_t(ma, mb, sa, sb, n1[i], n2[i])
    sim_cnt[i] = (pr < C.TAIL_ALPHA).sum()

res = {"note": "POST HOC (22 Dec 2026). Skew/normality sensitivity. Gamma null assumes a non-negative variable with the pooled CV; it is an upper bound on skewness for variables with a floor at zero.",
       "measures": T, "reps": a.reps, "n_cap_raw_simulation": a.ncap, "strata": {}}
for name, msk in [("all", np.ones(T, bool))] + BINS:
    O = int(gross[msk].sum()); Ow = int(gross_w[msk].sum()); Ep = float(E_plug[msk].sum()); Es = float(sim_cnt[msk].sum() / a.reps)
    q = sim_cnt[msk] / a.reps
    res["strata"][name] = {"measures": int(msk.sum()), "gross_observed_pooled_t": O, "gross_observed_welch": Ow,
                           "gross_expected_frozen_normal": Ep, "gross_expected_gamma_null_simulated": Es,
                           "mc_se_gamma": float(np.sqrt((q * (1 - q) / a.reps).sum())),
                           "excess_per_1000_vs_gamma": (O - Es) / int(msk.sum()) * 1000}
res["welch_vs_pooled_both_gross"] = int((gross & gross_w).sum())
(ROOT / "results" / "posthoc3.json").write_text(json.dumps(res, indent=1, sort_keys=True) + "\n", encoding="utf-8")
print(json.dumps(res, indent=1))
