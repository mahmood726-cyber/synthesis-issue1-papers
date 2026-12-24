"""Usability rules (PROTOCOL.md sections 3 and 4).

Points the protocol leaves open are listed in ../DEVIATIONS.md.
`opts` is a set of sensitivity switches (section 7); an empty set is the main definition.
"""
import re
from decimal import Decimal

from common import read_count, read_num, read_p

ONE_ROW = "one_row"
NO_PERCENT = "no_percentage"
NO_LS = "no_least_squares"
MEDIANS = "medians_allowed"
EXACT_P = "exact_p_allowed"
UNKNOWN = "unknown_types_allowed"
SWITCHES = (ONE_ROW, NO_PERCENT, NO_LS, MEDIANS, EXACT_P, UNKNOWN)

POOLED = re.compile(r"\b(total|overall|combined|pooled)\b", re.I)
ALL_FIRST = re.compile(r"\s*all\b", re.I)
PERCENT_UNIT = re.compile(r"^(percentage|percent|%|proportion) of (participants|patients|subjects)$")
CI_DISPERSION = re.compile(r"^(80|90|95|97\.5|99)% confidence interval$")
COMPARATORS = ("ACTIVE_COMPARATOR", "PLACEBO_COMPARATOR", "SHAM_COMPARATOR", "NO_INTERVENTION")
CONTINUOUS = ("MEAN", "LEAST_SQUARES_MEAN")
GEOMETRIC = ("GEOMETRIC_MEAN", "GEOMETRIC_LEAST_SQUARES_MEAN")
LS_TYPES = ("LEAST_SQUARES_MEAN", "GEOMETRIC_LEAST_SQUARES_MEAN")


def path(d, *keys):
    for k in keys:
        if not isinstance(d, dict):
            return None
        d = d.get(k)
    return d


def enum(x):
    """'Standard Error' and 'STANDARD_ERROR' both become 'STANDARD_ERROR'."""
    return re.sub(r"[^A-Z0-9]+", "_", str(x or "").upper()).strip("_")


def dispersion_kind(x):
    """SD, SE, CI (a listed level), GCV, RANGE (quartiles or full range) or None."""
    raw = str(x or "").strip().lower()
    if CI_DISPERSION.match(raw):
        return "CI"
    e = enum(x)
    if e == "STANDARD_DEVIATION":
        return "SD"
    if e in ("STANDARD_ERROR", "STANDARD_ERROR_OF_MEAN", "STANDARD_ERROR_OF_THE_MEAN"):
        return "SE"
    if e.startswith("GEOMETRIC_COEFFICIENT"):
        return "GCV"
    if e in ("INTER_QUARTILE_RANGE", "FULL_RANGE"):
        return "RANGE"
    return None


def analysis_type(param_type):
    """ratio / difference / unknown."""
    s = str(param_type or "").lower()
    if "ratio" in s or "relative risk" in s or "gmr" in s or s.strip() in ("hr", "or", "rr"):
        return "ratio"
    if "diff" in s:
        return "difference"
    return "unknown"


def excluded_group(title):
    t = str(title or "")
    return bool(POOLED.search(t) or ALL_FIRST.match(t))


def group_titles(o):
    return {g.get("id"): str(g.get("title") or "") for g in o.get("groups") or []}


# --- route A ---------------------------------------------------------------

def analysis_pair(a, titles, opts=frozenset()):
    """The pair of group ids if this posted analysis gives route A, else None."""
    ids = a.get("groupIds") or []
    if len(ids) != 2 or ids[0] == ids[1] or any(excluded_group(titles.get(i)) for i in ids):
        return None
    kind = analysis_type(a.get("paramType"))
    if kind == "unknown" and UNKNOWN not in opts:
        return None
    est = read_num(a.get("paramValue"))
    if est is None:
        return None
    pair = tuple(sorted(ids))
    pct = read_num(a.get("ciPctValue"))
    lo, hi = read_num(a.get("ciLowerLimit")), read_num(a.get("ciUpperLimit"))
    if (a.get("ciNumSides") == "TWO_SIDED" and pct is not None and Decimal(50) <= pct <= Decimal("99.9")
            and lo is not None and hi is not None and lo < hi and (kind != "ratio" or lo > 0)):
        return pair
    if kind != "ratio" and dispersion_kind(a.get("dispersionType")) == "SE":
        se = read_num(a.get("dispersionValue"))
        if se is not None and se > 0:
            return pair
    if EXACT_P in opts:
        p = read_p(a.get("pValue"))
        if p and p[0] == "=" and 0 < p[1] < 1 and (kind != "ratio" or est > 0):
            return pair
    return None


# --- route B ---------------------------------------------------------------

def participants(denoms):
    """{groupId: count} from the denominator in units 'Participants', else None."""
    for d in denoms or []:
        if str(d.get("units") or "").strip().lower() == "participants":
            return {c.get("groupId"): read_count(c.get("value")) for c in d.get("counts") or []}
    return None


def units_not_participants(o):
    u = o.get("typeUnitsAnalyzed") or o.get("denomUnitsSelected")
    return bool(u) and str(u).strip().lower() != "participants"


