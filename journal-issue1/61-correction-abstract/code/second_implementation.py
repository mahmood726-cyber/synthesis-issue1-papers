"""Second, independently written derivation of old/new abstract numbers in correction notices.

Phase 1 (derive) reads only notice_pmcid and article_pmid from results/records.csv.
Phase 2 (compare) runs after results/second_implementation.csv is written.
Notices and abstracts are processed in memory and never saved.

Usage: python second_implementation.py                 derive + compare
       python second_implementation.py --probe PMCID PMID [...]   dev check on own examples
"""
import csv
import difflib
import json
import re
import sys
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as ET
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RECORDS = ROOT / "results" / "records.csv"
OUT_CSV = ROOT / "results" / "second_implementation.csv"
OUT_JSON = ROOT / "results" / "second_implementation.json"
EUTILS = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
TOOL = "correction-abstract-study"
_last = [0.0]


def eutils(endpoint, **params):
    params["tool"] = TOOL
    url = EUTILS + endpoint + "?" + urllib.parse.urlencode(params)
    for attempt in range(4):
        wait = 1.1 - (time.monotonic() - _last[0])
        if wait > 0:
            time.sleep(wait)
        _last[0] = time.monotonic()
        try:
            req = urllib.request.Request(url, headers={"User-Agent": TOOL})
            with urllib.request.urlopen(req, timeout=60) as r:
                return r.read()
        except Exception:
            if attempt == 3:
                raise
            time.sleep(5 * (attempt + 1))


# ---------------------------------------------------------------- text extraction
SKIP_TAGS = {"table-wrap", "table", "fig", "fig-group", "ref-list", "ref", "xref", "object-id",
             "ext-link", "uri", "email", "fn-group", "supplementary-material", "inline-supplementary-material",
             "disp-formula", "label", "permissions"}
BLOCK_TAGS = {"p", "title", "disp-quote", "list-item", "sec", "boxed-text"}


def local(tag):
    return tag.rsplit("}", 1)[-1] if isinstance(tag, str) else ""


def flatten(el, out):
    """Append the text of el to out (list of strings), newline at block boundaries."""
    tag = local(el.tag)
    if tag in SKIP_TAGS:
        return
    block = tag in BLOCK_TAGS
    if block:
        out.append("\n")
    if el.text:
        out.append(el.text)
    for child in el:
        flatten(child, out)
        if child.tail:
            out.append(child.tail)
    if block:
        out.append("\n")


def notice_paragraphs(xml_bytes):
    root = ET.fromstring(xml_bytes)
    body = next((e for e in root.iter() if local(e.tag) == "body"), None)
    if body is None:
        return []
    out = []
    flatten(body, out)
    return [p for p in (clean(x) for x in "".join(out).split("\n")) if p]


def pubmed_abstract(xml_bytes):
    root = ET.fromstring(xml_bytes)
    parts = []
    for a in root.iter("AbstractText"):
        label = a.get("Label") or ""
        parts.append((label + ": " if label else "") + "".join(a.itertext()))
    return clean(" . ".join(parts))


def clean(s):
    s = s.replace("\u2212", "-").replace("\u2013", "-").replace("\u2014", " - ")
    s = re.sub(r"(?<=\d)[\u00b7\u2219\u22c5](?=\d)", ".", s)
    s = re.sub(r"(?<=\d)[\u2009\u202f\u00a0](?=\d{3}\b)", "", s)
    s = re.sub(r"\s+", " ", s)
    return s.strip()


