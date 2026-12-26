"""Study 93: summarise the simulation cells into results/summary.json. Usage: python code/analyse_sim.py <celldir> <out.json>
Pure pandas/scipy; every rule below is fixed in PROTOCOL.md section 7."""
import glob, io, json, math, sys
import numpy as np, pandas as pd
from scipy.stats import kendalltau

COMMON_K = (3, 6, 10)                      # cells where all seven methods exist
REG_PRIMARY = "REG_serious"
CONV = ("CONV_p01", "CONV_p03", "CONV_p10")
BIAS_LIM, COV_LO, COV_HI, FAIL_LIM = 0.05, 0.93, 0.97, 0.05


def load(celldir):
    fs = sorted(glob.glob(f"{celldir}/cell_*.csv"))
    if not fs:
        raise SystemExit("no cell files in " + celldir)
    return pd.concat([pd.read_csv(f) for f in fs], ignore_index=True)


def annotate(d):
    """Add failure rate, Monte Carlo errors and the three-way acceptability class (pass / fail / indeterminate)."""
    d = d.copy()
    d["fail"] = 1 - d.n_ok / d.reps
    d["mcse_bias"] = d.emp_sd / np.sqrt(d.n_ok.clip(lower=1))
    d["mcse_cover"] = np.sqrt(d.cover * (1 - d.cover) / d.n_ok.clip(lower=1))
    d["cover_all"] = (d.cover * d.n_ok / d.reps).fillna(0.0)          # failures counted as misses
    d["gap"] = (d.cover - 0.95).abs().fillna(0.95)       # no usable fit = maximal gap
    d["abs_bias"] = d.bias.abs()
    z = 1.96
    ok_b = (d.bias.abs() + z * d.mcse_bias) <= BIAS_LIM
    ok_c = ((d.cover - z * d.mcse_cover) >= COV_LO) & ((d.cover + z * d.mcse_cover) <= COV_HI)
    bad_b = (d.bias.abs() - z * d.mcse_bias) > BIAS_LIM
    bad_c = ((d.cover + z * d.mcse_cover) < COV_LO) | ((d.cover - z * d.mcse_cover) > COV_HI)
    bad_f = d.fail > FAIL_LIM
    cls = np.where(bad_b | bad_c | bad_f, "fail", np.where(ok_b & ok_c & (d.fail <= FAIL_LIM), "pass", "indeterminate"))
    cls = np.where(d.n_ok < 2, "fail", cls)
    d["cls"] = cls
    return d


def kt(a, b):
    """Kendall tau-b between two series aligned on index; nan if constant."""
    v = kendalltau(a, b)[0]
    return None if (v is None or math.isnan(v)) else float(v)


def group_means(d, scen_list, half, tau, col):
    s = d[(d.half == half) & d.scen.isin(scen_list) & d.k.isin(COMMON_K) & (d.tau == tau)]
    return s.groupby("method")[col].mean()


