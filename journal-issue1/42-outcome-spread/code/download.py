"""Download all randomised interventional trials with posted results and a placebo-comparator arm.
Adapted from study 40's download.py. Resumable: one gzip file per API page. SHA-256 is of the saved file."""
import gzip, hashlib, http.client, json, time, urllib.parse, urllib.request
from pathlib import Path

DATA = Path(__file__).resolve().parents[1] / "data"
RAW = DATA / "raw"
RAW.mkdir(parents=True, exist_ok=True)
API = "https://clinicaltrials.gov/api/v2/"
BASE = {"filter.advanced": "AREA[DesignAllocation]RANDOMIZED AND AREA[StudyType]INTERVENTIONAL AND AREA[ArmGroupType]PLACEBO_COMPARATOR",
        "aggFilters": "results:with", "pageSize": 500, "countTotal": "true",
        "fields": "NCTId,BriefTitle,OfficialTitle,BriefSummary,DetailedDescription,ConditionsModule,DesignModule,"
                  "ArmsInterventionsModule,SponsorCollaboratorsModule,OutcomeMeasuresModule,ConditionBrowseModule,InterventionBrowseModule"}


def get(url):
    for i in range(8):
        try:
            raw = urllib.request.urlopen(url, timeout=180).read()
            json.loads(raw)  # fail closed on a non-JSON reply
            return raw
        except (OSError, http.client.HTTPException, ValueError) as e:
            print("retry", e, flush=True)
            time.sleep(5 * (i + 1))
    raise SystemExit("download failed")


def main():
    started = time.strftime("%Y-%m-%dT%H:%M:%S")
    version = json.loads(get(API + "version"))
    token, page, files, ids = None, 0, {}, []
    while True:
        f = RAW / f"page_{page:04d}.json.gz"
        if not f.exists():
            q = dict(BASE, **({"pageToken": token} if token else {}))
            f.write_bytes(gzip.compress(get(API + "studies?" + urllib.parse.urlencode(q)), mtime=0))
            time.sleep(1.0)
        blob = f.read_bytes()
        d = json.loads(gzip.decompress(blob))
        files[f.name] = {"sha256": hashlib.sha256(blob).hexdigest(), "bytes": len(blob), "studies": len(d["studies"])}
        ids += [s["protocolSection"]["identificationModule"]["nctId"] for s in d["studies"]]
        if page == 0:
            total = d["totalCount"]
        token = d.get("nextPageToken")
        page += 1
        print("page", page, flush=True)
        if not token:
            break
    assert len(ids) == total == len(set(ids)), (len(ids), total, len(set(ids)))
    (DATA / "manifest.json").write_text(json.dumps(
        {"downloaded_local_time": started, "api_version": version, "endpoint": API + "studies", "query": BASE,
         "studies": total, "files": files}, indent=1), encoding="utf-8")
    print("studies", total, "bytes", sum(v["bytes"] for v in files.values()))


if __name__ == "__main__":
    main()
