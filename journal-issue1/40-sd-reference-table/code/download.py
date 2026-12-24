"""All randomised interventional studies with posted results. Resumable: one file per page."""
import gzip, hashlib, json, time, urllib.parse, urllib.request, http.client
from pathlib import Path
RAW = Path(__file__).resolve().parents[1] / "data" / "raw"
RAW.mkdir(parents=True, exist_ok=True)
BASE = {"filter.advanced": "AREA[DesignAllocation]RANDOMIZED AND AREA[StudyType]INTERVENTIONAL", "aggFilters": "results:with",
        "pageSize": 500, "countTotal": "true",
        "fields": "NCTId,ConditionsModule,OutcomeMeasuresModule,BaselineCharacteristicsModule"}
token, page, files = None, 0, {}
while True:
    f = RAW / f"page_{page:04d}.json.gz"
    if f.exists():
        raw = gzip.decompress(f.read_bytes())
    else:
        q = dict(BASE, **({"pageToken": token} if token else {}))
        for i in range(8):
            try:
                raw = urllib.request.urlopen("https://clinicaltrials.gov/api/v2/studies?" + urllib.parse.urlencode(q), timeout=180).read()
                break
            except (OSError, http.client.HTTPException) as e:
                print("retry", page, e, flush=True); time.sleep(5 * (i + 1))
        else:
            raise SystemExit("download failed")
        json.loads(raw)  # fail closed on a non-JSON reply
        f.write_bytes(gzip.compress(raw, mtime=0))
        time.sleep(1.0)
    files[f.name] = hashlib.sha256(raw).hexdigest()
    d = json.loads(raw)
    if page == 0:
        total = d["totalCount"]
    token = d.get("nextPageToken")
    page += 1
    print("page", page, flush=True)
    if not token:
        break
n = sum(len(json.loads(gzip.decompress((RAW / k).read_bytes()))["studies"]) for k in files)
assert n == total, (n, total)
(RAW.parent / "manifest.json").write_text(json.dumps({"downloaded": time.strftime("%Y-%m-%dT%H:%M:%S"), "query": BASE, "studies": n, "files": files}, indent=1), encoding="utf-8")
print("studies", n)