def main(celldir, out):
    d = annotate(load(celldir))
    A = d[d.half == "all"]
    res = {"n_cells": int(A.groupby(["scen", "k", "theta", "tau"]).ngroups), "scenarios": sorted(A.scen.unique().tolist())}
    # generated zero structure per scenario (cell-level, averaged over cells with k in COMMON_K)
    g = A[A.method == "peto"].drop_duplicates(["scen", "k", "theta", "tau"])
    res["gen_zero"] = g[g.k.isin(COMMON_K)].groupby("scen")[["gen_double_zero", "gen_single_zero"]].mean().round(4).to_dict("index")
    # generator check at the null (theta = 0, tau = 0): generated zero shares to compare with the registry values in calibration.json
    gn = g[(g.theta == 0) & (g.tau == 0) & g.k.isin(COMMON_K)]
    res["gen_zero_null"] = gn.groupby("scen")[["gen_double_zero", "gen_single_zero"]].mean().round(4).to_dict("index")
    # positive controls (PROTOCOL section 8): common-event scenario and fixed-effect-with-0.5 shrinkage
    ctl = A[(A.scen == "CTRL_common_p20")]
    t0 = ctl[(ctl.tau == 0) & ctl.k.isin((6, 10))]
    t5 = ctl[(ctl.tau == 0.5) & (ctl.k == 10)]
    fe_methods = ["peto", "mh", "iv05_FE_all", "cmel_fe"]
    res["control_common"] = {
        "tau0_all_methods_unbiased_and_covered": bool(((t0.bias.abs() <= BIAS_LIM) & t0.cover.between(COV_LO, COV_HI)).all()),
        "tau0_n_rows": int(len(t0)),
        "tau05_fixed_effect_methods_below_090": bool((t5[t5.method.isin(fe_methods)].cover < 0.90).all()),
        "tau05_n_rows": int(len(t5[t5.method.isin(fe_methods)]))}
    sh = A[(A.scen == "CONV_p01") & (A.k == 10) & (A.theta == 0.7) & (A.tau == 0)].set_index("method").bias
    res["control_shrinkage"] = {"iv05_FE_all_bias": float(sh["iv05_FE_all"]), "mh_bias": float(sh["mh"]), "iv05_FE_all_negative_and_below_mh": bool(sh["iv05_FE_all"] < 0 and sh["iv05_FE_all"] < sh["mh"])}
    # acceptability: share of cells (k in COMMON_K) in each class, per scenario, tau, method
    c = A[A.k.isin(COMMON_K)]
    res["class_share"] = {f"{s}|{t}|{m}": {k: float((x.cls == k).mean()) for k in ("pass", "fail", "indeterminate")}
                          for (s, t, m), x in c.groupby(["scen", "tau", "method"])}
    res["mean_fail"] = {f"{s}|{m}": float(x.fail.mean()) for (s, m), x in c.groupby(["scen", "method"])}
    res["mean_gap"] = {f"{s}|{t}|{m}": float(x.gap.mean()) for (s, t, m), x in c.groupby(["scen", "tau", "method"])}
    res["mean_abs_bias"] = {f"{s}|{t}|{m}": float(x.abs_bias.mean()) for (s, t, m), x in c.groupby(["scen", "tau", "method"])}
    # primary comparison: ranking of methods by mean coverage gap, registry-primary vs conventional grid (mean of three CONV scenarios)
    prim = {}
    for tau in (0.0, 0.5):
        reg = group_means(d, [REG_PRIMARY], "all", tau, "gap"); cv = group_means(d, CONV, "all", tau, "gap")
        row = {"kendall_reg_vs_conv": kt(reg.sort_index(), cv.sort_index()),
               "rank_reg": reg.rank(method="min").astype(int).to_dict(), "rank_conv": cv.rank(method="min").astype(int).to_dict()}
        # noise floor: split-half ranking agreement inside one scenario group (A vs B halves of the replicates)
        row["noise_floor_reg_AvsB"] = kt(group_means(d, [REG_PRIMARY], "A", tau, "gap").sort_index(), group_means(d, [REG_PRIMARY], "B", tau, "gap").sort_index())
        row["noise_floor_conv_AvsB"] = kt(group_means(d, CONV, "A", tau, "gap").sort_index(), group_means(d, CONV, "B", tau, "gap").sort_index())
        row["kendall_by_scenario"] = {s: kt(reg.sort_index(), group_means(d, [s], "all", tau, "gap").sort_index()) for s in res["scenarios"] if s != REG_PRIMARY}
        row["kendall_bias_reg_vs_conv"] = kt(group_means(d, [REG_PRIMARY], "all", tau, "abs_bias").sort_index(), group_means(d, CONV, "all", tau, "abs_bias").sort_index())
        prim[str(tau)] = row
    res["primary"] = prim
    fail_reg = c[c.scen == REG_PRIMARY].groupby("method").fail.mean(); fail_cv = c[c.scen.isin(CONV)].groupby("method").fail.mean()
    diff = (fail_reg - fail_cv)
    res["fail_diff_reg_minus_conv"] = diff.round(5).to_dict(); res["fail_reg"] = fail_reg.round(5).to_dict(); res["fail_conv"] = fail_cv.round(5).to_dict()
    res["max_abs_fail_diff"] = float(diff.abs().max())
    k0, k5 = prim["0.0"]["kendall_reg_vs_conv"], prim["0.5"]["kendall_reg_vs_conv"]
    stable = (k0 is not None and k5 is not None and k0 >= 0.9 and k5 >= 0.9 and res["max_abs_fail_diff"] < 0.02)
    res["rule_anchoring_does_not_change"] = bool(stable)
    # selected cell rows for the report (primary scenario, k=10, theta=0.7) and a coverage table for the common cells
    cols = ["scen", "k", "theta", "tau", "method", "reps", "n_ok", "fail", "bias", "mcse_bias", "cover", "mcse_cover", "cover_all", "rmse", "cls"]
    res["cells"] = json.loads(A[cols].round(5).to_json(orient="records"))
    json.dump(res, open(out, "w"), indent=1)
    print("cells", res["n_cells"], "rule_anchoring_does_not_change", res["rule_anchoring_does_not_change"], "kendall", k0, k5, "max fail diff", round(res["max_abs_fail_diff"], 4))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
