"""Study 48: time-frame parser and flag rule (PROTOCOL.md section 4, as implemented in PROTOCOL_POSTHOC.md).
One source of truth. Deterministic, regex-based. Tested on synthetic strings only (tests/test_all.py)."""
import re
import unicodedata

PARSER_VERSION = "1.1"
TOLERANCE_DAYS = 31.0           # protocol 2: primary tolerance
MONTH_DAYS = 30.4375            # protocol 4.3
YEAR_DAYS = 365.25
UNIT_ORDER = {"hour": 0, "day": 1, "week": 2, "month": 3, "year": 4}
BANDS = ("up to 1.5", "1.5 to 3", "over 3 to 12", "over 12")

NUM_WORDS = {"one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6, "seven": 7, "eight": 8,
             "nine": 9, "ten": 10, "eleven": 11, "twelve": 12, "twenty-four": 24, "twenty four": 24}
_WORD_RX = re.compile(r"(?<![a-z])(twenty[- ]four|one|two|three|four|five|six|seven|eight|nine|ten|eleven|twelve)(?![a-z])")
_ABBR = (
    (re.compile(r"(?<![a-z])wks?(?![a-z])"), "weeks"),
    (re.compile(r"(?<![a-z])mos?(?![a-z])"), "months"),
    (re.compile(r"(?<![a-z])yrs?(?![a-z])"), "years"),
    (re.compile(r"(?<![a-z])hrs?(?![a-z])"), "hours"),
)
# 1.1: a thousands-separated number needs at most two groups and must not follow a digit or comma (with optional space),
# so that lists such as "96,120,144,168 hours" or "30, 60,120 days" are read item by item (see DEVIATIONS D1)
_NUM = r"(?P<num>(?<![\d,])(?<![\d,] )\d{1,3}(?:,\d{3}){1,2}(?![\d,])|\d+(?:\.\d+)?(?:/\d+)?)"
_UNIT = r"(?P<unit>hour|day|week|month|year)s?(?![a-z])"
EXPR_RX = re.compile(_NUM + r"\s*-?\s*" + _UNIT)
EXPR_UNIT_FIRST_RX = re.compile(r"(?<![a-z])(?P<unit>day|week|month|year)s?\s+(?P<num>\d+(?:\.\d+)?)(?![\d/.]*\s*-?\s*(?:hour|day|week|month|year))")
_GAP_RX = re.compile(r"^\s*(?:and\s+)?$")
EXCL_BEFORE_RX = re.compile(
    r"(?<![a-z])(?:age|aged|years old|history of|diagnosed|prior to|before|per day|per week|every|once|twice)(?![a-z])|"
    r"(?<![a-z])each\s+visit")
OLD_AFTER_RX = re.compile(r"^\s*old(?![a-z])")
MG_RX = re.compile(r"(?<![a-z])mg(?![a-z])")
EVENT_RX = re.compile(r"until death|until progression|end of (?:the )?study|through (?:the )?study completion|overall survival")
DISCHARGE_RX = re.compile(r"at discharge|post-?operatively|during the procedure")


def normalise(text):
    """Protocol 4.2."""
    t = unicodedata.normalize("NFKC", text or "").lower()
    t = re.sub(r"[\u2010-\u2015\u2212]", "-", t)
    t = _WORD_RX.sub(lambda m: str(NUM_WORDS[m.group(1).replace("-", " ")]), t)
    for rx, rep in _ABBR:
        t = rx.sub(rep, t)
    return t


def _to_number(s):
    s = s.replace(",", "")
    if "/" in s:
        a, b = s.split("/", 1)
        return float(a) / float(b) if float(b) != 0 else None
    return float(s)


def _days(num, unit, month_days, year_days):
    return num * {"hour": 1 / 24, "day": 1.0, "week": 7.0, "month": month_days, "year": year_days}[unit]


def _expressions(t, extended, month_days, year_days):
    """List of dicts (start, end, days, unit) after merging compound expressions (4.3)."""
    ex = []
    for m in EXPR_RX.finditer(t):
        n = _to_number(m.group("num"))
        if n is None:
            continue
        ex.append({"start": m.start(), "end": m.end(), "unit": m.group("unit"),
                   "days": _days(n, m.group("unit"), month_days, year_days)})
    if extended:
        for m in EXPR_UNIT_FIRST_RX.finditer(t):
            if any(e["start"] <= m.start() < e["end"] for e in ex):
                continue
            ex.append({"start": m.start(), "end": m.end(), "unit": m.group("unit"),
                       "days": _days(float(m.group("num")), m.group("unit"), month_days, year_days)})
        ex.sort(key=lambda e: e["start"])
    merged = []
    for e in ex:
        if merged and UNIT_ORDER[e["unit"]] < UNIT_ORDER[merged[-1]["unit"]] and _GAP_RX.match(t[merged[-1]["end"]:e["start"]]):
            p = merged[-1]
            p["days"] += e["days"]
            p["end"] = e["end"]
            p["unit"] = e["unit"]       # next part must be smaller still
        else:
            merged.append(dict(e))
    return merged


def _excluded(t, e):
    if EXCL_BEFORE_RX.search(t[max(0, e["start"] - 40):e["start"]]):
        return True
    if OLD_AFTER_RX.match(t[e["end"]:]) and e["unit"] == "year":
        return True
    if MG_RX.search(t[max(0, e["start"] - 20):e["end"] + 20]):
        return True
    return False


def parse_time_frame(text, extended=False, strict_event=False, month_days=MONTH_DAYS, year_days=YEAR_DAYS):
    """Return (category, upper_bound_days or None). category 'parseable' or an unparseable class (4.7).
    extended: also read 'week 12', 'day 28' (unit before number); strict_event: any event-anchor phrase makes the text unparseable."""
    t = normalise(text)
    if not t.strip():
        return "empty", None
    if not re.search(r"\d", t):
        return "no_digit", None
    if strict_event and EVENT_RX.search(t):
        return "event_anchored", None
    ex = _expressions(t, extended, month_days, year_days)
    kept = [e for e in ex if not _excluded(t, e)]
    if kept:
        return "parseable", max(e["days"] for e in kept)
    if EVENT_RX.search(t):
        return "event_anchored", None
    if DISCHARGE_RX.search(t):
        return "discharge_only", None
    if ex:
        return "only_excluded_expressions", None
    return "no_duration_expression", None


def is_flagged(upper_days, interval_days, tol=TOLERANCE_DAYS):
    """Protocol 4.8: U > I + tol."""
    return upper_days is not None and interval_days is not None and upper_days > interval_days + tol


def ratio_band(upper_days, interval_days):
    """Protocol 4.9: R = U / max(I, 1)."""
    r = upper_days / max(interval_days, 1.0)
    if r <= 1.5:
        return BANDS[0]
    if r <= 3:
        return BANDS[1]
    if r <= 12:
        return BANDS[2]
    return BANDS[3]


def wilson(k, n, z=1.959963984540054):
    if n <= 0:
        return (float("nan"), float("nan"))
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** 0.5) / d
    return (max(0.0, c - h), min(1.0, c + h))
