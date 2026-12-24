"""Eligibility, classification and conversion rules of PROTOCOL.md. Pure functions, no file access."""
import math
import re

I = re.I

# ---------------------------------------------------------------- text helpers
PLACEBO_WORD = re.compile(r"placebo|sugar[- ]pill|\bvehicle\b", I)
FILLER = set("group groups arm arms control controls comparator treatment treated oral tablet tablets capsule capsules "
             "injection injections infusion intravenous iv subcutaneous sc topical gel cream solution spray patch dose "
             "doses matching matched match patients patient subjects subject participants participant the a an of to for "
             "and with only once twice daily weekly pill pills drops ointment suspension powder inhaler inhaled nasal "
             "mg mcg ug g ml kg".split())
SKIP_GROUP = re.compile(r"^\s*(?:total|overall|all\b)|pooled|open[- ]label|extension|run[- ]?in|^\s*(?:baseline|screening)\b|"
                        r"healthy (?:control|volunteer)|non-?randomi[sz]ed|untreated|\(\s*baseline\s*\)|\bbaseline\s*$|"
                        r"(?:placebo|vehicle)\s*(?:\[[^\]]*\]|\([^)]*\))?\s*(?:;|,?\s*then\b|followed by|->|\u2192)", I)
TIME_WORD = re.compile(r"\b(?:week|month|day|year|visit|hour|minute|min)s?\b", I)


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def tokens(s):
    return set(norm(s).split())


def core_tokens(s):
    """Tokens that name something: no placebo words, fillers or bare numbers."""
    return {t for t in tokens(PLACEBO_WORD.sub(" ", s)) if t not in FILLER and not t.isdigit()}


def pure_placebo(title):
    """A placebo word and nothing else that names an intervention ('Placebo matching X' counts as pure)."""
    if not PLACEBO_WORD.search(title):
        return False
    t = re.sub(r"(placebo|vehicle|sugar pill)\s*\(?\s*(?:matching|matched|to match|for|identical to)\b.*", r"\1", title, flags=I)
    return not core_tokens(t)


def add_on_placebo(title, others):
    """'X + placebo' where another group without a placebo word is 'X + Y'."""
    if not PLACEBO_WORD.search(title) or not re.search(r"\+|\bplus\b|\band\b|\bwith\b|/", title, I):
        return False
    mine = core_tokens(title)
    return bool(mine) and any(not PLACEBO_WORD.search(o) and mine < core_tokens(o) for o in others)


def classify_groups(groups, arms, interventions):
    """{group id: (role, how)} for results groups. role: 'placebo', 'experimental', 'active' or None.

    groups: results groups [{id,title}]; arms: protocol armGroups; interventions: protocol interventions.
    Order of rules: (a) exact arm label; (b) pure placebo title; (c) add-on placebo; (d) shared intervention name
    with an experimental arm; (e) two groups, two arms (one placebo, one other)."""
    labels = {}
    for a in arms:
        labels.setdefault(norm(a.get("label")), set()).add(a.get("type"))
    names = {}
    for iv in interventions:
        for n in [iv.get("name", "")] + iv.get("otherNames", []):
            for lab in iv.get("armGroupLabels", []):
                names.setdefault(norm(lab), set()).update(core_tokens(n))
    exp_tokens, other_tokens = set(), set()
    for a in arms:
        t = core_tokens(a.get("label", "")) | names.get(norm(a.get("label")), set())
        (exp_tokens if a.get("type") == "EXPERIMENTAL" else other_tokens).update(t)
    distinctive = exp_tokens - other_tokens
    out, titles = {}, {g["id"]: g.get("title", "") for g in groups}
    for gid, title in titles.items():
        role, how = None, None
        types = labels.get(norm(title), set())
        if SKIP_GROUP.search(title):
            pass
        elif len(types) == 1:
            t = next(iter(types))
            role = {"PLACEBO_COMPARATOR": "placebo", "EXPERIMENTAL": "experimental", "ACTIVE_COMPARATOR": "active"}.get(t)
            how = "label"
            if role in ("experimental", "active") and pure_placebo(title):
                role = None
        elif pure_placebo(title):
            role, how = "placebo", "pure"
        elif add_on_placebo(title, [v for k, v in titles.items() if k != gid]):
            role, how = "placebo", "add-on"
        elif not PLACEBO_WORD.search(title) and core_tokens(title) & distinctive:
            role, how = "experimental", "name"
        out[gid] = (role, how)
    if len(titles) == 2 and len(arms) == 2:
        kinds = sorted("P" if a.get("type") == "PLACEBO_COMPARATOR" else "T" for a in arms)
        if kinds == ["P", "T"]:
            a_type = next(a.get("type") for a in arms if a.get("type") != "PLACEBO_COMPARATOR")
            t_role = {"EXPERIMENTAL": "experimental", "ACTIVE_COMPARATOR": "active"}.get(a_type)
            (i, x), (j, y) = out.items()
            for known, other in ((i, j), (j, i)):
                if out[other][0] is None and not SKIP_GROUP.search(titles[other]):
                    if out[known][0] == "placebo" and t_role and not PLACEBO_WORD.search(titles[other]):
                        out[other] = (t_role, "pair")
                    elif out[known][0] in ("experimental", "active"):
                        out[other] = ("placebo", "pair")
    return out


