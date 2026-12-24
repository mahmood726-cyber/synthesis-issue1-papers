"""Post hoc (16 December 2026): registry records left out by the status rule, for counts and a sensitivity analysis.
Same country list, start range and primary-completion range as the cohort. No names of people and no reference list are requested."""
import datetime, gzip, hashlib, importlib, json, pathlib, time, urllib.parse
from common import SSA, ADVANCED
fetch = importlib.import_module("01_fetch")
ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "raw_ctgov_excluded"
STATUSES = "UNKNOWN OR ACTIVE_NOT_RECRUITING OR SUSPENDED OR RECRUITING OR ENROLLING_BY_INVITATION OR NOT_YET_RECRUITING"
QUERY = ADVANCED.replace("(COMPLETED OR TERMINATED)", f"({STATUSES})")
FIELDS = "|".join(["NCTId", "OverallStatus", "PrimaryCompletionDateStruct", "ResultsFirstSubmitDate", "ResultsFirstPostDateStruct", "HasResults",
    "LeadSponsorName", "LeadSponsorClass", "LocationCountry", "Phase", "EnrollmentInfo"])

if __name__ == "__main__":
    assert QUERY != ADVANCED
    if (OUT / "manifest.json").exists(): raise SystemExit("already saved; not overwriting")
    OUT.mkdir(parents=True, exist_ok=True)
    version = json.loads(fetch.get(fetch.API + "version"))
    files, k = [], 0
    for name in [n for ns in SSA.values() for n in ns]:
        token = None
        while True:
            p = {"filter.advanced": f'{QUERY} AND AREA[LocationCountry]"{name}"', "pageSize": 1000, "fields": FIELDS}
            if token: p["pageToken"] = token
            raw = fetch.get(fetch.API + "studies?" + urllib.parse.urlencode(p)); d = json.loads(raw); k += 1
            if "studies" not in d: raise RuntimeError("malformed response")
            f = OUT / f"x{k:04d}.json.gz"
            f.write_bytes(gzip.compress(raw, mtime=0))
            files.append({"file": f.name, "query_country": name, "sha256_uncompressed": hashlib.sha256(raw).hexdigest(), "n": len(d["studies"])})
            token = d.get("nextPageToken")
            time.sleep(0.34)
            if not token: break
    after = json.loads(fetch.get(fetch.API + "version"))
    if after["dataTimestamp"] != version["dataTimestamp"]: raise RuntimeError("registry updated during the fetch; delete the folder and rerun")
    (OUT / "manifest.json").write_text(json.dumps({"api": version, "fetched_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
        "query": QUERY, "fields": FIELDS, "responses": files}, indent=1, ensure_ascii=False), encoding="utf-8")
    print(version, len(files), sum(f["n"] for f in files))
