"""Frozen definitions for study 68. See PROTOCOL.md."""
import datetime as dt
import difflib
import hashlib
import pathlib
import re

ROOT = pathlib.Path(__file__).resolve().parent.parent
TYPES = ["ACTIVE_COMPARATOR", "EXPERIMENTAL"]


def sha(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes().replace(b"\r\n", b"\n")).hexdigest()


def check_frozen(root=ROOT):
    """True only if every file listed in PROTOCOL.sha256 exists and matches (LF-normalised)."""
    manifest = root / "PROTOCOL.sha256"
    if not manifest.exists():
        return False
    lines = [x.split() for x in manifest.read_text().splitlines() if x.strip()]
    return bool(lines) and all((root / n).exists() and sha(root / n) == d for d, n in lines)


def norm(s):
    return re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()


def is_pilot(nct):
    return int(hashlib.sha256(nct.encode()).hexdigest(), 16) % 10 == 0


# ---------------------------------------------------------------- design
def masking_group(design):
    """'open', 'masked' (participant masked, double or more) or None."""
    m = design.get("designInfo", {}).get("maskingInfo", {})
    if m.get("masking") == "NONE":
        return "open"
    if m.get("masking") in ("DOUBLE", "TRIPLE", "QUADRUPLE") and "PARTICIPANT" in m.get("whoMasked", []):
        return "masked"
    return None


def arms_by_type(study):
    """(control arm, experimental arm) when there are exactly one of each, else None."""
    arms = study["protocolSection"].get("armsInterventionsModule", {}).get("armGroups", [])
    if sorted(a.get("type", "") for a in arms) != TYPES:
        return None
    by = {a["type"]: a for a in arms}
    return by["ACTIVE_COMPARATOR"], by["EXPERIMENTAL"]


def drug_only(arm):
    """Every listed intervention is a drug or biological (and at least one is listed)."""
    names = arm.get("interventionNames", [])
    return bool(names) and all(n.startswith(("Drug:", "Biological:")) for n in names)


def placebo_labelled(arm):
    """Comparator that is only a placebo or sham by its label (mis-typed as active)."""
    t = norm(arm.get("label"))
    return bool(re.search(r"\b(placebo|sham)\b", t)) and not re.search(r"\b(plus|and|with)\b", t)


# ---------------------------------------------------------------- arm to flow-group mapping
def similarity(a, b):
    a, b = norm(a), norm(b)
    if not a or not b:
        return 0.0
    x, y = set(a.split()), set(b.split())
    return max(difflib.SequenceMatcher(None, a, b, autojunk=False).ratio(), len(x & y) / len(x | y))


def pair_score(arm, group, use_title=True, use_desc=True):
    s = similarity(arm.get("label"), group.get("title")) if use_title else 0.0
    d = similarity(arm.get("description"), group.get("description")) if use_desc else 0.0
    return max(s, d)


def map_groups(arms, groups, margin=0.3, floor=0.5, **kw):
    """arms = (control, experimental). Returns (control group id, experimental group id, method) or None."""
    if len(groups) != 2:
        return None
    labels = [norm(a.get("label")) for a in arms]
    titles = [norm(g.get("title")) for g in groups]
    if kw.get("use_title", True) and labels[0] != labels[1]:
        if labels == titles:
            return groups[0]["id"], groups[1]["id"], "exact"
        if labels == titles[::-1]:
            return groups[1]["id"], groups[0]["id"], "exact"
    s = [[pair_score(a, g, **kw) for g in groups] for a in arms]
    straight, crossed = s[0][0] + s[1][1], s[0][1] + s[1][0]
    if abs(straight - crossed) < margin:
        return None
    i, j = (0, 1) if straight > crossed else (1, 0)
    if min(s[0][i], s[1][j]) < floor:
        return None
    return groups[i]["id"], groups[j]["id"], "similar"


# ---------------------------------------------------------------- reasons
NOT_SUBJECT = re.compile(r"\b(physician|investigator|sponsor|pi|study team|staff|personnel|site|lost to|adverse|death|"
                         r"not withdrawn|discontinu\w*)\b")
WHO = r"(?:subject|participant|patient|volunteer|parent|guardian|legal representative|caregiver|family)s?"
CONSENT = [re.compile(p) for p in (
    r"\b(?:withdr[a-z]*|retract\w*|revok\w*)\b(?: \w+){0,3} consent\b",
    r"\bconsent\b(?: \w+){0,2} (?:withdr[a-z]*|retract\w*|revok\w*)\b",
    r"^(?:\w+ )?withdr[a-z]* by (?:the )?" + WHO + r"\b",
    r"^(?:the )?" + WHO + r"(?: (?:or )?" + WHO + r")? (?:withdrew|withdrawal|withdrawn|decision|request|choice|"
    r"refusal|refused)(?: to (?:withdraw|continue|participate))?$",
    r"^(?:the )?" + WHO + r" requested? (?:to )?withdr[a-z]*$",
    r"^voluntary withdrawal$",
)]


def is_withdrawal(reason, synonyms=True):
    """Registry preset 'Withdrawal by Subject'; with synonyms also parent/guardian and free-text consent withdrawal."""
    if reason == "Withdrawal by Subject":
        return True
    if not synonyms:
        return False
    t = norm(reason)
    return not NOT_SUBJECT.search(t) and any(p.search(t) for p in CONSENT)


def is_death(reason):
    return norm(reason) in ("death", "patient death", "death of patient", "subject died", "died", "deceased")


# ---------------------------------------------------------------- flow
def count(x):
    v = str(x.get("numSubjects", "")).strip()
    return int(v) if v.isdigit() else None


