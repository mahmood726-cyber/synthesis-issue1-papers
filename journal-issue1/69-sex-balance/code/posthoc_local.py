"""Post hoc analyses P1, P3, P5 from the local per-trial rows (data/ is not shipped). Writes results/posthoc_local.json
(aggregates only). Usage: python code/posthoc_local.py"""
import csv, json, math, pathlib
import numpy as np
import posthoc_lib as L

ROOT = pathlib.Path(__file__).resolve().parents[1]
EDGES = [0.0, 1e-6, 1e-3, 0.01, 0.05, 0.2, 0.5, 1.0000001]
LABELS = ["below 0.000001", "0.000001 to below 0.001", "0.001 to below 0.01", "0.01 to below 0.05",
          "0.05 to below 0.2", "0.2 to below 0.5", "0.5 and above"]
THR = EDGES[1:-1]


def load():
    rows = []
    with open(ROOT / "data" / "rows_private.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            rows.append({"nct": r["nct"], "t": tuple(int(r[k]) for k in ("f1", "m1", "f2", "m2")),
                         "industry": r["industry"] == "True"})
    return rows


def band_table(items):
    """items: list of (p, cum list) -> list of band dicts."""
    out = []
    for i, lab in enumerate(LABELS):
        lo, hi = EDGES[i], EDGES[i + 1]
        o = sum(1 for p, _ in items if lo <= p < hi)
        qs = []
        for _, cum in items:
            c_hi = 1.0 if i == len(LABELS) - 1 else cum[i]          # P(p < hi); all mass below 1.0000001
            c_lo = 0.0 if i == 0 else cum[i - 1]
            qs.append(c_hi - c_lo)
        qs = np.array(qs)
        e, v = float(qs.sum()), float((qs * (1 - qs)).sum())
        a, b = L.poisson_ci(o)
        out.append({"band": lab, "observed": o, "expected": e, "ratio": o / e, "lower95": a / e, "upper95": b / e,
                    "z": (o - e) / math.sqrt(v)})
    return out


def main():
    rows = load()
    items = [L.p_and_cum(*r["t"], THR) for r in rows]
    res = {"trials": len(rows)}
    res["bands_all"] = band_table(items)
    res["check_total_below_0.01"] = {"observed": sum(1 for p, _ in items if p < 0.01),
                                     "expected": float(sum(c[2] for _, c in items))}
    res["check_total_below_0.05"] = {"observed": sum(1 for p, _ in items if p < 0.05),
                                     "expected": float(sum(c[3] for _, c in items))}
    mid = {}
    for name, keep in (("industry", lambda r: r["industry"]), ("not_industry", lambda r: not r["industry"]),
                       ("n_under_100", lambda r: sum(r["t"]) < 100), ("n_100_plus", lambda r: sum(r["t"]) >= 100)):
        sub = [it for r, it in zip(rows, items) if keep(r)]
        mid[name] = [b for b in band_table(sub) if b["band"] == "0.01 to below 0.05"][0] | {"trials": len(sub)}
    res["mid_band_subgroups"] = mid
    # P3 duplicates
    key = lambda t: min(t, (t[2], t[3], t[0], t[1]))
    groups = {}
    for i, r in enumerate(rows):
        groups.setdefault(key(r["t"]), []).append(i)
    dup_sets = [g for g in groups.values() if len(g) > 1]
    in_dup = sorted(i for g in dup_sets for i in g)
    flagged = [i for i, (p, _) in enumerate(items) if p < 0.01]
    keep_idx = [g[0] for g in groups.values()]
    o_u = sum(1 for i in keep_idx if items[i][0] < 0.01)
    e_u = sum(items[i][1][2] for i in keep_idx)
    a, b = L.poisson_ci(o_u)
    exact_ident = {}
    for r in rows:
        exact_ident.setdefault(r["t"], 0)
        exact_ident[r["t"]] += 1
    res["duplicates"] = {
        "trials_in_duplicate_sets": len(in_dup), "duplicate_sets": len(dup_sets),
        "largest_set": max(len(g) for g in dup_sets) if dup_sets else 0,
        "flagged_trials": len(flagged), "flagged_in_duplicate_sets": sum(1 for i in flagged if i in set(in_dup)),
        "informative_trials_in_duplicate_sets": sum(1 for i in in_dup if items[i][1][2] > 0),
        "unique_tables": len(groups), "observed_unique": o_u, "expected_unique": e_u, "ratio_unique": o_u / e_u,
        "lower95_unique": a / e_u, "upper95_unique": b / e_u,
        "trials_in_exact_ordered_duplicate_sets": sum(v for v in exact_ident.values() if v > 1)}
    # flagged tail: duplicates among the 16 extreme
    ext = [i for i, (p, _) in enumerate(items) if p < 1e-6]
    res["duplicates"]["extreme_trials"] = len(ext)
    res["duplicates"]["extreme_in_duplicate_sets"] = sum(1 for i in ext if i in set(in_dup))
    # P5 sponsor ratio of ratios
    ind = [it for r, it in zip(rows, items) if r["industry"]]
    non = [it for r, it in zip(rows, items) if not r["industry"]]
    o1, e1 = sum(1 for p, _ in ind if p < 0.01), sum(c[2] for _, c in ind)
    o2, e2 = sum(1 for p, _ in non if p < 0.01), sum(c[2] for _, c in non)
    rr = (o2 / e2) / (o1 / e1)
    se = math.sqrt(1 / o1 + 1 / o2)
    res["sponsor_ratio_of_ratios"] = {"ratio": rr, "lower95": rr * math.exp(-1.96 * se), "upper95": rr * math.exp(1.96 * se),
                                      "z": math.log(rr) / se}
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results" / "posthoc_local.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
