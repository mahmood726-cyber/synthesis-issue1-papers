"""End to end on invented records and invented answers: run, sample, sheets, score."""
import copy
import gzip
import json
import math

import pytest
from openpyxl import load_workbook

import make_sheets
import run_rules
import sample
import score
from test_rules import an, om, study


def invented(n_each=40):
    out = []
    for i in range(3 * n_each + 3):
        if i >= 3 * n_each:
            s = study([])
        else:
            o = [om(analyses=[an()]), om(), om("MEDIAN", "Full Range")][i % 3]
            s = study([copy.deepcopy(o)])
        s["protocolSection"]["identificationModule"]["nctId"] = f"NCT{i:08d}"
        s["protocolSection"]["armsInterventionsModule"] = {"armGroups": [{"label": "Drug", "type": "EXPERIMENTAL"}]}
        out.append(s)
    return out


@pytest.fixture(scope="module")
def world(tmp_path_factory):
    tmp = tmp_path_factory.mktemp("w")
    studies = invented()
    res = run_rules.main(studies, tmp / "t.jsonl.gz", tmp / "r.json")
    with gzip.open(tmp / "t.jsonl.gz", "rt", encoding="utf-8") as fh:
        rows = [json.loads(line) for line in fh]
    key = sample.draw(rows)
    by = {s["protocolSection"]["identificationModule"]["nctId"]: s for s in studies}
    paths = {}
    for c in "12":
        paths[c] = tmp / f"s{c}.xlsx"
        make_sheets.build(by, key["order"][c], c, paths[c])
    return res, rows, key, paths, tmp


def test_run_counts(world):
    res = world[0]
    assert res["n_records"] == 123 and res["n_eligible"] == 120
    assert res["strata"] == {"A": 40, "B": 40, "N": 40}
    assert res["routes"] == {"A_only": 0, "B_only": 40, "both": 40, "neither": 40}
    assert res["all_primary_outcomes"] == {"k": 80, "n": 120}


def test_sample(world):
    rows, key = world[1], world[2]
    assert len(key["items"]) == 105
    for h in "ABN":
        items = [i for i in key["items"].values() if i["stratum"] == h]
        assert len(items) == 35 and sum(len(i["checkers"]) == 2 for i in items) == 5
    for c in "12":
        assert len(key["order"][c]) == len(set(key["order"][c])) == 60
        for h in "ABN":
            assert sum(key["items"][n]["stratum"] == h for n in key["order"][c]) == 20
    assert key == sample.draw(rows)


def test_sheets_hold_no_stratum(world):
    for p in world[3].values():
        wb = load_workbook(p)
        assert wb.sheetnames == ["Answers", "Records"]
        assert all(ws.sheet_state == "visible" for ws in wb)
        assert [wb["Answers"].cell(1, i).value for i in range(1, 9)] == make_sheets.HEADERS
        text = " ".join(str(x.value) for ws in wb for r in ws.iter_rows() for x in r if x.value is not None)
        assert "stratum" not in text.lower() and "route A" not in text
        assert all(x.data_type != "f" for ws in wb for r in ws.iter_rows() for x in r)


def fill(world, name, answer, stop=None):
    """answer(checker, nct, stratum) -> (q1, q2, q3)"""
    key, paths, tmp = world[2], world[3], world[4]
    out = []
    for c in "12":
        wb = load_workbook(paths[c])
        ws = wb["Answers"]
        for n, nct in enumerate(key["order"][c], 1):
            if stop and n > stop:
                break
            for col, v in zip((5, 6, 7), answer(c, nct, key["items"][nct]["stratum"])):
                ws.cell(n + 1, col).value = v
        p = tmp / f"{name}{c}.xlsx"
        wb.save(p)
        out.append(p)
    return out


def scored(world, paths):
    key = world[2]
    return score.score(key, {c: score.read_sheet(p, key["order"][c]) for c, p in zip("12", paths)})


def yes(*_):
    return ("Yes", "Arm results", "Yes")


def test_score_matches_truth(world):
    out = scored(world, fill(world, "a", lambda c, n, h: ("No", None, None) if h == "N" else yes()))
    assert out["status"] == "COMPLETE" and not out["provisional"]
    assert out["primary"]["p"] == pytest.approx(2 / 3)
    var = (1 / 9) * (36 / 37) * (1 / 37) / 35 * 3
    assert out["primary"]["low"] == pytest.approx(2 / 3 - 1.96 * math.sqrt(var))
    assert out["code_weighted_sensitivity"] == pytest.approx(1) and out["code_breakdowns_reliable"]
    assert out["agreement"] == {"agree": 15, "shared_judged_by_both": 15}
    assert out["code_accuracy"]["N"]["x"] == 0
    assert out["code_accuracy"]["N"]["high"] == pytest.approx(0.1000, abs=1e-3)


def test_score_hand_calculation():
    W = {"A": 0.5, "B": 0.3, "N": 0.2}
    r = score.estimate({"A": (30, 35), "B": (20, 35), "N": (7, 35)}, W)
    assert r["p"] == pytest.approx(0.5 * 30 / 35 + 0.3 * 20 / 35 + 0.2 * 7 / 35)
    v = sum(w * w * q * (1 - q) / 35 for w, q in zip((0.5, 0.3, 0.2), (31 / 37, 21 / 37, 8 / 37)))
    assert r["high"] - r["p"] == pytest.approx(1.96 * math.sqrt(v))
    assert score.estimate({"A": (35, 35), "B": (35, 35), "N": (35, 35)}, W)["low"] < 1
    assert score.exact(5, 10)["low"] == pytest.approx(0.1871, abs=1e-4)


def test_sensitivities_and_control(world):
    def answer(c, nct, h):
        if h == "N":
            return ("Cannot decide", None, None)
        return ("Yes", "Both", "No") if h == "B" else yes()
    out = scored(world, fill(world, "b", answer))
    assert out["primary"]["p"] == pytest.approx(2 / 3)
    assert out["usable_with_clear_control"]["p"] == pytest.approx(1 / 3)
    assert out["sensitivity_cannot_decide_as_usable"]["p"] == pytest.approx(1)
    assert out["cannot_decide"] == 35


def test_shared_trials_follow_preset_checker(world):
    key = world[2]
    out = scored(world, fill(world, "c", lambda c, n, h: yes() if c == "1" else ("No", None, None)))
    total = sum(out["counts"][h]["usable"] for h in "ABN")
    assert total == sum(i["enters"] == "1" for i in key["items"].values())
    assert out["agreement"]["agree"] == 0
    assert out["sensitivity_other_checker"]["p"] != out["primary"]["p"]


def test_unfinished_is_provisional_and_gaps_refused(world):
    out = scored(world, fill(world, "d", yes, stop=30))
    assert out["provisional"] and out["status"] == "COMPLETE"
    paths = fill(world, "e", yes)
    wb = load_workbook(paths[0])
    for col in (5, 6, 7):
        wb["Answers"].cell(5, col).value = None
    wb.save(paths[0])
    with pytest.raises(ValueError):
        scored(world, paths)


@pytest.mark.parametrize("col,value", [(5, "Maybe"), (6, None), (2, "NCT99999999")])
def test_bad_sheets_refused(world, col, value):
    paths = fill(world, f"f{col}", yes)
    wb = load_workbook(paths[0])
    wb["Answers"].cell(3, col).value = value
    wb.save(paths[0])
    with pytest.raises(ValueError):
        scored(world, paths)


def test_empty_sheets_pending(world):
    assert scored(world, [world[3]["1"], world[3]["2"]])["status"].startswith("PENDING")
