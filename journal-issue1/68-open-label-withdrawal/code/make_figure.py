"""Figure 1 from results/results.json and results/posthoc.json."""
import json
import pathlib

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

S = pathlib.Path(__file__).resolve().parent.parent
r = json.loads((S / "results/results.json").read_text())
p = json.loads((S / "results/posthoc.json").read_text())
s = r["secondary"]
rows = [("Primary analysis", r["primary"]), ("Unadjusted", s["unadjusted"]),
        ("Preset registry category only", s["preset_category_only"]),
        ("Exact arm-title match only", s["exact_title_mapping"]), ("All periods", s["all_periods"]),
        ("Weighted by trial size", s["weighted_by_size"]), ("At least 50 per arm", s["min_50_per_arm"]),
        ("Same comparator drug", s["same_comparator_drug"]), ("Same lead sponsor", s["same_sponsor"]),
        ("Phase 3", s["phase_3"]), ("Not oncology", s["not_oncology"]), ("Oncology", s["oncology"]),
        ("Negative control: death", r["negative_control_death"]),
        ("Post hoc: death, oncology only", p["oncology_death"])]
fig, ax = plt.subplots(figsize=(7.5, 5.2), dpi=200)
for i, (name, e) in enumerate(rows):
    y = len(rows) - i
    ax.plot([e["lo"], e["hi"]], [y, y], color="black", lw=1.2)
    ax.plot(e["estimate"], y, "s" if i == 0 else "o", color="black", ms=7 if i == 0 else 4)
ax.set_yticks(range(len(rows), 0, -1), [f"{n} ({e['n_open']}/{e['n_masked']})" for n, e in rows], fontsize=8)
for x, style in ((0, "-"), (-1, ":"), (1, ":"), (-2, "--"), (2, "--")):
    ax.axvline(x, color="grey", ls=style, lw=0.8)
ax.set_xlabel("Open-label minus masked difference (control minus experimental), percentage points", fontsize=8)
ax.tick_params(axis="x", labelsize=8)
fig.tight_layout()
fig.savefig(S / "figure1.png")
