"""PubMed novelty search. Saves queries, counts and titles."""
import json, time, urllib.parse, urllib.request
E = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/"
def get(path, **p):
    for i in range(5):
        try:
            return json.load(urllib.request.urlopen(E + path + "?" + urllib.parse.urlencode(p), timeout=60))
        except urllib.error.HTTPError as e:
            if e.code != 429: raise
            time.sleep(3 * (i + 1))
    raise SystemExit("rate limited")
Q = ['(data extraction[tiab]) AND (ClinicalTrials.gov[tiab]) AND (accuracy[tiab])',
     '(automat*[tiab] AND extract*[tiab]) AND (hazard ratio*[tiab] OR effect estimate*[tiab] OR effect size*[tiab]) AND (abstract*[tiab])',
     '(rule-based[tiab] OR regular expression*[tiab]) AND extract*[tiab] AND randomi*[tiab] AND (ratio[tiab] OR confidence interval*[tiab])',
     '(large language model*[tiab]) AND extract*[tiab] AND (ClinicalTrials.gov[tiab])']
for q in Q:
    r = get("esearch.fcgi", db="pubmed", term=q, retmode="json", retmax=25, sort="relevance")["esearchresult"]
    print("\nQUERY", q, "| hits", r["count"])
    time.sleep(0.5)
    if r["idlist"]:
        s = get("esummary.fcgi", db="pubmed", id=",".join(r["idlist"]), retmode="json")["result"]
        for i in r["idlist"]:
            print(i, s[i]["pubdate"][:4], s[i]["title"][:150])
    time.sleep(0.5)
