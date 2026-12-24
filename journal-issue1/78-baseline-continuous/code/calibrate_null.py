"""Study 78 pipeline calibration on the PILOT split only: repeat the synthetic null (each measure replaced by a draw from its
own null, rounded as reported) with several seeds and report O/E for the body, p < 0.05, p < 0.01 and the gross tail.
Output: pilot/null_calibration.json. If the mean body ratio were far from 1, the expected-count model would be biased."""
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import analyse as A  # noqa: E402
import common as C  # noqa: E402
import run as R  # noqa: E402

SEEDS = (101, 102, 103, 104, 105, 106)

if __name__ == "__main__":
    rows = R.rows_for("pilot", R.ROOT / "data" / "measures.jsonl")
    main = [r for r in rows if "main" in A.stratum_of(r)]
    res = []
    for sd in SEEDS:
        sr = A.compute(R.synthetic_null_rows(main, seed=sd))
        b = A.body_ratio(sr)
        t = A.tail_rate(sr)
        o05 = A.ratio_below(sr, 0.05)
        o01 = A.ratio_below(sr, 0.01)
        res.append({"seed": sd, "body_O": b["O"], "body_E": b["E"], "body_ratio": b["ratio"], "tail_O": t["O"], "tail_E": t["E"],
                    "p<0.05_ratio": o05["ratio"], "p<0.01_ratio": o01["ratio"]})
        print(res[-1])
    br = np.array([r["body_ratio"] for r in res])
    totO = sum(r["body_O"] for r in res)
    totE = sum(r["body_E"] for r in res)
    out = {"split": "pilot", "runs": res, "mean_body_ratio": float(br.mean()), "sd_body_ratio": float(br.std(ddof=1)),
           "pooled_body_ratio": totO / totE, "pooled_tail_O": sum(r["tail_O"] for r in res), "pooled_tail_E": sum(r["tail_E"] for r in res),
           "note": "pooled over seeds; the same pilot measures are redrawn each time, so the runs are independent draws of the null"}
    R.write_json(R.ROOT / "pilot" / "null_calibration.json", out)
    print(out["mean_body_ratio"], out["sd_body_ratio"], out["pooled_body_ratio"], out["pooled_tail_O"], out["pooled_tail_E"])
