"""Matching and conversion rules (PROTOCOL.md). Pure functions."""
import math, re

I = re.I
OUTCOMES = {
    "SBP": re.compile(r"systolic blood pressure|systolic bp\b|\bsbp\b|blood pressure[^.]{0,25}\bsystolic|systolic and diastolic blood pressure", I),
    "DBP": re.compile(r"diastolic blood pressure|diastolic bp\b|\bdbp\b|blood pressure[^.]{0,25}\bdiastolic|systolic and diastolic blood pressure", I),
    "LDL": re.compile(r"\bldl[- ]?c\b|\bldl[- ]cholesterol|low[- ]density lipoprotein|\bldl\b(?=[^.]{0,20}\b(level|concentration|change))", I),
    "HBA1C": re.compile(r"\bhb ?a1c\b|\ba1c\b|\bgly(?:cated|cosylated) ha?emoglobin|ha?emoglobin a1c", I),
    "WALK": re.compile(r"\b6[- ]?(?:m|min|minutes?)[- ]?walk|\bsix[- ]minutes?[- ]walk|\b6mw[dt]\b", I),
}
NOT_CONTINUOUS = re.compile(r"proportion|percentage of (?:participants|patients|subjects)|percent of (?:participants|patients|subjects)|number of|"
                            r"minimum|maximum|maximal|\bpeak\b|lowest|highest|nadir|responder|achiev|reach(?:ed|ing)\b|time to|incidence|\bratio\b|area under|\bauc\b|variability|\bload\b|dipping|correlat|\bgoals?\b|[<>≤≥]", I)
NOT_BP = re.compile(r"pulmonary|ventric|ankle|\btoe\b|portal|intraocular", I)
NOT_LDL = re.compile(r"particle|oxidi[sz]|receptor|subfraction|\bsize\b|small[- ,]*dense|\bsd[- ]?ldl", I)
POPULATIONS = {
    "Hypertension": (r"hypertens|high blood pressure", r"pulmonary|ocular|intracranial|portal|pregnan|gestation|pre-?hypertens"),
    "Diabetes": (r"diabet|\bt[12]dm\b", r"insipidus|pre-?diabet|non[- ]?diabet|diabet[a-z]*(?: mellitus)? risk|risk (?:of|for) (?:type (?:2|1|ii) )?diabet"),
    "Dyslipidaemia": (r"dyslipid|hyperlipid|hypercholester|hypertriglycerid|hyperlipoprotein", None),
    "Coronary or cerebrovascular disease": (r"coronary|myocardial infarction|angina|isch[a]?emic heart|stroke|cerebrovascular|atherosclero", r"heat stroke"),
    "Heart failure": (r"heart failure|cardiac failure", None),
    "Pulmonary hypertension": (r"pulmonary (?:arterial )?hypertension|hypertension, pulmonary", None),
    "Peripheral artery disease": (r"peripheral (?:arter|vascular)|claudication", None),
    "Chronic kidney disease": (r"chronic kidney|\bckd\b|diabetic nephropathy|diabetic kidney|chronic renal|end[- ]stage (?:renal|kidney)|dialysis", None),
    "Obesity": (r"obes|overweight", None),
}
RANGE = {("SBP", "mmHg"): (3, 45), ("DBP", "mmHg"): (2, 30), ("LDL", "mg/dL"): (5, 90), ("LDL", "percent"): (5, 60),
         ("HBA1C", "%-points"): (0.1, 4), ("WALK", "m"): (15, 250)}


def populations(conditions):
    return [p for p, (yes, no) in POPULATIONS.items()
            if any(re.search(yes, c, I) and not (no and re.search(no, c, I)) for c in conditions)]


def outcomes_in(title, row_title):
    """Outcomes an (outcome measure title, row title) pair refers to; a title naming several needs a row that picks one."""
    title, row_title = VLDL.sub(" ", title), row_title or ""
    if VLDL.search(row_title):
        return []
    found = [k for k, p in OUTCOMES.items() if p.search(title)]
    if len(found) >= 1 and OTHER_MEASURE.search(row_title) and not any(OUTCOMES[k].search(row_title) for k in found):
        return []
    if NOT_CONTINUOUS.search(title + " " + row_title):
        return []
    if row_title and len(found) >= 1 and MEASURE_LIST.search(title):
        other_words = re.sub(r"[^A-Za-z]+", " ", ROW_WORDS.sub(" ", row_title)).strip()
        if other_words and not any(re.search(NAMED[k], row_title, I) for k in found):
            return []  # the title lists several measures and the row names none of ours
    if len(found) > 1:
        words = {"SBP": r"systolic|\bsbp\b", "DBP": r"diastolic|\bdbp\b"}
        found = [k for k in found if re.search(words.get(k, OUTCOMES[k].pattern), row_title, I)]
    if len(found) != 1:
        return []
    k = found[0]
    if k in ("SBP", "DBP"):
        if NOT_BP.search(title + " " + row_title):
            return []
        other = r"diastolic|\bdbp\b" if k == "SBP" else r"systolic|\bsbp\b"
        if re.search(other, row_title, I):
            return []
    if k == "LDL" and NOT_LDL.search(title + " " + row_title):
        return []
    return [k]


