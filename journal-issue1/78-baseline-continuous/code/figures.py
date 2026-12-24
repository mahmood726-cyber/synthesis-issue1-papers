"""Figures from results/results.json and results/posthoc.json. usage: python code/figures.py (run from anywhere)"""
import json, pathlib
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parent.parent
R = json.loads((ROOT / "results" / "results.json").read_text())
(ROOT / "figures").mkdir(exist_ok=True)
alphas = ["0.05", "0.01", "0.001", "0.0001", "1e-06"]
labels = ["0.05", "0.01", "0.001", "1e-4", "1e-6"]
fig, ax = plt.subplots(figsize=(7, 4.5))
for key, name, st, col, mk in (("main", "Randomised (main)", "-", "black", "o"), ("pos", "Non-randomised (positive control)", "--", "#D55E00", "s"),
                               ("neg", "Randomised, industry phase 3 masked (negative control)", "-.", "#0072B2", "^"),
                               ("synthetic_null_main", "Synthetic null", ":", "#009E73", "d")):
    ys = [R[key]["by_threshold"][a]["ratio"] for a in alphas]
    ax.plot(range(len(alphas)), [max(y, 1e-1) for y in ys], st, marker=mk, color=col, label=name)
ax.axhline(1, color="grey", lw=0.8)
ax.set_yscale("log")
ax.set_xticks(range(len(alphas)))
ax.set_xticklabels(labels)
ax.set_xlabel("p-value threshold (a measure is counted if its p is below it)")
ax.set_ylabel("Observed / expected number of measures")
ax.grid(axis="y", alpha=0.3)
ax.legend(frameon=False, fontsize=8, loc="upper left")
plt.tight_layout()
plt.savefig(ROOT / "figures" / "figure1.png", dpi=300)
plt.close()

fig, ax = plt.subplots(figsize=(7, 4.5))
w = 0.38
xs = range(10)
for off, key, name, col in ((-w / 2, "main", "Randomised (main)", "black"), (w / 2, "synthetic_null_main", "Synthetic null", "#009E73")):
    b = R[key]["uniformity_descriptive"]["bins"]
    ax.bar([x + off for x in xs], [x["ratio"] for x in b], width=w, color=col, label=name)
ax.axhline(1, color="grey", lw=0.8)
ax.set_ylim(0.8, 1.2)
ax.set_xticks(list(xs))
ax.set_xticklabels(["%.1f-%.1f" % (x["lo"], x["hi"]) for x in R["main"]["uniformity_descriptive"]["bins"]], fontsize=8)
ax.set_xlabel("p-value bin (two-sided t test of the two baseline means)")
ax.set_ylabel("Observed / expected number of measures")
ax.grid(axis="y", alpha=0.3)
ax.legend(frameon=False, fontsize=8, loc="upper left")
plt.tight_layout()
plt.savefig(ROOT / "figures" / "figure2.png", dpi=300)
plt.close()
print("figures ok")
