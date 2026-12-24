"""Hand-written records: for each rule one that flags, one that does not, one at the tolerance edge."""
import pytest

from common import effect_class, read_count, read_num, read_p
from rules import VARIANTS, check_study


def study(analyses=None, ae=None, out=None, base=None, flow=None, model="PARALLEL"):
    res = {}
    if analyses is not None:
        res["outcomeMeasuresModule"] = {"outcomeMeasures": [{"type": "PRIMARY", "analyses": analyses}]}
    if out is not None:
        res["outcomeMeasuresModule"] = {"outcomeMeasures": [out]}
    if ae is not None:
        res["adverseEventsModule"] = {"eventGroups": ae}
    if base is not None:
        res["baselineCharacteristicsModule"] = base
    if flow is not None:
        res["participantFlowModule"] = {"periods": flow}
    return {"protocolSection": {"designModule": {"designInfo": {"interventionModel": model}}},
            "resultsSection": res}


def flags(s, rule, variant="base"):
    return [c.flag for c in check_study(s, VARIANTS[variant]) if c.rule == rule]


def an(est=None, lo=None, hi=None, p=None, ptype="Hazard Ratio (HR)", **kw):
    a = {"paramType": ptype, "ciNumSides": "TWO_SIDED", "ciPctValue": "95",
         "groupIds": ["OG000", "OG001"], "nonInferiorityType": "SUPERIORITY"}
    for k, v in (("paramValue", est), ("ciLowerLimit", lo), ("ciUpperLimit", hi), ("pValue", p)):
        if v is not None:
            a[k] = v
    a.update(kw)
    return study([a])


@pytest.mark.parametrize("rule,bad,good,edge", [
    ("R1", an(lo="2.00", hi="1.00"), an(lo="1.00", hi="2.00"), an(lo="1.02", hi="1.00")),
    ("R2", an("3.00", "1.00", "2.00"), an("1.50", "1.00", "2.00"), an("2.02", "1.00", "2.00")),
    ("R3", an("-0.50", "0.10", "0.90"), an("0.50", "0.10", "0.90"), an("0.50", "-0.01", "0.90")),
    ("R4", an(p="1.5"), an(p="0.04"), an(p="1.1")),
    ("R5", an("1.50", "0.50", "2.00"), an("1.00", "0.50", "2.00"), an("1.0", "0.5", "2.0")),
    ("R6", an("0.70", "0.50", "0.90", p="0.60"), an("0.70", "0.50", "0.90", p="0.01"),
     an("0.80", "0.60", "0.99", p="0.50")),
])
def test_analysis_rules(rule, bad, good, edge):
    assert flags(bad, rule) == [True]
    assert flags(good, rule) == [False]
    assert flags(edge, rule) == [False]


def test_edges_flag_without_tolerance():
    assert flags(an(lo="1.02", hi="1.00"), "R1", "no_tolerance") == [True]
    assert flags(an(lo="1.03", hi="1.00"), "R1") == [True]
    assert flags(an("2.02", "1.00", "2.00"), "R2", "half_delta") == [True]
    assert flags(an("0.50", "-0.02", "0.90"), "R3") == [True]
    assert flags(an(p="1.11"), "R4") == [True]


def test_r6_branches_and_exclusions():
    assert flags(an("1.00", "0.80", "1.20", p="<0.001"), "R6") == [True]
    assert flags(an("1.00", "0.80", "1.20", p="<0.05"), "R6") == []
    assert flags(an("1.00", "0.80", "1.20", p=">0.05"), "R6") == []
    assert flags(an("0.70", "0.50", "0.90", p=">0.5"), "R6") == [True]
    assert flags(an("0.70", "0.50", "0.90", p="0.6", statisticalMethod="Wilcoxon"), "R6") == []
    assert flags(an("0.70", "0.50", "0.90", p="0.6", pValueComment="unadjusted p-value"), "R6") == [True]
    assert flags(an("0.70", "0.50", "0.90", p="0.6", ciPctValue="90"), "R6") == []
    assert flags(an("70", "50", "90", p="0.6"), "R6") == []  # scale ambiguous
    assert flags(an("1.00", "0.80", "1.20", p="0.04"), "R6", "r6_around_005") == [True]
    assert flags(an("0.70", "0.50", "0.90", p="0.06"), "R6", "r6_around_005") == [True]
    assert flags(an("0.70", "0.50", "0.90", p="0.055"), "R6", "r6_around_005") == [False]


