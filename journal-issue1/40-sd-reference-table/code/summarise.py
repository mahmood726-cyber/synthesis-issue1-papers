"""Secondary outcomes and the summaries the paper quotes. Run after extract.py."""
import json, statistics
from collections import Counter

from common import RESULTS, ROOT, load, read_csv, write_csv

OUTCOME_ORDER = ["SBP", "DBP", "LDL", "HBA1C", "WALK"]
CELL = ("outcome", "population", "value_type", "setting", "follow_up", "unit")


def key(r, fields=CELL):
    return tuple(r[f] for f in fields)


def main():
    table = read_csv(RESULTS / "table.csv")
    rows = load(ROOT / "data" / "rows.json")
    primary = [r for r in table if r["source"] == "SD"]
    write_csv(RESULTS / "table_primary.csv", primary)
    med = {(key(r), r["source"]): float(r["median"]) for r in table}

    # change versus value at a time point, same outcome, population, setting, follow-up, unit and source
    cv = []
    for r in table:
        if r["value_type"] != "change":
            continue
        other = key(dict(r, value_type="value")), r["source"]
        if other in med:
            cv.append({**{f: r[f] for f in CELL if f != "value_type"}, "source": r["source"], "median_change": float(r["median"]),
                       "median_value": med[other], "difference": round(float(r["median"]) - med[other], 3),
                       "ratio": round(float(r["median"]) / med[other], 3)})
    write_csv(RESULTS / "change_vs_value.csv", cv)

    # reported SD versus SE-derived SD in the same cell
    se = []
    for r in table:
        if r["source"] != "SD" and (key(r), "SD") in med:
            se.append({**{f: r[f] for f in CELL}, "source": r["source"], "median_se_derived": float(r["median"]),
                       "median_sd": med[(key(r), "SD")], "ratio": round(float(r["median"]) / med[(key(r), "SD")], 3)})
    write_csv(RESULTS / "sd_vs_se.csv", se)

    out = {"trial_cells": len(rows), "trials_with_a_cell": len({r["nct"] for r in rows}),
           "cells_with_population": sum(bool(r["populations"]) for r in rows),
           "trials_in_table_population": len({r["nct"] for r in rows if r["populations"]}),
           "table_rows_all_sources": len(table), "primary_rows": len(primary),
           "primary_rows_by_source_all": dict(Counter(r["source"] for r in table))}
    out["by_outcome"] = {}
    for o in OUTCOME_ORDER:
        p = [r for r in primary if r["outcome"] == o]
        out["by_outcome"][o] = {
            "trials_with_a_cell": len({r["nct"] for r in rows if r["outcome"] == o}),
            "primary_rows": len(p),
            "populations": sorted({r["population"] for r in p}),
            "min_trials": min((int(r["trials"]) for r in p), default=0),
            "max_trials": max((int(r["trials"]) for r in p), default=0)}

    def spread(vals):
        v = [float(x) for x in vals]
        return {"n": len(v), "min": min(v), "median": round(statistics.median(v), 3), "max": max(v)} if v else {"n": 0}

    out["p90_over_p10_primary"] = spread(round(float(r["p90"]) / float(r["p10"]), 3) for r in primary)
    out["change_vs_value"] = {o: spread(r["ratio"] for r in cv if r["outcome"] == o and r["source"] == "SD") for o in OUTCOME_ORDER}
    out["change_vs_value_all_sd"] = spread(r["ratio"] for r in cv if r["source"] == "SD")
    out["change_below_value_sd_cells"] = sum(r["ratio"] < 1 for r in cv if r["source"] == "SD")
    out["sd_vs_se"] = {s: spread(r["ratio"] for r in se if r["source"] == s) for s in ("SE of mean", "SE of least squares mean")}

    # sensitivity of the table to the amendment
    old = {(key(r), r["source"]): r for r in read_csv(RESULTS / "v0" / "table.csv")}
    new = {(key(r), r["source"]): r for r in table}
    both = sorted(set(old) & set(new))
    changes = [abs(float(new[k]["median"]) / float(old[k]["median"]) - 1) for k in both]
    out["amendment"] = {"rows_before": len(old), "rows_after": len(new), "rows_in_both": len(both),
                        "only_before": len(set(old) - set(new)), "only_after": len(set(new) - set(old)),
                        "median_abs_change_percent": round(100 * statistics.median(changes), 2),
                        "max_abs_change_percent": round(100 * max(changes), 2),
                        "rows_changed_over_5_percent": sum(c > 0.05 for c in changes)}

    # development check, first rules
    dev = read_csv(RESULTS / "dev_check.csv")
    faults = Counter(f for r in dev if r["correct"] == "0" for f in r["fault"].split(";"))
    out["dev_check"] = {"rows": len(dev), "correct": sum(r["correct"] == "1" for r in dev),
                        "wrong": sum(r["correct"] == "0" for r in dev), "faults": dict(faults)}
    out["counts"] = load(RESULTS / "counts.json")
    out["download"] = {k: v for k, v in load(ROOT / "data" / "manifest.json").items() if k in ("downloaded", "studies")}
    (RESULTS / "summary.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