# ---------------------------------------------------------------- numbers
NOISE = [
    r"https?://\S+", r"\b10\.\d{4,9}/\S+", r"\bdoi:?\s*\S+", r"\bNCT\d+", r"\bISRCTN\d+", r"\bPMC\d+",
    r"\b(?:CRD|ACTRN|ChiCTR)[\w-]*\d+",
    r"\b(?:tables?|figures?|figs?\.?|pages?|pp?\.|references?|refs?\.|equations?|appendix|supplement(?:ary)?|"
    r"volume|vol\.|issue|sections?|paragraphs?|lines?|columns?|rows?|affiliations?|panels?)\s*S?\d+[A-Za-z]?",
    r"\b\d{1,2}(?:st|nd|rd|th)?\s+(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+\d{4}",
    r"\b(?:January|February|March|April|May|June|July|August|September|October|November|December)\s+(?:\d{1,2},?\s+)?\d{4}",
    r"\b\d{4}[-/]\d{1,2}[-/]\d{1,2}\b",
    r"\[[\d,;\s-]+\]",  # bracketed citations
]
NOISE_RE = re.compile("|".join(NOISE), re.I)
NUM_RE = re.compile(r"(?<![A-Za-z\d.,])-?(?:\d{1,3}(?:,\d{3})+(?!\d)|\d+)(?:\.\d+)?|(?<![A-Za-z\d])-?\.\d+")
TOKEN_RE = re.compile(r"-?(?:\d{1,3}(?:,\d{3})+(?!\d)|\d+)(?:\.\d+)?|-?(?<![\w.])\.\d+|[A-Za-z]+(?:'[a-z]+)?|[%<>=\u2264\u2265]")


def blank_noise(s):
    return NOISE_RE.sub(lambda m: " " * len(m.group()), s)


def value(tok):
    try:
        return float(tok.replace(",", ""))
    except ValueError:
        return None


def is_year(tok):
    return bool(re.fullmatch(r"(?:19|20)\d\d", tok))


def numbers(s):
    """[(string, float, start, end)] of eligible numbers in s."""
    s = blank_noise(s)
    res = []
    for m in NUM_RE.finditer(s):
        t = m.group()
        # a hyphen right after a digit or letter is a range or compound, not a minus sign
        start = m.start()
        if t.startswith("-") and start > 0 and (s[start - 1].isalnum() or s[start - 1] in "%)"):
            t, start = t[1:], start + 1
        if is_year(t):
            continue
        res.append((t, value(t), start, m.end()))
    return res


def is_num_token(t):
    return bool(re.match(r"-?\.?\d", t))


def tokens(s):
    s = blank_noise(s)
    s = re.sub(r"(?<=[\w%)])-(?=\.?\d)", " ", s)
    return TOKEN_RE.findall(s)


STOP = set("""the a an of in on at to and or for with was were is are be been being this that these those it its
as by from not no than then which who whom has have had should read reads instead rather sentence abstract section
results result methods method conclusion conclusions background objective correct corrected incorrect incorrectly
originally published article paper following text given stated reported written previously there their we our
s""".split())


def context(toks, i, width=8):
    lo, hi = max(0, i - width), min(len(toks), i + width + 1)
    return {t.lower() for j, t in enumerate(toks[lo:hi], lo)
            if j != i and not is_num_token(t) and t.lower() not in STOP}


def pair_from(old_tok, new_tok, ctx):
    if is_year(old_tok) or is_year(new_tok):
        return None
    a, b = value(old_tok), value(new_tok)
    if a is None or b is None or a == b:
        return None
    return (old_tok, new_tok, ctx)


# ---------------------------------------------------------------- pair finding
OTHER_PLACE = re.compile(
    r"\b(?:in|under)\s+(?:the\s+)?(?:\w+\s+){0,3}?(?:introduction|discussion|materials? and methods|methods?|results?|"
    r"conclusions?|background)\s+(?:section|subsection)|\b(?:in|under)\s+(?:the\s+)?section\b|"
    r"\b(?:in|under)\s+(?:the\s+)?(?:\w+\s+){0,2}?(?:table|figure|fig\.)|\bin the (?:main text|body|introduction|discussion)\b|"
    r"^(?:introduction|discussion|materials? and methods|table|figure|fig\.)\b|^(?:\d\.\s*)?(?:error in |figure legend|missing )|"
    r"\b(?:correction has been made to|mistake in|error in)\s+(?:the\s+)?(?:introduction|discussion|table|figure|materials|methods|results)\b",
    re.I)
ABSTRACT = re.compile(r"\babstract\b", re.I)


