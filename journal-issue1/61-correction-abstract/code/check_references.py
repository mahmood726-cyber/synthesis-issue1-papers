"""Resolve every reference DOI in Crossref (and PMID in Europe PMC); writes results/references_resolved.json."""
import json, pathlib, sys, time, urllib.request

DOIS = ["10.1001/jama.281.12.1110", "10.1186/s12874-017-0459-5", "10.5195/jmla.2019.629",
        "10.20529/IJME.2024.037", "10.1002/leap.2103", "10.1016/S0140-6736(07)61602-X",
        "10.1080/01621459.1927.10502953",
        "10.1016/j.wneu.2022.01.070", "10.1111/j.1471-1842.2004.00459.x", "10.1186/s13643-023-02381-4"]
UA = {"User-Agent": "correction-abstract-study"}


def get(url):
    time.sleep(1)
    with urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60) as r:
        return json.load(r)


out = {}
for doi in DOIS:
    w = get(f"https://api.crossref.org/works/{doi}")["message"]
    e = get(f"https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&resultType=core&query=DOI:%22{doi}%22")
    pmid = next((x.get("pmid") for x in e["resultList"]["result"] if x.get("pmid")), None)
    out[doi] = {"title": w["title"][0], "journal": (w.get("container-title") or [""])[0], "year": w["issued"]["date-parts"][0][0],
                "volume": w.get("volume"), "issue": w.get("issue"), "page": w.get("page") or w.get("article-number"),
                "authors": [f"{a.get('family')} {''.join(p[0] for p in a.get('given', '').replace('-', ' ').split())}" for a in w.get("author", [])],
                "pmid": pmid,
                "europepmc_authors": next((x.get("authorString") for x in e["resultList"]["result"] if x.get("pmid") == pmid and pmid), None),
                "europepmc_pages": next((x.get("pageInfo") for x in e["resultList"]["result"] if x.get("pmid") == pmid and pmid), None)}
    print(doi, out[doi])
nlm = "https://www.nlm.nih.gov/bsd/policy/errata.html"
with urllib.request.urlopen(urllib.request.Request(nlm, headers=UA), timeout=60) as r:
    page = r.read().decode("utf-8", "replace")
out[nlm] = {"http_status": r.status, "has_publisher_sentence": "responsible for updating the article citation" in page}
print(out[nlm])
(pathlib.Path(__file__).resolve().parent.parent / "results" / "references_resolved.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
