"""AMENDMENT_1 analysis of the human check. The frozen analysis.py still produces the raw counts."""
import gzip
import json

from scipy.stats import beta

from analysis import phase_group, year_group
from common import LOCAL, RESULTS, ROOT, write_json
from rules import TIER_A, TIER_B

SHEET = ROOT / "human_check" / "human_check_sheet_A1.xlsx"
R_RULES, C_RULES = ("R1", "R2", "R3", "R4"), ("C1", "C2", "C3", "C4")


def read_verdicts(path=SHEET):
    if not path.exists():
        return {}
    from openpyxl import load_workbook
    out = {}
    for row in load_workbook(path, read_only=True)["check"].iter_rows(min_row=2, values_only=True):
        if row[7] not in (None, ""):
            v = float(row[7])
            if v not in (1, 2, 3, 4):
                raise ValueError(f"item {row[0]}: verdict {row[7]!r}")
            out[int(row[0])] = int(v)
    return out


def clopper_pearson(x, n):
    return [0.0 if x == 0 else float(beta.ppf(0.025, x, n - x + 1)),
            1.0 if x == n else float(beta.ppf(0.975, x + 1, n - x))]


def confirmed_share(trials, rules, checked, variant="base"):
    """checked: {(nct, rule): 1/0} for the one flag looked at in each base-flagged Tier A trial.

    k counts trials with a confirmed flag. k_upper adds trials whose checked flag was not confirmed,
    or that were not checked, but that have flags nobody looked at. No sampling interval applies.
    """
    n = k = open_ = 0
    for t in trials:
        tally = t["tally"][variant]
        if not any(r in tally for r in rules):
            continue
        n += 1
        flagged = [r for r in rules if tally.get(r, [0, 0])[1]]
        if not flagged:
            continue
        if any(checked.get((t["nct"], r)) for r in flagged):
            k += 1
        elif any((t["nct"], r) not in checked or tally[r][1] > 1 for r in flagged):
            open_ += 1
    return {"k": k, "n": n, "pct": 100 * k / n if n else None,
            "k_upper": k + open_, "pct_upper": 100 * (k + open_) / n if n else None}


def analyse(trials, key, verdicts):
    missing = sum(1 for i in key if i["item"] not in verdicts)
    if missing:
        return {"status": "PENDING human check", "items_without_verdict": missing, "items": len(key)}
    out = {"status": "complete",
           "controls": {str(v): sum(1 for i in key if i["control"] and verdicts[i["item"]] == v)
                        for v in range(1, 5)}}
    flagged = [i for i in key if not i["control"]]
    for label, yes in (("main", (1,)), ("cannot_decide_confirmed", (1, 4))):
        checked = {(i["nct"], i["rule"]): int(verdicts[i["item"]] in yes) for i in flagged if i["rule"] in TIER_A}
        block = {"tierA": confirmed_share(trials, TIER_A, checked),
                 "tierA_R": confirmed_share(trials, R_RULES, checked),
                 "tierA_C": confirmed_share(trials, C_RULES, checked)}
        share_ok = sum(checked.values()) / len(checked) if checked else None
        block["share_of_flagged_tierA_trials_confirmed"] = share_ok
        block["automatic_flags_reliable"] = share_ok is not None and share_ok >= 0.5
        block["tierA_per_rule"] = {r: {"flagged_trials": sum(1 for _, x in checked if x == r),
                                       "confirmed_trials": sum(v for (_, x), v in checked.items() if x == r)}
                                   for r in TIER_A}
        block["tierB_per_rule"] = {}
        for r in TIER_B:
            vals = [int(verdicts[i["item"]] in yes) for i in flagged if i["rule"] == r]
            if not vals:
                continue
            x, n = sum(vals), len(vals)
            n_flag = sum(1 for t in trials if t["tally"]["base"].get(r, [0, 0])[1])
            n_elig = sum(1 for t in trials if r in t["tally"]["base"])
            ci = clopper_pearson(x, n) if n < n_flag else [x / n, x / n]
            scale = 100 * n_flag / n_elig
            block["tierB_per_rule"][r] = {
                "checked_trials": n, "confirmed": x, "share_of_flagged": x / n, "interval95": ci,
                "flagged_trials": n_flag, "eligible_trials": n_elig,
                "pct_of_eligible": scale * x / n, "pct_interval95": [scale * ci[0], scale * ci[1]]}
        for variant in ("half_delta", "no_tolerance"):
            block[variant] = confirmed_share(trials, TIER_A, checked, variant)
        groups = {"phase3_including_phase2_3": [t for t in trials if "PHASE3" in t["phases"]],
                  "phase3_only": [t for t in trials if t["phases"] == ["PHASE3"]]}
        for name, fn in (("year", lambda t: year_group(t["year"])), ("sponsor", lambda t: t["sponsor"]),
                         ("phase", lambda t: phase_group(t["phases"]))):
            for t in trials:
                groups.setdefault(f"{name}: {fn(t)}", []).append(t)
        block["subgroups"] = {g: confirmed_share(v, TIER_A, checked) for g, v in groups.items()}
        out[label] = block
    return out


def main():
    with gzip.open(LOCAL / "trials.jsonl.gz", "rt", encoding="utf-8") as fh:
        trials = [json.loads(line) for line in fh]
    key = json.loads((LOCAL / "answer_key_a1.json").read_text(encoding="utf-8"))
    res = analyse(trials, key, read_verdicts())
    write_json(RESULTS / "results_a1.json", res)
    print(json.dumps(res)[:4000])


if __name__ == "__main__":
    main()
