"""Feasibility only: how many sampled PubMed records point to a trial with posted results. Runs no extraction."""
import json, re, time, urllib.parse, urllib.request
def get(u):
    for i in range(5):
        try:
            return urllib.request.urlopen(u, timeout=90).read().decode("utf-8")
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(3 * (i + 1))
    raise SystemExit("rate limited")
E = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
term = 'clinicaltrials.gov[si] AND randomized controlled trial[pt] AND ("2026/07/16"[edat] : "2026/12/15"[edat]) AND hasabstract'
ids = json.loads(get(E + "esearch.fcgi?" + urllib.parse.urlencode({"db": "pubmed", "term": term, "retmode": "json", "retmax": 9999})))["esearchresult"]["idlist"]
ncts = {}
for i in range(0, len(ids), 200):
    xml = get(E + "efetch.fcgi?" + urllib.parse.urlencode({"db": "pubmed", "id": ",".join(ids[i:i+200]), "retmode": "xml"}))
    for art in xml.split("<PubmedArticle>")[1:]:
        pmid = re.search(r"<PMID[^>]*>(\d+)<", art).group(1)
        for n in set(re.findall(r"<AccessionNumber>(NCT\d{8})</AccessionNumber>", art)):
            ncts.setdefault(n, []).append(pmid)
    time.sleep(0.4)
keys = sorted(ncts); posted = []
for i in range(0, len(keys), 200):
    u = "https://clinicaltrials.gov/api/v2/studies?" + urllib.parse.urlencode({"filter.ids": ",".join(keys[i:i+200]), "aggFilters": "results:with", "fields": "NCTId", "pageSize": 1000})
    posted += [s["protocolSection"]["identificationModule"]["nctId"] for s in json.loads(get(u))["studies"]]
    time.sleep(0.5)
print("pmids", len(ids), "trials", len(keys), "with_results", len(posted), "pmids_linked_to_posted", len({p for n in posted for p in ncts[n]}))