def level_ok(outcome, unit, values):
    """True when every arm mean (in table units) could be a level rather than a change."""
    lo, hi = LEVEL[(outcome, unit)]
    return all(lo <= v <= hi for v in values)


def states_change(title, time_frame, description):
    """The title, time frame or description says the figures are changes or differences from baseline."""
    return bool(SAYS_CHANGE.search(" . ".join((title, time_frame, description))))


def value_type(title, row_title, unit):
    """'change', 'percent change', 'baseline' or 'value'; the row title decides when it says."""
    for text in (row_title, title + " " + unit):
        if re.search(r"percent(?:age)?[- ]change|%\s*change|change[^.]{0,15}\(\s*%\s*\)|percent(?:age)? (?:reduction|decrease)", text, I):
            return "percent change"
        if re.search(r"change|reduction|decrease|increase|difference from baseline|\bcfb\b", text, I):
            return "change"
        if re.search(r"baseline", text, I) and not re.search(r"(?:week|month|day|year)s?\s*[1-9]|(?<![\d.])[1-9]\d*\s*-?\s*(?:week|month|day|year)", text, I):
            return "baseline"
    return "value"


def convert(outcome, vtype, unit):
    """Factor to the table unit, or None when the unit is not recognised."""
    u = unit.lower().strip()
    pct = bool(re.search(r"%|percent", u))
    if outcome in ("SBP", "DBP"):
        return ("mmHg", 1.0) if re.search(r"mm ?[-/]? ?\(?hg|mm mercury|mil?limet(?:er|re)s? ?(?:\((?:s|mm)\))? ?of (?:mercury|hg)", u) and vtype != "percent change" else None
    if outcome == "LDL":
        if pct:
            return ("percent", 1.0) if vtype in ("percent change", "change") else None
        if vtype == "percent change":
            return None
        if re.search(r"mg ?/ ?dl|milligrams? ?(?:\(mg\))? ?(?:per|/) ?decilit", u):
            return ("mg/dL", 1.0)
        if re.search(r"mmol ?/ ?l|millimol(?:es?)? ?(?:\(mmol\))? ?(?:per|/) ?l(?:it|\b)", u):
            return ("mg/dL", 38.67)
        return None
    if outcome == "HBA1C":
        if vtype == "percent change":
            return None
        if re.search(r"mmol ?/ ?mol", u):
            return ("%-points", 1 / 10.929)
        return ("%-points", 1.0) if pct or re.search(r"hba1c|a1c|glyc", u) else None
    if vtype == "percent change" or pct:
        return None
    if re.fullmatch(r"(?:m|meters?|metres?|meters? walked|distance in meters|meter \(m\)|meters \(m\)|m \(meters\)|distance ?\((?:m|meters|metres)\))", u):
        return ("m", 1.0)
    return ("m", 0.3048) if re.fullmatch(r"feet|ft", u) else None


def weeks(text):
    """Longest time mentioned, in weeks."""
    per = {"day": 1 / 7, "week": 1.0, "wk": 1.0, "month": 4.0, "year": 52.0}
    for i, word in enumerate("one two three four five six seven eight nine ten eleven twelve".split(), 1):
        text = re.sub(rf"\b{word}\b", str(i), text, flags=I)
    found = [float(n) * per[u.lower()] for n, u in re.findall(r"(\d+(?:\.\d+)?)\s*-?\s*(day|week|wk|month|year)s?\b", text, I)]
    found += [float(n) * per[u.lower()] for u, n in re.findall(r"\b(day|week|wk|month|year)s?\s*(\d+(?:\.\d+)?)", text, I)]
    return max(found) if found else None


def follow_up(row_title, time_frame, title=""):
    at = " ".join(m.group(0) for m in AT_TIME.finditer(title))
    w = weeks(row_title) or weeks(at) or weeks(time_frame)
    if w is None:
        hours = [float(x) for x in re.findall(r"\d+", " ".join(re.findall(r"[\d, and]+hours?[ -](?:post|after)", time_frame, I)))]
        w = max(hours) / 168 if hours else None
    if w is None and SHORT_TIME.search(time_frame):
        w = 0.0
    if w is None:
        return "unclear"
    return "up to 12 weeks" if w <= 12.5 else "13 to 26 weeks" if w <= 26.5 else "27 to 52 weeks" if w <= 53 else "over 52 weeks"


def setting(outcome, title, description=""):
    if outcome not in ("SBP", "DBP"):
        return ""
    if (not re.search(r"office|clinic|sitting|seated|\bhome\b|central|aortic", title + " " + description, I)
            and re.search(r"ambulatory|\babpm\b", description, I)):
        return "ambulatory"
    if re.search(r"ambulatory|\babpm\b|24[- ]?h", title, I):
        return "ambulatory"
    if re.search(r"\bhome\b", title, I):
        return "home"
    if re.search(r"central|aortic", title, I):
        return "central"
    return "other or unstated"


