"""Step 4 (post hoc, after the main results were seen): AI-provisional reading summary, open-ended phrasing, frozen-vs-corrected run.
usage: python code/posthoc.py   -> results/posthoc.json (counts only; no record text, no identifiers)"""
import json
import pathlib
import re

import pandas as pd

import common as C

ROOT = pathlib.Path(__file__).resolve().parents[1]
OPEN_RX = re.compile(r"\b(?:up ?to|approximately|approx|average|until|through|maximum|whichever|expected|anticipated|till)\b", re.I)


def main():
    R = {}
    cur = pd.read_csv(ROOT / "data" / "study_flags.csv", dtype={"nct_id": str})
    cur["flag"] = cur["flag"].astype(bool)
    old = pd.read_csv(ROOT / "data" / "study_flags_v1_0.csv", dtype={"nct_id": str})
    f_old = json.loads((ROOT / "results" / "results_frozen_run_v1_0.json").read_text())
    f_new = json.loads((ROOT / "results" / "results.json").read_text())
    oldf, newf = set(old.loc[old["flag"], "nct_id"]), set(cur.loc[cur["flag"], "nct_id"])
    R["frozen_vs_corrected"] = {"frozen_flagged": f_old["primary"]["flagged"], "corrected_flagged": f_new["primary"]["flagged"],
                                "only_in_frozen": len(oldf - newf), "only_in_corrected": len(newf - oldf),
                                "frozen_prop": f_old["primary"]["prop"], "corrected_prop": f_new["primary"]["prop"],
                                "frozen_flagged_with_upper_bound_over_100_years": int((old.loc[old["flag"], "Umax"] > 36525).sum())}
    # open-ended phrasing among flagged (post hoc)
    cur["open"] = cur["text"].astype(str).map(lambda t: bool(OPEN_RX.search(t)))
    k = int(cur["flag"].sum())
    ko = int((cur["flag"] & cur["open"]).sum())
    R["open_phrasing"] = {"flagged": k, "flagged_open": ko, "flagged_fixed": k - ko,
                          "denominator": int(len(cur)), "denominator_open": int(cur["open"].sum()),
                          "prop_fixed_only_over_all": (k - ko) / len(cur),
                          "prop_fixed_only_within_fixed": (k - ko) / int((~cur["open"]).sum())}
    lo, hi = C.wilson(k - ko, len(cur))
    R["open_phrasing"]["lo_over_all"], R["open_phrasing"]["hi_over_all"] = lo, hi
    # AI-provisional reading
    key = json.loads((ROOT / "human_check" / "ai_key_PRIVATE.json").read_text())
    lab = json.loads((ROOT / "results" / "ai_reading_labels.json").read_text())
    flag_now = dict(zip(cur["nct_id"], cur["flag"]))
    txt = dict(zip(cur["nct_id"], cur["text"].astype(str)))
    rows = [{"item": int(i), "flag": bool(flag_now[key[i]["nct_id"]]), "label": lab[i], "open": bool(OPEN_RX.search(txt[key[i]["nct_id"]]))} for i in key]
    df = pd.DataFrame(rows)
    fl, un = df[df["flag"]], df[~df["flag"]]
    c = lambda d, l: int((d["label"] == l).sum())
    ppv_lo, ppv_hi = C.wilson(c(fl, "Y"), len(fl))
    R["ai_reading"] = {"items": len(df), "drawn_flagged_under_frozen_run": int(sum(key[i]["flagged"] for i in key)),
                       "flagged_now": len(fl), "flagged_Y": c(fl, "Y"), "flagged_N": c(fl, "N"), "flagged_U": c(fl, "U"),
                       "unflagged": len(un), "unflagged_Y": c(un, "Y"), "unflagged_N": c(un, "N"), "unflagged_U": c(un, "U"),
                       "ppv": c(fl, "Y") / len(fl), "ppv_lo": ppv_lo, "ppv_hi": ppv_hi,
                       "ppv_upper_if_unclear_yes": (c(fl, "Y") + c(fl, "U")) / len(fl),
                       "unflagged_yes_upper95": C.wilson(c(un, "Y"), len(un))[1],
                       "flagged_U_with_open_marker": int(((fl["label"] == "U") & fl["open"]).sum()),
                       "flagged_Y_with_open_marker": int(((fl["label"] == "Y") & fl["open"]).sum()),
                       "flagged_Y_without_open_marker": int(((fl["label"] == "Y") & ~fl["open"]).sum()),
                       "flagged_without_marker": int((~fl["open"]).sum())}
    (ROOT / "results" / "posthoc.json").write_text(json.dumps(R, indent=1, sort_keys=True), encoding="utf-8")
    print(json.dumps(R, indent=1))


if __name__ == "__main__":
    main()
