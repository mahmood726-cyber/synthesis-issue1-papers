"""Resolve every reference from PubMed (esummary) or Crossref; write the list from the returned records.
Usage: python code/resolve_references.py results/references_resolved.json"""
import json, sys, time, urllib.request

# (PMID or None, DOI or None, words that must appear in the resolved title, first author expected or "")
ITEMS = [
    ("17213044", None, "Age-specific search strategies", "Kastner"),
    ("41229662", None, "infant hedges", "Kysh"),
    ("6344946", None, "Indexing consistency", "Funk"),
    ("42453322", None, "scoping review", "Giustini"),
    ("37483360", None, "Automated indexing", "Chen"),
    ("39975491", None, "Algorithmic indexing", "Amar"),
    ("39975499", None, "Filtering failure", "Askin"),
    ("17941714", None, "STROBE", ""),
    (None, "10.1080/01621459.1927.10502953", "Probable Inference", "Wilson"),
    ("4005387", None, "sparse follow-up data", "Greenland"),
    ("41171215", None, "Mantel-Haenszel risk difference", "Qiu"),
]


def get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-client"}), timeout=60) as r:
        return json.load(r)


def main(out):
    refs = []
    for pmid, doi, word, author in ITEMS:
        if pmid:
            d = get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id=" + pmid)["result"][pmid]
            title = d["title"].rstrip(".")
            people = [a["name"] for a in d["authors"] if a.get("authtype") == "Author"] or [a["name"] for a in d["authors"]]
            names = ", ".join(people[:6]) + (", et al" if len(people) > 6 else "")
            doi = next((a["value"] for a in d["articleids"] if a["idtype"] == "doi"), None)
            pages, year = d.get("pages", ""), d["pubdate"][:4]
            where = "%s. %s;%s%s%s." % (d["source"], year, d.get("volume", ""),
                                        "(%s)" % d["issue"] if d.get("issue") else "", ":" + pages if pages else "")
        else:
            d = get("https://api.crossref.org/works/" + doi)["message"]
            title = d["title"][0].rstrip(".")
            names = ", ".join("%s %s" % (a["family"], "".join(x[0] for x in a.get("given", "").replace(".", " ").split()))
                              for a in d["author"])
            year = str(d["issued"]["date-parts"][0][0])
            where = "%s. %s;%s(%s):%s." % (d["container-title"][0], year, d.get("volume", ""), d.get("issue", ""), d.get("page", ""))
        if word.lower() not in title.lower() or not names.startswith(author):
            raise SystemExit("reference does not match: %s | %s" % (names, title))
        text = "%s. %s. %s%s%s" % (names.rstrip("."), title, where, " PMID: %s." % pmid if pmid else "", " doi:%s" % doi if doi else "")
        refs.append({"pmid": pmid, "doi": doi, "year": year, "title": title, "text": text})
        time.sleep(0.4)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(refs, f, indent=1, ensure_ascii=False)
    for i, r in enumerate(refs, 1):
        print("%d. %s" % (i, r["text"]))


if __name__ == "__main__":
    main(sys.argv[1])
