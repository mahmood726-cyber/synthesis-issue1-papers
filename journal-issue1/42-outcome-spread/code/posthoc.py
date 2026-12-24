"""Post hoc analyses asked for by review (not in the protocol). Same model as analyse.py.

  python code/posthoc.py    writes results/posthoc.json for the planned (pairs.json) and revised (pairs_v3.json) data
"""
import json
import math
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyse as A

ROOT = Path(__file__).resolve().parents[1]


def smd(r):
    sp = math.sqrt(((r["nt"] - 1) * r["st"] ** 2 + (r["np"] - 1) * r["sp"] ** 2) / (r["nt"] + r["np"] - 2))
    return abs(r["mt"] - r["mp"]) / sp


def cv_abs(r):
    """CV ratio on absolute means (both arms changed in the same direction)."""
    return A.ln_cvr(dict(r, mt=abs(r["mt"]), mp=abs(r["mp"])))


def run(pairs):
    main = [r for r in pairs if r["kind"] == "main"]
    change = [r for r in main if r["vtype"] == "change"]
    final = [r for r in main if r["vtype"] == "final" and r["ratio_unit"] and r["mt"] > 0 and r["mp"] > 0]
    same = [r for r in change if r["mt"] * r["mp"] > 0]
    out = {"change CV ratio on absolute means": A.pooled(same, cv_abs)}
    for k in (0.5, 1.0):
        out[f"change CV ratio, both means above {k} SD"] = A.pooled(
            [r for r in same if abs(r["mt"]) > k * r["st"] and abs(r["mp"]) > k * r["sp"]], cv_abs)
    for label, rows in (("change", change), ("final", final)):
        out[f"{label}: SD ratio at equal means"] = math.exp(A.regression(rows)["intercept"]["estimate"])
        g = A.regression(rows)["intercept"]
        out[f"{label}: SD ratio at equal means, interval"] = [math.exp(g["low"]), math.exp(g["high"])]
    for k in (0.5, 0.8):
        out[f"change SD ratio, standardised difference above {k}"] = A.pooled([r for r in change if smd(r) > k], A.ln_vr)
        out[f"change SD ratio, difference above {k}, no bounded scales"] = A.pooled(
            [r for r in change if smd(r) > k and not r["bounded"]], A.ln_vr)
        out[f"final CV ratio, standardised difference above {k}"] = A.pooled([r for r in final if smd(r) > k], A.ln_cvr)
    return out


if __name__ == "__main__":
    res = {name: run(json.loads((ROOT / "data" / f).read_text(encoding="utf-8")))
           for name, f in (("planned", "pairs.json"), ("revised", "pairs_v3.json"))}
    (ROOT / "results" / "posthoc.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    for name, block in res.items():
        print("##", name)
        for k, v in block.items():
            print(k, (round(v["ratio"], 3), round(v["low"], 3), round(v["high"], 3), v["trials"]) if isinstance(v, dict)
                  else (round(v, 3) if isinstance(v, float) else [round(x, 3) for x in v]))