INERT_WORD = re.compile(PLACEBO_WORD.pattern + r"|\bsham\b|\bsaline\b|sodium chloride|sterile water|\bdextrose\b", I)


def has_inert_wording(arms, group_title, pattern=INERT_WORD):
    """The group title, or a placebo-comparator arm (label, description, interventions), names something inert."""
    text = [group_title]
    for a in arms:
        if a.get("type") == "PLACEBO_COMPARATOR":
            text += [a.get("label", ""), a.get("description", "")] + a.get("interventionNames", [])
    return any(pattern.search(t) for t in text)


# ---------------------------------------------------------------- choosing groups
DOSE = re.compile(r"(\d+(?:\.\d+)?)\s*(mg/kg|mcg/kg|µg/kg|mcg|µg|ug|mg|g|iu|units?|%)(?![a-z])", I)
UNIT = {"mg/kg": ("mg/kg", 1.0), "mcg/kg": ("mg/kg", 1e-3), "µg/kg": ("mg/kg", 1e-3), "mcg": ("mg", 1e-3),
        "µg": ("mg", 1e-3), "ug": ("mg", 1e-3), "mg": ("mg", 1.0), "g": ("mg", 1e3), "iu": ("iu", 1.0),
        "unit": ("iu", 1.0), "units": ("iu", 1.0), "%": ("%", 1.0)}


def dose(title):
    """(unit family, largest dose written in the title) or None; None also when families are mixed."""
    title = title.replace("\u03bc", "\u00b5")  # Greek mu written for the micro sign
    found = [(UNIT[u.lower()][0], float(n) * UNIT[u.lower()][1]) for n, u in DOSE.findall(title)]
    fams = {f for f, _ in found}
    return (fams.pop(), max(v for _, v in found)) if len(fams) == 1 else None


def choose_treatment(candidates):
    """candidates: [(n, title, payload)] in registry order. Most analysed; tie: highest dose if all tied ones give a
    dose in one unit family; otherwise the first."""
    top = max(c[0] for c in candidates)
    tied = [c for c in candidates if c[0] == top]
    d = [dose(c[1]) for c in tied]
    if len(tied) > 1 and all(d) and len({x[0] for x in d}) == 1:
        return tied[max(range(len(tied)), key=lambda k: (d[k][1], -k))]
    return tied[0]


def duplicate_key(title):
    """Title without leading enumeration and cohort/part labels, for same-treatment duplicate groups."""
    t = re.sub(r"^\s*\(?\d+\s*[.):]\s+", "", title)
    t = re.sub(r"\b(?:cohort|part|group|arm|study|sequence)\s*[#:]?\s*(?:\d+|[A-Z]\b|[ivx]+\b)\s*[:,\-]?", " ", t, flags=I)
    return norm(t)


# ---------------------------------------------------------------- outcome measures
NOT_PARTICIPANT = re.compile(r"(?:percentage|percent|proportion|number|count|fraction)\s+of\s+(?:the\s+)?(?:\w+\s+){0,2}?"
                             r"(?:participants|patients|subjects|people|women|men|children|infants)|"
                             r"\bincidence\b|\bresponders?\b", I)
PERSON_UNIT = re.compile(r"^\s*(?:percentage of |percent of |proportion of |number of |count of )?"
                         r"(?:participants|patients|subjects)\s*$", I)
