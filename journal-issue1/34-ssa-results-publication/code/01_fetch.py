"""Registry snapshot (protocol section 2). Saves every raw API response, gzipped, with SHA-256. No contact details requested."""
import datetime, gzip, hashlib, json, pathlib, time, urllib.parse, urllib.request
from common import SSA, ADVANCED
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "raw_ctgov"
API = "https://clinicaltrials.gov/api/v2/"
FIELDS = "|".join(["NCTId", "BriefTitle", "OfficialTitle", "OverallStatus", "StartDateStruct", "PrimaryCompletionDateStruct",
    "ResultsFirstSubmitDate", "ResultsFirstPostDateStruct", "HasResults", "LeadSponsorName", "LeadSponsorClass",
    "LocationCountry", "OverallOfficialName", "StudyType", "Phase", "EnrollmentInfo", "DesignAllocation",
    "IsFDARegulatedDrug", "IsFDARegulatedDevice", "Condition", "InterventionName", "ReferencesModule", "UnpostedAnnotation"])

def get(url):
    for i in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "registry-research-client"})
            raw = urllib.request.urlopen(req, timeout=90).read()
            json.loads(raw)
            return raw
        except Exception:
            if i == 4: raise
            time.sleep(2 ** i)

if __name__ == "__main__":
    if (OUT / "manifest.json").exists(): raise SystemExit("snapshot already saved; not overwriting")
    OUT.mkdir(parents=True, exist_ok=True)
    version = json.loads(get(API + "version"))
    files = []
    names = [n for ns in SSA.values() for n in ns] + ["Sudan"]
    k = 0
    for name in names:
        token = None
        while True:
            p = {"filter.advanced": f'{ADVANCED} AND AREA[LocationCountry]"{name}"', "pageSize": 1000, "fields": FIELDS}
            if token: p["pageToken"] = token
            url = API + "studies?" + urllib.parse.urlencode(p)
            raw = get(url); d = json.loads(raw); k += 1
            if "studies" not in d: raise RuntimeError("malformed response " + url)
            f = OUT / f"r{k:04d}.json.gz"
            f.write_bytes(gzip.compress(raw, mtime=0))
            files.append({"file": f.name, "query_country": name, "sha256_uncompressed": hashlib.sha256(raw).hexdigest(), "n": len(d["studies"])})
            token = d.get("nextPageToken")
            time.sleep(0.34)
            if not token: break
    after = json.loads(get(API + "version"))
    if after["dataTimestamp"] != version["dataTimestamp"]: raise RuntimeError("registry updated during the fetch; delete data/raw_ctgov and rerun")
    (OUT / "manifest.json").write_text(json.dumps({"api": version, "fetched_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "query": ADVANCED, "fields": FIELDS, "responses": files}, indent=1, ensure_ascii=False), encoding="utf-8")
    print(version, len(files))
