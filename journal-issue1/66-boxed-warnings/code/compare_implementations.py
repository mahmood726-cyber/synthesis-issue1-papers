"""Compare run.py (main.json) with second_impl.py (second_main.json), group by group. Writes results/second_impl_comparison.json."""
import json
from pathlib import Path

R = Path(__file__).resolve().parents[1] / "results"
a = json.loads((R / "main.json").read_text(encoding="utf-8"))
b = json.loads((R / "second_main.json").read_text(encoding="utf-8"))
key = lambda r: (tuple(r["group"][0]), r["group"][1], r["group"][2])
A = {key(r): r for r in a["rows"] if r.get("ref_state") == "box" and r["result"] in ("concordant", "generic lacks")}
B = {key(r): r for r in b["rows"] if r["result"] in ("concordant", "generic lacks")}
diff = []
for k in sorted(set(A) | set(B)):
    x, y = A.get(k), B.get(k)
    if not (x and y) or x["result"] != y["result"] or sorted(x["discordant"]) != sorted(y.get("lacking", [])) \
            or x["n_generic"] != y["n_generic"] or x.get("ref_days_stable", 0) != y.get("days", 0):
        diff.append(str(k))
sa, sb = a["summary"]["stable_365_days"], b["summary"]["stable_365"]
out = {"groups_run_py": len(A), "groups_second": len(B), "groups_differing": diff,
       "k_run_py": sa["k"], "k_second": sb["k"], "n_run_py": sa["n"], "n_second": sb["n"],
       "wilson_run_py": sa["wilson"], "wilson_second": sb["wilson"],
       "label_level_run_py": a["summary"]["label_level"], "label_level_second": b["summary"]["label_level"],
       "bootstrap_run_py": sa["cluster_bootstrap"], "bootstrap_second_numpy_rng": sb["bootstrap_numpy"],
       "direction_B_run_py_after_xml": a["summary"]["direction_B_for_adjudication"],
       "direction_B_second_before_xml": b["summary"]["direction_B_candidates"],
       "same_all_windows": all(a["summary"][f"stable_{w}_days"]["k"] == b["summary"][f"stable_{w}"]["k"] for w in (0, 182, 365, 730))}
(R / "second_impl_comparison.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out, indent=1))
