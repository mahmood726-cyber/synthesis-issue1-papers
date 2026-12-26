import requests,json,time
o=json.load(open("nov_pubmed.json"))
skip=("(\"Clinical Trials Information System\" OR CTIS) AND (ClinicalTrials.gov) AND (registry OR registration)","duplicate trial registrations identify","registered in more than one registry trials")
ids=[]
for q,c,l in o:
    if q in skip: continue
    for i in l:
        if i not in ids: ids.append(i)
ids+= ['34724557','39266975']
r=requests.get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi",params={"db":"pubmed","id":",".join(ids),"retmode":"json"},timeout=60).json()["result"]
for i in ids:
    d=r.get(i)
    if d: print(i,d["pubdate"][:4],d["source"],"|",d["title"][:150])
