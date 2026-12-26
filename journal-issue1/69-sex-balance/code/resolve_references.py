"""Resolve every reference from PubMed esummary and write references_resolved.json.
Usage: python code/resolve_references.py references_resolved.json
Fails closed if a resolved record lacks the expected title word or first author."""
import json, sys, time, urllib.request

# (key, PMID, word expected in title, first author expected)
ITEMS = [
    ("carlisle2012", "22404311", "168 randomised", "Carlisle"),
    ("carlisle2017", "28580651", "5087 randomised", "Carlisle"),
    ("bolland2019", "31125614", "uniform for continuous", "Bolland"),
    ("barnett2023", "37360941", "", "Barnett"),
    ("bolland2023", "36584733", "", "Bolland"),
    ("bolland2025", "39829675", "", "Bolland"),
    ("klang2026", "42995542", "combined p-values", "Klang"),
    ("consort2010", "20332511", "CONSORT 2010 explanation", "Moher"),
    ("senn1994", "7997705", "baseline balance", "Senn"),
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
