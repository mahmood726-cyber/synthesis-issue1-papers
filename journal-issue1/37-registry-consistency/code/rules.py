"""Rules R1-R6 and C1-C7 (PROTOCOL.md section 4).

check_study(study, variant) yields one Check per eligible unit per rule.
Interpretations of points the protocol leaves open are listed in ../DEVIATIONS.md.
"""
import math
import re
from collections import namedtuple
from decimal import Decimal

from common import effect_class, read_count, read_num, read_p

# key = (outcome index, analysis/measure index, group, sub-index); used for sorting
Check = namedtuple("Check", "rule unit key flag info")

TIER_A = ("R1", "R2", "R3", "R4", "C1", "C2", "C3", "C4")
TIER_B = ("R5", "R6", "C5", "C6", "C7")
ALL_RULES = ("R1", "R2", "R3", "R4", "R5", "R6", "C1", "C2", "C3", "C4", "C5", "C6", "C7")

Variant = namedtuple("Variant", "tol p_lo p_hi")
BASE = Variant(Decimal(1), Decimal("0.01"), Decimal("0.20"))
VARIANTS = {
    "base": BASE,
    "half_delta": BASE._replace(tol=Decimal("0.5")),
    "no_tolerance": BASE._replace(tol=Decimal(0)),
}
# R6 thresholds "p < 0.045 and p > 0.055": strict inequalities
P05 = Variant(Decimal(1), Decimal("0.045"), Decimal("0.055"))
VARIANTS["r6_around_005"] = P05


def _words(terms):
    """A term counts as mentioned when it starts at a word boundary."""
    return re.compile(r"\b(?:" + "|".join(terms) + ")", re.I)


R5_EXCL = _words(["exact", "bootstrap", "profile", "score", "miettinen", "farrington",
                  "newcombe", "bayes", "credible", "firth"])
R6_EXCL = _words([r"one[- ]?sided", r"1[- ]?sided", r"non[- ]?inferior", "equivalence",
                  "adjusted p", "bonferroni", "holm", "hochberg", "interaction", "trend",
                  r"within[- ]group", "wilcoxon", r"mann[- ]whitney", r"van[- ]elteren", "sign test"])
POOLED = re.compile(r"\b(?:total|all|overall|combined|pooled)\b", re.I)
SUPERIORITY = ("SUPERIORITY", "SUPERIORITY_OR_OTHER", "SUPERIORITY_OR_OTHER_LEGACY")
COMMENT_FIELDS = ("statisticalMethod", "statisticalComment", "pValueComment", "estimateComment",
                  "nonInferiorityComment", "ciLowerLimitComment", "ciUpperLimitComment")


def get(d, *path):
    for p in path:
        if not isinstance(d, dict):
            return None
        d = d.get(p)
    return d


def analysis_checks(a, oi, ai, v):
    """R1-R6 for one posted analysis of a primary outcome."""
    t = v.tol
    ptype = a.get("paramType")
    cls = effect_class(ptype)
    pt = (ptype or "").lower().strip()
    two = a.get("ciNumSides") == "TWO_SIDED"
    raw = {"est": a.get("paramValue"), "lo": a.get("ciLowerLimit"), "hi": a.get("ciUpperLimit")}
    n = {k: read_num(x) for k, x in raw.items()}
    E, L, U = n["est"], n["lo"], n["hi"]
    text = " ".join(str(a.get(f) or "") for f in COMMENT_FIELDS)
    info = {"cls": cls}
    key = (oi, ai, "", 0)

    def mk(rule, flag):
        return Check(rule, "analysis", key, bool(flag), info)

    def d(x):
        return x.unit * t

    if two and L and U:
        yield mk("R1", L.v - d(L) > U.v + d(U))
    if two and E and L and U:
        yield mk("R2", E.v + d(E) < L.v - d(L) or E.v - d(E) > U.v + d(U))
    present = [k for k in raw if raw[k] is not None]
    if cls == "ratio" and present and all(n[k] for k in present):
        yield mk("R3", any(n[k].v + d(n[k]) < 0 for k in present))
    p = read_p(a.get("pValue"))
    if p:
        yield mk("R4", p[1].v < 0 or p[1].v > 1 + d(p[1]))

    # R5
    if two and E and L and U and cls == "ratio" and not R5_EXCL.search(text):
        method = (a.get("statisticalMethod") or "").lower()
        is_type = ("hazard ratio" in pt or pt == "hr"
                   or (("odds ratio" in pt or pt == "or") and "logistic" in method)
                   or "geometric mean ratio" in pt or "ratio of geometric" in pt or "gmr" in pt)
        if is_type and all(x.v - d(x) > 0 for x in (E, L, U)):
            half = (math.log(float(U.v)) - math.log(float(L.v))) / 2
            if half > 0:
                e_lo, e_hi = (math.log(float(E.v - d(E))), math.log(float(E.v + d(E))))
                m_lo = (math.log(float(L.v - d(L))) + math.log(float(U.v - d(U)))) / 2
                m_hi = (math.log(float(L.v + d(L))) + math.log(float(U.v + d(U)))) / 2
                gap = max(0.0, e_lo - m_hi, m_lo - e_hi)
                yield mk("R5", gap > 0.10 * half + 1e-12)

    # R6
    ambiguous = cls == "ratio" and E and L and U and min(E.v, L.v, U.v) > 10
    pct = read_num(a.get("ciPctValue"))
    if (cls in ("ratio", "difference") and not ambiguous and two and L and U and p
            and pct is not None and pct.v == 95
            and len(a.get("groupIds") or []) == 2
            and a.get("nonInferiorityType") in SUPERIORITY
            and a.get("testedNonInferiority") is not True
            and not R6_EXCL.search(text)):
        op, x = p
        strict = v.p_lo == P05.p_lo
        at_most = op in ("=", "<", "<=")  # p is at most x
        at_least = op in ("=", ">", ">=")  # p is at least x
        low = at_most and (x.v < v.p_lo if strict and op != "<" else x.v <= v.p_lo)
        high = at_least and (x.v > v.p_hi if strict and op != ">" else x.v >= v.p_hi)
        if op == "=" or low or high:
            null = Decimal(1) if cls == "ratio" else Decimal(0)
            inside = L.v + d(L) <= null <= U.v - d(U)
            outside = null < L.v - d(L) or null > U.v + d(U)
            yield mk("R6", (low and inside) or (high and outside))


