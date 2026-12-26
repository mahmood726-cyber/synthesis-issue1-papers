"""Resolve every reference programmatically and write references_resolved.json. usage: python resolve_references.py <out.json>
PubMed items via esummary (title and first-author checks, fails closed); web pages by HTTP status. No contact address is sent."""
import json
import sys
import time
import urllib.request

PM = [  # key, PMID, word expected in title, first author expected
    ("speich2021", "34724557", "Reliability of Trial Information Across Registries", "Speich"),
    ("kumari2020", "32559240", "Hidden duplicates", "Kumari"),
    ("vanvalkenhoef2016", "27422636", "duplicate registrations", "van Valkenhoef"),
    ("fernandez2026", "42049315", "cross-registration", "Fernandez"),
    ("namiot2023", "37790806", "data integrity", "Namiot"),
    ("fleminger2018", "29513684", "status discrepancies", "Fleminger"),
    ("borah2024", "39266975", "Identifying trials run in India", "Borah"),
    ("strobe2007", "17941714", "Strengthening the Reporting of Observational Studies", "von Elm"),
    ("record2015", "26440803", "RECORD", "Benchimol"),
]
WEB = [("ctis", "https://euclinicaltrials.eu/", "European Medicines Agency. Clinical Trials Information System public portal"),
       ("aact", "https://aact.ctti-clinicaltrials.org/", "Clinical Trials Transformation Initiative. Aggregate Analysis of ClinicalTrials.gov (AACT) database")]


def get(url, tries=4):
    last = None
    for a in range(tries):
        try:
            return urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "reference-check/1.0"}), timeout=40).read()
        except Exception as e:
            last = e
            time.sleep(2 * (a + 1))
    raise SystemExit("not reachable: %s (%s)" % (url, last))


refs = []
for key, pmid, word, author in PM:
    time.sleep(1.0)
    d = json.loads(get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id=" + pmid))["result"][pmid]
    title = d["title"].rstrip(".")
    names = [a["name"] for a in d["authors"] if a.get("authtype") == "Author"]
    if word.lower() not in title.lower() or not names or not names[0].startswith(author):
        raise SystemExit("reference %s does not match: %s | %s" % (key, names[:1], title))
    first = ", ".join(names[:6]) + (", et al" if len(names) > 6 else "")
    doi = next((a["value"] for a in d["articleids"] if a["idtype"] == "doi"), None)
    where = "%s. %s;%s%s%s." % (d["source"], d["pubdate"][:4], d.get("volume", ""), "(%s)" % d["issue"] if d.get("issue") else "", ":" + d["pages"] if d.get("pages") else "")
    refs.append(dict(key=key, pmid=pmid, doi=doi, year=d["pubdate"][:4], title=title,
                     text="%s. %s. %s PMID: %s%s" % (first, title, where, pmid, ". doi:" + doi if doi else "")))
for key, url, label in WEB:
    time.sleep(1.0)
    get(url, tries=2)
    refs.append(dict(key=key, pmid=None, doi=None, year=None, title=label, text="%s. %s. Accessed 26 December 2026." % (label, url)))
json.dump(refs, open(sys.argv[1], "w", encoding="utf-8"), indent=1, ensure_ascii=False)
print(len(refs), "resolved")
