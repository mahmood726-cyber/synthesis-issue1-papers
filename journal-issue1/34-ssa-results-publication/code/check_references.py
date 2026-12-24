"""Resolve every reference: PMID via E-utilities, DOI via Crossref. Writes references_resolved.json."""
import json, pathlib, time, urllib.request
ROOT = pathlib.Path(__file__).resolve().parent.parent
PMIDS = ["34289892", "42098823", "39350104", "25760355", "31958402", "27635471", "25874642", "22214755", "22214756", "15033648", "17947786", "29875212", "26888209", "30209058", "41387014"]
DOIS = ["10.1080/01621459.1927.10502953", "10.1080/01621459.1958.10501452"]

def get(url):
    time.sleep(0.4)
    return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "registry-research-client"}), timeout=60))

def main():
    out = []
    d = get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&tool=registry-research-client&id=" + ",".join(PMIDS))["result"]
    for p in PMIDS:
        r = d[p]
        doi = next((x["value"] for x in r["articleids"] if x["idtype"] == "doi"), None)
        e = {"pmid": p, "doi": doi, "title": r["title"], "authors": [a["name"] for a in r["authors"]], "journal": r["source"],
             "year": r["pubdate"][:4], "volume": r.get("volume"), "issue": r.get("issue"), "pages": r.get("pages")}
        if doi:
            c = get("https://api.crossref.org/works/" + urllib.request.quote(doi))["message"]
            e["crossref_title"] = c["title"][0]
            e["pages"] = e["pages"] or c.get("article-number") or c.get("page")
        out.append(e)
    for doi in DOIS:
        c = get("https://api.crossref.org/works/" + doi)["message"]
        out.append({"pmid": None, "doi": doi, "title": c["title"][0], "authors": [a.get("family", "") + " " + "".join(w[0] for w in a.get("given", "").replace("-", " ").split()) for a in c["author"]],
                    "journal": c["container-title"][0], "year": str(c["issued"]["date-parts"][0][0]), "volume": c.get("volume"), "issue": c.get("issue"), "pages": c.get("page") or c.get("article-number")})
    (ROOT / "references_resolved.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    for e in out: print(e["pmid"], e["doi"], e["year"], e["journal"], e["volume"], e["pages"], e["authors"][:3], len(e["authors"]), e["title"][:100], "| CR:", e.get("crossref_title", "")[:60])

if __name__ == "__main__":
    main()
