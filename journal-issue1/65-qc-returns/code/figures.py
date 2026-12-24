"""Figures from results/results.json. usage: python figures.py"""
import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parent.parent
R = json.loads((ROOT / "results" / "results.json").read_text())["by_year"]
years = sorted(R)
x = [int(y) for y in years]
(ROOT / "figures").mkdir(exist_ok=True)


def finish(ax, name, top):
    ax.set_xlabel("Year of first results submission")
    ax.set_ylim(0, top)
    ax.set_xticks(x)
    ax.grid(axis="y", alpha=0.3)
    ax.legend(frameon=False, fontsize=9, loc="lower right" if name == "figure1.png" else "upper right")
    plt.tight_layout()
    plt.savefig(ROOT / "figures" / name, dpi=300)
    plt.close()


fig, ax = plt.subplots(figsize=(7, 4.5))
all_ = [100 * R[y]["primary"]["proportion"] for y in years]
err = [[a - 100 * R[y]["ci95"][0] for a, y in zip(all_, years)], [100 * R[y]["ci95"][1] - a for a, y in zip(all_, years)]]
ax.errorbar(x, all_, yerr=err, marker="o", color="black", capsize=3, label="All sponsors (95% interval)")
for key, label, style, colour in (("industry", "Industry lead sponsor", "--", "#0072B2"),
                                  ("not_industry", "Other lead sponsor", ":", "#D55E00")):
    ax.plot(x, [100 * R[y]["strata"][key]["proportion"] for y in years], style, marker="s", color=colour, label=label)
ax.set_ylabel("First submissions not meeting QC criteria (%)")
finish(ax, "figure1.png", 100)

fig, ax = plt.subplots(figsize=(7, 4.5))
for d, style, marker, colour in (("30", "-", "o", "black"), ("90", "--", "s", "#0072B2"), ("180", "-.", "^", "#D55E00"),
                                 ("330", ":", "d", "#009E73")):
    ax.plot(x, [100 * R[y]["not_met_by_days"][d]["proportion"] for y in years], style, marker=marker, color=colour,
            label=f"{d} days after first submission")
ax.set_ylabel("No version yet meeting QC criteria (%)")
ax.set_yticks([0, 20, 40, 60, 80, 100])
finish(ax, "figure2.png", 118)
