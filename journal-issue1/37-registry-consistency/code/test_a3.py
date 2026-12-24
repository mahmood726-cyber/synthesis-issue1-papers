"""AMENDMENT_3: third sample, joining the returned sheets, agreement. All verdicts here are INVENTED."""
import json
import random
import shutil
import subprocess
import sys

import pytest
from openpyxl import load_workbook

from agreement import agreement, kappa
from join_sheets import join, master_links, read_sheet
from sample_a3 import MASTER, SHEET3, draw
from common import LOCAL, ROOT

needs_local = pytest.mark.skipif(not (MASTER.exists() and (LOCAL / "answer_key_a1.json").exists()),
                                 reason="the check sheets and key are not public")


def key():
    return json.loads((LOCAL / "answer_key_a1.json").read_text(encoding="utf-8"))


def fill(source, path, verdicts, keep=None):
    """Copy of a blank sheet with invented verdicts; keep: item numbers whose rows stay."""
    wb = load_workbook(source)
    ws = wb["check"]
    for r in range(ws.max_row, 1, -1):
        item = ws.cell(r, 1).value
        if keep is not None and item not in keep:
            ws.delete_rows(r)
        else:
            ws.cell(r, 8).value = verdicts.get(item)
    wb.save(path)


@needs_local
def test_third_draw():
    k = key()
    d = draw(k)
    assert d == draw(k)
    items = d[1] + d[2]
    assert len(set(items)) == 30 and set(items) <= {i["item"] for i in k if not i["control"]}
    assert all(1 <= i <= 57 for i in d[1]) and all(58 <= i <= 113 for i in d[2]) and abs(len(d[1]) - len(d[2])) <= 3
    assert items == sorted(json.loads((LOCAL / "answer_key_a3.json").read_text()))


@needs_local
def test_third_sheet_is_blank_and_copies_the_master_rows():
    a = {r[0]: r for r in load_workbook(MASTER)["check"].iter_rows(values_only=True)}
    ws = load_workbook(SHEET3)["check"]
    rows = list(ws.iter_rows(values_only=True))
    assert rows[0] == a["item"] and len(rows) == 31
    for r in rows[1:]:
        assert r[:7] == a[r[0]][:7] and all(x is None for x in r[7:])
    assert all(ws.cell(n, 2).hyperlink.target == ws.cell(n, 2).value for n in range(2, 32))
    assert ws.data_validations.dataValidation[0].sqref.__str__() == "H2:H31"


@needs_local
def test_join(tmp_path):
    links = master_links()
    one = {i: 1 for i in range(1, 58)}
    two = {i: 3 for i in range(58, 114)}
    fill(MASTER, tmp_path / "a.xlsx", {**one, 60: 1})          # checker 1 also answered one item of the other half
    fill(MASTER, tmp_path / "b.xlsx", two, keep=set(two))       # checker 2 returned only their own rows
    v, rep = join(read_sheet(tmp_path / "a.xlsx", links), read_sheet(tmp_path / "b.xlsx", links), links)
    assert v == {**one, **two} and rep["gaps"] == [] and rep["outside_own_half_disagreeing"] == 1
    fill(MASTER, tmp_path / "c.xlsx", {i: 3 for i in range(59, 114)})
    v, rep = join(read_sheet(tmp_path / "a.xlsx", links), read_sheet(tmp_path / "c.xlsx", links), links)
    assert rep["gaps"] == [58] and 58 not in v and 60 in v and v[60] == 3


@needs_local
def test_join_refuses_bad_sheets(tmp_path):
    links = master_links()
    head = "item,record link,VERDICT (1-4)\n"
    bad = {"twice": f"1,{links[1]},1\n1,{links[1]},1\n", "unknown": "500,x,1\n", "range": f"1,{links[1]},5\n",
           "moved": f"1,{links[2]},1\n", "text": f"1,{links[1]},yes\n"}
    for name, body in bad.items():
        p = tmp_path / f"{name}.csv"
        p.write_text(head + body, encoding="utf-8")
        with pytest.raises(ValueError):
            read_sheet(p, links)
    p = tmp_path / "ok.csv"
    p.write_text(head + f"1,{links[1]},2\n2,{links[2]},\n", encoding="utf-8-sig")
    assert read_sheet(p, links) == {1: 2, 2: None}


def test_kappa():
    assert kappa([(True, True), (False, False)], (True, False)) == 1
    assert kappa([(True, True), (True, True)], (True, False)) is None
    assert abs(kappa([(True, True)] * 4 + [(False, False)] * 4 + [(True, False), (False, True)], (True, False)) - 0.6) < 1e-12


@needs_local
def test_agreement():
    k = key()
    items = json.loads((LOCAL / "answer_key_a3.json").read_text())
    first = {i["item"]: 1 for i in k}
    import gzip
    with gzip.open(LOCAL / "trials.jsonl.gz", "rt", encoding="utf-8") as fh:
        trials = [json.loads(line) for line in fh]
    same = agreement(trials, k, first, items, {i: 1 for i in items})
    assert same["all"]["share"] == 1 and same["reproducible"] and same["both_must_confirm"] == same["either_confirms"]
    none = agreement(trials, k, first, items, {i: 3 for i in items})
    assert none["all"]["share"] == 0 and not none["reproducible"]
    assert none["both_must_confirm"]["tierA"]["k"] < none["either_confirms"]["tierA"]["k"] == 61
    assert agreement(trials, k, first, items, {items[0]: 1})["status"] == "PENDING"
    with pytest.raises(ValueError):
        agreement(trials, k, first, items, {**{i: 1 for i in items}, max(set(first) - set(items)): 1})


@needs_local
@pytest.mark.parametrize("seed", [1, 2])
def test_end_to_end_on_invented_answers(tmp_path, seed):
    """A copy of the folder: fill sheets, join, rebuild the paper and supplement, run the number checker."""
    copy = tmp_path / "paper"
    shutil.copytree(ROOT, copy, ignore=shutil.ignore_patterns("data", "__pycache__", ".pytest_cache", "superseded"))
    rng = random.Random(seed)
    choices = (1, 1, 1, 2, 3, 4) if seed == 1 else (3, 3, 2, 1, 4)  # mostly confirmed, then mostly not
    first = {i: rng.choice(choices) for i in range(1, 114)}
    third_items = json.loads((LOCAL / "answer_key_a3.json").read_text())
    third = {i: first[i] if seed == 1 else 1 for i in third_items}
    master = copy / "human_check" / MASTER.name
    fill(master, tmp_path / "one.xlsx", {i: v for i, v in first.items() if i <= 57})
    fill(master, tmp_path / "two.xlsx", {i: v for i, v in first.items() if i > 57})
    fill(copy / "human_check" / SHEET3.name, tmp_path / "three.xlsx", third)

    def run(*args):
        done = subprocess.run([sys.executable, *args], cwd=copy, capture_output=True, text=True, timeout=600)
        assert done.returncode == 0, done.stdout[-4000:] + done.stderr[-4000:]
        return done.stdout

    run("code/join_sheets.py", str(tmp_path / "one.xlsx"), str(tmp_path / "two.xlsx"), "--third", str(tmp_path / "three.xlsx"))
    for script in ("build_manuscript.py", "build_supplement.py", "build_docx.py", "build_jats.py"):
        run(f"code/{script}")
    assert "mismatches 0" in run("code/verify_numbers.py")
    text = (copy / "manuscript.md").read_text(encoding="utf-8")
    assert "Table 5" in text and "reports no verdicts" not in text
    assert ("verdicts were not reproducible" in text) == (seed == 2)  # Methods states the rule either way
