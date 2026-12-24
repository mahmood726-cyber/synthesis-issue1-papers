"""PubMed linkage (protocol section 6). Sends only registry IDs, PMIDs and a generic client name. Resumable; fails closed."""
import datetime, gzip, json, pathlib, time, urllib.parse, urllib.request, xml.etree.ElementTree as ET
from trials import load, ROOT
OUT = ROOT / "data" / "raw_pubmed"
BASE = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
last = [0.0]

def call(endpoint, params, check):
    params = dict(params, tool="registry-research-client")
    for i in range(7):
        time.sleep(max(0, 0.36 - (time.time() - last[0]))); last[0] = time.time()
        try:
            req = urllib.request.Request(BASE + endpoint, data=urllib.parse.urlencode(params).encode(), headers={"User-Agent": "registry-research-client"})
            raw = urllib.request.urlopen(req, timeout=90).read()
            check(raw)
            return raw
        except Exception as e:
            print("retry", i, endpoint, type(e).__name__, e, flush=True)
            if i == 6: raise
            time.sleep(3 * 2 ** i)

def check_search(raw):
    r = json.loads(raw)["esearchresult"]
    if "ERROR" in r or "count" not in r or "idlist" not in r: raise ValueError("bad esearch response")
    if int(r["count"]) != len(r["idlist"]): raise ValueError("truncated idlist")

def check_fetch(raw):
    if ET.fromstring(raw).tag != "PubmedArticleSet": raise ValueError("bad efetch response")

def main():
    OUT.mkdir(parents=True, exist_ok=True)
    _, trials, _ = load()
    sfile = OUT / "esearch.jsonl"
    done = {}
    if sfile.exists():
        for line in sfile.read_text(encoding="utf-8").splitlines():
            o = json.loads(line); done[o["nct"]] = o
    with sfile.open("a", encoding="utf-8") as fh:
        for i, t in enumerate(trials):
            nct = t["nct"]
            if nct in done: continue
            raw = call("esearch.fcgi", {"db": "pubmed", "term": f"{nct}[si] OR {nct}[tiab]", "retmode": "json", "retmax": 9999}, check_search)
            o = {"nct": nct, "retrieved": datetime.date.today().isoformat(), "response": json.loads(raw)}
            fh.write(json.dumps(o) + "\n"); fh.flush(); done[nct] = o
            if i % 250 == 0: print("search", i, len(trials), flush=True)
    pmids = set()
    for t in trials:
        pmids.update(done[t["nct"]]["response"]["esearchresult"]["idlist"])
        pmids.update(p for p, kind in t["refs"] if p and kind in ("RESULT", "DERIVED"))
    pmids = sorted(pmids, key=int)
    print("pmids", len(pmids), flush=True)
    for k in range(0, len(pmids), 200):
        f = OUT / f"efetch{k // 200:03d}.xml.gz"
        if f.exists(): continue
        raw = call("efetch.fcgi", {"db": "pubmed", "id": ",".join(pmids[k:k + 200]), "retmode": "xml"}, check_fetch)
        f.write_bytes(gzip.compress(raw, mtime=0))
    got = set()
    for f in OUT.glob("efetch*.xml.gz"):
        root = ET.fromstring(gzip.decompress(f.read_bytes()))
        got.update(e.text for e in root.findall("./PubmedArticle/MedlineCitation/PMID"))
        got.update(e.text for e in root.findall("./PubmedBookArticle/BookDocument/PMID"))
    (OUT / "missing_pmids.json").write_text(json.dumps(sorted(set(pmids) - got, key=int)))
    print("done; pmids without a record:", len(set(pmids) - got))

if __name__ == "__main__":
    main()
