"""Post hoc additions, written after the main results were seen (not in PROTOCOL.md):
(1) cold-start bootstrap (B=100) for the exact-p subset fits S7a/S7b, because the warm-start intervals were degenerate there;
(2) analyses per trial and the fit by number of analyses per trial (1, 2-3, 4 or more), to explain why the one-per-trial fits are higher.
Usage: python code/posthoc.py <analyses_csv> <out_json>"""
import json, pathlib, sys
import numpy as np
from scipy.stats import norm
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common as C
import run as RUN

SEED = 20261224 + 100


def cold(df, z, B, seed):
    _, tix = np.unique(df.nct_id.values, return_inverse=True); T = tix.max() + 1
    bi = C.bin_index(np.abs(z)); rng = np.random.default_rng(seed); dr = {k: [] for k in RUN.KEYS}
    for _ in range(B):
        m = np.bincount(rng.integers(0, T, T), minlength=T)
        s = C.mixture_summaries(C.fit_em(np.bincount(bi, weights=m[tix], minlength=len(C.CENTERS))), C.GRID)
        for k in RUN.KEYS:
            dr[k].append(s[k])
    return {k: [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))] for k, v in dr.items()}


def point(z):
    return C.mixture_summaries(C.fit_em(C.counts_from(z)), C.GRID)


def main(csv, out):
    df = RUN.load(csv)
    P = df[(df.outcome_type == "PRIMARY") & (df.scale == "ratio") & ~df.ni & ~df.one_sided]
    E = P[P.exact_p]
    R = {}
    zp = norm.isf(E.p.values / 2)
    R["S7a_cold"] = dict(n=int(len(E)), estimates=point(E.z.values), ci95_cold=cold(E, E.z.values, 100, SEED))
    R["S7b_cold"] = dict(n=int(len(E)), estimates=point(zp), ci95_cold=cold(E, zp, 100, SEED + 1))
    R["share_exact_p_among_P"] = float(len(E) / len(P))
    R["obs_share_sig_exact_p"] = float((np.abs(E.z) > C.Z975).mean())
    R["obs_share_sig_not_exact_p"] = float((np.abs(P[~P.exact_p].z) > C.Z975).mean())
    cnt = P.groupby("nct_id").aid.transform("count")
    pt = P.groupby("nct_id").aid.count()
    R["analyses_per_trial"] = dict(median=float(pt.median()), mean=float(pt.mean()), max=int(pt.max()),
                                   share_trials_with_1=float((pt == 1).mean()), share_analyses_from_trials_with_4plus=float((cnt >= 4).mean()))
    for nm, m in (("n1", cnt == 1), ("n2_3", cnt.between(2, 3)), ("n4plus", cnt >= 4)):
        sub = P[m]
        R["by_analyses_per_trial_" + nm] = dict(n_analyses=int(len(sub)), n_trials=int(sub.nct_id.nunique()),
                                                obs_share_sig=float((np.abs(sub.z) > C.Z975).mean()), estimates=point(sub.z.values),
                                                ci95_cold=cold(sub, sub.z.values, 100, SEED + 2))
    json.dump(R, open(out, "w", encoding="utf-8"), indent=1)
    print("written", out)


if __name__ == "__main__":
    main(*sys.argv[1:3])
