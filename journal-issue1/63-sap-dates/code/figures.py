"""Figures from the trial-level result files. Usage: python figures.py RESULTDIR FIGUREDIR"""
import csv
import json
import sys

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch


def rows(resultdir, group):
    with open("%s/%s_trials.csv" % (resultdir, group), encoding="utf-8") as f:
        return list(csv.DictReader(f))


def flow(resultdir, out):
    o, m = rows(resultdir, "open"), rows(resultdir, "masked")
    fig, ax = plt.subplots(figsize=(8, 4.6))
    ax.set_xlim(0, 10)
    ax.set_ylim(0, 6)
    ax.axis("off")

    def box(x, y, text):
        ax.add_patch(FancyBboxPatch((x, y), 4.4, 1.25, boxstyle="round,pad=0.02", fc="white", ec="black"))
        ax.text(x + 2.2, y + 0.62, text, ha="center", va="center", fontsize=9)

    R = json.load(open(resultdir + "/results.json", encoding="utf-8"))
    for x, label, key, data in ((0.3, "Open-label", "open", o), (5.3, "Masked", "masked", m)):
        n = len(data)
        k = sum(r["after"] == "True" for r in data)
        box(x, 4.5, "%s: registry records returned\nn = %s" % (label, f"{R[key]['retrieved']:,}"))
        box(x, 2.5, "Eligible trials analysed\nn = %s\n(1 excluded: completion date not actual)" % f"{n:,}")
        box(x, 0.5, "Earliest posted SAP document dated\nafter primary completion: %s\non or before: %s" % (f"{k:,}", f"{n - k:,}"))
        for y in (4.45, 2.45):
            ax.annotate("", xy=(x + 2.2, y - 0.65), xytext=(x + 2.2, y), arrowprops={"arrowstyle": "->"})
    fig.savefig(out + "/figure1.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def cumulative(resultdir, out):
    o = rows(resultdir, "open")
    groups = [("All open-label trials", o, "-"),
              ("Stand-alone SAP documents only", [r for r in o if r["standalone_only"] == "True"], "--"),
              ("Any combined protocol and SAP", [r for r in o if r["standalone_only"] == "False"], ":")]
    fig, ax = plt.subplots(figsize=(7.5, 4.6))
    xs = list(range(-365, 731, 5)) + [0]
    xs = sorted(set(xs))
    for label, data, style in groups:
        gaps = [int(r["gap_days"]) for r in data]
        ax.plot(xs, [100 * sum(g > x for g in gaps) / len(gaps) for x in xs], style, color="black",
                label="%s (n = %s)" % (label, f"{len(gaps):,}"))
    ax.axvline(0, color="grey", lw=0.8)
    ax.set_xlabel("Days from primary completion (x)")
    ax.set_ylabel("Trials with earliest SAP date\nmore than x days after (%)")
    ax.set_ylim(0, 100)
    ax.set_xlim(-365, 730)
    ax.legend(frameon=False, fontsize=8)
    fig.savefig(out + "/figure2.png", dpi=300, bbox_inches="tight")
    plt.close(fig)


def main(resultdir, out):
    flow(resultdir, out)
    cumulative(resultdir, out)


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
