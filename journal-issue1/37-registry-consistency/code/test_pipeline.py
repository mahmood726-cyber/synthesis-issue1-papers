"""Sampling, sheet text and analysis on made-up records. The verdicts here are test values only."""
from analysis import adjusted_block
from rules import TIER_A, check_study
from run_rules import unit_id
from sample import describe, draw_controls, draw_flags
from test_rules import an, c6, c7, cat, fl, study


def as_trial(nct, s):
    t = {"nct": nct, "phases": ["PHASE3"], "flags": [], "tally": {}}
    units = {}
    for name in ("base", "half_delta", "no_tolerance", "r6_around_005"):
        tally = t["tally"].setdefault(name, {})
        for c in check_study(s):
            x = tally.setdefault(c.rule, [0, 0])
            x[0] += 1
            x[1] += c.flag
            if name == "base":
                if c.unit in ("analysis", "ae_group", "category", "flow_group"):
                    units.setdefault(unit_id(c), []).append((c.rule, c.flag))
                if c.flag:
                    t["flags"].append({"rule": c.rule, "unit": c.unit, "key": list(c.key), "info": c.info})
            elif c.flag:
                t.setdefault("vflags", {}).setdefault(name, []).append([c.rule, list(c.key)])
    t["controls"] = sorted([list(u), sorted(r for r, _ in x)] for u, x in units.items()
                           if not any(f for _, f in x))
    return t


def records():
    full = study(flow=fl("10", "11", "0"), ae=[{"id": "EG000", "title": "A", "deathsNumAffected": "3",
                                                "deathsNumAtRisk": "2"}])
    out = [an(lo="2", hi="1", p="1.5"), cat("11", "10", "C2"), cat("11", "10", "C3"), c6("101"),
           c7([("BG0", "Drug"), ("BG1", "Placebo")], ["60", "41"]), full,
           an("1.50", "1.00", "2.00", p="0.04")]
    for s in out:
        res = s["resultsSection"]
        for o in res.get("outcomeMeasuresModule", {}).get("outcomeMeasures", []):
            o.setdefault("title", "Outcome")
            for cl in o.get("classes", []):
                for c in cl["categories"]:
                    c.setdefault("title", "Yes")
        f = res.get("participantFlowModule")
        if f:
            f["periods"][0].setdefault("title", "Overall Study")
    return {f"NCT{i:08d}": s for i, s in enumerate(out)}


def test_sample_describe_and_analysis():
    recs = records()
    trials = [as_trial(n, s) for n, s in recs.items()]
    flagged = draw_flags(trials)
    controls, pool = draw_controls(trials)
    assert flagged == draw_flags(trials) and pool > 0 and controls
    items = [{"item": i, **x} for i, x in enumerate(flagged + controls, 1)]
    for it in items:
        loc, values, _ = describe(recs[it["nct"]], it)
        assert loc and values
    assert adjusted_block(trials, items, {})["status"] == "PENDING human check"
    all_yes = adjusted_block(trials, items, {i["item"]: 1 for i in items})
    n_flagged = sum(1 for t in trials if any(f["rule"] in TIER_A for f in t["flags"]))
    n_elig = all_yes["main"]["tierA"]["n_eligible"]
    assert abs(all_yes["main"]["tierA"]["pct"] - 100 * n_flagged / n_elig) < 1e-9
    none = adjusted_block(trials, items, {i["item"]: 3 for i in items})
    assert none["main"]["reliable"] is False and "tierA" not in none["main"]
