"""Figures from results/*.json. usage: python code/figures.py"""
import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parents[1]
R = json.loads((ROOT / "results" / "results.json").read_text())
X = json.loads((ROOT / "results" / "extract_counts.json").read_text())
fmt = "{:,}".format

# Figure 1: flow
f = R["funnel"]
steps = [
    "Interventional studies in snapshot\n%s" % fmt(X["interventional"]),
    "Actual start date and actual primary\ncompletion date, not withdrawn\n%s" % fmt(f["actual_start_actual_pcd_not_withdrawn"]),
    "Start on or before primary completion\n%s (excluded: %s)" % (fmt(f["start_before_or_on_pcd"]), fmt(f["start_after_pcd"])),
    "At least one primary outcome with a time frame\n%s" % fmt(f["eligible_with_primary_time_frame"]),
    "At least one parseable time frame (denominator)\n%s" % fmt(f["denominator_studies_with_parseable"]),
    "Flagged: upper bound > interval + 31 days\n%s (%.2f%%)" % (fmt(R["primary"]["flagged"]), 100 * R["primary"]["prop"]),
]
fig, ax = plt.subplots(figsize=(7, 6.2))
ax.axis("off")
for i, s in enumerate(steps):
    y = 1 - i * 0.18
    ax.text(0.5, y, s, ha="center", va="center", fontsize=9, bbox=dict(boxstyle="round,pad=0.5", fc="#eef3f8", ec="#33506b"))
    if i < len(steps) - 1:
        ax.annotate("", xy=(0.5, y - 0.1), xytext=(0.5, y - 0.065), arrowprops=dict(arrowstyle="->", color="#33506b"))
ax.set_xlim(0, 1); ax.set_ylim(0.0, 1.08)
fig.savefig(ROOT / "figures" / "figure1.png", dpi=200, bbox_inches="tight")
plt.close(fig)

# Figure 2: flagged proportion across analyses
S = R["sensitivity"]
rows = [("Primary (tolerance 31 days)", R["primary"]),
        ("Tolerance 0 days", S["tol_0"]), ("Tolerance 92 days", S["tol_92"]), ("Tolerance 183 days", S["tol_183"]),
        ("First-listed primary outcome only", S["first_listed_primary_only"]), ("Interval over 90 days", S["interval_over_90_days"]),
        ("Unit-first phrasing also read", S["parser_extended_unit_first"]), ("Event phrases make text unparseable", S["parser_strict_event_anchor"]),
        ("Month 30 days, year 365", S["units_month30_year365"]), ("Month 31 days, year 365", S["units_month31_year365"]),
        ("Interval from AACT actual_duration", S["interval_from_actual_duration"]),
        ("Registered after primary completion", S["registered_after_pcd"]), ("Registered on or before", S["registered_on_or_before_pcd"]),
        ("Results posted", R["strata"]["results_reported"]["t"]), ("No results posted", R["strata"]["results_reported"]["f"]),
        ("Estimated primary completion dates", S["estimated_pcd"])]
fig, ax = plt.subplots(figsize=(7.5, 6))
for i, (name, r) in enumerate(rows[::-1]):
    ax.plot([100 * r["lo"], 100 * r["hi"]], [i, i], color="#33506b", lw=2)
    ax.plot(100 * r["prop"], i, "o", color="#33506b")
ax.set_yticks(range(len(rows))); ax.set_yticklabels([r[0] for r in rows[::-1]], fontsize=8)
P = R["control_permutation"]
ax.axvspan(100 * P["min"], 100 * P["max"], color="#d98c3f", alpha=0.35)
ax.text(100 * P["mean"] - 0.3, len(rows) / 2, "intervals shuffled\n(range of 200 shuffles)", ha="right", va="center", fontsize=7.5, color="#8a4b0f")
ax.set_xlabel("Studies flagged, % of denominator (95% Wilson interval)")
ax.set_xlim(0, 16)
fig.tight_layout()
fig.savefig(ROOT / "figures" / "figure2.png", dpi=200)
plt.close(fig)
print("ok")
