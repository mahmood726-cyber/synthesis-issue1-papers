"""Post hoc aggregates for the manuscript (written after the frozen main run; aggregate output only -> results/posthoc.json).
(1) trial concentration of the gross tail; (2) how far the tail depends on an overstated n (t deflated by sqrt(1-f) for f = 0.1..0.5);
(3) tail by arm-size ratio; (4) body ratio calibrated by the synthetic null (observed ratio / synthetic-null ratio);
(5) Number of tail measures by p below 1e-6 / 1e-8 and by variable family. Never prints or stores identifiers."""
import json, pathlib, sys
import numpy as np
from scipy.stats import t as tdist
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import analyse as A, run as RUN  # noqa

rows = A.compute([r for r in A.load_rows(ROOT / "data" / "measures_main.jsonl") if r["split"] == "main" and "main" in A.stratum_of(r)])
R = json.loads((ROOT / "results" / "results.json").read_text())
out = {"measures": len(rows)}
tail = [r for r in rows if r["stats"]["p"] < 1e-4]
out["tail_measures"] = len(tail)
by = {}
for r in tail:
    by[r["nct"]] = by.get(r["nct"], 0) + 1
out["tail_trials"] = len(by)
dist = {}
for v in by.values():
    dist[str(v)] = dist.get(str(v), 0) + 1
out["tail_trials_by_number_of_tail_measures"] = dist
out["max_tail_in_one_trial"] = max(by.values())
out["tail_p_below"] = {str(a): sum(1 for r in tail if r["stats"]["p"] < a) for a in (1e-6, 1e-8, 1e-12)}
# (2) overstated n: n deflated to (1-f) n in both arms; t scales by sqrt(1-f); df fixed at reported n (conservative: df shrinks too, ignored)
sens = {}
for f in (0.1, 0.2, 0.3, 0.5):
    cnt = 0
    for r in tail:
        n1, n2 = r["n"]
        df = n1 + n2 - 2
        tt = abs(r["stats"]["t"]) * np.sqrt(1 - f)
        p = 2 * tdist.sf(tt, df)
        cnt += p < 1e-4
    sens[str(f)] = int(cnt)
out["tail_remaining_if_n_overstated_by_fraction"] = sens
# (3) arm size ratio
def split(pred):
    rs = [r for r in rows if pred(r)]
    return A.tail_rate(rs) | {"measures": len(rs)}
bal = lambda r: max(r["n"]) / min(r["n"]) <= 1.5
out["tail_arm_ratio_le_1.5"] = split(bal)
out["tail_arm_ratio_gt_1.5"] = split(lambda r: not bal(r))
# (4) calibration of the body ratio by the synthetic null of this run
syn = R["synthetic_null_main"]["body"]["ratio"]
out["body_ratio"] = R["main"]["body"]["ratio"]
out["synthetic_null_body_ratio"] = syn
out["body_ratio_over_synthetic_null_ratio"] = out["body_ratio"] / syn
out["body_ratio_over_synthetic_null_ratio_interval"] = [R["main"]["body"]["lo"] / syn, R["main"]["body"]["hi"] / syn]
out["pilot_six_seed_pooled_null_ratio"] = json.loads((ROOT / "pilot" / "null_calibration.json").read_text())["pooled_body_ratio"]
# (5) high-p side: share of measures with p >= 0.95 vs expected
hi = [r for r in rows]
for a in (0.95, 0.99):
    O = sum(1 for r in hi if r["stats"]["p"] >= a)
    E = sum(1 - r["stats"]["e"][a] for r in hi) if a in rows[0]["stats"]["e"] else None
    out[f"p_ge_{a}"] = {"O": O, "E": E}
(ROOT / "results" / "posthoc.json").write_text(json.dumps(out, indent=1, sort_keys=True, default=float) + "\n", encoding="utf-8")
print(json.dumps(out, indent=1, default=float))
