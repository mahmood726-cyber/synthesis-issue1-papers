"""Second set of post hoc analyses (added at the 22-23 December 2026 review). Not in the protocol; no extraction rule is changed.
Reads only data/rows.json (no raw pages). Writes results/posthoc2.json and results/figure1.png / figure1.svg.

1. Trial-cluster bootstrap: trials (NCT ids) are resampled with replacement across all rows at once, so a trial that
   appears in several rows moves together. 95% percentile intervals for P10, P90, and for the median ratio P90/P10.
2. Size-weighted P10 and P90 (weight = participants behind each trial value) against the unweighted ones.
3. Sampling share of the log-SD variance by outcome, and with the sampling variance doubled (an illustration for heavy-tailed
   outcomes, not an estimate).
4. Within-trial comparison of the SD of change and the SD of the value at a time point (posted SDs only).
5. Data behind Figure 1.
"""
import json, math, statistics
from collections import defaultdict

import numpy as np

from common import RESULTS, ROOT, load

SEED = 20261223
REPS = 2000
OUTCOMES = ("SBP", "DBP", "LDL", "HBA1C", "WALK")
rows = load(ROOT / "data" / "rows.json")


def q(values, p):
    return statistics.quantiles(values, n=100, method="inclusive")[p - 1]


def wquantile(values, weights, p):
    """Weighted quantile: values sorted, position of each value = (cumulative weight - weight/2) / total weight,
    linear interpolation between positions, clamped at the ends."""
    order = np.argsort(values)
    v, w = np.asarray(values, float)[order], np.asarray(weights, float)[order]
    pos = (np.cumsum(w) - w / 2) / w.sum()
    return float(np.interp(p, pos, v))


detail = defaultdict(list)
for r in rows:
    if r["source"] != "SD":
        continue
    for pop in r["populations"]:
        detail[(r["outcome"], pop, r["vtype"], r["setting"], r["follow_up"], r["unit"])].append(r)
P = {k: v for k, v in detail.items() if len(v) >= 10}
keys = sorted(P)

# ---- 1 and 2: bootstrap and size weighting
trials = sorted({r["nct"] for v in P.values() for r in v})
index = {t: i for i, t in enumerate(trials)}
rowdata = []
for k in keys:
    v = P[k]
    rowdata.append((np.array([r["sd"] for r in v]), np.array([index[r["nct"]] for r in v]), np.array([r["n"] for r in v], float)))
rng = np.random.default_rng(SEED)
boot = np.empty((REPS, len(keys), 3))  # p10, p90, median
for b in range(REPS):
    counts = np.bincount(rng.integers(0, len(trials), len(trials)), minlength=len(trials))
    for j, (sd, tid, _) in enumerate(rowdata):
        x = np.repeat(sd, counts[tid])
        boot[b, j] = np.percentile(x, [10, 90, 50]) if x.size >= 2 else (np.nan, np.nan, np.nan)
ratio_median = np.nanmedian(boot[:, :, 1] / boot[:, :, 0], axis=1)
per_row = []
for j, k in enumerate(keys):
    sd, _, n = rowdata[j]
    p10, p90 = q(list(sd), 10), q(list(sd), 90)
    w10, w90 = wquantile(sd, n, .10), wquantile(sd, n, .90)
    lo10, hi10 = np.nanpercentile(boot[:, j, 0], [2.5, 97.5])
    lo90, hi90 = np.nanpercentile(boot[:, j, 1], [2.5, 97.5])
    per_row.append({"outcome": k[0], "population": k[1], "vtype": k[2], "setting": k[3], "follow_up": k[4], "unit": k[5],
                    "trials": len(sd), "p10": p10, "p90": p90, "p10_ci": [lo10, hi10], "p90_ci": [lo90, hi90],
                    "w10": w10, "w90": w90, "ratio": p90 / p10, "w_ratio": w90 / w10})


def summ(sel):
    sel = list(sel)
    if not sel:
        return None
    return {"rows": len(sel),
            "median_p10_ci_upper_over_lower": statistics.median(r["p10_ci"][1] / r["p10_ci"][0] for r in sel),
            "median_p90_ci_upper_over_lower": statistics.median(r["p90_ci"][1] / r["p90_ci"][0] for r in sel),
            "median_weighted_over_unweighted_p10": statistics.median(r["w10"] / r["p10"] for r in sel),
            "median_weighted_over_unweighted_p90": statistics.median(r["w90"] / r["p90"] for r in sel),
            "max_abs_change_p10_percent": 100 * max(abs(r["w10"] / r["p10"] - 1) for r in sel),
            "max_abs_change_p90_percent": 100 * max(abs(r["w90"] / r["p90"] - 1) for r in sel),
            "rows_weighted_change_over_10_percent": sum(abs(r["w10"] / r["p10"] - 1) > .1 or abs(r["w90"] / r["p90"] - 1) > .1 for r in sel),
            "median_ratio_p90_p10_weighted": statistics.median(r["w_ratio"] for r in sel)}


bootstrap = {"seed": SEED, "replicates": REPS, "trials_resampled": len(trials),
             "median_p90_p10_ratio": statistics.median(r["ratio"] for r in per_row),
             "median_p90_p10_ratio_ci": [float(np.percentile(ratio_median, 2.5)), float(np.percentile(ratio_median, 97.5))],
             "all_rows": summ(per_row), "rows_under_20_trials": summ(r for r in per_row if r["trials"] < 20),
             "rows_20_or_more_trials": summ(r for r in per_row if r["trials"] >= 20)}