COUNT_TITLE = re.compile(r"\b(?:numbers?|counts?|frequency)\s+of\b|\b(?:lesion|episode|event|attack|seizure|exacerbation)s?\s+"
                         r"(?:counts?|frequency)\b|annuali[sz]ed .{0,40}\brate\b", I)
PK = re.compile(r"\bc ?max\b|\bt ?max\b|\bauc(?:\b|[0-9_])|area under .{0,40}(?:concentration|curve)|half[- ]life|"
                r"\bclearance of\b|pharmacokinetic", I)
ADJUSTED = re.compile(r"least[- ]squares?|\bls[- ]means?\b|adjusted means?|estimated marginal|marginal means?", I)
CHANGE = re.compile(r"\bchanges?\b|reduction|decrease|increase|difference from baseline|\bcfb\b|improvement|\bdelta\b|"
                    r"ratio to baseline|fold[- ]change|gain\b", I)
CHANGE_FROM = re.compile(r"change[sd]?\s+(?:\w+\s+)?from\s+(?:the\s+)?baseline|change[sd]?\s+in\s+.{0,60}\bfrom\s+baseline", I)
BASELINE_WORD = re.compile(r"\bbaseline\b|\bscreening\b|\bpre-?(?:dose|treatment|intervention)\b", I)
NOT_BASELINE_ONLY = re.compile(r"change|reduction|decrease|increase|improvement|\bfrom\b|\bto\b|\bpost|\bend\b|\bminus\b|"
                               r"\b(?:week|month|day|year|hour|minute|wk|min)s?\b", I)
BASELINE_TITLE = re.compile(r"^\s*(?:mean\s+)?(?:baseline|pre-?treatment|screening)\b(?!.{0,80}\b(?:change|to|post|week|month|day)\b)", I)
EXTENSION_TITLE = re.compile(r"open[- ]label|extension (?:study|period|phase)", I)


def baseline_row(row):
    """A row that reports the starting value: it names baseline and nothing that makes it a change or a later time."""
    return bool(BASELINE_WORD.search(row or "") and not NOT_BASELINE_ONLY.search(row or ""))


NON_RATIO_UNIT = re.compile(r"z[- ]?scores?|t[- ]scores?|\bsds\b|standard deviation scores?|\blog(?:10|2)?\b|\bln\b|logarithm|"
                            r"°\s*[cf]\b|degrees? (?:celsius|fahrenheit|c\b|f\b)|\bdecibels?\b|\bdb\b|logmar|diopt", I)
BOUNDED = re.compile(r"scores?\b|\bscale\b|points?\b|\bindex\b|questionnaire|inventory|\bvas\b|visual analog|rating|%|percent", I)


def outcome_excluded(title, unit, row, description):
    """Reason an outcome row is not eligible from its text, or None."""
    head = " ".join((title, row or ""))
    if PERSON_UNIT.search(unit) or NOT_PARTICIPANT.search(head + " " + unit):
        return "count or percentage of people"
    if COUNT_TITLE.search(head):
        return "count of events"
    if PK.search(head):
        return "pharmacokinetic"
    if ADJUSTED.search(" ".join((head, unit, description or ""))):
        return "model-adjusted mean"
    return None


def value_type(title, row, unit, time_frame, description):
    """'change' or 'final'. The row title decides when it speaks; then title and unit; then an explicit
    'change from baseline' in the time frame or description."""
    row = row or ""
    if CHANGE.search(row):
        return "change"
    if re.search(r"end[- ]of[- ](?:treatment|study)|\bfinal value|\bendpoint value|\babsolute value", row, I):
        return "final"
    if CHANGE.search(title + " " + unit):
        return "change"
    if CHANGE_FROM.search(" ".join((time_frame or "", description or ""))):
        return "change"
    return "final"


def weeks(text):
    """Longest time mentioned in a row title, in weeks, or None."""
    per = {"minute": 1 / 10080, "min": 1 / 10080, "hour": 1 / 168, "day": 1 / 7, "week": 1.0, "wk": 1.0,
           "month": 4.35, "year": 52.0}
    u = "minute|min|hour|day|week|wk|month|year"
    found = [float(n) * per[x.lower()] for n, x in re.findall(rf"(\d+(?:\.\d+)?)\s*-?\s*({u})s?\b", text, I)]
    found += [float(n) * per[x.lower()] for x, n in re.findall(rf"\b({u})s?\s*(\d+(?:\.\d+)?)", text, I)]
    return max(found) if found else None


