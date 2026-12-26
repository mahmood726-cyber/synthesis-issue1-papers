"""Deterministic outcome-text normaliser and change classifier (Study 46, DRAFT 1).

No registry data are read here. Inputs are plain dicts or strings supplied by the caller.
Everything is deterministic: no randomness, no model calls, no network.

FUZZY_THRESHOLD is a PLACEHOLDER. It is to be set on a development sample (not the
coded sample) and then frozen with the protocol hash. Until then it is only a default.
"""
from __future__ import annotations

import re
import unicodedata
from difflib import SequenceMatcher

FUZZY_THRESHOLD = 0.85  # placeholder, NOT frozen

_DASHES = dict.fromkeys(map(ord, "\u2010\u2011\u2012\u2013\u2014\u2212"), "-")
_QUOTES = dict.fromkeys(map(ord, "\u2018\u2019\u201a\u201b\u2032"), "'")
_QUOTES.update(dict.fromkeys(map(ord, "\u201c\u201d\u201e\u201f\u2033"), '"'))
_WS = re.compile(r"\s+")
_TRAIL = re.compile(r"[\s.;:,]+$")
_LEAD = re.compile(r"^[\s.;:,]+")
# Frozen unit map for time frames only (whole-word, lowercase).
_UNITS = {
    "wk": "week", "wks": "week", "weeks": "week", "week": "week", "w": "week",
    "mo": "month", "mos": "month", "months": "month", "month": "month",
    "yr": "year", "yrs": "year", "years": "year", "year": "year", "y": "year",
    "day": "day", "days": "day", "d": "day",
    "hr": "hour", "hrs": "hour", "hours": "hour", "hour": "hour", "h": "hour",
}
_NUM_UNIT = re.compile(r"(\d+(?:\.\d+)?)\s*-?\s*([a-z]+)\b")


def normalise_text(s) -> str:
    """Case, Unicode form, dash/quote variants, whitespace, edge punctuation. Nothing else."""
    if s is None:
        return ""
    s = unicodedata.normalize("NFKC", str(s)).translate(_DASHES).translate(_QUOTES)
    s = s.lower()
    s = _WS.sub(" ", s)
    s = _LEAD.sub("", s)
    s = _TRAIL.sub("", s)
    return s


def normalise_time_frame(s) -> str:
    """normalise_text, then '12 weeks'/'12-wk'/'12 Wks' -> '12 week'. Unknown units untouched."""
    t = normalise_text(s)

    def repl(m):
        unit = _UNITS.get(m.group(2))
        return f"{m.group(1)} {unit}" if unit else m.group(0)

    return _NUM_UNIT.sub(repl, t)


def similarity(a: str, b: str) -> float:
    """Ratio in [0,1] on normalised strings. Both empty -> 1.0 (identical); one empty -> 0.0."""
    a, b = normalise_text(a), normalise_text(b)
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    return SequenceMatcher(None, a, b, autojunk=False).ratio()


def _key(o):
    return normalise_text(o.get("title"))


def match_outcomes(prev, nxt, threshold=FUZZY_THRESHOLD):
    """Pair outcomes of two versions. Returns (pairs, dropped_idx, added_idx).

    Pass 1: exact match on normalised title (first unused, in order).
    Pass 2: fuzzy; all remaining pairs scored, taken best-first, ties by (i, j) order.
    pairs: list of (i, j, kind) with kind 'exact' or 'fuzzy'.
    """
    used_p, used_n, pairs = set(), set(), []
    for i, p in enumerate(prev):
        for j, n in enumerate(nxt):
            if j not in used_n and _key(p) == _key(n):
                pairs.append((i, j, "exact"))
                used_p.add(i)
                used_n.add(j)
                break
    cand = []
    for i, p in enumerate(prev):
        if i in used_p:
            continue
        for j, n in enumerate(nxt):
            if j in used_n:
                continue
            sc = similarity(p.get("title"), n.get("title"))
            if sc >= threshold:
                cand.append((-sc, i, j))
    for _, i, j in sorted(cand):
        if i not in used_p and j not in used_n:
            pairs.append((i, j, "fuzzy"))
            used_p.add(i)
            used_n.add(j)
    dropped = [i for i in range(len(prev)) if i not in used_p]
    added = [j for j in range(len(nxt)) if j not in used_n]
    return sorted(pairs), dropped, added


