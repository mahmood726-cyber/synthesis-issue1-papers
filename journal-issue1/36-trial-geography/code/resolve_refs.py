"""Resolve the PMIDs cited in the manuscript against PubMed esummary (read-only; sends only PMIDs).
Writes data/references.json. The manuscript reference list must match it (test_verify_numbers.py)."""
import json, pathlib, re, time, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
PMIDS = ["29489839", "29360559", "40436420", "17941714", "26440803"]  # order = citation order [1]-[5]


def fetch(pmids):
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id=" + ",".join(pmids)
    res = json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "ref-check/1.0"}), timeout=30))["result"]
    out = []
    for i, p in enumerate(pmids, 1):
        r = res.get(p)
        if not r or "error" in r:
            raise SystemExit(f"PMID {p} did not resolve")
        doi = next((a["value"] for a in r.get("articleids", []) if a["idtype"] == "doi"), "")
        out.append({"n": i, "pmid": p, "doi": doi, "title": r["title"].rstrip("."), "journal": r["source"],
                    "year": r["pubdate"][:4], "volume": r.get("volume", ""), "pages": r.get("pages", ""),
                    "authors": [a["name"] for a in r["authors"]]})
    return out


def corrections(pmids):
    """Programmatic check for errata and retractions (PubMed CommentsCorrections, article type Retracted Publication)."""
    out = {}
    for p in pmids:
        url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id=" + p
        for attempt in range(5):
            try:
                x = urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "ref-check/1.0"}), timeout=30).read().decode("utf-8")
                break
            except Exception:
                time.sleep(3 * (attempt + 1))
        else:
            raise SystemExit(f"corrections check failed for PMID {p}")
        links = re.findall(r'<CommentsCorrections RefType="(ErratumIn|RetractionIn|ExpressionOfConcernIn|UpdateIn)"[^>]*>.*?<PMID[^>]*>(\d+)', x, re.S)
        out[p] = {"links": links, "retracted_type": "Retracted Publication" in x}
        time.sleep(1)
    return out


def fmt(r):
    au = ", ".join(r["authors"][:3]) + (", et al" if len(r["authors"]) > 3 else "")
    return f'{r["n"]}. {au}. {r["title"]}. {r["journal"]}. {r["year"]};{r["volume"]}:{r["pages"]}. doi:{r["doi"]}. PMID {r["pmid"]}.'


if __name__ == "__main__":
    refs = fetch(PMIDS)
    (ROOT / "data" / "references.json").write_text(json.dumps(refs, indent=1), encoding="utf-8")
    for r in refs:
        print(fmt(r))
    print("Corrections/retractions:", json.dumps(corrections(PMIDS)))
