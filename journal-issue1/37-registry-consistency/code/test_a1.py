"""AMENDMENT_1 sampling and analysis on made-up records. The verdicts here are test values only."""
from analysis_a1 import analyse, clopper_pearson
from rules import TIER_A, TIER_B
from sample_a1 import draw_flags
from test_pipeline import as_trial, records
from test_rules import fl, study


def make():
    recs = records()
    two = study(flow=fl("10", "11", "0", groups=("FG000", "FG001")))  # one trial, two C4 flags
    two["resultsSection"]["participantFlowModule"]["periods"][0]["title"] = "Overall Study"
    recs["NCT99999999"] = two
    return [{**as_trial(n, s), "year": 2020, "sponsor": "OTHER"} for n, s in recs.items()]


def test_one_flag_per_trial_and_rule():
    trials = make()
    flagged = draw_flags(trials)
    assert flagged == draw_flags(trials)
    pairs = [(i["nct"], i["rule"]) for i in flagged]
    assert len(pairs) == len(set(pairs))
    want = {(t["nct"], f["rule"]) for t in trials for f in t["flags"] if f["rule"] in TIER_A}
    assert {p for p in pairs if p[1] in TIER_A} == want
    assert all(sum(i["rule"] == r for i in flagged) <= 8 for r in TIER_B)


def test_analysis():
    trials = make()
    key = [{"item": n, **x} for n, x in enumerate(draw_flags(trials), 1)]
    assert analyse(trials, key, {})["status"] == "PENDING human check"
    n_flagged = sum(any(f["rule"] in TIER_A for f in t["flags"]) for t in trials)
    yes = analyse(trials, key, {i["item"]: 1 for i in key})["main"]
    assert yes["tierA"]["k"] == yes["tierA"]["k_upper"] == n_flagged
    assert yes["automatic_flags_reliable"] is True
    no = analyse(trials, key, {i["item"]: 3 for i in key})["main"]
    assert no["tierA"]["k"] == 0 and no["automatic_flags_reliable"] is False
    multi = sum(any(f["rule"] in TIER_A and sum(g["rule"] == f["rule"] for g in t["flags"]) > 1
                    for f in t["flags"]) for t in trials)
    assert multi >= 1 and no["tierA"]["k_upper"] == multi
    undecided = analyse(trials, key, {i["item"]: 4 for i in key})
    assert undecided["main"]["tierA"]["k"] == 0 and undecided["cannot_decide_confirmed"]["tierA"]["k"] == n_flagged


def test_clopper_pearson():
    assert clopper_pearson(0, 8)[0] == 0 and abs(clopper_pearson(0, 8)[1] - 0.3694) < 1e-3
    assert clopper_pearson(8, 8)[1] == 1
