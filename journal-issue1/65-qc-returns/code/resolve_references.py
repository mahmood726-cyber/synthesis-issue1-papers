"""Resolve every reference from PubMed (esummary) or Crossref and write the reference list from the records.
Usage: python resolve_references.py OUTFILE.json
"""
import json
import sys
import time
import urllib.request

# (key, PMID or None, DOI or None, a word that must appear in the resolved title, first author expected)
ITEMS = [
    ("zarin2011", "21366476", None, "results database", "Zarin"),
    ("zarin2016", "27635471", None, "Final Rule", "Zarin"),
    ("zarin2019", "31722160", None, "10-Year Update", "Zarin"),
    ("keyes", "31657841", None, "Time From Submission", "Keyes"),
    ("tetteh", "32755266", None, "checklist", "Tetteh"),
    ("devito", "31958402", None, "Compliance with legal requirement", "DeVito"),
    ("strobe", "17941714", None, "STROBE", ""),
    ("tse", "29802130", None, "10 issues", "Tse"),
]


def get(url):
    req = urllib.request.Request(url, headers={"User-Agent": "research-client"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.load(r)


def main(out):
    refs = []
    for key, pmid, doi, word, author in ITEMS:
        if pmid:
            d = get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id=" + pmid)["result"][pmid]
            title = d["title"].rstrip(".")
            names = [a["name"] for a in d["authors"] if a.get("authtype") == "Author"]
            names = ", ".join(names[:6]) + (", et al" if len(names) > 6 else "")
            if not names:
                names = ", ".join(a["name"] for a in d["authors"])
            doi = next((a["value"] for a in d["articleids"] if a["idtype"] == "doi"), None)
            pages = d.get("pages", "")
            where = "%s. %s;%s%s%s." % (d["source"], d["pubdate"][:4], d.get("volume", ""),
                                        "(%s)" % d["issue"] if d.get("issue") else "", ":" + pages if pages else "")
            year = d["pubdate"][:4]
        else:
            d = get("https://api.crossref.org/works/" + doi)["message"]
            title = d["title"][0].rstrip(".")
            names = ", ".join("%s %s" % (a["family"], "".join(x[0] for x in a.get("given", "").replace(".", " ").split()))
                              for a in d["author"])
            year = str(d["issued"]["date-parts"][0][0])
            where = "%s. %s;%s(%s):%s." % (d["container-title"][0], year, d.get("volume", ""), d.get("issue", ""), d.get("page", ""))
        if word.lower() not in title.lower() or not (names.startswith(author) or not author):
            raise SystemExit("reference %s does not match: %s | %s" % (key, names, title))
        text = "%s%s. %s%s%s" % (names + ". " if names else "", title, where, " PMID: %s." % pmid if pmid else "", " doi:%s" % doi if doi else "")
        refs.append({"key": key, "pmid": pmid, "doi": doi, "year": year, "title": title, "text": text})
        time.sleep(0.4)
    with open(out, "w", encoding="utf-8") as f:
        json.dump(refs, f, indent=1, ensure_ascii=False)
    for i, r in enumerate(refs, 1):
        print(i, r["text"])


if __name__ == "__main__":
    main(sys.argv[1])
