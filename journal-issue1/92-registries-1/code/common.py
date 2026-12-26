"""Shared pure functions for study 92 (CTIS <-> ClinicalTrials.gov link completeness and matcher benchmark).
No file or network access here, so everything can be tested on synthetic data (tests/test_all.py).
Frozen: this file is covered by PROTOCOL.sha256."""
import math
import re
import unicodedata
from datetime import date

import numpy as np

SEED = 20261226
TOPK = 50
SPONSOR_WORDS = (r"\b(inc|incorporated|ltd|limited|llc|gmbh|ag|sa|s a|sas|spa|s p a|bv|b v|nv|n v|co|corp|corporation|company|plc|kg|kgaa|ab|as|aps|oy|pty|"
                 r"the|of|de|di|und|and|for|et|e v|ev|srl|s r l|sl|s l|lp)\b")


# ---------------------------------------------------------------- text
def norm(s):
    """ASCII-fold, lower-case, keep letters and digits only, single spaces."""
    if not s:
        return ""
    s = unicodedata.normalize("NFKD", str(s))
    s = "".join(ch for ch in s if not unicodedata.combining(ch)).lower()
    return re.sub(r"[^a-z0-9]+", " ", s).strip()


def sponsor_norm(s):
    return re.sub(SPONSOR_WORDS, " ", norm(s)).strip()


def jaccard(a, b):
    a, b = set(a), set(b)
    return len(a & b) / len(a | b) if (a or b) else 0.0


# ---------------------------------------------------------------- CTIS record fields
def parse_dmy(s):
    """'24/12/2026' -> date; anything else -> None."""
    m = re.fullmatch(r"\s*(\d{1,2})/(\d{1,2})/(\d{4})\s*", s or "")
    if not m:
        return None
    try:
        return date(int(m[3]), int(m[2]), int(m[1]))
    except ValueError:
        return None


def sponsor_class(sponsor_type):
    """Pre-specified rule: industry iff the first listed CTIS sponsor type is 'Pharmaceutical company' or 'Industry'; else non-industry."""
    first = (sponsor_type or "").split(",")[0].strip().lower()
    return "industry" if first in ("pharmaceutical company", "industry") else "non-industry"


def phase_group(p):
    s = (p or "").lower()
    if "phase i and phase ii" in s:
        return "I/II"
    if "phase ii and phase iii" in s:
        return "II/III"
    if "phase iii and phase iv" in s:
        return "III/IV"
    if "(phase iv)" in s:
        return "IV"
    if "(phase iii)" in s:
        return "III"
    if "(phase ii)" in s:
        return "II"
    if "(phase i)" in s:
        return "I"
    return "other"


# ---------------------------------------------------------------- identifier patterns and gold routes
RE_EU4 = re.compile(r"20\d\d-\d{6}-\d\d-\d\d")      # CTIS number, e.g. 2023-503456-12-00
RE_EU3 = re.compile(r"20\d\d-5\d{5}-\d\d")           # CTIS number without the -00 suffix (6-digit part starts with 5)
RE_EUDRACT = re.compile(r"20\d\d-\d{6}-\d\d")        # EudraCT number (6-digit part does not start with 5 in practice)
RE_NCT = re.compile(r"NCT\d{8}")


def cited_ctis_number(value, ctis_set, ctis_by_3part):
    """Map an identifier cited in a CT.gov record to a CTIS number in the public list, or None.
    4-part exact match, or 3-part CTIS-style (starts with 5) matched to the -00 trial. No typo repair."""
    v = (value or "").strip()
    if RE_EU4.fullmatch(v):
        return v if v in ctis_set else None
    if RE_EU3.fullmatch(v):
        return ctis_by_3part.get(v)
    return None


def build_gold(idi_pairs, ctis_nct_field, eudract_of, nct_pool):
    """idi_pairs: iterable of (nct_id, id_value) from CT.gov id_information (all study types).
    ctis_nct_field: dict ctis_number -> NCT listed in the CTIS record (declared field only), or None.
    eudract_of: dict ctis_number -> EudraCT code of the transitioned trial.
    nct_pool: set of NCT ids in the candidate pool (interventional records).
    Returns dict with sets of (nct, ctis) for routes A, B, C and the counters needed for the report."""
    ctis_set = set(ctis_nct_field)
    by3 = {c[:-3]: c for c in ctis_set if len(c) > 3}
    inv = {}
    for c, e in eudract_of.items():
        if e:
            inv.setdefault(e.strip(), []).append(c)
    A, C = set(), set()
    A_out_of_pool, A_not_in_list, C_out_of_pool = set(), set(), set()
    for n, v in idi_pairs:
        v = (v or "").strip()
        if RE_EU4.fullmatch(v) or RE_EU3.fullmatch(v):
            c = cited_ctis_number(v, ctis_set, by3)
            if c is None:
                A_not_in_list.add((n, v))
            elif n in nct_pool:
                A.add((n, c))
            else:
                A_out_of_pool.add((n, c))
        if RE_EUDRACT.fullmatch(v) and v in inv:
            for c in inv[v]:
                if n in nct_pool:
                    C.add((n, c))
                else:
                    C_out_of_pool.add((n, c))
    B, B_out_of_pool = set(), set()
    for c, n in ctis_nct_field.items():
        if n and RE_NCT.fullmatch(n):
            (B if n in nct_pool else B_out_of_pool).add((n, c))
    return dict(A=A, B=B, C=C, A_out_of_pool=A_out_of_pool, A_not_in_list=A_not_in_list, B_out_of_pool=B_out_of_pool, C_out_of_pool=C_out_of_pool)


