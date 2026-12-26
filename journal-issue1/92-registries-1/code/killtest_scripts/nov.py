import sys; sys.path.insert(0,".")
import requests,time,json
Q=[
'("Clinical Trials Information System" OR CTIS) AND (ClinicalTrials.gov) AND (registry OR registration)',
'CTIS "ClinicalTrials.gov" cross-registration',
'EU CT number ClinicalTrials.gov linkage',
'trial registry record linkage ClinicalTrials.gov EudraCT duplicate registration',
'EU Clinical Trials Register ClinicalTrials.gov matching registrations',
'record linkage clinical trial registries algorithm',
'cross-registered trials ClinicalTrials.gov EU Clinical Trials Register',
'multiple registrations same trial registries',
'duplicate trial registrations identify',
'secondary identifier ClinicalTrials.gov EudraCT number completeness',
'EudraCT number ClinicalTrials.gov registry identifier reporting',
'Clinical Trials Regulation 536/2014 CTIS transparency public registry',
'CTIS public website clinical trials analysis',
'EU Clinical Trials Information System trials characteristics',
'trial deduplication across registries ICTRP',
'ICTRP duplicate records trials multiple registries',
'matching clinical trial records between registries title sponsor',
'trial identifier linkage registry publication bidirectional',
'benchmark dataset linking trial registrations',
'linking ClinicalTrials.gov and EU CTR records',
'registered in more than one registry trials',
'dual registration clinical trials ClinicalTrials.gov ISRCTN EudraCT',
'CTIS ClinicalTrials.gov discrepancies',
'transition EudraCT to CTIS trials',
'entity resolution clinical trial registries',
'ctgov euctr overlap trials',
]
out=[]
for q in Q:
    for a in range(5):
        r=requests.get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi",params={"db":"pubmed","term":q,"retmode":"json","retmax":15,"datetype":"pdat","mindate":"2015"},timeout=60)
        if r.status_code==200: break
        time.sleep(3*(a+1))
    j=r.json()["esearchresult"]
    out.append((q,j.get("count"),j.get("idlist")))
    print(q,"|",j.get("count"),j.get("idlist"),flush=True)
    time.sleep(0.6)
json.dump(out,open("nov_pubmed.json","w"))
