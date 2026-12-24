"""Outcomes P, S1, S3, S4 and the automated PubMed linkage (protocol sections 5-6)."""
import calendar, collections, datetime, gzip, json, re, xml.etree.ElementTree as ET
from trials import load, add_months, ROOT
BAD_TYPES = {"Review", "Systematic Review", "Meta-Analysis", "Clinical Trial Protocol", "Editorial", "Comment"}
BAD_TITLE = re.compile(r"protocol|rationale|statistical analysis plan|study design", re.I)
MONTHS = {m: i for i, m in enumerate("Jan Feb Mar Apr May Jun Jul Aug Sep Oct Nov Dec".split(), 1)}

def pubdate(node):
    """A publication date element. Missing day -> last day of the month; missing month -> 31 December (DEVIATIONS.md)."""
    if node is None: return None
    y, m, d = node.findtext("Year"), node.findtext("Month"), node.findtext("Day")
    if not y:
        md = node.findtext("MedlineDate") or ""
        g = re.match(r"(\d{4})(?:\s+([A-Z][a-z]{2}))?", md)
        if not g: return None
        y, m, d = g.group(1), g.group(2), None
    y = int(y)
    m = (int(m) if m.isdigit() else MONTHS[m[:3]]) if m else None
    if m is None: return datetime.date(y, 12, 31)
    return datetime.date(y, m, int(d) if d else calendar.monthrange(y, m)[1])

def articles():
    out = {}
    for f in sorted((ROOT / "data/raw_pubmed").glob("efetch*.xml.gz")):
        for a in ET.fromstring(gzip.decompress(f.read_bytes())).findall("PubmedArticle"):
            c = a.find("MedlineCitation"); art = c.find("Article")
            dates = [pubdate(art.find("Journal/JournalIssue/PubDate"))] + [pubdate(x) for x in art.findall("ArticleDate")]
            dates = [d for d in dates if d]
            title = "".join(art.find("ArticleTitle").itertext())
            out[c.findtext("PMID")] = dict(date=min(dates) if dates else None, title=title, journal=art.findtext("Journal/Title") or "",
                types={p.text for p in art.findall("PublicationTypeList/PublicationType")})
    return out

def search_hits():
    hits = {}
    for line in (ROOT / "data/raw_pubmed/esearch.jsonl").read_text(encoding="utf-8").splitlines():
        o = json.loads(line); hits[o["nct"]] = o["response"]["esearchresult"]["idlist"]
    return hits

def build():
    man, trials, flow = load()
    arts, hits = articles(), search_hits()
    missing = set(json.loads((ROOT / "data/raw_pubmed/missing_pmids.json").read_text()))
    for t in trials:
        ref = {p for p, k in t["refs"] if p and k in ("RESULT", "DERIVED")}
        search = set(hits[t["nct"]])
        cands = []
        for p in ref | search:
            if p not in arts:
                assert p in missing, (t["nct"], p)
                continue
            a = arts[p]
            if a["date"] and t["pcd"] <= a["date"] <= add_months(t["pcd"], 36) and not (a["types"] & BAD_TYPES) and not BAD_TITLE.search(a["title"]):
                cands.append((a["date"], int(p), p))
        cands.sort()
        t["cands"] = [c[2] for c in cands]
        t["cand_ref"] = any(p in ref for p in t["cands"])
        t["cand_search"] = any(p in search for p in t["cands"])
        t["S3"] = bool(cands)
        for name, n in (("P", 36), ("S1", 12)):
            t[name] = bool(t["has_results"] and t["submitted"] and t["submitted"] <= add_months(t["pcd"], n))
        t["S4"] = not t["P"] and not t["S3"]
    return man, trials, flow, arts
