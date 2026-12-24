"""Step 4: apply the frozen rules once. Writes per-trial rows (local) and aggregate counts."""
import gzip
import json
import sys
from collections import Counter

from common import LOCAL, RESULTS, iter_studies, nct_of, verify_snapshot, write_json
from rules import SWITCHES, evaluate

PER_TRIAL = LOCAL / "trials.jsonl.gz"
OUT = RESULTS / "results_code.json"


def kn(rows, test):
    return {"k": sum(bool(test(r)) for r in rows), "n": len(rows)}


def year_group(y):
    if y is None:
        return "not given"
    return "to 2012" if y <= 2012 else "2013-2016" if y <= 2016 else "2017-2019" if y <= 2019 else "2020 on"


def usable(r):
    return r["a"] or r["b"]


def summarise(rows):
    out = {"strata": {h: sum(r["stratum"] == h for r in rows) for h in "ABN"},
           "routes": {"A_only": sum(r["a"] and not r["b"] for r in rows),
                      "B_only": sum(r["b"] and not r["a"] for r in rows),
                      "both": sum(r["a"] and r["b"] for r in rows),
                      "neither": sum(not usable(r) for r in rows)},
           "usable": kn(rows, usable), "route_A": kn(rows, lambda r: r["a"]),
           "route_B": kn(rows, lambda r: r["b"]),
           "comparator_identified": kn(rows, lambda r: r["comparator"]),
           "comparator_among_usable": kn([r for r in rows if usable(r)], lambda r: r["comparator"]),
           "any_primary_usable": kn(rows, lambda r: r["n_primary_usable"] > 0),
           "all_primary_outcomes": {"k": sum(r["n_primary_usable"] for r in rows),
                                    "n": sum(r["n_primary"] for r in rows)}}
    keys = {"measure": lambda r: r["measure"], "phase": lambda r: "/".join(r["phases"]) or "not given",
            "sponsor": lambda r: r["sponsor"], "year": lambda r: year_group(r["year"]),
            "design": lambda r: r["design"]}
    for name, key in keys.items():
        groups = {}
        for r in rows:
            groups.setdefault(key(r), []).append(r)
        out["by_" + name] = {g: dict(kn(v, usable), route_A=sum(r["a"] for r in v),
                                     route_B=sum(r["b"] for r in v)) for g, v in groups.items()}
    sens = {sw: kn(rows, lambda r: r["variants"][sw]) for sw in SWITCHES}
    sens["crossover_removed"] = kn([r for r in rows if not r["crossover"]], usable)
    sens["phase_3_and_4_only"] = kn([r for r in rows if {"PHASE3", "PHASE4"} & set(r["phases"])], usable)
    out["sensitivity"] = sens
    return out


def main(studies=None, per_trial=PER_TRIAL, out=OUT):
    if studies is None:
        if out.exists():
            sys.exit("the rules have already been run")
        verify_snapshot()
        studies = iter_studies()
    rows, excluded, n = [], Counter(), 0
    for s in studies:
        n += 1
        r = evaluate(s)
        if r is None:
            excluded["no primary outcome measure in the results section"] += 1
            continue
        r["nct"] = nct_of(s)
        rows.append(r)
    rows.sort(key=lambda r: r["nct"])
    per_trial.parent.mkdir(parents=True, exist_ok=True)
    with open(per_trial, "wb") as raw, gzip.GzipFile(fileobj=raw, mode="wb", mtime=0) as fh:
        for r in rows:
            fh.write((json.dumps(r, sort_keys=True) + "\n").encode("utf-8"))
    res = dict(summarise(rows), n_records=n, n_eligible=len(rows), excluded=dict(excluded))
    write_json(out, res)
    print(json.dumps({k: res[k] for k in ("n_records", "n_eligible", "excluded", "strata", "routes", "sensitivity")},
                     indent=1))
    return res


if __name__ == "__main__":
    main()
