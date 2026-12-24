"""Resolve every reference DOI in Crossref (and PMID in Europe PMC); writes results/references_resolved.json."""
import json, pathlib, sys, time, urllib.request

DOIS = ['10.6004/jnccn.2021.7015', '10.1093/jnci/djag351', '10.1093/ije/dyu115', '10.1002/jrsm.1708', '10.1016/j.jclinepi.2013.03.019', '10.1056/NEJMsr1203730', '10.1016/S0140-6736(07)61602-X']
UA = {"User-Agent": "registry-study"}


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
(pathlib.Path(__file__).resolve().parent.parent / "results" / "references_resolved.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
