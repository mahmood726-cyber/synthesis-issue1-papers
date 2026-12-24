"""Hand-written records only. For each rule of PROTOCOL.md section 4, a case that passes and one that fails."""
import copy

import pytest

from common import read_count, read_num
from rules import (EXACT_P, MEDIANS, NO_LS, NO_PERCENT, ONE_ROW, UNKNOWN, analysis_pair, analysis_type,
                   arm_pairs, comparator_identified, evaluate, excluded_group)

T = {"g1": "Drug", "g2": "Placebo"}


def an(**kw):
    a = {"groupIds": ["g1", "g2"], "paramType": "Mean Difference (Final Values)", "paramValue": "1.2",
         "ciNumSides": "TWO_SIDED", "ciPctValue": "95", "ciLowerLimit": "0.1", "ciUpperLimit": "2.3"}
    a.update(kw)
    return a


def om(ptype="MEAN", disp="Standard Deviation", v1=None, v2=None, n=("50", "50"), unit="mmHg", **kw):
    v1 = v1 or {"value": "10", "spread": "2"}
    v2 = v2 or {"value": "12", "spread": "3"}
    o = {"type": "PRIMARY", "title": "t", "paramType": ptype, "dispersionType": disp, "unitOfMeasure": unit,
         "groups": [{"id": "g1", "title": "Drug"}, {"id": "g2", "title": "Placebo"}],
         "denoms": [{"units": "Participants", "counts": [{"groupId": "g1", "value": n[0]},
                                                         {"groupId": "g2", "value": n[1]}]}],
         "classes": [{"categories": [{"measurements": [dict(v1, groupId="g1"), dict(v2, groupId="g2")]}]}]}
    o.update(kw)
    return o


def b(o, cross=False, *opts):
    return bool(arm_pairs(o, cross, frozenset(opts)))


def test_numbers():
    assert read_num("1,234.5") == read_num("1234.5")
    assert read_num("1e-3") is not None and read_num("-0.5") is not None
    assert read_num("p<0.01") is None and read_num("NA") is None and read_num("12%") is None
    assert read_count("7.0") == 7 and read_count("7.5") is None and read_count("-1") is None


def test_pooled_titles():
    assert excluded_group("Total") and excluded_group("All Participants") and excluded_group("Drug, pooled doses")
    assert not excluded_group("Allopurinol") and not excluded_group("Drug at all sites")
    assert analysis_pair(an(), T)
    assert not analysis_pair(an(), {"g1": "Drug", "g2": "Overall"})
    assert not b(om(groups=[{"id": "g1", "title": "Drug"}, {"id": "g2", "title": "Total"}]))


@pytest.mark.parametrize("text,kind", [("Hazard Ratio (HR)", "ratio"), ("HR", "ratio"), ("Geometric LS Mean Ratio", "ratio"),
                                       ("Relative Risk", "ratio"), ("GMR", "ratio"), ("difference in ratio", "ratio"),
                                       ("Risk Difference (RD)", "difference"), ("LS mean diff", "difference"),
                                       ("Vaccine efficacy", "unknown"), ("hazard", "unknown"), (None, "unknown")])
def test_types(text, kind):
    assert analysis_type(text) == kind


def test_route_a():
    assert analysis_pair(an(), T) == ("g1", "g2")
    assert not analysis_pair(an(groupIds=["g1"]), T)
    assert not analysis_pair(an(groupIds=["g1", "g1"]), T)
    assert not analysis_pair(an(groupIds=["g1", "g2", "g3"]), T)
    assert not analysis_pair(an(paramType=None), T) and analysis_pair(an(paramType=None), T, {UNKNOWN})
    assert not analysis_pair(an(paramValue="NA"), T)
    assert not analysis_pair(an(ciNumSides="ONE_SIDED"), T)
    assert analysis_pair(an(ciPctValue="50"), T) and not analysis_pair(an(ciPctValue="49"), T)
    assert analysis_pair(an(ciPctValue="99.9"), T) and not analysis_pair(an(ciPctValue="99.95"), T)
    assert not analysis_pair(an(ciUpperLimit=None), T)
    assert not analysis_pair(an(ciLowerLimit="3"), T)
    assert analysis_pair(an(ciLowerLimit="-1"), T)
    assert not analysis_pair(an(paramType="Odds Ratio (OR)", ciLowerLimit="-1"), T)
    assert not analysis_pair(an(paramType="Odds Ratio (OR)", ciLowerLimit="0"), T)
    assert analysis_pair(an(paramType="Odds Ratio (OR)", ciLowerLimit="0.5"), T)