def classify_change(prev_primary, next_primary, prev_secondary=(), next_secondary=(),
                    threshold=FUZZY_THRESHOLD):
    """Classify the change in the primary-outcome set between two consecutive versions.

    Outcomes are dicts with optional keys title, description, time_frame.
    Returns dict:
      raw_changed   D1: any difference in the raw strings (before any normalisation)
      set_change    D2: True if an outcome was added, dropped or moved between primary/secondary
      category      one of NONE, FORMAT_ONLY, TIMEFRAME_EDIT, DESCRIPTION_EDIT, TITLE_EDIT_MINOR,
                    ADDED, DROPPED, REPLACED, MOVED_TO_SECONDARY, PROMOTED_FROM_SECONDARY, MULTIPLE
      details       list of per-outcome notes (for the human coders' sheet)
    D3 (human-judged meaningful) is NOT computed here; it comes from the coded sample.
    """
    prev_primary, next_primary = list(prev_primary or []), list(next_primary or [])
    prev_secondary, next_secondary = list(prev_secondary or []), list(next_secondary or [])
    raw = [(o.get("title"), o.get("description"), o.get("time_frame")) for o in prev_primary] != \
          [(o.get("title"), o.get("description"), o.get("time_frame")) for o in next_primary]
    pairs, dropped, added = match_outcomes(prev_primary, next_primary, threshold)
    cats, details = set(), []
    for i, j, kind in pairs:
        p, n = prev_primary[i], next_primary[j]
        if kind == "fuzzy":
            cats.add("TITLE_EDIT_MINOR")
            details.append(f"title edit: {p.get('title')!r} -> {n.get('title')!r}")
        if normalise_time_frame(p.get("time_frame")) != normalise_time_frame(n.get("time_frame")):
            cats.add("TIMEFRAME_EDIT")
            details.append(f"time frame: {p.get('time_frame')!r} -> {n.get('time_frame')!r}")
        if normalise_text(p.get("description")) != normalise_text(n.get("description")):
            cats.add("DESCRIPTION_EDIT")
            details.append(f"description edited for {n.get('title')!r}")
    sec_prev_keys = {_key(o) for o in prev_secondary}
    sec_next_keys = {_key(o) for o in next_secondary}
    set_change = False
    for i in dropped:
        k = _key(prev_primary[i])
        if k in sec_next_keys:
            cats.add("MOVED_TO_SECONDARY")
            details.append(f"moved to secondary: {prev_primary[i].get('title')!r}")
        else:
            cats.add("DROPPED")
            details.append(f"dropped: {prev_primary[i].get('title')!r}")
        set_change = True
    for j in added:
        k = _key(next_primary[j])
        if k in sec_prev_keys:
            cats.add("PROMOTED_FROM_SECONDARY")
            details.append(f"promoted from secondary: {next_primary[j].get('title')!r}")
        else:
            cats.add("ADDED")
            details.append(f"added: {next_primary[j].get('title')!r}")
        set_change = True
    if dropped and added and cats & {"DROPPED", "ADDED"} == {"DROPPED", "ADDED"}:
        cats -= {"DROPPED", "ADDED"}
        cats.add("REPLACED")
    if not cats:
        category = "FORMAT_ONLY" if raw else "NONE"
    elif len(cats) == 1:
        category = next(iter(cats))
    else:
        category = "MULTIPLE"
    return {"raw_changed": raw, "set_change": set_change, "category": category,
            "details": sorted(details)}
