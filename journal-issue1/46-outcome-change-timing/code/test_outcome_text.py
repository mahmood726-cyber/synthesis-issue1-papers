"""Unit tests on made-up strings only. No registry data."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from outcome_text import (classify_change, match_outcomes, normalise_text,  # noqa: E402
                          normalise_time_frame, similarity)


def O(title, tf="12 weeks", desc=""):
    return {"title": title, "time_frame": tf, "description": desc}


def test_normalise_basic():
    assert normalise_text("  Change in  HbA1c\u2013level. ") == "change in hba1c-level"
    assert normalise_text(None) == ""
    assert normalise_text("\u2018Pain\u2019;") == "'pain'"


def test_normalise_idempotent():
    s = " Total  Score\u2014Week 4. "
    assert normalise_text(normalise_text(s)) == normalise_text(s)


def test_time_frame_units():
    assert normalise_time_frame("12 Wks") == "12 week"
    assert normalise_time_frame("12-weeks") == "12 week"
    assert normalise_time_frame("6 months") == normalise_time_frame("6 mo")
    assert normalise_time_frame("3 fortnights") == "3 fortnights"  # unknown unit untouched
    assert normalise_time_frame("12 weeks") != normalise_time_frame("12 months")


def test_similarity_edges():
    assert similarity("", "") == 1.0
    assert similarity("a", "") == 0.0
    assert similarity("Pain score", "pain  score.") == 1.0
    assert similarity("pain score", "mortality at day 28") < 0.5


def test_none_vs_format_only():
    a = [O("Pain score")]
    assert classify_change(a, [O("Pain score")])["category"] == "NONE"
    r = classify_change(a, [O("pain  score.")])
    assert r["category"] == "FORMAT_ONLY" and r["raw_changed"] and not r["set_change"]


def test_timeframe_edit_and_unit_spelling():
    a = [O("Pain score", "12 weeks")]
    assert classify_change(a, [O("Pain score", "12 wks")])["category"] == "FORMAT_ONLY"
    assert classify_change(a, [O("Pain score", "24 weeks")])["category"] == "TIMEFRAME_EDIT"


def test_description_edit():
    r = classify_change([O("Pain score", desc="VAS")], [O("Pain score", desc="NRS 0-10")])
    assert r["category"] == "DESCRIPTION_EDIT" and not r["set_change"]


def test_minor_title_edit_fuzzy():
    r = classify_change([O("Change in systolic blood pressure")],
                        [O("Change in systolic blood pressure (mmHg)")], threshold=0.8)
    assert r["category"] == "TITLE_EDIT_MINOR" and not r["set_change"]


def test_add_drop_replace():
    a, b = [O("Pain score")], [O("Pain score"), O("Mortality at day 28")]
    r = classify_change(a, b)
    assert r["category"] == "ADDED" and r["set_change"]
    r = classify_change(b, a)
    assert r["category"] == "DROPPED" and r["set_change"]
    r = classify_change([O("Pain score")], [O("Mortality at day 28")])
    assert r["category"] == "REPLACED" and r["set_change"]


def test_move_between_primary_and_secondary():
    r = classify_change([O("Pain score"), O("Sleep hours")], [O("Pain score")],
                        prev_secondary=[], next_secondary=[O("sleep hours")])
    assert r["category"] == "MOVED_TO_SECONDARY" and r["set_change"]
    r = classify_change([O("Pain score")], [O("Pain score"), O("Sleep hours")],
                        prev_secondary=[O("Sleep hours")], next_secondary=[])
    assert r["category"] == "PROMOTED_FROM_SECONDARY"


def test_multiple():
    r = classify_change([O("Pain score", "12 weeks")],
                        [O("Pain score", "24 weeks"), O("Mortality at day 28")])
    assert r["category"] == "MULTIPLE"


def test_empty_sets():
    assert classify_change([], [])["category"] == "NONE"
    assert classify_change([], [O("Pain score")])["category"] == "ADDED"
    assert classify_change([O("Pain score")], [])["category"] == "DROPPED"


def test_order_invariance_for_set_level():
    a = [O("Pain score"), O("Mortality at day 28")]
    b = [O("Mortality at day 28"), O("Pain score")]
    r = classify_change(a, b)
    assert r["category"] == "NONE" or not r["set_change"]
    assert not r["set_change"]


def test_matching_is_deterministic_with_duplicates():
    a = [O("Pain"), O("Pain")]
    b = [O("Pain")]
    pairs, dropped, added = match_outcomes(a, b)
    assert pairs == [(0, 0, "exact")] and dropped == [1] and added == []
    assert match_outcomes(a, b) == (pairs, dropped, added)


def test_fuzzy_one_to_one():
    a = [O("Change in blood pressure at rest")]
    b = [O("Change in blood pressure at rest (mmHg)"), O("Change in blood pressure at rest (kPa)")]
    pairs, dropped, added = match_outcomes(a, b, threshold=0.8)
    assert len(pairs) == 1 and dropped == [] and len(added) == 1
