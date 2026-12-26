"""Post hoc analyses P1 to P3 of PROTOCOL_POSTHOC_2.md. Usage: python -I code/posthoc.py results/cells results/posthoc.json"""
import json, sys
import pandas as pd
sys.path.insert(0, __file__.rsplit("code", 1)[0] + "code")
import analyse_sim as A

d = A.annotate(A.load(sys.argv[1]))
d["gap_all"] = (d.cover_all - 0.95).abs()
C = d[d.k.isin(A.COMMON_K)]


def gm(scen, tau, col, methods=None):
    s = C[(C.half == "all") & C.scen.isin(scen) & (C.tau == tau)]
    if methods is not None:
        s = s[s.method.isin(methods)]
    return s.groupby("method")[col].mean().sort_index()


closed = [m for m in sorted(C.method.unique()) if m != "glmm_UMRS"]
out = {}
for name, methods in (("all_seven", None), ("closed_form_six", closed)):
    for col, lab in (("gap", "frozen_gap"), ("gap_all", "failures_as_misses")):
        out[f"{name}|{lab}"] = {str(t): {"kendall": A.kt(gm([A.REG_PRIMARY], t, col, methods), gm(list(A.CONV), t, col, methods)),
                                         "rank_reg": gm([A.REG_PRIMARY], t, col, methods).rank(method="min").astype(int).to_dict(),
                                         "rank_conv": gm(list(A.CONV), t, col, methods).rank(method="min").astype(int).to_dict()} for t in (0.0, 0.5)}
x = C[(C.half == "all") & (C.scen == "CTRL_common_p20") & (C.tau == 0) & C.k.isin((6, 10))]
out["control2_classes"] = x.cls.value_counts().to_dict(); out["control2_rows"] = int(len(x))
out["control2_point_value_misses"] = [dict(k=int(r.k), theta=float(r.theta), method=r.method, cover=float(r.cover), n_ok=int(r.n_ok)) for r in x.itertuples() if not (0.93 <= r.cover <= 0.97 and abs(r.bias) <= 0.05)]
json.dump(out, open(sys.argv[2], "w"), indent=1)
print(json.dumps({k: v for k, v in out.items() if k.startswith(("all", "closed"))}, indent=0)[:1500]); print(out["control2_classes"], out["control2_rows"], out["control2_point_value_misses"])
