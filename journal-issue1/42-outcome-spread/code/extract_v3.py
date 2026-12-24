"""Deviation 2 (see DEVIATIONS.md): further extraction fixes on top of extract_v2.

  python code/extract_v3.py   writes data/pairs_v3.json, results/results_v3.json, counts_v3.json, human_check_80_v3.csv
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyse
import extract
import extract_v2 as v2  # applies the deviation 1 patches
import rules

ROOT = Path(__file__).resolve().parents[1]
I = re.I
SHIFT = re.compile(r"\bshift\b", I)
ADJ_BASE = re.compile(r"adjusted for (?:the )?baseline", I)
PRE_ROW = re.compile(r"\b(?:before|prior to) (?:treatment|therapy|intervention)\b", I)
BASE_ROW = re.compile(r"^\W*(?:at )?(?:baseline|pre-?(?:treatment|dose|intervention))\b|\bbaseline\b\s*(?:value|level)?\W*$", I)
ROW_CHANGE = re.compile(rules.CHANGE.pattern, I)

_measure_rows, _vt, _excl = extract.measure_rows, extract.value_type, extract.outcome_excluded
levels = set()  # row labels of the current measure that are levels


def measure_rows(om, count):
    """When a measure has a baseline row, its other rows that do not name a change are levels; and when some rows name
    a change, only those are used."""
    rows = list(_measure_rows(om, count))
    titles = [r for r, _ in rows]
    has_base = any(BASE_ROW.search(t or "") for t in titles)
    changes = [(r, c) for r, c in rows if ROW_CHANGE.search(r or "")]
    levels.clear()
    if changes:
        yield from changes
        return
    if has_base:
        levels.update(r for r in titles if r)
    yield from rows


def value_type(title, row, unit, time_frame, description):
    if row and row in levels:
        return "final"
    if SHIFT.search(title):
        return "change"
    return _vt(title, row, unit, time_frame, description)


def outcome_excluded(title, unit, row, description):
    head = " ".join((title, row or ""))
    if PRE_ROW.search(head):
        return "pre-treatment measurement"
    if ADJ_BASE.search(" ".join((head, description or ""))):
        return "model-adjusted mean"
    return _excl(title, unit, row, description)


extract.measure_rows, extract.value_type, extract.outcome_excluded = measure_rows, value_type, outcome_excluded


def main():
    analyse.require_freeze()
    count, mains, controls = Counter(), [], []
    for s in extract.studies():
        count["trials downloaded"] += 1
        m, c = v2.trial(s, count)
        if m:
            mains.append(m)
        controls += c
    pairs = mains + controls
    (ROOT / "data" / "pairs_v3.json").write_text(json.dumps(pairs), encoding="utf-8")
    (ROOT / "results" / "counts_v3.json").write_text(json.dumps(extract.summarise(mains, controls, count), indent=1), encoding="utf-8")
    (ROOT / "results" / "results_v3.json").write_text(json.dumps(analyse.analyse(pairs), indent=1), encoding="utf-8")
    analyse.SEED = "n4-2026-12-r3"
    analyse.human_check(pairs, ROOT / "results" / "human_check_80_v3.csv")
    print("eligible", len(mains))


if __name__ == "__main__":
    main()
