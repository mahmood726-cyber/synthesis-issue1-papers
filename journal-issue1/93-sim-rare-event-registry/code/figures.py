"""Figure 1 from results/summary.json. Usage: python -I code/figures.py results/summary.json figures"""
import json, sys, pathlib
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt, pandas as pd
S = json.load(open(sys.argv[1])); out = pathlib.Path(sys.argv[2]); out.mkdir(exist_ok=True)
d = pd.DataFrame(S["cells"]); d = d[d.k.isin([3, 6, 10])]; d["gap"] = (d.cover - 0.95).abs().fillna(0.95)
M = ["peto", "mh", "iv05_DL", "iv05_REMLhk", "iv05_FE_all", "cmel_fe", "glmm_UMRS"]
L = {"peto": "Peto", "mh": "Mantel-Haenszel", "iv05_DL": "IV 0.5, DL", "iv05_REMLhk": "IV 0.5, REML+HKSJ", "iv05_FE_all": "FE IV, 0.5 to all", "cmel_fe": "Exact cond. lik. (FE)", "glmm_UMRS": "Mixed model"}
reg = d[d.scen == "REG_serious"]; cv = d[d.scen.isin(["CONV_p01", "CONV_p03", "CONV_p10"])]
fig, ax = plt.subplots(1, 2, figsize=(10, 4.2), sharey=True)
y = range(len(M))
for a, (col, tau, ttl) in zip(ax, [("fail", None, "Failure rate (%)"), ("gap", 0.5, "Coverage gap at tau 0.5 (percentage points)")]):
    for df, c, lab, off in ((reg, "#1b6ca8", "Registry-calibrated (REG_serious)", -0.15), (cv, "#d98c1f", "Conventional grid (three scenarios)", 0.15)):
        x = df if tau is None else df[df.tau == tau]
        v = x.groupby("method")[col].mean().reindex(M) * 100
        a.scatter(v.values, [i + off for i in y], color=c, label=lab, zorder=3, s=36)
    a.set_title(ttl, fontsize=10); a.grid(axis="x", alpha=0.3); a.set_yticks(list(y)); a.set_yticklabels([L[m] for m in M]); a.invert_yaxis()
ax[0].legend(loc="lower right", fontsize=8, frameon=False)
fig.tight_layout(); fig.savefig(out / "fig1.png", dpi=150); print("ok")
