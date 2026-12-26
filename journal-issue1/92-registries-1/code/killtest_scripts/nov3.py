import sys,io; sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding="utf-8",errors="replace")
import requests,time
Q=['"CTIS" AND "ClinicalTrials.gov" AND (cross-registration OR "same trial" OR duplicate OR linkage OR matching)',
'"EU CT number" AND "ClinicalTrials.gov"',
'"Clinical Trials Information System" AND "ClinicalTrials.gov" AND (registered OR registrations OR overlap)',
'"cross-registration" AND trial AND registry',
'"hidden duplicates" AND trial AND registries',
'"record linkage" AND "clinical trial registr*"',
'"EudraCT" AND "ClinicalTrials.gov" AND (linked OR linkage OR "secondary identifier" OR "registry identifier")',
'"trial registration number" AND (linkage OR "cross-reference" OR bidirectional) AND registry',
'"CTIS" AND "benchmark" AND "trial registries"',
'"EU CTR" AND "ClinicalTrials.gov" AND "title"',
'"ICTRP" AND (deduplication OR duplicate) AND trials',
'"ClinicalTrials.gov" AND "EU Clinical Trials Register" AND (match OR matched OR identify) AND trials',
]
for q in Q:
    for a in range(4):
        r=requests.get("https://www.ebi.ac.uk/europepmc/webservices/rest/search",params={"query":q+" AND PUB_YEAR:[2015 TO 2026]","format":"json","pageSize":8,"resultType":"lite"},timeout=60)
        if r.status_code==200: break
        time.sleep(3)
    j=r.json()
    print("##",q,"| hits",j.get("hitCount"))
    for x in j["resultList"]["result"]:
        print("  ",x.get("pmid") or x.get("id"),x.get("pubYear"),x.get("source"),"|",x["title"][:120])
    time.sleep(0.5)
