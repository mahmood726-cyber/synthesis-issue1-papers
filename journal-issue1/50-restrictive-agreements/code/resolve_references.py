"""Resolve every reference from PubMed esummary and write references_resolved.json (added after the frozen run).
usage: python code/resolve_references.py references_resolved.json
Fails closed if a resolved record does not contain the expected title word and first author."""
import json
import sys
import time
import urllib.request

# (key, PMID, word that must appear in the resolved title, first author expected)
ITEMS = [
    ("stretton2016", "26193425", "restrictions", "Stretton"),
    ("kasenda2016", "27352244", "publication rights", "Kasenda"),
    ("gotzsche2006", "16609085", "publication rights", "G"),
    ("mello2005", "15917385", "agreements", "Mello"),
    ("ross2009", "19901971", "registration", "Ross"),
    ("zarin2011", "21366476", "results database", "Zarin"),
    ("tse2018", "29802130", "ClinicalTrials.gov", "Tse"),
    ("mantel1959", "13655060", "retrospective studies", "MANTEL"),
    ("lipsitch2010", "20335814", "negative controls", "Lipsitch"),
    ("strobe", "17941714", "STROBE", ""),
    ("record", "26440803", "RECORD", "Benchimol"),
]


def get(url):
    for i in range(6):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-client"}), timeout=60) as r:
                return json.load(r)
        except Exception:
            time.sleep(3 * (i + 1))
    raise SystemExit("could not fetch " + url)


def main(out):
    refs = []
    for key, pmid, word, author in ITEMS:
        time.sleep(1.5)
        d = get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id=" + pmid)["result"][pmid]
        title = d["title"].rstrip(".")
        names = [a["name"] for a in d["authors"] if a.get("authtype") == "Author"]
        names = ", ".join(names[:6]) + (", et al" if len(names) > 6 else "")
        doi = next((a["value"] for a in d["articleids"] if a["idtype"] == "doi"), None)
        pages = d.get("pages", "")
        year = d["pubdate"][:4]
        where = "%s. %s;%s%s%s." % (d["source"], year, d.get("volume", ""), "(%s)" % d["issue"] if d.get("issue") else "", ":" + pages if pages else "")
        if word.lower() not in title.lower() or not (names.startswith(author) or not author):
            raise SystemExit("reference %s does not match: %s | %s" % (key, names, title))
        text = "%s%s. %s PMID: %s.%s" % (names + ". " if names else "", title, where, pmid, " doi:%s" % doi if doi else "")
        refs.append({"key": key, "pmid": pmid, "doi": doi, "year": year, "title": title, "text": text})
    with open(out, "w", encoding="utf-8") as f:
        json.dump(refs, f, indent=1, ensure_ascii=False)
    for i, r in enumerate(refs, 1):
        print(i, r["text"])


if __name__ == "__main__":
    main(sys.argv[1])
