"""Resolve every reference from PubMed esummary; write references_resolved.json. Fails closed on title/author mismatch.
usage: python code/resolve_references.py references_resolved.json"""
import json, sys, time, urllib.request

ITEMS = [  # key, PMID, word expected in title, first author expected
    ("tasneem2012", "22438982", "AACT", "Tasneem"),
    ("zarin2011", "21366476", "results database", "Zarin"),
    ("zarin2017", "28121511", "Trial Registration", "Zarin"),
    ("tse2018", "29802130", "ClinicalTrials.gov", "Tse"),
    ("jones2015", "26581191", "registered and published outcomes", "Jones"),
    ("jones2017", "29025842", "recruitment status", "Jones"),
    ("bargeri2024", "39019348", "registered protocol", "Bargeri"),
    ("strobe", "18064739", "STROBE", "von Elm"),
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
        if word.lower() not in title.lower() or not names or not names[0].startswith(author):
            raise SystemExit("reference %s does not match: %s | %s" % (key, names[:1], title))
        nm = ", ".join(names[:3]) + (", et al" if len(names) > 3 else "")
        doi = next((a["value"] for a in d["articleids"] if a["idtype"] == "doi"), None)
        if not doi:
            raise SystemExit("no DOI for " + key)
        pages = d.get("pages", "")
        text = "%s. %s. %s. %s;%s%s%s. PMID: %s. doi:%s" % (nm, title, d["source"], d["pubdate"][:4], d.get("volume", ""),
              "(%s)" % d["issue"] if d.get("issue") else "", ":" + pages if pages else "", pmid, doi)
        refs.append({"key": key, "pmid": pmid, "doi": doi, "year": d["pubdate"][:4], "title": title, "text": text})
    pathlib.Path(out).write_text(json.dumps(refs, indent=1, ensure_ascii=False), encoding="utf-8")
    for r in refs:
        print(r["text"])


if __name__ == "__main__":
    import pathlib
    main(sys.argv[1])
