import sys; sys.path.insert(0,".")
import json,time,requests,re,os,threading
from concurrent.futures import ThreadPoolExecutor
L=json.load(open("ctis_list.json"))
OUT="ctis_ret.jsonl"
done=set()
if os.path.exists(OUT):
    for l in open(OUT,encoding="utf-8"):
        try: done.add(json.loads(l)["ct"])
        except: pass
lock=threading.Lock()
f=open(OUT,"a",encoding="utf-8")
def g(d,*ks):
    for k in ks:
        if not isinstance(d,dict): return None
        d=d.get(k)
    return d
def work(ct):
    if ct in done: return
    for a in range(6):
        try:
            r=requests.get("https://euclinicaltrials.eu/ctis-public-api/retrieve/"+ct,timeout=60)
            if r.status_code==200: break
            time.sleep(3*(a+1))
        except Exception: time.sleep(3*(a+1))
    else:
        return
    j=r.json(); s=json.dumps(j)
    ap=j.get("authorizedApplication") or {}
    p1=ap.get("authorizedPartI") or {}
    td=p1.get("trialDetails") or {}
    ids=td.get("clinicalTrialIdentifiers") or {}
    rec={"ct":ct,"full":ids.get("fullTitle"),"pub":ids.get("publicTitle"),"short":ids.get("shortTitle"),
     "addreg":g(ids,"secondaryIdentifyingNumbers"),
     "assoc":td.get("associatedClinicalTrials"),
     "start":g(td,"trialInformation","trialDuration","estimatedRecruitmentStartDate"),
     "end":g(td,"trialInformation","trialDuration","estimatedEndDate"),
     "nct_any":sorted(set(re.findall(r"NCT\d{8}",s))),
     "eudract":ap.get("eudraCt"),
     "sponsors":[ (x.get("organisation") or {}).get("name") if isinstance(x,dict) else None for x in (p1.get("sponsors") or [])],
     "pubmed":td.get("pubmedCode"),
     "status":j.get("ctStatus"),"decision":j.get("decisionDate")}
    with lock:
        f.write(json.dumps(rec)+"\n"); f.flush()
cts=[r["ctNumber"] for r in L]
with ThreadPoolExecutor(4) as ex:
    for i,_ in enumerate(ex.map(work,cts)):
        if i%500==0: print(i,flush=True)
print("DONE")