def abstract_scope(paragraphs):
    """Text of the parts of the notice that are about the abstract, as a list of runs."""
    runs, cur, inside = [], [], False
    for p in paragraphs:
        if ABSTRACT.search(p):
            if not inside and cur:
                cur = []
            inside = True
        elif OTHER_PLACE.search(p):
            if cur:
                runs.append(cur)
                cur = []
            inside = False
        if inside:
            cur.append(p)
    if cur:
        runs.append(cur)
    return [" ".join(r) for r in runs]


NEW_CUE = re.compile(
    r"(?:(?:should|must)\s+(?:instead\s+|therefore\s+|correctly\s+)?(?:have\s+)?(?:read|be|been|state|stated|say|appear)"
    r"(?:\s+(?:as|read|corrected to))?(?:\s+as follows)?|"
    r"(?:has|have)\s+(?:now\s+)?been\s+(?:corrected|changed|updated|revised|amended)\s+to(?:\s+read)?|"
    r"(?:correct(?:ed)?|revised|right)\s+(?:sentence|version|text|abstract|paragraph|statement|wording|value|number|"
    r"results?(?: section)?)(?:\s+(?:is|are|reads?|should read|appears? below))?|"
    r"(?:corrected|changed|revised|updated)\s+to(?:\s+read)?|now reads?)\s*[:,]?", re.I)
OLD_CUE = re.compile(
    r"(?:(?:incorrect|erroneous|original|wrong)\s+(?:sentence|version|text|abstract|paragraph|statement|wording|value|number)"
    r"(?:\s+(?:is|are|reads?|read|was|stated))?|"
    r"(?:previously|originally|incorrectly|erroneously|currently|mistakenly)\s+(?:stated|read|reads|reported|written|"
    r"published|given|appeared)(?:\s+as)?|instead of\s*:?(?=\s*[\"\u201c\u2018])|(?:now\s+)?(?:currently\s+)?reads)\s*[:,]?", re.I)

NUM = r"(?<![A-Za-z\d.,-])(-?(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d+)?|\.\d+)"
UNIT = r"(?:\s*(?:%|percent|patients|participants|cases|subjects|years|months|days|weeks|mg|studies|trials))?"
QUOTE = r"[\"'\u201c\u201d\u2018\u2019]?"
# (regex, group index of old, group index of new)
WRONGLY = r"(?:incorrectly|erroneously|mistakenly|wrongly)\s+\w+\s+(?:as\s+)?"
DIRECT = [
    # "incorrectly reported as X instead of / whereas the correct value is Y"
    (re.compile(WRONGLY + QUOTE + NUM + UNIT + QUOTE + r"(?:(?!\.\s[A-Z]).){0,120}?(?:instead of|rather than|"
                r"correct (?:\w+ ){0,3}?(?:is|should be|was))\s+(?:(?!\d).){0,40}?" + NUM, re.I), 1, 2),
    # "Y instead of X" / "Y rather than X"
    (re.compile(NUM + UNIT + QUOTE + r"\s*,?\s*(?:instead of|rather than|and not|not)\s+" + QUOTE + NUM, re.I), 2, 1),
    # "instead of X ... should read Y"
    (re.compile(r"(?:instead of|rather than)\s+" + QUOTE + NUM + UNIT + QUOTE +
                r"[^.;]{0,40}?(?:should (?:read|be)|read)\s*:?\s*" + QUOTE + NUM, re.I), 1, 2),
    # "Y was incorrectly given as X"
    (re.compile(NUM + UNIT + QUOTE + r"\s+(?:was|were|had been|has been)\s+(?:incorrectly|erroneously|mistakenly|wrongly)\s+"
                r"\w+\s+(?:as\s+)?" + QUOTE + NUM, re.I), 2, 1),
    # "X should read Y", "from X to Y" with a correction verb
    (re.compile(NUM + UNIT + QUOTE + r"\s*,?\s*(?:should (?:instead )?(?:read|be|have been|have read)|"
                r"(?:has|have) been (?:corrected|changed) to|(?:was|were|is) (?:corrected|changed) to)\s*:?\s*" +
                QUOTE + NUM, re.I), 1, 2),
    (re.compile(r"(?:corrected|changed|amended|revised|updated)\s+from\s+" + QUOTE + NUM + UNIT + QUOTE +
                r"\s+to\s+" + QUOTE + NUM, re.I), 1, 2),
]