def test_route_a_standard_error_and_p():
    se = an(ciNumSides=None, dispersionType="STANDARD_ERROR_OF_MEAN", dispersionValue="0.4")
    assert analysis_pair(se, T)
    assert not analysis_pair(dict(se, dispersionValue="0"), T)
    assert not analysis_pair(dict(se, dispersionType="STANDARD_DEVIATION"), T)
    assert not analysis_pair(dict(se, paramType="Hazard Ratio (HR)"), T)
    p = an(ciNumSides=None, pValue="0.03")
    assert not analysis_pair(p, T) and analysis_pair(p, T, {EXACT_P})
    assert not analysis_pair(dict(p, pValue="<0.001"), T, {EXACT_P})


def test_binary_count():
    o = om("COUNT_OF_PARTICIPANTS", None, {"value": "5"}, {"value": "0"})
    assert b(o)
    assert not b(om("COUNT_OF_PARTICIPANTS", None, {"value": "51"}, {"value": "1"}))
    assert not b(om("COUNT_OF_PARTICIPANTS", None, {"value": "NA"}, {"value": "1"}))
    assert not b(dict(o, denoms=[{"units": "Eyes", "counts": []}]))
    assert not b(o, True)
    assert not b(dict(o, typeUnitsAnalyzed="eyes"))


@pytest.mark.parametrize("unit,value,ok", [("percentage of participants", "55.5", True), (" % of Patients ", "3", True),
                                           ("proportion of subjects", "0.4", True), ("proportion of subjects", "4", False),
                                           ("percent of participants", "101", False), ("percentage", "5", False),
                                           ("percentage of lesions", "5", False), ("participants", "7", True),
                                           ("patients", "7.5", False), ("participants", "60", False),
                                           ("events", "7", False)])
def test_binary_number(unit, value, ok):
    assert b(om("NUMBER", None, {"value": value}, {"value": value}, unit=unit)) is ok


def test_percentage_switch():
    o = om("NUMBER", None, {"value": "5"}, {"value": "6"}, unit="percentage of participants")
    assert b(o) and not b(o, False, NO_PERCENT)


def test_continuous():
    assert b(om()) and b(om(disp="Standard Error"))
    assert not b(om(disp="Inter-Quartile Range"))
    assert not b(om(disp=None))
    assert not b(om(v1={"value": "10"}))
    assert not b(om(v1={"value": "10", "spread": "-1"}))
    assert b(om(v1={"value": "10", "spread": "0"}))
    assert not b(om(v1={"value": "10", "spread": "0"}, v2={"value": "9", "spread": "0"}))
    assert not b(om(n=("1", "50"))) and b(om(n=("2", "2")))
    ci = {"value": "10", "lowerLimit": "8", "upperLimit": "12"}
    for level in ("80", "90", "95", "97.5", "99"):
        assert b(om(disp=level + "% Confidence Interval", v1=ci, v2=ci))
    assert not b(om(disp="50% Confidence Interval", v1=ci, v2=ci))
    assert not b(om(disp="95% Confidence Interval", v1=ci, v2={"value": "1", "lowerLimit": "0"}))
    assert b(om("LEAST_SQUARES_MEAN")) and not b(om("LEAST_SQUARES_MEAN"), False, NO_LS)