def typo_candidates(not_in_list, ctis_set):
    """Counted only, never added to gold: cited CTIS-format numbers that are absent from the list but whose
    '<6 digits>-<2>-<2>' tail equals the tail of a listed CTIS number with a different year."""
    tails = {}
    for c in ctis_set:
        tails.setdefault(c[5:], []).append(c)
    hits = 0
    for _, v in not_in_list:
        if RE_EU4.fullmatch(v) and v[5:] in tails and v not in ctis_set:
            hits += 1
    return hits


# ---------------------------------------------------------------- statistics
def wilson(k, n, z=1.959964):
    if n <= 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return (max(0.0, c - h), min(1.0, c + h))


def operating_curve(pos_s, pos_ok, neg_s):
    """Held-out scores. pos_s: best-candidate score of each trial that has a known twin; pos_ok: that candidate is a known twin;
    neg_s: best-candidate score of the same trials with their known twins removed from the pool.
    Returns thresholds (descending) with tpr (correct and >= t, over all positives, so missed and wrong both count against recall),
    wrong (positives whose top candidate is wrong but >= t, over positives) and fpr (negatives >= t, over negatives)."""
    pos_s = np.asarray(pos_s, float)
    pos_ok = np.asarray(pos_ok, bool)
    neg_s = np.asarray(neg_s, float)
    n, m = len(pos_s), len(neg_s)
    if n == 0 or m == 0:
        raise ValueError("empty positives or negatives")
    ths = np.unique(np.concatenate([pos_s, neg_s]))[::-1]
    ok_sorted = np.sort(pos_s[pos_ok])
    bad_sorted = np.sort(pos_s[~pos_ok])
    neg_sorted = np.sort(neg_s)
    cnt_ge = lambda arr, t: len(arr) - np.searchsorted(arr, t, side="left")
    tpr = cnt_ge(ok_sorted, ths) / n
    wrong = cnt_ge(bad_sorted, ths) / n
    fpr = cnt_ge(neg_sorted, ths) / m
    return ths, tpr, wrong, fpr


def precision_at(pi, tpr, wrong, fpr):
    """Precision of 'link proposed' decisions when a fraction pi of the trials being matched has a twin in the pool.
    Flagged = correct links + wrong links on trials with a twin + any link on trials without a twin."""
    tpr, wrong, fpr = np.asarray(tpr, float), np.asarray(wrong, float), np.asarray(fpr, float)
    den = pi * tpr + pi * wrong + (1 - pi) * fpr
    with np.errstate(divide="ignore", invalid="ignore"):
        return np.where(den > 0, pi * tpr / den, np.nan)


def operating_point(ths, tpr, wrong, fpr, recall_target=0.8):
    """Highest threshold at which recall >= target. None if recall never reaches it."""
    idx = np.where(tpr >= recall_target)[0]
    if len(idx) == 0:
        return None
    i = int(idx.min())
    return dict(threshold=float(ths[i]), tpr=float(tpr[i]), wrong=float(wrong[i]), fpr=float(fpr[i]))


def pi_star(tpr, wrong, fpr, target=0.9):
    """Smallest twin prevalence at which precision reaches target at a given operating point (closed form).
    precision >= q  <=>  pi*(tpr*(1-q) - q*wrong + q*fpr) >= q*fpr.  Returns 1.0 if never reached below 1, nan if fpr==0 and tpr>0 gives 0."""
    q = target
    a = tpr * (1 - q) - q * wrong + q * fpr
    b = q * fpr
    if b <= 0:
        return 0.0 if a >= 0 and tpr > 0 else float("nan")
    if a <= 0:
        return float("nan")      # unreachable at any prevalence
    return min(1.0, b / a)


def implied_prevalence(q_flagged, tpr, fpr):
    """Rogan-Gladen type solution of q = pi*tpr + (1-pi)*fpr for pi, clipped to [0, 1]. Needs tpr > fpr."""
    if tpr - fpr <= 1e-9:
        return float("nan")
    return float(min(1.0, max(0.0, (q_flagged - fpr) / (tpr - fpr))))


def kfold_ids(ids, k, seed):
    """Deterministic fold assignment: shuffled sorted ids split into k nearly equal folds. Returns dict id -> fold."""
    ids = sorted(ids)
    rng = np.random.default_rng(seed)
    perm = rng.permutation(len(ids))
    return {ids[j]: int(r % k) for r, j in enumerate(perm)}


def time_split(dates_by_id, frac=0.7):
    """Train = trials with date <= the date at index floor(frac*n) of the sorted dates (ties go to train); test = later."""
    items = sorted(dates_by_id.items(), key=lambda kv: (kv[1], kv[0]))
    cut = items[int(math.floor(frac * len(items))) - 1][1]
    train = {i for i, d in dates_by_id.items() if d <= cut}
    test = {i for i, d in dates_by_id.items() if d > cut}
    return cut, train, test
