"""Figures 1 (flow) and 2 (reports lacking a tag, by indexing method and group) from the result files."""
import json
from pathlib import Path
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = Path(__file__).resolve().parents[1]
R = json.loads((ROOT / "results" / "results_main.json").read_text(encoding="utf-8"))
F, M = R["flow"], R["by_method"]
plt.rcParams.update({"font.size": 9, "font.family": "DejaVu Sans"})

fig, ax = plt.subplots(figsize=(6.5, 5.2))
ax.axis("off")
ax.set_xlim(0, 10)
ax.set_ylim(0, 10)


def box(x, y, w, h, text):
    ax.add_patch(plt.Rectangle((x, y), w, h, fill=False, lw=0.8))
    ax.text(x + w / 2, y + h / 2, text, ha="center", va="center", fontsize=8)


def arrow(a, b):
    ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="->", lw=0.8))


box(-0.3, 8.8, 6.4, 1.0, "18,973 randomised trials with one-sided eligibility\nand a linked PubMed record")
box(6.0, 7.9, 3.8, 0.7, "1,862 in the pilot tenth")
box(0.3, 6.7, 5.2, 0.8, "%s trials in the main sample" % f"{F['trials']:,}")
box(6.0, 5.7, 3.8, 0.8, "%d excluded: posted baseline\ncontradicted every group" % F["trial_dropped_by_baseline"])
box(6.0, 4.3, 3.8, 0.8, "%s without an eligible report" % f"{F['no_eligible_report']:,}")
box(0.3, 2.9, 5.2, 0.8, "%s trials with one selected report" % f"{F['selected']:,}")
arrow((2.9, 8.8), (2.9, 7.5))
arrow((2.9, 8.25), (6.0, 8.25))
arrow((2.9, 6.7), (2.9, 3.7))
arrow((2.9, 6.1), (6.0, 6.1))
arrow((2.9, 4.7), (6.0, 4.7))
for i, m in enumerate(("Automated", "Curated", "Manual")):
    x = 0.3 + i * 3.25
    box(x, 0.4, 3.0, 1.3, "%s\n%s reports\n%d lacking a tag" % (m, f"{M[m]['n']:,}", M[m]["k"]))
    arrow((2.9, 2.9), (x + 1.5, 1.7))
fig.savefig(ROOT / "figures" / "figure1.png", dpi=450, bbox_inches="tight")
plt.close(fig)

fig, ax = plt.subplots(figsize=(6.5, 3.6))
groups = [("female", "Female only"), ("male", "Male only"), ("child", "Under 18 only"), ("older", "65 and over only")]
for j, (m, marker, colour) in enumerate((("Automated", "o", "#000000"), ("Curated", "s", "#0072B2"), ("Manual", "^", "#D55E00"))):
    for i, (g, _) in enumerate(groups):
        d = R["by_method_domain"]["%s|%s" % (m, g)]
        y = i + (j - 1) * 0.22
        ax.plot([100 * d["lower"], 100 * d["upper"]], [y, y], color=colour, lw=1.2)
        ax.plot(100 * d["p"], y, marker, color=colour, ms=5, label=m if i == 0 else None)
ax.set_yticks(range(4), [g[1] for g in groups])
ax.invert_yaxis()
ax.set_xlabel("Reports lacking the implied tag, % (95% interval)")
ax.set_xlim(0, 20)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
ax.legend(frameon=False, title="Indexing")
fig.savefig(ROOT / "figures" / "figure2.png", dpi=450, bbox_inches="tight")
print("figures written")
