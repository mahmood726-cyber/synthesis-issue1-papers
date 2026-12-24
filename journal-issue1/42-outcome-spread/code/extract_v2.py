"""Deviation 1: revised extraction after the frozen rules failed the error limit. See DEVIATIONS.md.
The frozen files are imported unchanged and patched here.

  python code/extract_v2.py     writes data/pairs_v2.json, results/results_v2.json, results/human_check_80_v2.csv
"""
import json
import re
import sys
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyse
import extract
import rules

ROOT = Path(__file__).resolve().parents[1]
I = re.I
PRE_ONLY = re.compile(r"\bat baseline\b|\bbaseline (?:level|value)s?\b|\bpre-?(?:therapy|procedure|intervention|treatment)\b", I)
LATER = re.compile(r"change|reduction|decrease|increase|improvement|difference|\bfrom\b|\bpost|\bfollow|\bend\b|\bafter\b|"
                   r"\b(?:week|month|day)\b", I)
MORE_CHANGE = re.compile(r"difference\b.{0,80}\bbaseline\b|\bchange in disease\b|"
                         r"\bchange\b.{0,60}\bafter\b.{0,30}\b(?:weeks?|months?|days?)\b|"
                         r"difference\b.{0,80}\bbefore and after\b", I)
POST_LEVEL = re.compile(r"\bpost-?(?:treatment|intervention|dose)\b", I)
MODEL = re.compile(r"\bbayesian\b.{0,40}\bmodel\b|using an? (?:[\w-]+ ){0,3}(?:repeated[- ]measures?|mixed[- ]effects?) model", I)
CLOCK = re.compile(r"\b(?:[01]\d|2[0-3])[0-5]\d\s*(?:hours?|hrs?|h)\b", I)

_value_type, _excluded, _weeks, _trial = extract.value_type, extract.outcome_excluded, rules.weeks, extract.trial


def value_type(title, row, unit, time_frame, description):
    if POST_LEVEL.search(row or "") and not rules.CHANGE.search(row or ""):
        return "final"
    if MORE_CHANGE.search(" ".join((title, description or ""))) and not rules.CHANGE.search(row or ""):
        return "change"
    return _value_type(title, row, unit, time_frame, description)


def outcome_excluded(title, unit, row, description):
    head = " ".join((title, row or ""))
    if PRE_ONLY.search(head) and not LATER.search(head):
        return "pre-treatment measurement"
    if MODEL.search(" ".join((head, description or ""))):
        return "model-adjusted mean"
    return _excluded(title, unit, row, description)


def trial(study, count):
    main, controls = _trial(study, count)
    for r in ([main] if main else []) + controls:
        if r["vtype"] == "final" and r["mt"] < 0 and r["mp"] < 0:  # a level on these measures cannot be negative
            r["vtype"] = "change"
            count["reclassified: both means negative"] += 1
    return main, controls


rules.weeks = lambda text: _weeks(CLOCK.sub(" ", text))
extract.value_type, extract.outcome_excluded = value_type, outcome_excluded


def main():
    analyse.require_freeze()
    count, mains, controls = Counter(), [], []
    for s in extract.studies():
        count["trials downloaded"] += 1
        m, c = trial(s, count)
        if m:
            mains.append(m)
        controls += c
    pairs = mains + controls
    (ROOT / "data" / "pairs_v2.json").write_text(json.dumps(pairs), encoding="utf-8")
    (ROOT / "results" / "counts_v2.json").write_text(json.dumps(extract.summarise(mains, controls, count), indent=1), encoding="utf-8")
    (ROOT / "results" / "results_v2.json").write_text(json.dumps(analyse.analyse(pairs), indent=1), encoding="utf-8")
    analyse.SEED = "n4-2026-12-r2"
    analyse.human_check(pairs, ROOT / "results" / "human_check_80_v2.csv")
    print("eligible", len(mains))


if __name__ == "__main__":
    main()
