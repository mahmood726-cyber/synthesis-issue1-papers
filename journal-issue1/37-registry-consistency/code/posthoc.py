"""POST HOC analyses (added 16 December 2026 after a review, before any human verdict). No frozen rule changes.

1. Wider ratio list: analyses classed "unknown" whose effect type contains the whole word ratio(s) are
   passed to the frozen R3, R5 and R6 under a canonical ratio name.
2. Structure of the C6 flags.
3. Tier A denominator using only the rules that raised at least one flag.
"""
import gzip
import json
import re
from collections import Counter

from common import LOCAL, RESULTS, effect_class, iter_studies, write_json
from rules import analysis_checks, BASE, check_study, get, pick_denoms

WORD = re.compile(r"\bratios?\b", re.I)


def wider_name(param_type, method):
    """Canonical ratio name for a wider-list analysis, or None if it is not on the wider list."""
    if param_type is None or effect_class(param_type) != "unknown" or not WORD.search(param_type):
        return None
    s = param_type.lower()
    if any(t in s for t in ("geometric", "gmt", "gmc", "gmean", "glsm", "gls mean")):
        return "geometric mean ratio"
    if "hazard" in s:
        return "hazard ratio"
    if "odds" in s:
        return "odds ratio"
    return "risk ratio"  # a ratio with no log-symmetry assumption: R3 and R6 only


def main():
    out = Counter()
    trials_by_rule = {r: set() for r in ("R3", "R5", "R6")}
    for s in iter_studies():
        nct = s["protocolSection"]["identificationModule"]["nctId"]
        outcomes = get(s, "resultsSection", "outcomeMeasuresModule", "outcomeMeasures") or []
        for oi, o in enumerate(outcomes):
            if o.get("type") != "PRIMARY":
                continue
            for ai, a in enumerate(o.get("analyses") or []):
                pt = a.get("paramType")
                if pt is not None and "ratio" in pt.lower() and not WORD.search(pt):
                    cls = effect_class(pt)
                    if cls in ("unknown", "excluded"):
                        out["substring_not_word_" + cls] += 1
                name = wider_name(pt, a.get("statisticalMethod"))
                if not name:
                    continue
                out["wider_analyses"] += 1
                for ck in analysis_checks({**a, "paramType": name}, oi, ai, BASE):
                    if ck.rule in trials_by_rule:
                        out["eligible_" + ck.rule] += 1
                        if ck.flag:
                            out["flags_" + ck.rule] += 1
                            trials_by_rule[ck.rule].add(nct)
        checks = list(check_study(s))
        if any(c.rule == "C6" and c.flag for c in checks):
            flow = get(s, "resultsSection", "participantFlowModule") or {}
            periods = flow.get("periods") or []
            n_flow = max(len(flow.get("groups") or []),
                         max((len(m.get("achievements") or []) for p in periods[:1]
                              for m in p.get("milestones") or []), default=0))
            primary = {i: o for i, o in enumerate(outcomes) if o.get("type") == "PRIMARY"}
            for c in checks:
                if c.rule != "C6" or not c.flag:
                    continue
                den = pick_denoms(primary[c.key[0]].get("denoms")) or {}
                out["c6_flags"] += 1
                out["c6_at_least_twice"] += c.info["total"] >= 2 * c.info["started"]
                out["c6_more_groups_than_flow"] += len(den) > n_flow
                out["c6_more_than_one_period"] += len(periods) > 1

    with gzip.open(LOCAL / "trials.jsonl.gz", "rt", encoding="utf-8") as fh:
        T = [json.loads(line) for line in fh]
    a_rules = ("R1", "R2", "R3", "R4", "C1", "C2", "C3", "C4")
    flagged_a = {t["nct"] for t in T if any(t["tally"]["base"].get(r, [0, 0])[1] for r in a_rules)}
    r3_before = {t["nct"] for t in T if t["tally"]["base"].get("R3", [0, 0])[1]}
    firing = [r for r in a_rules if any(t["tally"]["base"].get(r, [0, 0])[1] for t in T)]
    for r in ("R3", "R5", "R6"):
        before = {t["nct"] for t in T if t["tally"]["base"].get(r, [0, 0])[1]}
        out["new_trials_" + r] = len(trials_by_rule[r] - before)
    out["wider_trials_R3_total"] = len(r3_before | trials_by_rule["R3"])
    out["wider_tierA_trials"] = len(flagged_a | trials_by_rule["R3"])
    out["tierA_denominator_firing_rules_only"] = sum(any(r in t["tally"]["base"] for r in firing) for t in T)
    out["tierA_trials"] = len(flagged_a)
    keys = ["wider_analyses", "substring_not_word_unknown", "substring_not_word_excluded"]
    keys += [f"{a}_{r}" for r in ("R3", "R5", "R6") for a in ("eligible", "flags", "new_trials")]
    write_json(RESULTS / "posthoc.json", {**{k: 0 for k in keys}, **out})
    print((RESULTS / "posthoc.json").read_text())


if __name__ == "__main__":
    main()
