"""PROTOCOL.md section 8. Adjusted shares are computed only when every sampled item has a verdict."""
import csv
import gzip
import json
import math
import random

from common import LOCAL, RESULTS, ROOT, write_json
from rules import ALL_RULES, TIER_A, TIER_B

SETS = {"tierA": TIER_A, "tierA_R": ("R1", "R2", "R3", "R4"), "tierA_C": ("C1", "C2", "C3", "C4"),
        "tierB": TIER_B}


def share(k, n):
    return {"k": k, "n": n, "pct": (100 * k / n) if n else None}


def wilson(x, n, z=1.959963984540054):
    if not n:
        return None
    p = x / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [c - h, c + h]


def raw_share(trials, variant, rules):
    elig = [t for t in trials if any(r in t["tally"][variant] for r in rules)]
    k = sum(1 for t in elig if any(t["tally"][variant].get(r, [0, 0])[1] for r in rules))
    return share(k, len(elig))


def phase_group(p):
    return "/".join(p) if p else "not given"


def year_group(y):
    if y is None:
        return "not given"
    return "to 2012" if y <= 2012 else "2013-2016" if y <= 2016 else "2017-2019" if y <= 2019 else "2020 on"


def read_verdicts():
    """{item: verdict 1-4} from the filled sheet, or {}."""
    path = ROOT / "human_check" / "human_check_sheet.xlsx"
    if not path.exists():
        return {}
    from openpyxl import load_workbook
    ws = load_workbook(path, read_only=True)["check"]
    out = {}
    for row in ws.iter_rows(min_row=2, values_only=True):
        if row[7] not in (None, ""):
            v = int(row[7])
            if v not in (1, 2, 3, 4):
                raise ValueError(f"item {row[0]}: verdict {row[7]!r}")
            out[int(row[0])] = v
    return out


def adjusted(trials, variant, rules, checked, counts, draws=2000, seed=20261218):
    """checked: {(nct, rule, key): 1/0}; counts: {rule: (confirmed, checked)}."""
    p = {r: (c / n) for r, (c, n) in counts.items() if n}
    rows, n_elig = [], 0
    for t in trials:
        tally = t["tally"][variant]
        if not any(r in tally for r in rules):
            continue
        n_elig += 1
        if variant == "base":
            flags = [(f["rule"], tuple(f["key"])) for f in t["flags"]]
        else:
            flags = [(r, tuple(k)) for r, k in t.get("vflags", {}).get(variant, [])]
        flags = [(r, k) for r, k in flags if r in rules]
        if not flags:
            continue
        known, unknown = 1.0, {}
        for r, k in flags:
            v = checked.get((t["nct"], r, k))
            if v is None:
                unknown[r] = unknown.get(r, 0) + 1
            else:
                known *= 1 - v
        rows.append((known, tuple(sorted(unknown.items()))))
    patterns = {}
    for row in rows:
        patterns[row] = patterns.get(row, 0) + 1

    def total(pr):
        s = 0.0
        for (known, unk), m in patterns.items():
            q = known
            for r, c in unk:
                q *= (1 - pr[r]) ** c
            s += m * (1 - q)
        return 100 * s / n_elig

    if not n_elig:
        return None
    rng = random.Random(seed)
    unchecked_rules = sorted({r for (_, unk) in patterns for r, _ in unk})
    sims = []
    for _ in range(draws):
        pr = dict(p)
        for r in unchecked_rules:
            c, n = counts[r]
            pr[r] = rng.betavariate(c + 0.5, n - c + 0.5)
        sims.append(total(pr))
    sims.sort()

    def pct(q):
        h = (len(sims) - 1) * q
        lo = int(h)
        return sims[lo] + (h - lo) * (sims[min(lo + 1, len(sims) - 1)] - sims[lo])

    return {"pct": total(p), "interval": [pct(0.025), pct(0.975)], "n_eligible": n_elig}


