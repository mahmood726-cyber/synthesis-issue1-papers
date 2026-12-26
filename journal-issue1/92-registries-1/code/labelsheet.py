"""Step 3 of the frozen run: prepare a BLINDED label sheet for human raters (no model score, no stratum, no gold flag on the sheet).
The key (stratum and score per pair) is written to a separate folder that is git-ignored and must not be opened by the analyst or the drafter.
usage: python -I code/labelsheet.py <data_dir> <results_json> <sheet_dir> <key_dir>
Design (fixed in PROTOCOL.md section 8): 40 unlinked pairs above the threshold, 30 unlinked pairs below it from the 1,000 best-scoring trials under the threshold,
20 unlinked pairs from all lower-ranked trials, 20 known (gold) pairs; all random draws seeded with SEED + 100. Frozen: covered by PROTOCOL.sha256."""
import csv
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import SEED

N_ABOVE, N_NEAR, N_FAR, N_GOLD, NEAR_POOL = 40, 30, 20, 20, 1000
COLS = ["pair_id", "CTIS_number", "CTIS_titles", "CTIS_sponsor", "CTIS_phase", "CTIS_enrolment", "CTIS_start_year",
        "NCT_number", "CTG_brief_title", "CTG_official_title", "CTG_lead_sponsor", "CTG_phase", "CTG_enrolment", "CTG_start_date",
        "rater1_verdict", "rater1_relation", "rater1_looked_up_registry", "rater2_verdict", "rater2_relation", "rater2_looked_up_registry"]


def main(data_dir, results_json, sheet_dir, key_dir):
    res = json.load(open(results_json, encoding="utf-8"))
    thr = res["matcher"]["implied_prevalence"]["threshold"]
    ub = pd.read_parquet(os.path.join(data_dir, "unlinked_best.parquet")).sort_values(["s", "ct"], ascending=[False, True]).reset_index(drop=True)
    C = pd.read_parquet(os.path.join(data_dir, "ctis.parquet")).set_index("ct")
    G = pd.read_parquet(os.path.join(data_dir, "ctg.parquet")).set_index("nct_id")
    gold = json.load(open(os.path.join(data_dir, "gold.json")))
    rng = np.random.default_rng(SEED + 100)
    above = ub[ub.s >= thr]
    below = ub[ub.s < thr]
    near = below.iloc[:NEAR_POOL]
    far = below.iloc[NEAR_POOL:]
    pick = lambda df, n: df.iloc[np.sort(rng.choice(len(df), size=min(n, len(df)), replace=False))]
    items = []
    for name, df, n in (("unlinked_above", above, N_ABOVE), ("unlinked_below_near", near, N_NEAR), ("unlinked_below_far", far, N_FAR)):
        for r in pick(df, n).itertuples():
            items.append((name, r.ct, r.nct, float(r.s)))
    pairs = sorted({(b, a) for route in gold.values() for a, b in route})
    sel = rng.choice(len(pairs), size=min(N_GOLD, len(pairs)), replace=False)
    for i in sorted(sel):
        items.append(("known_link", pairs[i][0], pairs[i][1], float("nan")))
    order = rng.permutation(len(items))
    os.makedirs(sheet_dir, exist_ok=True)
    os.makedirs(key_dir, exist_ok=True)
    cut = lambda s, n=500: (str(s) if s is not None and str(s) != "nan" else "")[:n]
    with open(os.path.join(sheet_dir, "label_sheet.csv"), "w", newline="", encoding="utf-8") as fs, open(os.path.join(key_dir, "key.csv"), "w", newline="", encoding="utf-8") as fk:
        ws, wk = csv.writer(fs), csv.writer(fk)
        ws.writerow(COLS)
        wk.writerow(["pair_id", "stratum", "ctis", "nct", "score", "threshold"])
        for n, j in enumerate(order, 1):
            stratum, ct, nct, s = items[j]
            pid = "P%03d" % n
            c, g = C.loc[ct], G.loc[nct]
            ws.writerow([pid, ct, cut(c.titles_full, 600), cut(c.sponsor_raw), cut(c.phase_raw), cut(c.enrol), cut(c.start_year),
                         nct, cut(g.brief_title), cut(g.official_title), cut(g.lead), cut(g.phase), cut(g.enrollment), cut(g.start_date), "", "", "", "", "", ""])
            wk.writerow([pid, stratum, ct, nct, s, thr])
    print("pairs", len(items))


if __name__ == "__main__":
    main(*sys.argv[1:5])
