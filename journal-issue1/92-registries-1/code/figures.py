"""Figures for study 92 (post-freeze; reads results/results.json only). usage: python figures.py <results.json> <outdir>"""
import json
import os
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

R = json.load(open(sys.argv[1], encoding="utf-8"))
out = sys.argv[2]
os.makedirs(out, exist_ok=True)
C, M = R["completeness"], R["matcher"]

# Figure 1: link status by decision year
rows = C["by_decision_year"]
yrs = [r["level"] for r in rows]
both = np.array([r["both"] for r in rows])
ctis_only = np.array([r["ctis_lists_nct"]["k"] for r in rows]) - both
ctg_only = np.array([r["ctg_cites_ctis"]["k"] for r in rows]) - both
none = np.array([r["n"] for r in rows]) - both - ctis_only - ctg_only
tot = np.array([r["n"] for r in rows], float)
fig, ax = plt.subplots(figsize=(7, 5.2))
bot = np.zeros(len(rows))
for vals, lab, col in ((both, "Link in both directions", "#1b6ca8"), (ctis_only, "CTIS record lists the NCT number only", "#2e8b57"),
                       (ctg_only, "ClinicalTrials.gov record cites the CTIS or EudraCT number only", "#b8860b"), (none, "No known link", "#bbbbbb")):
    ax.bar(yrs, 100 * vals / tot, bottom=bot, label=lab, color=col, width=0.7)
    bot += 100 * vals / tot
for i, t in enumerate(tot):
    ax.text(i, 101, "n=%d" % t, ha="center", fontsize=8)
ax.set_ylim(0, 108)
ax.set_xlabel("Year of CTIS decision date")
ax.set_ylabel("CTIS public trials (%)")
ax.legend(fontsize=7, loc="upper center", bbox_to_anchor=(0.5, -0.16), ncol=2)
fig.tight_layout()
fig.savefig(os.path.join(out, "fig1_link_status_by_year.png"), dpi=200)
plt.close(fig)

# Figure 2: precision against twin prevalence at the recall >= 0.8 operating point
pis = np.linspace(0.01, 0.99, 99)
prec = lambda p, t, w, f: p * t / (p * t + p * w + (1 - p) * f)
fig, ax = plt.subplots(figsize=(7, 4.2))
for spec, d in M["grid_union_gold"].items():
    s = d["seeds"][0]
    if not s.get("reached"):
        continue
    primary = spec == R["settings"]["primary_spec"]
    ax.plot(pis, prec(pis, s["recall"], s["wrong_rate"], s["removal_fpr"]), color="black" if primary else "#999999", lw=2.2 if primary else 0.9, label=spec if primary else ("other feature sets" if spec == "title_only" else None))
ip = M["implied_prevalence"]
if ip["pi_hat"] == ip["pi_hat"]:
    ax.axvspan(ip["ci"][0], ip["ci"][1], color="#1b6ca8", alpha=0.18, label="implied prevalence among unlinked trials (95% interval)")
ax.axhline(0.9, color="#c0392b", lw=0.8, ls="--")
ps = M["primary"]["summary"]["pi_star_090"]
if ps == ps:
    ax.axvline(ps, color="#c0392b", lw=0.8, ls=":", label="break-even prevalence for precision 0.90")
ax.set_xlabel("Share of trials being matched that have a twin in the pool")
ax.set_ylabel("Precision of proposed links")
ax.set_ylim(0, 1.02)
ax.grid(alpha=0.3)
ax.legend(fontsize=7, loc="lower right")
fig.tight_layout()
fig.savefig(os.path.join(out, "fig2_precision_by_prevalence.png"), dpi=200)
plt.close(fig)
print("figures written")