# ---- 3: sampling share by outcome
share = defaultdict(list)
for k in keys:
    v = P[k]
    obs = statistics.variance(math.log(r["sd"]) for r in v)
    exp = statistics.mean(1 / (2 * (r["n"] - r["arms"])) for r in v)
    share[k[0]].append(exp / obs)
by_outcome = {o: {"rows": len(s), "median_share": statistics.median(s), "min_share": min(s), "max_share": max(s),
                  "median_share_if_sampling_variance_doubled": statistics.median(min(1.0, 2 * x) for x in s)}
              for o, s in share.items()}
allshare = [x for s in share.values() for x in s]
sampling = {"by_outcome": by_outcome, "all_median_share": statistics.median(allshare),
            "all_median_share_if_doubled": statistics.median(min(1.0, 2 * x) for x in allshare)}

# ---- 4: within-trial change versus value
by = defaultdict(dict)
for r in rows:
    if r["source"] == "SD" and r["vtype"] in ("change", "value"):
        by[(r["nct"], r["outcome"], r["setting"], r["follow_up"], r["unit"])][r["vtype"]] = r["sd"]
pairs = [(k, v["change"] / v["value"]) for k, v in by.items() if "change" in v and "value" in v]
ratios = [x for _, x in pairs]
nct_of = [k[0] for k, _ in pairs]
rng2 = np.random.default_rng(SEED + 1)
uniq = sorted(set(nct_of))
members = defaultdict(list)
for t, x in zip(nct_of, ratios):
    members[t].append(x)
meds = []
for _ in range(REPS):
    pick = rng2.integers(0, len(uniq), len(uniq))
    meds.append(statistics.median(x for i in pick for x in members[uniq[i]]))
within = {"pairs": len(pairs), "trials": len(uniq), "median_ratio": statistics.median(ratios),
          "median_ratio_ci_trial_bootstrap": [float(np.percentile(meds, 2.5)), float(np.percentile(meds, 97.5))],
          "q1": q(ratios, 25), "q3": q(ratios, 75), "pairs_with_change_lower": sum(x < 1 for x in ratios),
          "by_outcome": {o: {"pairs": sum(k[1] == o for k, _ in pairs),
                             "median_ratio": statistics.median(x for k, x in pairs if k[1] == o)}
                         for o in OUTCOMES if any(k[1] == o for k, _ in pairs)},
          "bootstrap_seed": SEED + 1}

out = {"cluster_bootstrap_and_weighting": bootstrap, "sampling_share": sampling, "within_trial_change_vs_value": within}
(RESULTS / "posthoc2.json").write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")

# ---- 5: figure data and figure
import csv
fig_rows = []
for k in keys:
    v = [r["sd"] for r in P[k]]
    fig_rows.append({"outcome": k[0], "population": k[1], "value_type": k[2], "setting": k[3], "follow_up": k[4], "unit": k[5],
                     "trials": len(v), "p10": round(q(v, 10), 3), "q1": round(q(v, 25), 3), "median": round(statistics.median(v), 3),
                     "q3": round(q(v, 75), 3), "p90": round(q(v, 90), 3)})
with open(RESULTS / "figure1_data.csv", "w", newline="", encoding="utf-8") as fh:
    w = csv.DictWriter(fh, fig_rows[0].keys())
    w.writeheader()
    w.writerows(fig_rows)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

TITLE = {"SBP": "Systolic blood pressure (mmHg)", "DBP": "Diastolic blood pressure (mmHg)", "LDL": "LDL cholesterol (mg/dL, % for percent change)",
         "HBA1C": "HbA1c (percentage points)", "WALK": "Six-minute walk distance (m)"}
VT = {"change": "change", "value": "value", "percent change": "% change", "baseline": "baseline"}
FU = {"up to 12 weeks": "<=12 wk", "13 to 26 weeks": "13-26 wk", "27 to 52 weeks": "27-52 wk", "over 52 weeks": "52+ wk"}
fig, axes = plt.subplots(5, 1, figsize=(9, 15), gridspec_kw={"height_ratios": [sum(r["outcome"] == o for r in fig_rows) + 1.5 for o in OUTCOMES]})
for ax, o in zip(axes, OUTCOMES):
    sub = [r for r in fig_rows if r["outcome"] == o]
    for i, r in enumerate(reversed(sub)):
        ax.plot([r["p10"], r["p90"]], [i, i], color="#555555", lw=1.2, solid_capstyle="butt")
        ax.plot([r["q1"], r["q3"]], [i, i], color="#1f5fa8", lw=5, solid_capstyle="butt")
        ax.plot([r["median"]], [i], "o", color="white", mec="black", ms=4.5, zorder=3)
    labels = [f"{r['population']}, {VT.get(r['value_type'], r['value_type'])}, {FU.get(r['follow_up'], r['follow_up'])}"
              f"{', ' + r['setting'] if r['setting'] else ''} (k={r['trials']})" for r in reversed(sub)]
    ax.set_yticks(range(len(sub)))
    ax.set_yticklabels(labels, fontsize=6.5)
    ax.set_ylim(-0.8, len(sub) - 0.2)
    ax.set_title(TITLE[o], fontsize=9, loc="left")
    ax.tick_params(axis="x", labelsize=7)
    ax.grid(axis="x", color="#dddddd", lw=0.5)
    ax.set_axisbelow(True)
fig.text(0.01, 0.005, "Thin line: 10th to 90th percentile. Thick bar: first to third quartile. Circle: median. k = trials in the row.",
         fontsize=7)
fig.tight_layout(rect=(0, 0.015, 1, 1))
fig.savefig(RESULTS / "figure1.png", dpi=170)
fig.savefig(RESULTS / "figure1.svg")
print(json.dumps(out, indent=1, default=float))
