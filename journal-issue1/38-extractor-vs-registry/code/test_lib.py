"""Hand-written examples; none is a study abstract."""
from decimal import Decimal as D

import baseline
from lib import classify, find_printed, numbers, score_triplet, traceable

HR = (D("0.6213"), D("0.4488"), D("0.8502"))


def test_numbers_range_and_sign():
    assert [t for *_, t in numbers("95% CI, 0.45-0.85")] == ["95", "0.45", "0.85"]
    assert [t for *_, t in numbers("-1.2 (-2.0 to −0.4)")] == ["-1.2", "-2.0", "-0.4"]
    assert [t for *_, t in numbers("0·75")] == ["0.75"]


def test_classify():
    assert classify("Hazard Ratio (HR)") == "HR"
    assert classify("LS Mean Difference") == "MD"
    assert classify("Risk Difference (RD)") == "RD"
    assert classify("Difference in percentage") == "RD"
    assert classify("Rate ratio") == "RATE"
    for bad in ("Log hazard ratio", "Relative risk reduction", "Vaccine efficacy", "Geometric mean ratio",
                "Median difference (final values)", "Difference in ratios", "Slope"):
        assert classify(bad) is None, bad


def test_printed_as_posted_and_reciprocal():
    a = find_printed("HR 0.62 (95% CI, 0.45 to 0.85).", "HR", *HR)
    assert a["orientation"] == "as_posted" and a["printed"] == ["0.62", "0.45", "0.85"]
    b = find_printed("HR 1.61 (95% CI 1.18-2.23).", "HR", *HR)
    assert b["orientation"] == "reciprocal"
    assert find_printed("HR 0.6 (95% CI 0.4-0.9).", "HR", *HR) is None
    assert find_printed("HR 0.62, 0.45, 0.85.", "HR", *HR) is None  # no mention of an interval


def test_negated_difference():
    r = find_printed("difference 1.2 (95% CI 0.4 to 2.0)", "MD", D("-1.2"), D("-2.0"), D("-0.4"))
    assert r["orientation"] == "negated"


def test_scoring():
    p = ["0.62", "0.45", "0.85"]
    e = lambda t, a, b, c: {"type": t, "est": a, "lo": b, "hi": c}
    assert score_triplet("HR", p, [e("HR", .62, .45, .85)]) == {"outcome": "match", "class_ok": True}
    assert score_triplet("HR", p, [e("OR", .62, .45, .85)])["class_ok"] is False
    assert score_triplet("HR", p, [e("HR", 1.6129, 1.1765, 2.2222)])["outcome"] == "reversed"
    assert score_triplet("HR", p, [e("HR", .62, None, None)])["outcome"] == "limits_wrong"
    assert score_triplet("HR", p, [])["outcome"] == "not_returned"


def test_baseline_and_traceable():
    got = baseline.extract("OR 1.50; 95% confidence interval [CI], 1.10 to 2.04; and 0.8 (95% CI 0.6–0.9)")
    assert [(g["est"], g["lo"], g["hi"]) for g in got] == [(1.5, 1.1, 2.04), (0.8, 0.6, 0.9)]
    assert traceable(got[0], "1.50 1.10 2.04")
    assert not traceable(got[0], "1.50 1.10")


def test_difference_needs_decimals_in_all_three():
    assert find_printed("95% CI; groups 1.5, 1 and 2", "MD", D("-1.49"), D("-1.85"), D("-1.12")) is None
