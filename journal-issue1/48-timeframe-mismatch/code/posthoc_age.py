"""Post hoc (26 December 2026, after the independent review of 25 December): age-like wording read as a duration.
Parser 1.1 (code/common.py, frozen, primary) is NOT changed. This script defines a clearly labelled post hoc parser 1.2 as a
SENSITIVITY ANALYSIS only: it additionally sets aside durations that are age or eligibility phrases with the unit after the number
("N years of age", "N years and older", "older than N years", "younger than N years").
"over N years" is ambiguous (it can be a real duration) and is counted separately, not set aside.
usage: python code/posthoc_age.py  -> results/posthoc_age.json (counts only; no record text, no identifiers)"""
import json
import pathlib
import re

import pandas as pd

import common as C

ROOT = pathlib.Path(__file__).resolve().parents[1]
AGE_AFTER_RX = re.compile(r"^\s*(?:of age|(?:and|or)\s+(?:older|above|over|up)|\+|and\s+(?:up|upwards))(?![a-z])")
AGE_BEFORE_RX = re.compile(r"(?<![a-z])(?:older than|younger than|elder than|over the age of|under the age of)\s*$")
OVER_BEFORE_RX = re.compile(r"(?<![a-z])(?:over|more than|above|greater than|under|below|less than)\s*$")


def age_like(t, e):
    return bool(AGE_AFTER_RX.match(t[e["end"]:]) or AGE_BEFORE_RX.search(t[max(0, e["start"] - 40):e["start"]]))


def over_like(t, e):
    return bool(OVER_BEFORE_RX.search(t[max(0, e["start"] - 12):e["start"]])) and e["unit"] == "year"


def classify(text):
    """Return (cat_v11, U_v11, U_v12, has_age_like_kept, has_over_year_kept) for one time-frame text."""
    cat, u11 = C.parse_time_frame(text)
    if cat != "parseable":
        return cat, None, None, False, False
    t = C.normalise(text)
    ex = C._expressions(t, False, C.MONTH_DAYS, C.YEAR_DAYS)
    kept = [e for e in ex if not C._excluded(t, e)]
    k12 = [e for e in kept if not age_like(t, e)]
    u12 = max(e["days"] for e in k12) if k12 else None
    top = max(kept, key=lambda e: e["days"])
    return cat, u11, u12, age_like(t, top), over_like(t, top)


def main():
    st = pd.read_csv(ROOT / "data" / "st.csv", parse_dates=["start_date", "pcd"], dtype={"nct_id": str})
    st["interval"] = (st["pcd"] - st["start_date"]).dt.days.astype(float)
    po = pd.read_csv(ROOT / "data" / "po.csv", dtype={"nct_id": str, "time_frame": str})
    flags = pd.read_csv(ROOT / "data" / "study_flags.csv", dtype={"nct_id": str})
    flags["flag"] = flags["flag"].astype(bool)
    po = po[po["nct_id"].isin(flags["nct_id"])].copy()
    m = {t: classify(t) for t in po["time_frame"].drop_duplicates()}
    for i, nm in enumerate(("cat", "u11", "u12", "age_top", "over_top")):
        po[nm] = po["time_frame"].map(lambda t: m[t][i])
    # independent recount of the primary result under 1.1 must equal the stored flags
    p11 = po[po["cat"] == "parseable"].groupby("nct_id")["u11"].max()
    iv = st.set_index("nct_id")["interval"]
    f11 = (p11 > iv.reindex(p11.index) + C.TOLERANCE_DAYS)
    assert int(f11.sum()) == int(flags["flag"].sum()) and len(p11) == len(flags), "1.1 recount differs from stored flags"
    p12 = po[po["u12"].notna()].groupby("nct_id")["u12"].max()
    f12 = (p12 > iv.reindex(p12.index) + C.TOLERANCE_DAYS)
    lo, hi = C.wilson(int(f12.sum()), len(p12))
    ft = flags.loc[flags["flag"], "nct_id"]
    # flagged studies whose flagging outcome (longest duration) is age-like / over-N-years
    top = po[po["cat"] == "parseable"].sort_values(["nct_id", "u11"], ascending=[True, False]).groupby("nct_id").first()
    age_fl = int(top.loc[top.index.isin(ft), "age_top"].sum())
    over_fl = int(top.loc[top.index.isin(ft), "over_top"].sum())
    R = {"parser_v1_2_post_hoc": {"n": int(len(p12)), "flagged": int(f12.sum()), "prop": f12.mean(), "lo": lo, "hi": hi},
         "flagged_v1_1": int(flags["flag"].sum()), "denominator_v1_1": int(len(flags)),
         "flagged_with_age_like_flagging_duration": age_fl,
         "flagged_with_over_n_years_flagging_duration": over_fl,
         "flagged_v1_1_not_flagged_v1_2": int((f11[f11].index.difference(f12[f12].index)).size),
         "studies_lost_from_denominator_v1_2": int(len(p11) - len(p12))}
    (ROOT / "results" / "posthoc_age.json").write_text(json.dumps(R, indent=1, sort_keys=True), encoding="utf-8")
    print(json.dumps(R, indent=1))


if __name__ == "__main__":
    main()
