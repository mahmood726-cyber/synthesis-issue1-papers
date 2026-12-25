"""POST HOC additions 3 (25 December 2026, after the second fresh review; see DEVIATIONS.md). Frozen files untouched.
usage: python code/posthoc3.py --zip PATH [--out results/posthoc3.json]
The frozen run builds the sponsor universe for the bootstrap, and the within-sponsor record order for the permutation,
from the row order of a database query, which is not fixed. Point estimates do not depend on it; bootstrap limits and the
permutation summary do. Here (1) records are sorted by sponsor key and registry identifier, so the same seed gives the
same result in every run; (2) the primary and crude estimates and the permutation check are repeated with that order
for seeds 50 to 59, to measure Monte Carlo variation."""
import argparse
import json
import os
import sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import analyse as A  # noqa: E402
import common as C  # noqa: E402
import run as RUN  # noqa: E402

SEEDS = list(range(50, 60))


def r6(v):
    return round(float(v), 6)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--zip", default=os.environ.get("AACT_ZIP"))
    ap.add_argument("--workdir", default=None)
    ap.add_argument("--out", default=os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "results", "posthoc3.json"))
    a = ap.parse_args()
    df, flow = C.load_cohort(a.zip, a.workdir)
    df["ex"] = df["restr"]
    m = df[df["main"]].sort_values(["skey", "nct_id"], kind="mergesort").reset_index(drop=True)
    mm = m[m.skey.isin(RUN.mixed_keys(m))]
    R = {"sorted_by": "skey, nct_id", "seeds": SEEDS, "reps": RUN.REPS, "perm": RUN.PERM, "per_seed": []}
    for sd in SEEDS:
        p = A.rd_with_ci(m, m, "linked_result", "ex", ("skey",), RUN.REPS, sd, True)
        c = A.rd_with_ci(m, m, "linked_result", "ex", ("skey",), RUN.REPS, sd, False)
        null = A.permutation_null(mm, "linked_result", "ex", RUN.PERM, sd)
        pv = (1 + (np.abs(null) >= abs(p["est"])).sum()) / (1 + len(null))
        R["per_seed"].append({"seed": sd, "primary_est": r6(p["est"]), "primary_lo": r6(p["lo"]), "primary_hi": r6(p["hi"]),
                              "crude_lo": r6(c["lo"]), "crude_hi": r6(c["hi"]),
                              "perm_lo": r6(np.percentile(null, 2.5)), "perm_hi": r6(np.percentile(null, 97.5)), "perm_p": r6(pv)})
    ps = R["per_seed"]
    R["primary_sorted_seed50"] = {k: ps[0][k] for k in ("primary_est", "primary_lo", "primary_hi", "crude_lo", "crude_hi", "perm_p")}
    for key in ("primary_lo", "primary_hi", "crude_lo", "crude_hi", "perm_p"):
        v = [x[key] for x in ps]
        R[key + "_range"] = [min(v), max(v)]
    os.makedirs(os.path.dirname(os.path.abspath(a.out)), exist_ok=True)
    with open(a.out, "w", encoding="utf-8") as f:
        json.dump(R, f, indent=1, sort_keys=True)
    print("wrote", a.out)


if __name__ == "__main__":
    main()
