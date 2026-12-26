"""Secondary 5: publication year per PMID from PubMed esummary (identifiers and year only are kept)."""
import csv, json, pathlib, urllib.parse
from common import EUTILS, fetch

ROOT = pathlib.Path(__file__).resolve().parent.parent


def main():
    with open(ROOT / "data" / "sample.csv", encoding="utf-8") as f:
        pmids = [r["pmid"] for r in csv.DictReader(f)]
    out = {}
    for i in range(0, len(pmids), 200):
        chunk = pmids[i:i + 200]
        body = urllib.parse.urlencode({"db": "pubmed", "id": ",".join(chunk), "retmode": "json"}).encode()
        raw = fetch(EUTILS + "esummary.fcgi", data=body, pause=0.5)
        res = json.loads(raw)["result"]
        for p in chunk:
            pd = res.get(p, {}).get("pubdate", "")
            out[p] = pd[:4] if pd[:4].isdigit() else ""
        print(i, flush=True)
    (ROOT / "results" / "pubyear.json").write_text(json.dumps(out), encoding="utf-8")


if __name__ == "__main__":
    main()