def pick_denoms(denoms):
    """Participant denominators {groupId: count or None}; None if no Participants entry."""
    for dn in denoms or []:
        if str(dn.get("units", "")).strip().lower() == "participants":
            return {c.get("groupId"): read_count(c.get("value")) for c in dn.get("counts", [])}
    return None


def category_checks(rule, m, oi, mi, fallback):
    """C2 / C3: a category count above the group's denominator."""
    if m.get("paramType") != "COUNT_OF_PARTICIPANTS":
        return
    own = m.get("denoms") or fallback
    for ci, cl in enumerate(m.get("classes") or []):
        den = pick_denoms(cl.get("denoms") or own)
        if den is None:
            continue
        for gi, cat in enumerate(cl.get("categories") or []):
            for meas in cat.get("measurements") or []:
                g = meas.get("groupId")
                x, n = read_count(meas.get("value")), den.get(g)
                if x is None or n is None:
                    continue
                yield Check(rule, "category", (oi, mi, g or "", ci * 1000 + gi), x > n,
                            {"cls_i": ci, "cat_i": gi, "count": x, "denom": n})


def flow_started(periods):
    """Sum of STARTED over groups in the first period, or None."""
    if not periods:
        return None
    for ms in periods[0].get("milestones") or []:
        if ms.get("type") == "STARTED":
            vals = [read_count(a.get("numSubjects")) for a in ms.get("achievements") or []]
            if vals and all(x is not None for x in vals):
                return sum(vals)
    return None


def check_study(s, v=BASE):
    res = s.get("resultsSection") or {}
    crossover = get(s, "protocolSection", "designModule", "designInfo", "interventionModel") == "CROSSOVER"
    outcomes = get(res, "outcomeMeasuresModule", "outcomeMeasures") or []
    primary = [(i, o) for i, o in enumerate(outcomes) if o.get("type") == "PRIMARY"]

    for oi, o in primary:
        for ai, a in enumerate(o.get("analyses") or []):
            yield from analysis_checks(a, oi, ai, v)

    ae = res.get("adverseEventsModule") or {}
    for gi, g in enumerate(ae.get("eventGroups") or []):
        for si, pre in enumerate(("deaths", "serious", "other")):
            x, n = read_count(g.get(pre + "NumAffected")), read_count(g.get(pre + "NumAtRisk"))
            if x is not None and n is not None:
                yield Check("C1", "ae_group", (-1, gi, g.get("id") or "", si), x > n,
                            {"which": pre, "count": x, "denom": n})

    for oi, o in primary:
        yield from category_checks("C2", o, oi, -1, None)

    base = res.get("baselineCharacteristicsModule") or {}
    for mi, m in enumerate(base.get("measures") or []):
        yield from category_checks("C3", m, -1, mi, base.get("denoms"))

    periods = get(res, "participantFlowModule", "periods") or []
    for pi, per in enumerate(periods):
        cnt = {}
        for ms in per.get("milestones") or []:
            for a in ms.get("achievements") or []:
                cnt.setdefault(a.get("groupId") or "", {})[ms.get("type")] = read_count(a.get("numSubjects"))
        for g in sorted(cnt):
            st, co, nc = (cnt[g].get(k) for k in ("STARTED", "COMPLETED", "NOT COMPLETED"))
            info = {"period": pi, "started": st, "completed": co, "not_completed": nc}
            if st is not None and co is not None:
                yield Check("C4", "flow_group", (-1, pi, g, 0), co > st, info)
                if nc is not None:
                    yield Check("C5", "flow_group", (-1, pi, g, 1), co + nc != st, info)

    started = flow_started(periods)
    if started is None or crossover:
        return

    # C6: each primary outcome; record excluded if a primary-outcome group title is pooled
    titles = [g.get("title") or "" for _, o in primary for g in o.get("groups") or []]
    if not any(POOLED.search(t) for t in titles):
        for oi, o in primary:
            den = pick_denoms(o.get("denoms"))
            if den and all(x is not None for x in den.values()):
                tot = sum(den.values())
                yield Check("C6", "outcome", (oi, -1, "", 0), tot > started,
                            {"total": tot, "started": started})

    # C7
    groups = base.get("groups") or []
    total_ids = [g.get("id") for g in groups if (g.get("title") or "").strip().lower() == "total"]
    others = [g.get("title") or "" for g in groups if g.get("id") not in total_ids]
    den = pick_denoms(base.get("denoms"))
    if den and not any(POOLED.search(t) for t in others):
        if total_ids:
            vals = [den.get(total_ids[0])] if len(total_ids) == 1 else []
        else:
            vals = list(den.values())
        if vals and all(x is not None for x in vals):
            tot = sum(vals)
            yield Check("C7", "trial", (-1, -1, "", 0), tot > started,
                        {"total": tot, "started": started, "used_total_group": bool(total_ids)})