def arm_value(o, m, n, opts=frozenset()):
    """What one group's cell in one row gives: None, or ('binary'|'continuous', spread_is_zero)."""
    ptype = enum(o.get("paramType"))
    unit = str(o.get("unitOfMeasure") or "").strip().lower()
    if n is None or n < 1:
        return None
    if ptype == "COUNT_OF_PARTICIPANTS":
        x = read_count(m.get("value"))
        return ("binary", False) if x is not None and x <= n else None
    if ptype == "NUMBER":
        match = PERCENT_UNIT.match(unit)
        if match:
            if NO_PERCENT in opts:
                return None
            v = read_num(m.get("value"))
            top = 1 if match.group(1) == "proportion" else 100
            return ("binary", False) if v is not None and 0 <= v <= top else None
        if unit in ("participants", "patients"):
            x = read_count(m.get("value"))
            return ("binary", False) if x is not None and x <= n else None
        return None
    if n < 2:
        return None
    if NO_LS in opts and ptype in LS_TYPES:
        return None
    value = read_num(m.get("value"))
    if value is None:
        return None
    kind = dispersion_kind(o.get("dispersionType"))
    spread = read_num(m.get("spread"))
    lo, hi = read_num(m.get("lowerLimit")), read_num(m.get("upperLimit"))
    limits = lo is not None and hi is not None
    if ptype in CONTINUOUS:
        if kind in ("SD", "SE"):
            return ("continuous", spread == 0) if spread is not None and spread >= 0 else None
        return ("continuous", False) if kind == "CI" and limits else None
    if ptype in GEOMETRIC or ptype == "LOG_MEAN":
        if ptype in GEOMETRIC:
            raw_lo = m.get("lowerLimit")
            if value <= 0 or (raw_lo is not None and lo is not None and lo <= 0):
                return None
        if kind in ("GCV", "SD", "SE"):
            return ("continuous", False) if spread is not None and spread >= 0 else None
        return ("continuous", False) if kind == "CI" and limits else None
    if ptype == "MEDIAN" and MEDIANS in opts:
        return ("continuous", False) if kind == "RANGE" and limits else None
    return None


def arm_pairs(o, crossover, opts=frozenset()):
    """Pairs of group ids that give route B in at least one shared row."""
    if crossover or units_not_participants(o):
        return set()
    classes = o.get("classes") or []
    if ONE_ROW in opts and (len(classes) != 1 or len(classes[0].get("categories") or []) > 2):
        return set()
    titles = group_titles(o)
    pairs = set()
    for cl in classes:
        den = participants(cl.get("denoms") or o.get("denoms"))
        if den is None:
            continue
        for cat in cl.get("categories") or []:
            ok = {}
            for m in cat.get("measurements") or []:
                g = m.get("groupId")
                if excluded_group(titles.get(g)):
                    continue
                v = arm_value(o, m, den.get(g), opts)
                if v:
                    ok[g] = v[1]
            ids = sorted(ok, key=str)
            for i, a in enumerate(ids):
                for b in ids[i + 1:]:
                    if not (ok[a] and ok[b]):  # not both spreads zero
                        pairs.add((a, b))
    return pairs


# --- comparator, outcome, trial --------------------------------------------

def norm_label(s):
    return re.sub(r"[^a-z0-9]", "", str(s or "").lower())


def comparator_identified(pairs, titles, arms):
    labels = {}
    for a in arms:
        labels.setdefault(norm_label(a.get("label")), []).append(a.get("type"))
    for x, y in pairs:
        kx, ky = norm_label(titles.get(x)), norm_label(titles.get(y))
        if kx and ky and kx != ky and len(labels.get(kx, [])) == 1 and len(labels.get(ky, [])) == 1:
            if (labels[kx][0] in COMPARATORS) != (labels[ky][0] in COMPARATORS):
                return True
    return False


def outcome_routes(o, crossover, opts=frozenset()):
    """(pairs by route A, pairs by route B)."""
    titles = group_titles(o)
    a = {p for p in (analysis_pair(x, titles, opts) for x in o.get("analyses") or []) if p}
    return a, arm_pairs(o, crossover, opts)


def primary_outcomes(s):
    lst = path(s, "resultsSection", "outcomeMeasuresModule", "outcomeMeasures") or []
    return [o for o in lst if o.get("type") == "PRIMARY"]


def is_crossover(s):
    return path(s, "protocolSection", "designModule", "designInfo", "interventionModel") == "CROSSOVER"


def stratum(has_a, has_b):
    return "A" if has_a else "B" if has_b else "N"


def evaluate(s):
    """One row per record; None when there is no primary outcome measure in the results section."""
    prim = primary_outcomes(s)
    if not prim:
        return None
    cross = is_crossover(s)
    first = prim[0]
    a, b = outcome_routes(first, cross)
    arms = path(s, "protocolSection", "armsInterventionsModule", "armGroups") or []
    usable = [bool(a or b)]
    for o in prim[1:]:
        x, y = outcome_routes(o, cross)
        usable.append(bool(x or y))
    posted = path(s, "protocolSection", "statusModule", "resultsFirstPostDateStruct", "date")
    phases = path(s, "protocolSection", "designModule", "phases") or []
    return {
        "a": bool(a), "b": bool(b), "stratum": stratum(a, b),
        "comparator": comparator_identified(a | b, group_titles(first), arms),
        "variants": {sw: any(outcome_routes(first, cross, frozenset([sw]))) for sw in SWITCHES},
        "crossover": cross,
        "measure": enum(first.get("paramType")) or "NOT_GIVEN",
        "phases": phases,
        "sponsor": path(s, "protocolSection", "sponsorCollaboratorsModule", "leadSponsor", "class") or "NOT_GIVEN",
        "year": int(posted[:4]) if posted else None,
        "design": path(s, "protocolSection", "designModule", "designInfo", "interventionModel") or "NOT_GIVEN",
        "n_primary": len(prim), "n_primary_usable": sum(usable),
    }