def pick_row(rows):
    """rows: [(row title, payload)] eligible rows of one measure, in registry order. If every row title gives a time,
    the latest (first of equals); otherwise the first."""
    t = [weeks(r[0] or "") for r in rows]
    if all(x is not None for x in t):
        return rows[max(range(len(rows)), key=lambda k: (t[k], -k))]
    return rows[0]


def to_sd(spread, n, dispersion):
    """SD from the posted spread; None when unusable."""
    if spread is None or not math.isfinite(spread) or spread <= 0 or n is None or n < 2:
        return None
    if dispersion == "Standard Deviation":
        return spread
    if dispersion == "Standard Error":
        return spread * math.sqrt(n)
    return None


# ---------------------------------------------------------------- strata
AREAS = [("Oncology", r"^Neoplasms$"), ("Mental and behavioural", r"^Mental Disorders$"),
         ("Cardiovascular", r"^Cardiovascular Diseases$"), ("Respiratory", r"^Respiratory Tract Diseases$"),
         ("Endocrine, metabolic and nutritional", r"^(?:Nutritional and Metabolic Diseases|Endocrine System Diseases)$"),
         ("Neurological", r"^Nervous System Diseases$"), ("Digestive", r"^Digestive System Diseases$"),
         ("Skin", r"^Skin and Connective Tissue Diseases$"), ("Musculoskeletal", r"^Musculoskeletal Diseases$"),
         ("Urogenital", r"^(?:Male Urogenital Diseases|Female Urogenital Diseases|Urogenital Diseases|"
                        r"Female Urogenital Diseases and Pregnancy Complications)$"),
         ("Infection", r"^Infections$"), ("Immune", r"^Immune System Diseases$"), ("Eye", r"^Eye Diseases$")]


def therapy_area(mesh_terms):
    """First area in the fixed priority list matched by any MeSH condition term or ancestor."""
    for area, pattern in AREAS:
        if any(re.search(pattern, t) for t in mesh_terms):
            return area
    return "Other or unclassified"


FAMILIES = [("Pain", r"\bpain\b|\bache\b|migraine"), ("Blood pressure", r"blood pressure|\bsbp\b|\bdbp\b"),
            ("Glycaemic", r"hba1c|\ba1c\b|glucose|glyc[a-z]*[mh]ic|insulin"),
            ("Lipids", r"cholesterol|\bldl\b|\bhdl\b|triglycerid|lipoprotein|apolipoprotein"),
            ("Body size", r"body weight|\bweight\b|\bbmi\b|body mass|waist|fat mass"),
            ("Lung function", r"\bfev1?\b|\bfvc\b|forced expiratory|peak (?:expiratory )?flow|lung function|dlco"),
            ("Physical performance", r"walk|exercise|strength|physical performance|peak vo2|vo2 ?max"),
            ("Sleep", r"sleep|insomnia|awakening"),
            ("Rating scale or questionnaire", r"score|scale|questionnaire|inventory|index|points|rating|\bvas\b"),
            ("Laboratory or biomarker", r"level|concentration|serum|plasma|blood|urin|/ ?d?m?l\b|mmol|count")]


def outcome_family(title, unit):
    text = title + " " + unit
    for name, pattern in FAMILIES:
        if re.search(pattern, text, I):
            return name
    return "Other"


CROSSOVER = re.compile(r"cross[- ]?over", I)
SEQUENCE_ARM = re.compile(r"\bthen\b|\bsequence\b|\bfollowed by placebo\b|placebo first|first intervention", I)
CLUSTER = re.compile(r"cluster[- ]?randomi[sz]|randomi[sz]ed (?:by|in) clusters?|cluster[- ]level randomi[sz]", I)


def design_excluded(design, title_text, all_text, arm_labels):
    info = design.get("designInfo", {})
    if info.get("allocation") != "RANDOMIZED" or design.get("studyType") != "INTERVENTIONAL":
        return "not randomised interventional"
    if info.get("interventionModel") != "PARALLEL":
        return "not parallel-group"
    if CROSSOVER.search(title_text) or any(SEQUENCE_ARM.search(a) for a in arm_labels):
        return "cross-over wording"
    if CLUSTER.search(all_text):
        return "cluster wording"
    return None
