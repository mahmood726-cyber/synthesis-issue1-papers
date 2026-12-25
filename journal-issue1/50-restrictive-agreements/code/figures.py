"""Figures from results/results.json and results/posthoc.json (added after the frozen run)."""
import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

ROOT = pathlib.Path(__file__).resolve().parents[1]
R = json.loads((ROOT / "results" / "results.json").read_text(encoding="utf-8"))
H = json.loads((ROOT / "results" / "posthoc.json").read_text(encoding="utf-8"))
(ROOT / "figures").mkdir(exist_ok=True)
BLUE, ORANGE, GREY = "#0072B2", "#D55E00", "#555555"

# Figure 1: prevalence by year
yrs = sorted(R["prevalence"]["by_year"], key=int)
yrs = [y for y in yrs if R["prevalence"]["by_year"][y]["n"] >= 100]
x = [int(y) for y in yrs]
by = R["prevalence"]["by_year"]
fig, ax = plt.subplots(figsize=(7.5, 4.4), dpi=160)
ax.fill_between(x, [100 * by[y]["lo"] for y in yrs], [100 * by[y]["hi"] for y in yrs], color=BLUE, alpha=0.18, lw=0)
ax.plot(x, [100 * by[y]["restricted"] / by[y]["n"] for y in yrs], color=BLUE, marker="o", ms=4, label="All records")
ax.plot(x, [100 * by[y]["restricted_industry"] / by[y]["n_industry"] for y in yrs], color=ORANGE, marker="s", ms=4, label="Industry lead sponsor")
ax.plot(x, [100 * by[y]["restricted_non_industry"] / by[y]["n_non_industry"] for y in yrs], color=GREY, marker="^", ms=4, label="Non-industry lead sponsor")
ax.plot(x, [100 * H["standardised_prevalence"]["by_year"][y]["standardised_to_2009_mix"] for y in yrs], color=BLUE, ls="--", lw=1.2,
        label="All records, re-weighted to the 2009 sponsor mix")
ax.set_xlabel("Year results were first posted")
ax.set_ylabel("Records with a restrictive agreement (%)")
ax.set_ylim(0, 100)
ax.set_xticks(x[::2])
ax.grid(axis="y", alpha=0.3)
ax.legend(frameon=False, fontsize=8, loc="center", bbox_to_anchor=(0.62, 0.3))
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.tight_layout()
fig.savefig(ROOT / "figures" / "figure1.png")
plt.close(fig)

# Figure 2: within-sponsor risk differences
S = R["sensitivity"]
rows = [("Primary: sponsor-stratified (D1)", R["primary"]),
        ("S1 sponsor x era strata", S["S1_sponsor_by_era"]),
        ("S2 GT60 or OTHER vs none", S["S2_gt60_or_other_vs_none"]),
        ("S3 LTE60 vs none", S["S3_LTE60_vs_none"]),
        ("S3 GT60 vs none", S["S3_GT60_vs_none"]),
        ("S3 OTHER vs none", S["S3_OTHER_vs_none"]),
        ("S4 result reference with PMID", S["S4_result_with_pmid"]),
        ("S5 result or derived reference", S["S5_result_or_derived"]),
        ("S6 industry sponsors", S["S6_industry_sponsors"]),
        ("S7 non-industry sponsors", S["S7_non_industry_sponsors"]),
        ("S8 without 10 largest sponsors", S["S8_exclude_top10_sponsors"]),
        ("S9 posted to 2015", S["S9a_posted_to_2015"]),
        ("S9 posted 2016 to 2021", S["S9b_posted_2016_to_2021"]),
        ("S10 at least 5 studies per arm", S["S10_at_least_5_per_arm"]),
        ("S11 fixed-effect model, adjusted", S["S11_fe_lpm_adjusted"]),
        ("Negative control: background reference", R["controls"]["negative_control_outcome_background_reference"])]
fig, ax = plt.subplots(figsize=(7.5, 6.2), dpi=160)
for i, (lab, r) in enumerate(rows):
    yv = len(rows) - 1 - i
    col = ORANGE if lab.startswith("Negative") else BLUE
    ax.plot([100 * r["lo"], 100 * r["hi"]], [yv, yv], color=col, lw=1.8)
    ax.plot(100 * r["est"], yv, "o", color=col, ms=5)
ax.axvline(0, color="black", lw=0.8)
ax.set_yticks(range(len(rows)))
ax.set_yticklabels([r[0] for r in rows][::-1], fontsize=8)
ax.set_xlabel("Risk difference, restricted minus not (percentage points)")
ax.grid(axis="x", alpha=0.3)
for s in ("top", "right"):
    ax.spines[s].set_visible(False)
fig.tight_layout()
fig.savefig(ROOT / "figures" / "figure2.png")
plt.close(fig)
print("figures ok")
