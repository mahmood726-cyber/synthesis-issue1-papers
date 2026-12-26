"""Study 69: eligibility, parsing and exact calculations. One source of truth for pilot and main run."""
import json
import re
import time
import urllib.parse
import urllib.request

import numpy as np
from scipy.special import gammaln

API = "https://clinicaltrials.gov/api/v2/studies"
FIELDS = ("NCTId,BriefTitle,OfficialTitle,BriefSummary,DetailedDescription,DesignModule,"
          "ArmGroupLabel,BaselineCharacteristicsModule,ParticipantFlowModule,LeadSponsorClass")
ALPHA = 0.01

CLUSTER = re.compile(
    r"cluster[- ]?randomi[sz]|randomi[sz]ed cluster|clusters? (?:were |will be |are )?randomi[sz]|"
    r"group[- ]randomi[sz]ed|unit of randomi[sz]ation (?:is|was|will be)(?! (?:the )?(?:individual|patient|participant|subject))|"
    r"randomi[sz](?:ed|ation) (?:at the level of|by|of) (?:the )?(?:schools?|practices?|villages?|clinics?|households?|"
    r"wards?|hospitals?|communit|classrooms?|famil)", re.I)
CROSSOVER = re.compile(r"cross[- ]?over", re.I)
STRAT_SEX = re.compile(
    r"(?:stratif|minimi[sz]ation)[^.]{0,150}\b(?:sex|gender)\b|\b(?:sex|gender)[- ](?:stratified|matched)\b|"
    r"\b(?:sex|gender)\b[^.]{0,40}stratification", re.I)
SEX_ARM = re.compile(r"\b(?:male|female|males|females|men|women|boys|girls)\b", re.I)


def study_text(s):
    p = s.get("protocolSection", {})
    i = p.get("identificationModule", {})
    d = p.get("descriptionModule", {})
    return " ".join(filter(None, [i.get("briefTitle"), i.get("officialTitle"),
                                  d.get("briefSummary"), d.get("detailedDescription")]))


def _int(x):
    try:
        v = float(str(x).replace(",", ""))
    except (TypeError, ValueError):
        return None
    return int(v) if v >= 0 and v == int(v) else None


def _is_total(g):
    return (g.get("title") or "").strip().lower() == "total"


def sex_counts(measure, gids):
    """Female and male counts per group, or None. Requires one class with exactly one Female and one Male row."""
    classes = measure.get("classes") or []
    if len(classes) != 1:
        return None
    rows = {}
    for c in classes[0].get("categories") or []:
        t = (c.get("title") or "").strip().lower()
        if t in ("female", "male"):
            if t in rows:
                return None
            rows[t] = {m.get("groupId"): _int(m.get("value")) for m in c.get("measurements") or []}
    if set(rows) != {"female", "male"}:
        return None
    out = []
    for g in gids:
        f, m = rows["female"].get(g), rows["male"].get(g)
        if f is None or m is None:
            return None
        out.append((f, m))
    return out