def direct_pairs(text):
    out = []
    for rx, gi_old, gi_new in DIRECT:
        for m in rx.finditer(blank_noise(text)):
            if gi_old == 2 and re.search(WRONGLY + r"$", text[:m.start()], re.I):
                continue
            before = tokens(text[max(0, m.start() - 120):m.start()])[-8:]
            after = tokens(text[m.end():m.end() + 80])[:6]
            ctx = {t.lower() for t in before + after if not is_num_token(t) and t.lower() not in STOP}
            p = pair_from(m.group(gi_old), m.group(gi_new), ctx)
            if p:
                out.append((m.start(), p))
    return out


def diff_pairs(old_text, new_text):
    """Numbers that were replaced between two versions of a passage."""
    a, b = tokens(old_text), tokens(new_text)
    al, bl = [t.lower() for t in a], [t.lower() for t in b]
    sm = difflib.SequenceMatcher(None, al, bl, autojunk=False)
    matched = sum(x.size for x in sm.get_matching_blocks())
    if matched < 4 or matched < 0.4 * min(len(a), len(b)):
        return []
    out = []
    for op, i1, i2, j1, j2 in sm.get_opcodes():
        if op != "replace":
            continue
        olds = [i for i in range(i1, i2) if is_num_token(a[i])]
        news = [j for j in range(j1, j2) if is_num_token(b[j])]
        if len(olds) != len(news):
            continue
        for i, j in zip(olds, news):
            p = pair_from(a[i], b[j], context(a, i) | context(b, j))
            if p:
                out.append((i, p))
    return out


def cue_segments(text):
    """Split text at old/new cue phrases -> [(kind, start, segment)]."""
    marks = [(m.start(), m.end(), "new") for m in NEW_CUE.finditer(text)]
    for m in OLD_CUE.finditer(text):
        if not any(s < m.end() and m.start() < e for s, e, _ in marks):
            marks.append((m.start(), m.end(), "old"))
    marks.sort()
    segs, prev_end, prev_kind = [], 0, "lead"
    for s, e, kind in marks:
        segs.append((prev_kind, prev_end, text[prev_end:s]))
        prev_end, prev_kind = e, kind
    segs.append((prev_kind, prev_end, text[prev_end:]))
    return segs


def passage_pairs(text):
    segs = cue_segments(text)
    out = []
    for k, (kind, start, seg) in enumerate(segs):
        if kind != "new":
            continue
        # candidates for the old version: every earlier segment, nearest first; then a later "old" one
        cands = [segs[i] for i in range(k - 1, -1, -1) if segs[i][0] != "new"]
        cands += [s for s in segs[k + 1:k + 2] if s[0] == "old"]
        found = []
        for _, ostart, oseg in cands:
            found = diff_pairs(oseg, seg)
            if found:
                out += [(start + pos, p) for pos, p in found]
                break
        if found or not cands:
            continue
        # short replacement: "... X should read Y"
        nn = numbers(seg)
        prev = numbers(cands[0][2])
        if nn and prev and len(tokens(seg)) <= 8 and len(nn) == 1:
            ptoks = tokens(cands[0][2])
            ctx = {t.lower() for t in ptoks[-12:] if not is_num_token(t) and t.lower() not in STOP}
            p = pair_from(prev[-1][0], nn[0][0], ctx)
            if p:
                out.append((start, p))
    return out


def find_pairs(paragraphs):
    pairs, seen = [], set()
    for run in abstract_scope(paragraphs):
        found = sorted(direct_pairs(run) + passage_pairs(run), key=lambda x: x[0])
        for _, (o, n, ctx) in found:
            key = (value(o), value(n))
            if key not in seen:
                seen.add(key)
                pairs.append((o, n, ctx))
    return pairs


# ---------------------------------------------------------------- locate in abstract
def locate(abstract, pairs):
    toks = tokens(abstract)
    vals = [(i, value(t)) for i, t in enumerate(toks) if is_num_token(t) and not is_year(t)]

    def present(v, ctx):
        return any(x == v and (not ctx or ctx & context(toks, i)) for i, x in vals)

    for o, n, ctx in pairs:
        has_o, has_n = present(value(o), ctx), present(value(n), ctx)
        if has_o or has_n:
            return o, n, "both" if has_o and has_n else "old" if has_o else "new"
    if pairs:
        return pairs[0][0], pairs[0][1], "none"
    return "", "", "no_pair"


