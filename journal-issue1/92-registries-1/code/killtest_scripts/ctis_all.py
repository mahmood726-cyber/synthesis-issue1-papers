import sys; sys.path.insert(0,".")
import json,time
from ctis_list import page
allr={}
for d in ("DESC","ASC"):
    for p in range(1,15):
        try:
            j=page(p,1000,d)
        except Exception as e:
            print(d,p,"ERR",e);break
        n=len(j["data"]); 
        for r in j["data"]: allr[r["ctNumber"]]=r
        print(d,p,n,len(allr),flush=True)
        if n==0: break
        time.sleep(0.5)
json.dump(list(allr.values()),open("ctis_list.json","w"))
print("total",len(allr))