def arm_flow(flow, gid, periods):
    """Started (first listed period), non-completers and reason counts for one group. None if unreadable."""
    started = None
    nc = 0
    reasons = {}
    for k, per in enumerate(periods):
        ms = {m["type"]: count(a) for m in per.get("milestones", [])
              for a in m.get("achievements", []) if a.get("groupId") == gid}
        s, c, n = ms.get("STARTED"), ms.get("COMPLETED"), ms.get("NOT COMPLETED")
        if k == 0:
            started = s
        if n is None:
            if s is None or c is None:
                return None
            n = max(s - c, 0)
        nc += n
        for w in per.get("dropWithdraws", []):
            for r in w.get("reasons", []):
                if r.get("groupId") == gid:
                    v = count(r)
                    if v is None:
                        return None
                    reasons[w.get("type", "")] = reasons.get(w.get("type", ""), 0) + v
    if not started or nc > started:
        return None
    return {"started": started, "nc": nc, "reasons": reasons}


def unreasoned(arm):
    """Non-completers with no listed reason."""
    return max(arm["nc"] - sum(arm["reasons"].values()), 0)


def parse(study, scope="single"):
    """One API record with flow -> (row, None) or (None, exclusion). scope: single | first | all periods."""
    arms = arms_by_type(study)
    if arms is None:
        return None, "arm set"
    if placebo_labelled(arms[0]):
        return None, "comparator labelled placebo"
    flow = study.get("resultsSection", {}).get("participantFlowModule", {})
    periods = flow.get("periods", [])
    if flow.get("typeUnitsAnalyzed"):
        return None, "units other than participants"
    if not periods:
        return None, "no flow"
    if scope == "single" and len(periods) != 1:
        return None, "more than one period"
    if scope == "first":
        periods = periods[:1]
    m = map_groups(arms, flow.get("groups", []))
    if m is None:
        return None, "arms not mapped to two flow groups"
    ctl, exp = arm_flow(flow, m[0], periods), arm_flow(flow, m[1], periods)
    if ctl is None or exp is None:
        return None, "counts unreadable"
    row = {"nct_id": study["protocolSection"]["identificationModule"]["nctId"], "mapping": m[2],
           "periods": len(periods)}
    for side, a in (("ctl", ctl), ("exp", exp)):
        n = a["started"]
        w = sum(v for k, v in a["reasons"].items() if is_withdrawal(k))
        row[side + "_n"] = n
        row[side + "_w"] = w
        row[side + "_w_preset"] = sum(v for k, v in a["reasons"].items() if is_withdrawal(k, False))
        row[side + "_death"] = sum(v for k, v in a["reasons"].items() if is_death(k))
        row[side + "_unreasoned"] = unreasoned(a)
    # complete = every non-completer in both arms has a listed reason
    row["complete"] = int(row["ctl_unreasoned"] == 0 and row["exp_unreasoned"] == 0)
    return row, None


def diff(row, field, add_ctl=0, add_exp=0):
    """Control minus experimental difference in proportion of participants started, percentage points."""
    return 100 * ((row["ctl_" + field] + add_ctl) / row["ctl_n"] - (row["exp_" + field] + add_exp) / row["exp_n"])


# ---------------------------------------------------------------- covariates
CONDITIONS = (("oncology", "neoplasms"), ("infection", "infections"), ("mental", "mental disorders"),
              ("cardiometabolic", "cardiovascular diseases|metabolic diseases|diabetes mellitus"),
              ("neurology", "nervous system diseases"), ("respiratory", "respiratory tract diseases"),
              ("musculoskeletal", "musculoskeletal diseases"))


def condition_group(study):
    b = study["protocolSection"].get("conditionBrowseModule") or study.get("derivedSection", {}).get(
        "conditionBrowseModule", {})
    terms = {t.get("term", "").lower() for k in ("meshes", "ancestors") for t in b.get(k, [])}
    for name, pattern in CONDITIONS:
        if terms & set(pattern.split("|")):
            return name
    return "other"


def months(a, b):
    try:
        x, y = (dt.date.fromisoformat((d + "-15")[:10]) for d in (a, b))
    except (TypeError, ValueError):
        return None
    d = (y - x).days / 30.44
    return d if d >= 0 else None


def covariates(study):
    p = study["protocolSection"]
    st, lead = p.get("statusModule", {}), p.get("sponsorCollaboratorsModule", {}).get("leadSponsor", {})
    end = st.get("completionDateStruct", {}).get("date") or st.get("primaryCompletionDateStruct", {}).get("date")
    phases = p.get("designModule", {}).get("phases", [])
    comparator = arms_by_type(study)[0]
    return {"open": int(masking_group(p.get("designModule", {})) == "open"),
            "phase": "/".join(phases) or "NA",
            "industry": int(lead.get("class") == "INDUSTRY"),
            "sponsor_key": lead.get("key") or p["identificationModule"]["nctId"],
            "condition": condition_group(study),
            "duration": months(st.get("startDateStruct", {}).get("date"), end),
            "comparator_key": "+".join(sorted(norm(x.split(":", 1)[1]) for x in comparator.get("interventionNames", [])))}


def eligible_design(study):
    """Design-level eligibility of the primary population (no results needed)."""
    arms = arms_by_type(study)
    p = study["protocolSection"]
    return (arms is not None and masking_group(p.get("designModule", {})) is not None
            and all(drug_only(a) for a in arms) and not placebo_labelled(arms[0])
            and not is_pilot(p["identificationModule"]["nctId"]))
