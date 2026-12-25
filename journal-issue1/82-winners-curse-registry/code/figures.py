"""Figures from results/results.json and data/analyses.csv. usage: python code/figures.py"""
import json, pathlib, sys
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import norm
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent))
import common as C
import run as RUN

ROOT = pathlib.Path(__file__).resolve().parent.parent
R = json.loads((ROOT / "results" / "results.json").read_text(encoding="utf-8"))
(ROOT / "figures").mkdir(exist_ok=True)
df = RUN.load(ROOT / "data" / "analyses.csv")
P = df[(df.outcome_type == "PRIMARY") & (df.scale == "ratio") & ~df.ni & ~df.one_sided]
w = np.array(list(R["populations"]["P_primary"]["weights"].values()))

fig, ax = plt.subplots(figsize=(7, 4.3))
a = np.abs(P.z.values); a = a[a <= 8]
ax.hist(a, bins=np.arange(0, 8.01, 0.25), density=False, color="#9ecae1", edgecolor="white", label="Observed |z| (P, up to 8)")
x = np.linspace(0, 8, 400)
dens = sum(wk * 2 * norm.pdf(x, 0, np.sqrt(1 + s ** 2)) for wk, s in zip(w, C.GRID)) * len(P) * 0.25
ax.plot(x, dens, color="black", lw=1.6, label="Fitted mixture")
ax.axvline(C.Z975, color="#D55E00", ls="--", lw=1)
ax.set_xlabel("|z| = |log ratio| / SE (from the 95% CI)")
ax.set_ylabel("Number of analyses per 0.25")
ax.legend(frameon=False, fontsize=8)
plt.tight_layout(); plt.savefig(ROOT / "figures" / "figure1.png", dpi=300); plt.close()

order = [("P_primary", "Primary population P"), ("S1_one_per_trial_first", "One per trial (first)"), ("S2_one_per_trial_random", "One per trial (random)"),
         ("S3_trial_weighted", "Trial-weighted"), ("S4_kill_test_replica_incl_NI", "Incl. non-inferiority"), ("S5_strict_superiority_label", "Superiority label only"),
         ("S6_drop_p_inconsistent", "Drop p-inconsistent"), ("S8_symmetric_CI_only", "Symmetric CI only"), ("S9a_hazard_ratio", "Hazard ratios"),
         ("S9b_odds_ratio", "Odds ratios"), ("S9c_risk_or_rate_ratio", "Risk/rate ratios"), ("G1_industry_lead", "Industry lead sponsor"),
         ("G2_non_industry_lead", "Other lead sponsors"), ("G3_phase3", "Phase 3"), ("G4_phase2", "Phase 2"), ("G5_phase4", "Phase 4"),
         ("G6_phase_na_early_missing", "Phase n/a, early or missing"), ("X1_secondary_outcomes_ratio", "Secondary outcomes"),
         ("D1_difference_scale_primary", "Primary, difference scale")]
fig, axes = plt.subplots(1, 2, figsize=(9, 6.6), sharey=True)
for ax, key, lab, refs in ((axes[0], "median_power", "Median achieved power", ((0.13, "Cochrane 0.13"), (0.49, "Oncology 0.49"))),
                           (axes[1], "exaggeration_just_sig", "Exaggeration of a just-significant estimate", ((1.7, "Cochrane 1.7"),))):
    for i, (k, nm) in enumerate(order):
        p = R["populations"][k]
        if "estimates" not in p:
            continue
        e, ci = p["estimates"][key], p["ci95"][key]
        ax.errorbar(e, i, xerr=[[e - ci[0]], [ci[1] - e]], fmt="o", color="black" if k == "P_primary" else "#0072B2", capsize=2, ms=4)
    for v, t in refs:
        ax.axvline(v, color="#D55E00", ls="--", lw=1)
        ax.text(v, -0.9, t, rotation=90, va="top", ha="right", fontsize=7, color="#D55E00")
    ax.set_xlabel(lab)
    ax.grid(axis="x", alpha=0.3)
axes[0].set_yticks(range(len(order))); axes[0].set_yticklabels([n for _, n in order], fontsize=8); axes[0].invert_yaxis()
plt.tight_layout(); plt.savefig(ROOT / "figures" / "figure2.png", dpi=300); plt.close()
print("figures ok")