def fetch(notice_pmcid, pmid):
    n = eutils("efetch.fcgi", db="pmc", id=notice_pmcid, retmode="xml")
    a = eutils("efetch.fcgi", db="pubmed", id=pmid, retmode="xml")
    return notice_paragraphs(n), pubmed_abstract(a)


def derive():
    with open(RECORDS, encoding="utf-8-sig", newline="") as f:
        ids = [(r["notice_pmcid"].strip(), r["article_pmid"].strip()) for r in csv.DictReader(f)]
    rows, errors = [], {}
    for k, (pmcid, pmid) in enumerate(ids, 1):
        try:
            paras, abstract = fetch(pmcid, pmid)
            o, n, state = locate(abstract, find_pairs(paras))
        except Exception as e:  # recorded, never silently dropped
            errors[pmcid] = type(e).__name__
            o, n, state = "", "", "no_pair"
        rows.append({"notice_pmcid": pmcid, "article_pmid": pmid, "old2": o, "new2": n, "state2": state})
        if k % 20 == 0:
            print(f"{k}/{len(ids)}", flush=True)
    with open(OUT_CSV, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=["notice_pmcid", "article_pmid", "old2", "new2", "state2"])
        w.writeheader()
        w.writerows(rows)
    return rows, errors


def same_pair(r, m):
    def norm(x):
        x = clean(x or "").replace(" ", "").rstrip("%")
        v = value(x) if x else None
        return v if v is not None else x
    return norm(r["old"]) == norm(m["old2"]) and norm(r["new"]) == norm(m["new2"])


def compare(rows, errors):
    with open(RECORDS, encoding="utf-8-sig", newline="") as f:
        theirs = {(r["notice_pmcid"].strip(), r["article_pmid"].strip()): r for r in csv.DictReader(f)}
    table, dis = Counter(), []
    pair_ok = state_ok = 0
    for m in rows:
        r = theirs[(m["notice_pmcid"], m["article_pmid"])]
        p, s = same_pair(r, m), r["state"].strip() == m["state2"]
        pair_ok += p
        state_ok += s
        table[(r["state"].strip(), m["state2"])] += 1
        if not (p and s):
            dis.append({"notice_pmcid": m["notice_pmcid"], "pair_agrees": bool(p), "state_agrees": s,
                        "state_records": r["state"].strip(), "state2": m["state2"]})
    derived = [m for m in rows if m["state2"] in ("old", "new")]
    cols = sorted({b for _, b in table})
    result = {
        "n_rows": len(rows),
        "n_derived_old_or_new": len(derived),
        "k_old_among_derived": sum(m["state2"] == "old" for m in derived),
        "state2_counts": dict(Counter(m["state2"] for m in rows)),
        "records_state_counts": dict(Counter(r["state"].strip() for r in theirs.values())),
        "records_n_old_or_new": sum(r["state"].strip() in ("old", "new") for r in theirs.values()),
        "records_k_old": sum(r["state"].strip() == "old" for r in theirs.values()),
        "agreement_pair": pair_ok,
        "agreement_state": state_ok,
        "table_records_by_second": {a: {b: table[(a, b)] for b in cols} for a in sorted({a for a, _ in table})},
        "disagreeing_notice_pmcids": [d["notice_pmcid"] for d in dis],
        "disagreements": dis,
        "fetch_or_parse_errors": errors,
    }
    OUT_JSON.write_text(json.dumps(result, indent=2), encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k not in ("disagreements",)}, indent=1))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
    if sys.argv[1:2] == ["--probe"]:
        for pmcid, pmid in zip(sys.argv[2::2], sys.argv[3::2]):
            paras, abstract = fetch(pmcid, pmid)
            pairs = find_pairs(paras)
            print(pmcid, pmid, [(o, n) for o, n, _ in pairs], locate(abstract, pairs))
    else:
        compare(*derive())