def adjusted_block(trials, key, verdicts):
    """All adjusted results, or a note that the human check is not complete."""
    flagged = [i for i in key if not i["control"]]
    missing = sum(1 for i in key if i["item"] not in verdicts)
    if missing:
        return {"status": "PENDING human check", "items_without_verdict": missing, "items": len(key)}
    out = {"status": "complete",
           "controls": {str(v): sum(1 for i in key if i["control"] and verdicts[i["item"]] == v) for v in range(1, 5)}}
    for label, confirmed in (("main", (1,)), ("cannot_decide_confirmed", (1, 4))):
        checked = {(i["nct"], i["rule"], tuple(i["key"])): int(verdicts[i["item"]] in confirmed) for i in flagged}
        counts, per_rule = {}, {}
        for r in ALL_RULES:
            vals = [checked[(i["nct"], i["rule"], tuple(i["key"]))] for i in flagged if i["rule"] == r]
            counts[r] = (sum(vals), len(vals))
            per_rule[r] = {"checked": len(vals), "confirmed": sum(vals), "wilson95": wilson(sum(vals), len(vals)),
                           "unreliable": bool(vals) and sum(vals) / len(vals) < 0.5}
        nflags = {r: sum(t["tally"]["base"].get(r, [0, 0])[1] for t in trials) for r in TIER_A}
        w = sum(n for r, n in nflags.items() if counts[r][1])
        pooled = sum(n * counts[r][0] / counts[r][1] for r, n in nflags.items() if counts[r][1]) / w if w else None
        block = {"per_rule": per_rule, "pooled_tierA_precision": pooled,
                 "reliable": pooled is not None and pooled >= 0.5}
        for name, rules in SETS.items():
            if name != "tierB" and not block["reliable"]:
                continue  # no adjusted Tier A rate is given as a finding
            block[name] = adjusted(trials, "base", rules, checked, counts)
        if label == "main" and block["reliable"]:
            for variant in ("half_delta", "no_tolerance", "r6_around_005"):
                block[variant] = adjusted(trials, variant, TIER_B if variant == "r6_around_005" else TIER_A,
                                          checked, counts)
            block["phase3_only"] = adjusted([t for t in trials if "PHASE3" in t["phases"]], "base",
                                            TIER_A, checked, counts)
        out[label] = block
    return out


def main():
    with gzip.open(LOCAL / "trials.jsonl.gz", "rt", encoding="utf-8") as fh:
        trials = [json.loads(line) for line in fh]
    res = {"n_trials": len(trials), "rules": {}, "raw": {}, "coverage": {}, "sensitivity_raw": {},
           "descriptive_tierA": {}}
    for r in ALL_RULES:
        t = [x["tally"]["base"][r] for x in trials if r in x["tally"]["base"]]
        res["rules"][r] = {"eligible_units": sum(a for a, _ in t), "flags": sum(b for _, b in t),
                           "trials_eligible": len(t), "trials_flagged": sum(1 for _, b in t if b)}
    for name, rules in SETS.items():
        res["raw"][name] = raw_share(trials, "base", rules)
    for k in ("n_primary", "n_primary_with_analysis", "n_primary_analyses"):
        res["coverage"][k] = sum(t[k] for t in trials)
    res["coverage"]["trials_with_primary_analysis"] = sum(1 for t in trials if t["n_primary_analyses"])
    res["coverage"]["trials_without_tierA_check"] = len(trials) - res["raw"]["tierA"]["n"]
    for variant in ("half_delta", "no_tolerance", "r6_around_005"):
        res["sensitivity_raw"][variant] = {
            "tierA": raw_share(trials, variant, TIER_A), "tierB": raw_share(trials, variant, TIER_B),
            "flags": {r: sum(t["tally"][variant].get(r, [0, 0])[1] for t in trials) for r in ALL_RULES}}
    p3 = [t for t in trials if "PHASE3" in t["phases"]]
    res["sensitivity_raw"]["phase3_only"] = {n: raw_share(p3, "base", r) for n, r in SETS.items()}
    res["sensitivity_raw"]["phase3_only"]["n_trials"] = len(p3)
    for label, fn in (("year_results_first_posted", lambda t: year_group(t["year"])),
                      ("lead_sponsor_class", lambda t: t["sponsor"]),
                      ("phase", lambda t: phase_group(t["phases"]))):
        groups = {}
        for t in trials:
            groups.setdefault(fn(t), []).append(t)
        res["descriptive_tierA"][label] = {g: {"trials": len(v), **raw_share(v, "base", TIER_A)}
                                           for g, v in sorted(groups.items())}
    keyfile = LOCAL / "answer_key.json"
    res["adjusted"] = (adjusted_block(trials, json.loads(keyfile.read_text(encoding="utf-8")), read_verdicts())
                       if keyfile.exists() else {"status": "PENDING sample"})
    write_json(RESULTS / "results.json", res)
    with open(RESULTS / "table_rules.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["rule", "eligible_units", "flags", "trials_eligible", "trials_flagged"])
        for r, v in res["rules"].items():
            w.writerow([r, v["eligible_units"], v["flags"], v["trials_eligible"], v["trials_flagged"]])
    print(json.dumps({k: res[k] for k in ("n_trials", "rules", "raw", "coverage", "sensitivity_raw",
                                          "descriptive_tierA", "adjusted")}))


if __name__ == "__main__":
    main()
