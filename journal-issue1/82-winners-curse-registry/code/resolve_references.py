"""Resolve every reference from PubMed esummary and write references_resolved.json.
Usage: python code/resolve_references.py references_resolved.json
Fails closed if a resolved record lacks the expected title word or first author."""
import json, sys, time, urllib.request

# (key, PMID, word expected in title, first author expected)
ITEMS = [
    ("vanzwet2021", "34425632", "statistical properties of RCTs", "van Zwet"),
    ("vanzwet2024", "38111969", "shrinkage estimator", "van Zwet"),
    ("sherry2024", "39348660", "Prior", "Sherry"),
    ("sherry2025", "40628175", "Reproducibility", "Sherry"),
    ("zarin2011", "21366476", "results database", "Zarin"),
    ("gelman2014", "26186114", "Type S", "Gelman"),
    ("ioannidis2008", "18633328", "inflated", "Ioannidis"),
    ("barnett2019", "31753893", "CIs in health", "Barnett"),
    ("strobe", "17941714", "STROBE", ""),
    ("record", "26440803", "RECORD", "Benchimol"),
]


def get(url):
    for i in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-client"}), timeout=60) as r:
                return json.load(r)
        except Exception:
            time.sleep(3 * (i + 1))
    raise SystemExit("could not fetch " + url)


def main(out):
    refs = []
    for key, pmid, word, author in ITEMS:
        time.sleep(1.0)
        d = get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id=" + pmid)["result"][pmid]
        title = d["title"].rstrip(".")
        names = [a["name"] for a in d["authors"] if a.get("authtype") == "Author"]
        first = ", ".join(names[:6]) + (", et al" if len(names) > 6 else "")
        doi = next((a["value"] for a in d["articleids"] if a["idtype"] == "doi"), None)
        year = d["pubdate"][:4]
        pages = d.get("pages", "")
        where = "%s. %s;%s%s%s." % (d["source"], year, d.get("volume", ""), "(%s)" % d["issue"] if d.get("issue") else "", ":" + pages if pages else "")
        if word.lower() not in title.lower() or (author and not names[0].startswith(author)):
            raise SystemExit("reference %s does not match: %s | %s" % (key, first, title))
        refs.append(dict(key=key, pmid=pmid, doi=doi, year=year, title=title,
                         text="%s %s %s PMID: %s%s" % (first + ".", title + ".", where, pmid, ". doi:" + doi if doi else "")))
    json.dump(refs, open(out, "w", encoding="utf-8"), indent=1, ensure_ascii=False)
    print(len(refs), "resolved")


if __name__ == "__main__":
    main(sys.argv[1])