def pooled_sd(arms):
    """arms: [(n, sd)]."""
    return math.sqrt(sum((n - 1) * s * s for n, s in arms) / sum(n - 1 for n, _ in arms))


NOT_AN_ARM = re.compile(r"^\s*(?:before|baseline|pre[- ]?(?:treatment|intervention))\b", I)
VLDL = re.compile(r"very[- ]low[- ]density(?: lipoprotein)?|\bvldl\b", I)
OTHER_MEASURE = re.compile(r"triglycer|\bhdl|high[- ]density|total cholesterol|non[- ]?hdl|apo(?:lipoprotein)?[- ]?[ab]|lipoprotein ?\(a\)|"
                           r"phospholipid|free cholesterol|glucose|\bfpg\b|body weight|\bbmi\b|waist|heart rate|pulse rate|creatinine|egfr|\bborg\b", I)
# ranges a mean level can take, in table units
LEVEL = {("SBP", "mmHg"): (60, 260), ("DBP", "mmHg"): (35, 160), ("LDL", "mg/dL"): (30, 400), ("LDL", "percent"): (0, 0),
         ("HBA1C", "%-points"): (3.5, 16), ("WALK", "m"): (100, 900)}
SAYS_CHANGE = re.compile(r"\bchanges?\b|\bvariation\b|\bdifferences? (?:between|from|in)\b|\breduction\b|\bdecrease\b|\bincrease\b|\bdelta\b", I)
AT_TIME = re.compile(r"\b(?:at|to|after) (?:(?:day|week|month|year)s? ?\d+|\d+ ?(?:day|week|month|year)s?)\b", I)
TOTAL_COLUMN = re.compile(r"^\s*(?:total|overall|entire|all (?:participants|subjects|patients|randomi[sz]ed|groups|arms|treated|enrolled))\b", I)
MAYBE_TOTAL = re.compile(r"^\s*(?:all|combined|pooled)\b", I)  # a total only when its number is the sum of the other columns
LISTED_N = re.compile(r"\bn\s*=\s*(\d(?:[\d\s,;]|n\s*=)*)", I)
NOT_A_TIME_POINT = re.compile(r"\bearly (?:withdrawal|termination|discontinuation)\b|\bpremature (?:withdrawal|discontinuation)\b", I)
SHORT_TIME = re.compile(r"\b\d+(?:st|nd|rd|th) (?:minute|hour)\b|\b\d+ ?(?:minutes?|hours?) (?:after|post|following)\b", I)
OVERLAP_MARGIN = 1.1  # analysis sets can be a little larger than the baseline table; overlapping groups are far larger
BASELINE_FRAME = re.compile(r"^\s*(?:at )?(?:baseline|screening)\s*(?:\([^)]*\))?\.?\s*$", I)
TOO_LARGE_FOR_CHANGE = {"SBP": 60, "DBP": 60, "HBA1C": 5.5, "WALK": 200}


def listed_n(row_title, spreads):
    """Participant numbers written in a row title, matched to the arms. None: no list; []: list that cannot be matched."""
    m = LISTED_N.search(row_title)
    if not m:
        return None
    if re.search(r"\(\s*n\s*=\s*\d", row_title, I) and not re.search(r"\(\s*n\s*=\s*\d(?:[\d\s,;]|n\s*=)*\)", row_title, I):
        return []  # a bracketed list with words in it cannot be read
    pieces = re.findall(r"\d+", m.group(1))
    if any(p.startswith("0") for p in pieces):
        return []  # a thousands separator, not a list
    ns = [int(x) for x in pieces]
    if len(ns) == len(spreads):
        return ns
    have = [i for i, x in enumerate(spreads) if x is not None]
    if len(ns) != len(have):
        return []
    out = [None] * len(spreads)
    for i, n in zip(have, ns):
        out[i] = n
    return out
MEASURE_LIST = re.compile(r"triglycer|\bhdl|high[- ]density|total cholesterol|apolipoprotein|glucose|chloride|sodium|potassium|calcium|\burea\b|"
                          r"bilirubin|temperature|respirat|uric|creatinine|heart rate|pulse rate|body weight|\bbmi\b|waist", I)
# words in a row title that only say when or how it was measured
ROW_WORDS = re.compile(r"\b(?:n ?=|weeks?|wk|months?|days?|years?|hours?|hrs?|minutes?|mins?|visit|baseline|base ?line|end(?:point)?|of|at|to|from|the|"
                       r"change|changes|percent(?:age)?|treatment|study|period|follow[- ]?up|fu|locf|lov|final|last|early|extension|double[- ]blind|"
                       r"open[- ]label|phase|part|on|and|in|post|pre|dose|screening|randomi[sz]ation|value|mean|observed|bl|eot|w|d|m|v|h|q)\b", I)
NAMED = {"SBP": r"systolic|\bsbp\b", "DBP": r"diastolic|\bdbp\b", "LDL": r"\bldl|low[- ]density", "HBA1C": r"a1c|glyc", "WALK": r"walk|6 ?mw"}
