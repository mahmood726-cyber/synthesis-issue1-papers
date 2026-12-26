import json,time,requests,sys
URL="https://euclinicaltrials.eu/ctis-public-api/search"
def page(p,size,direction):
    body={"pagination":{"page":p,"size":size},"sort":{"property":"decisionDate","direction":direction},"searchCriteria":{}}
    for a in range(6):
        r=requests.post(URL,json=body,timeout=60)
        if r.status_code==200: return r.json()
        time.sleep(2*(a+1))
    raise RuntimeError(r.status_code)
if __name__=="__main__":
    for size in (100,500,1000):
        try:
            j=page(1,size,"DESC");print(size,len(j["data"]),j["pagination"])
        except Exception as e: print(size,"ERR",e)
