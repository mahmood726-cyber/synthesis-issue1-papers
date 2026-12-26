"""Figures from results/results.json only. usage: python code/figures.py results/results.json figures"""
import json, os, sys
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

R = json.load(open(sys.argv[1], encoding="utf-8")); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
fig, ax = plt.subplots(1, 2, figsize=(9, 3.6))
hs = [0] + [int(h) for h in R["curve"]]
y = [0] + [100 * R["curve"][str(h)]["cif"] for h in hs[1:]]
lo = [0] + [100 * R["curve"][str(h)]["ci95"][0] for h in hs[1:]]
hi = [0] + [100 * R["curve"][str(h)]["ci95"][1] for h in hs[1:]]
ax[0].plot(hs, y, marker="o", color="#1f4e79")
ax[0].fill_between(hs, lo, hi, color="#1f4e79", alpha=0.25)
ax[0].set_xlabel("Months after registered primary completion"); ax[0].set_ylabel("Cumulative incidence of a first\nset-level change (%)")
ax[0].set_title("A. All trials", fontsize=10); ax[0].set_xticks(hs); ax[0].set_xlim(-0.5, 24.5); ax[0].set_ylim(bottom=0)
names = [("industry", "Industry"), ("us_federal", "US federal"), ("other", "Other")]
vals = [100 * R["sponsor"][k]["cif24"] for k, _ in names]
err = [[100 * R["sponsor"][k]["cif24"] - 100 * R["sponsor"][k]["ci95"][0] for k, _ in names],
       [100 * R["sponsor"][k]["ci95"][1] - 100 * R["sponsor"][k]["cif24"] for k, _ in names]]
ax[1].bar([n for _, n in names], vals, yerr=err, color=["#1f4e79", "#7a7a7a", "#c07a1a"], capsize=4)
ax[1].set_ylabel("Cumulative incidence at\n24 months (%)"); ax[1].set_title("B. By lead sponsor class (current class)", fontsize=10)
fig.tight_layout(); fig.savefig(os.path.join(out, "fig1.png"), dpi=150)
