"""Tests for the post hoc robustness code and the manuscript checks added on 23 December 2026 (separate from the frozen test_code.py)."""
import json
import math
import subprocess
import sys
from pathlib import Path

import pytest

sys.path.insert(0, str(Path(__file__).resolve().parent))
import robustness as RB  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def test_exact_ci_edges_and_known_value():
    lo, hi = RB.exact_ci(0, 10)
    assert lo == 0.0 and hi == pytest.approx(1 - 0.025 ** (1 / 10))
    lo, hi = RB.exact_ci(10, 10)
    assert hi == 1.0 and lo == pytest.approx(0.025 ** (1 / 10))
    lo, hi = RB.exact_ci(9, 80)
    assert lo < 9 / 80 < hi and lo > 0.05 and hi < 0.21


def test_verdict_at_margins():
    assert RB.verdict_at(0.99, 1.04, 0.95, 1.05) == "no material change"
    assert RB.verdict_at(1.02, 1.08, 0.95, 1.05) == "inconclusive"
    assert RB.verdict_at(1.06, 1.2, 0.95, 1.05) == "material"
    assert RB.verdict_at(0.5, 0.9, 0.95, 1.05) == "material"


def test_swap_inverts_the_ratio_and_is_an_involution():
    r = dict(nt=20, mt=3.0, st=2.0, np=30, mp=2.0, sp=1.0)
    assert RB.swap(RB.swap(r)) == r
    assert RB.swap(r)["st"] == 1.0 and RB.swap(r)["nt"] == 30


def test_ai_check_parse_gives_9_wrong_12_doubtful_of_80():
    rows = RB.parse_ai_check(ROOT / "results" / "ai_check_v3.md")
    assert len(rows) == 80
    assert sum(r["verdict"] == "wrong" for r in rows) == 9
    assert sum(r["verdict"] == "doubtful" for r in rows) == 12
    assert len({r["nct"] for r in rows}) == 80


def test_audit_block_fails_closed_on_wrong_row_count():
    rows = RB.parse_ai_check(ROOT / "results" / "ai_check_v3.md")[:79]
    with pytest.raises(AssertionError):
        RB.audit_block(rows)


def test_saved_results_are_consistent():
    d = json.loads((ROOT / "results" / "robustness.json").read_text(encoding="utf-8"))
    assert d["audit"]["wrong"] == 9 and d["audit"]["rate_wrong"]["ci_low"] < 0.1125 < d["audit"]["rate_wrong"]["ci_high"]
    assert d["cortes_sd_ratio"]["sd_ratio"][1] == pytest.approx(0.9)
    for blk in d["null_planned"]["label_swap_full_sample"].values():
        assert blk["ratio_2.5"] < 1 < blk["ratio_97.5"]
    for v in d["margins_planned"].values():
        assert v["verdict_0.95_1.05"] != "no material change" or v["verdict_0.90_1.10"] == "no material change"


def test_manuscript_numbers_match_results():
    r = subprocess.run([sys.executable, str(ROOT / "code" / "verify_numbers.py")], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stdout
    assert "mismatches 0" in r.stdout


def test_references_all_resolved():
    d = json.loads((ROOT / "results" / "reference_check.json").read_text(encoding="utf-8"))
    assert d["references"] == 13 and d["resolved_and_agree"] == 13


def test_extra_sensitivity_consistent_with_saved_results():
    """extra_sensitivity.json (25 Dec 2026): rebuilt first-outcome analysis matches results_v3.json; trimming removes about 5% per end."""
    ex = json.loads((ROOT / "results" / "extra_sensitivity.json").read_text(encoding="utf-8"))
    assert ex["first_outcome_rebuild_matches_results_v3"] is True
    assert ex["last_outcome"]["eligible_first"] == ex["last_outcome"]["eligible_last"] > 0
    r3 = json.loads((ROOT / "results" / "results_v3.json").read_text(encoding="utf-8"))["primary"]
    for name, d in ex["trimmed_revised"].items():
        full = r3[name]["trials"]
        assert d["trials"] + d["removed"] == full
        assert 0.08 < d["removed"] / full < 0.12
        assert d["low"] <= d["ratio"] <= d["high"]