def test_r5_exclusions():
    assert flags(an("1.50", "0.50", "2.00", statisticalMethod="exact"), "R5") == []
    assert flags(an("1.50", "0.50", "2.00", ptype="Odds Ratio (OR)"), "R5") == []
    assert flags(an("1.50", "0.50", "2.00", ptype="Odds Ratio (OR)",
                    statisticalMethod="Regression, Logistic"), "R5") == [True]


def ae(x, n):
    return study(ae=[{"id": "EG000", "seriousNumAffected": x, "seriousNumAtRisk": n}])


def cat(value, n, rule):
    m = {"type": "PRIMARY", "paramType": "COUNT_OF_PARTICIPANTS",
         "denoms": [{"units": "Participants", "counts": [{"groupId": "G0", "value": n}]}],
         "classes": [{"categories": [{"measurements": [{"groupId": "G0", "value": value}]}]}]}
    return study(out=m) if rule == "C2" else study(base={"measures": [m]})


def fl(st, co, nc=None, groups=("FG000",), title=None):
    ms = [("STARTED", st), ("COMPLETED", co)] + ([("NOT COMPLETED", nc)] if nc is not None else [])
    return [{"milestones": [{"type": t, "achievements": [{"groupId": g, "numSubjects": v} for g in groups]}
                            for t, v in ms]}]


def c6(n, model="PARALLEL", title="Drug"):
    o = {"type": "PRIMARY", "groups": [{"id": "OG000", "title": title}],
         "denoms": [{"units": "Participants", "counts": [{"groupId": "OG000", "value": n}]}]}
    return study(out=o, flow=fl("100", "90"), model=model)


def c7(groups, counts):
    b = {"groups": [{"id": i, "title": t} for i, t in groups],
         "denoms": [{"units": "Participants",
                     "counts": [{"groupId": i, "value": v} for (i, _), v in zip(groups, counts)]}]}
    return study(base=b, flow=fl("100", "90"))


@pytest.mark.parametrize("rule,bad,good,edge", [
    ("C1", ae("11", "10"), ae("9", "10"), ae("10", "10")),
    ("C2", cat("11", "10", "C2"), cat("9", "10", "C2"), cat("10", "10", "C2")),
    ("C3", cat("11", "10", "C3"), cat("9", "10", "C3"), cat("10", "10", "C3")),
    ("C4", study(flow=fl("10", "11")), study(flow=fl("10", "9")), study(flow=fl("10", "10"))),
    ("C5", study(flow=fl("10", "8", "1")), study(flow=fl("10", "8", "2")), study(flow=fl("0", "0", "0"))),
    ("C6", c6("101"), c6("99"), c6("100")),
    ("C7", c7([("BG0", "Drug"), ("BG1", "Placebo")], ["60", "41"]),
     c7([("BG0", "Drug"), ("BG1", "Placebo")], ["50", "49"]),
     c7([("BG0", "Drug"), ("BG1", "Total")], ["60", "100"])),
])
def test_count_rules(rule, bad, good, edge):
    assert flags(bad, rule) == [True]
    assert flags(good, rule) == [False]
    assert flags(edge, rule) == [False]


def test_count_exclusions():
    assert flags(c6("101", model="CROSSOVER"), "C6") == []
    assert flags(c6("101", title="All Participants"), "C6") == []
    assert flags(c6("101", title="Allopurinol"), "C6") == [True]
    assert flags(c7([("BG0", "Overall"), ("BG1", "Placebo")], ["60", "41"]), "C7") == []


def test_parsing():
    assert str(read_num("0.75").unit) == "0.01"
    assert str(read_num("1.2").unit) == "0.1"
    assert read_num("12").unit == 1
    assert read_num("1,234.5").v == read_num("1234.5").v
    assert read_num("1.2e-5").v > 0
    assert read_num("1,5") is None and read_num("NA") is None
    assert read_p("<.001")[0] == "<" and read_p("p<0.05") is None
    assert read_count("1,000") == 1000 and read_count("1.5") is None and read_count("7.0") == 7 and read_count("53.") == 53
    assert effect_class("Hazard Ratio (HR)") == "ratio"
    assert effect_class("Mean Difference (Final Values)") == "difference"
    assert effect_class("log hazard ratio") == "excluded"
    assert effect_class("OR") == "ratio"
    assert effect_class("LS Mean") == "unknown"