def extract(s, pair_only=False):
    """Return (row, None) or (None, reason). pair_only takes the first two groups (pilot, 3+ arm trials)."""
    res = s.get("resultsSection", {})
    base = res.get("baselineCharacteristicsModule", {})
    groups = [g for g in base.get("groups") or [] if not _is_total(g)]
    flow = res.get("participantFlowModule", {})
    fgroups = flow.get("groups") or []
    arms = s.get("protocolSection", {}).get("armsInterventionsModule", {}).get("armGroups") or []
    if pair_only:
        if len(groups) < 3:
            return None, "not_3plus_groups"
    elif not (len(groups) == 2 and len(fgroups) == 2 and len(arms) == 2):
        return None, "not_two_arm_two_group"
    groups = groups[:2]
    if any(SEX_ARM.search(g.get("title") or "") for g in groups):
        return None, "sex_defined_group"
    gids = [g.get("id") for g in groups]
    sexm = [m for m in base.get("measures") or []
            if re.match(r"\s*(?:sex|gender)\b", m.get("title") or "", re.I)]
    if not sexm:
        return None, "no_sex_measure"
    counts = None
    for m in sexm:
        counts = sex_counts(m, gids)
        if counts is not None:
            break
    if counts is None:
        return None, "sex_measure_unusable"
    if (m.get("paramType") or "").upper() not in ("COUNT_OF_PARTICIPANTS", "NUMBER", "COUNT_OF_UNITS"):
        return None, "sex_not_a_count"
    if "percent" in (m.get("unitOfMeasure") or "").lower():
        return None, "sex_as_percentage"
    denom = {}
    for d in base.get("denoms") or []:
        if (d.get("units") or "").lower() == "participants":
            denom = {c.get("groupId"): _int(c.get("value")) for c in d.get("counts") or []}
    for d in m.get("denoms") or []:
        if (d.get("units") or "").lower() == "participants":
            denom = {c.get("groupId"): _int(c.get("value")) for c in d.get("counts") or []}
    n = [denom.get(g) for g in gids]
    if any(v is None for v in n):
        return None, "no_participant_denominator"
    if any(f + mm > v for (f, mm), v in zip(counts, n)):
        return None, "sex_exceeds_denominator"
    (f1, m1), (f2, m2) = counts
    if f1 + m1 == 0 or f2 + m2 == 0:
        return None, "empty_group"
    if f1 + f2 == 0 or m1 + m2 == 0:
        return None, "single_sex"
    same_n = None
    periods = flow.get("periods") or []
    if periods and not pair_only:
        for ms in periods[0].get("milestones") or []:
            if (ms.get("type") or "").upper() == "STARTED":
                started = [_int(x.get("numSubjects")) for x in ms.get("achievements") or []]
                if len(started) == 2 and None not in started:
                    same_n = sorted(n) == sorted(started)
    return {"f1": f1, "m1": m1, "f2": f2, "m2": m2, "baseline_equals_started": same_n}, None


def exclusion(s):
    """Design-level reason a study is outside the primary sample, or None."""
    dz = s.get("protocolSection", {}).get("designModule", {}).get("designInfo", {})
    if dz.get("allocation") != "RANDOMIZED":
        return "not_randomised"
    if dz.get("interventionModel") != "PARALLEL":
        return "not_parallel"
    t = study_text(s)
    if CLUSTER.search(t):
        return "cluster"
    if CROSSOVER.search(t):
        return "crossover_text"
    if STRAT_SEX.search(t):
        return "stratified_by_sex"
    return None


def pmf(r1, r2, c):
    """Hypergeometric pmf of the female count in group 1: group sizes r1, r2, total females c."""
    x = np.arange(max(0, c - r2), min(r1, c) + 1)

    def lc(n, k):
        return gammaln(n + 1) - gammaln(k + 1) - gammaln(n - k + 1)

    p = np.exp(lc(r1, x) + lc(r2, c - x) - lc(r1 + r2, c))
    return x, p / p.sum()


def fisher_all(p):
    """Two-sided Fisher p value (minimum-likelihood rule) at every point of the support."""
    s = np.sort(p)
    cs = np.cumsum(s)
    return np.minimum(1.0, cs[np.searchsorted(s, p * (1 + 1e-7), side="right") - 1])


def evaluate(row, alpha=ALPHA):
    """(observed p, exact null probability of p < alpha) for one 2x2 table, margins fixed."""
    r1, r2 = row["f1"] + row["m1"], row["f2"] + row["m2"]
    x, p = pmf(r1, r2, row["f1"] + row["f2"])
    pv = fisher_all(p)
    return float(pv[row["f1"] - x[0]]), float(p[pv < alpha].sum())


def fetch(advanced, term=None, max_pages=10**6, page_size=500):
    """Yield studies with posted results, streamed; nothing is written to disk."""
    q = {"filter.advanced": advanced, "aggFilters": "results:with", "fields": FIELDS,
         "pageSize": str(page_size), "countTotal": "true"}
    if term:
        q["query.term"] = term
    token, pages = None, 0
    while pages < max_pages:
        if token:
            q["pageToken"] = token
        url = API + "?" + urllib.parse.urlencode(q)
        for attempt in range(5):
            try:
                req = urllib.request.Request(url, headers={"User-Agent": "registry-research-client"})
                with urllib.request.urlopen(req, timeout=120) as r:
                    d = json.load(r)
                break
            except Exception:
                if attempt == 4:
                    raise
                time.sleep(2 ** attempt)
        yield from d["studies"]
        token = d.get("nextPageToken")
        pages += 1
        if not token:
            return
