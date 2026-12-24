"""Novelty search in OpenAlex, Crossref and Europe PMC. Saves titles, years and identifiers only."""
import json, pathlib, time, urllib.parse, urllib.request

QUERIES = ["correction notice abstract not updated PubMed erratum",
           "errata change numbers in abstract bibliographic database not corrected",
           "erratum linkage MEDLINE abstract still shows incorrect value",
           "are published corrections incorporated into the article abstract",
           "uncorrected errors in PubMed abstracts after published erratum",
           "corrigendum corrected version of record online article not updated"]
UA = {"User-Agent": "correction-abstract-study"}


def get(url):
    time.sleep(1)
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return json.load(r)


out = []
for q in QUERIES:
    e = urllib.parse.quote(q)
    for w in get(f"https://api.openalex.org/works?search={e}&per_page=15")["results"]:
        out.append(("OpenAlex", q, w.get("publication_year"), (w.get("title") or "")[:200], w.get("doi") or w["id"]))
    for w in get(f"https://api.crossref.org/works?query.bibliographic={e}&rows=15&select=title,issued,DOI")["message"]["items"]:
        out.append(("Crossref", q, w.get("issued", {}).get("date-parts", [[None]])[0][0],
                    (w.get("title") or [""])[0][:200], w["DOI"]))
    for w in get(f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?query={e}&format=json&pageSize=15")["resultList"]["result"]:
        out.append(("EuropePMC", q, w.get("pubYear"), w.get("title", "")[:200], w.get("doi") or w.get("pmid")))
p = pathlib.Path(__file__).resolve().parent.parent / "results"
p.mkdir(exist_ok=True)
(p / "novelty_search.json").write_text(json.dumps(out, indent=0), encoding="utf-8")
seen = set()
for s, q, y, t, i in out:
    k = t.lower()[:80]
    if k not in seen and any(x in k for x in ("errat", "correct", "corrig", "retract")):
        seen.add(k)
        print(y, s[:2], t[:140], i)
print(len(out), "hits")
