"""Reading posted values and classifying effect types (PROTOCOL.md section 3)."""
import gzip
import json
import re
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RAW = ROOT / "data" / "raw"
RESULTS = ROOT / "results"
LOCAL = ROOT / "local"  # files holding NCT numbers: not for release

NUM = r"[+-]?(?:(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
NUM_RE = re.compile(NUM + r"\Z")
P_RE = re.compile(r"(<=|>=|<|>|=)?\s*(" + NUM + r")\Z")
INT_RE = re.compile(r"(\d{1,3}(?:,\d{3})+|\d+)(?:\.0*)?\Z")


class Num:
    """A reported number and one unit of its last reported decimal place."""
    __slots__ = ("v", "unit")

    def __init__(self, text):
        d = Decimal(text.replace(",", ""))
        self.v = d
        e = d.as_tuple().exponent
        self.unit = Decimal(1).scaleb(e)


def read_num(x):
    if x is None:
        return None
    s = str(x).strip()
    if not NUM_RE.match(s):
        return None
    return Num(s)


def read_p(x):
    """Return (operator, Num) or None."""
    if x is None:
        return None
    m = P_RE.match(str(x).strip())
    if not m:
        return None
    return (m.group(1) or "=", Num(m.group(2)))


def read_count(x):
    """Participant count: a non-negative integer (a zero decimal part is allowed), no tolerance."""
    if x is None:
        return None
    s = str(x).strip()
    m = INT_RE.match(s)
    if not m:
        return None
    return int(m.group(1).replace(",", ""))


EXCLUDE_TERMS = ("log", "ln ", "reduction", "efficacy", "1 -")
RATIO_TERMS = ("hazard ratio", "odds ratio", "risk ratio", "relative risk", "rate ratio",
               "geometric mean ratio", "ratio of geometric", "gmr")


def effect_class(param_type):
    """excluded / ratio / difference / unknown; substring tests, case ignored."""
    if param_type is None:
        return "unknown"
    s = str(param_type).lower()
    exact = s.strip() in ("hr", "or", "rr")
    names_ratio = exact or "ratio" in s or any(t in s for t in RATIO_TERMS)
    if any(t in s for t in EXCLUDE_TERMS) or (names_ratio and "difference" in s):
        return "excluded"
    if exact or any(t in s for t in RATIO_TERMS):
        return "ratio"
    if "difference" in s and "ratio" not in s:
        return "difference"
    return "unknown"


def iter_studies():
    for f in sorted(RAW.glob("page_*.json.gz")):
        with gzip.open(f, "rt", encoding="utf-8") as fh:
            yield from json.load(fh)["studies"]


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(obj, fh, indent=1, sort_keys=True, ensure_ascii=False)