def test_geometric_and_log():
    g = {"value": "5", "spread": "30"}
    assert b(om("GEOMETRIC_MEAN", "Geometric Coefficient of Variation", g, g))
    assert not b(om("GEOMETRIC_MEAN", "Geometric Coefficient of Variation", dict(g, value="0"), g))
    ci = {"value": "5", "lowerLimit": "0", "upperLimit": "9"}
    assert not b(om("GEOMETRIC_LEAST_SQUARES_MEAN", "95% Confidence Interval", ci, ci))
    assert b(om("LOG_MEAN", "95% Confidence Interval", ci, ci))
    assert b(om("LOG_MEAN", "Standard Deviation", {"value": "-2", "spread": "1"}, g))
    assert not b(om("GEOMETRIC_MEAN", "Full Range", g, g))


def test_medians_and_other_measures():
    m = {"value": "5", "lowerLimit": "1", "upperLimit": "9"}
    o = om("MEDIAN", "Inter-Quartile Range", m, m)
    assert not b(o) and b(o, False, MEDIANS)
    assert not b(om("COUNT_OF_UNITS", None))


def test_same_row_and_class_denominator():
    o = om()
    o["classes"] = [{"categories": [{"measurements": [{"groupId": "g1", "value": "1", "spread": "1"}]}]},
                    {"categories": [{"measurements": [{"groupId": "g2", "value": "1", "spread": "1"}]}]}]
    assert not b(o)
    o = om("COUNT_OF_PARTICIPANTS", None, {"value": "8"}, {"value": "8"})
    o["classes"][0]["denoms"] = [{"units": "Participants", "counts": [{"groupId": "g1", "value": "5"},
                                                                      {"groupId": "g2", "value": "50"}]}]
    assert not b(o)
    o["classes"][0]["denoms"][0]["counts"][0]["value"] = "9"
    assert b(o)


def test_one_row_switch():
    o = om()
    assert b(o, False, ONE_ROW)
    o["classes"] = o["classes"] * 2
    assert b(o) and not b(o, False, ONE_ROW)


def test_comparator():
    arms = [{"label": "Drug", "type": "EXPERIMENTAL"}, {"label": "Placebo.", "type": "PLACEBO_COMPARATOR"}]
    pairs = {("g1", "g2")}
    assert comparator_identified(pairs, T, arms)
    assert not comparator_identified(pairs, {"g1": "Drug 5 mg", "g2": "Placebo"}, arms)
    assert not comparator_identified(pairs, T, [dict(arms[0], type="ACTIVE_COMPARATOR"), arms[1]])
    assert not comparator_identified(pairs, T, [arms[0], dict(arms[1], type="EXPERIMENTAL")])
    assert not comparator_identified(set(), T, arms)


def study(outcomes, model="PARALLEL"):
    return {"protocolSection": {"identificationModule": {"nctId": "NCT00000000"},
                                "designModule": {"designInfo": {"interventionModel": model}, "phases": ["PHASE3"]},
                                "statusModule": {"resultsFirstPostDateStruct": {"date": "2018-02-01"}}},
            "resultsSection": {"outcomeMeasuresModule": {"outcomeMeasures": outcomes}}}


def test_trial_strata_and_denominator():
    second = dict(om(), type="SECONDARY")
    assert evaluate(study([second])) is None
    assert evaluate(study([])) is None
    bad = om("MEDIAN", "Full Range")
    r = evaluate(study([second, bad, om()]))
    assert r["stratum"] == "N" and r["n_primary"] == 2 and r["n_primary_usable"] == 1
    assert evaluate(study([om(analyses=[an()])]))["stratum"] == "A"
    assert evaluate(study([om()]))["stratum"] == "B"
    cross = evaluate(study([om()], "CROSSOVER"))
    assert cross["stratum"] == "N" and cross["crossover"]
    assert evaluate(study([copy.deepcopy(om(analyses=[an()]))], "CROSSOVER"))["stratum"] == "A"
    assert r["year"] == 2018 and r["measure"] == "MEDIAN"
