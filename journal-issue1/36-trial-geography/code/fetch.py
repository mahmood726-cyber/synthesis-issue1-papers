"""Dated snapshot (protocol section 2): every raw response, gzipped, with SHA-256. Also saves MeSH 2026
descriptors (tree numbers) and the World Bank country list in force. Refuses to overwrite. Sends no personal details."""
import datetime, gzip, hashlib, json, pathlib, time, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parent.parent
OUT = ROOT / "data" / "snapshot"
API = "https://clinicaltrials.gov/api/v2/"
# 2012-2024 in one pull: the yearly figure (section 5) needs 2016-2020 as well as P1 and P2.
ADVANCED = ("AREA[StudyType]INTERVENTIONAL AND AREA[LeadSponsorClass]INDUSTRY AND AREA[DesignAllocation]RANDOMIZED "
            "AND (AREA[Phase]PHASE2 OR AREA[Phase]PHASE3 OR AREA[Phase]PHASE4) AND AREA[StartDate]RANGE[2012-01-01,2024-12-31]")
FIELDS = "|".join(["NCTId", "BriefTitle", "OfficialTitle", "BriefSummary", "Condition", "InterventionName", "InterventionType",
    "OverallStatus", "StartDateStruct", "EnrollmentInfo", "Phase", "DesignAllocation", "StudyType", "LeadSponsorName",
    "LeadSponsorClass", "ConditionBrowseModule", "LocationCountry", "LocationFacility", "LocationCity", "MiscInfoModule"])
MESH_URL = "https://nlmpubs.nlm.nih.gov/projects/mesh/MESH_FILES/xmlmesh/desc2026.gz"
SUPP_URL = "https://nlmpubs.nlm.nih.gov/projects/mesh/MESH_FILES/xmlmesh/supp2026.gz"  # DEVIATIONS.md D3
WB_URL = "https://api.worldbank.org/v2/country?format=json&per_page=400"


def get(url, is_json=True):
    for i in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "registry-research-client"})
            raw = urllib.request.urlopen(req, timeout=300).read()
            if is_json:
                json.loads(raw)
            return raw
        except Exception:
            if i == 4:
                raise
            time.sleep(2 ** i)


def main():
    if (OUT / "manifest.json").exists():
        raise SystemExit("snapshot already saved; not overwriting")
    OUT.mkdir(parents=True, exist_ok=True)
    version = json.loads(get(API + "version"))
    queries = {"base": {}, "cond_cardiovascular": {"query.cond": "cardiovascular"}}
    files, totals = [], {}
    for label, extra in queries.items():
        token, k, n = None, 0, 0
        while True:
            p = {"filter.advanced": ADVANCED, "pageSize": 1000, "fields": FIELDS, "countTotal": "true", **extra}
            if token:
                p["pageToken"] = token
            raw = get(API + "studies?" + urllib.parse.urlencode(p))
            d = json.loads(raw)
            k += 1
            n += len(d["studies"])
            totals.setdefault(label, d.get("totalCount"))
            name = f"{label}_{k:04d}.json.gz"
            (OUT / name).write_bytes(gzip.compress(raw, mtime=0))
            files.append({"file": name, "query": label, "n": len(d["studies"]), "sha256_uncompressed": hashlib.sha256(raw).hexdigest()})
            token = d.get("nextPageToken")
            time.sleep(0.34)
            if not token:
                break
        if n != totals[label]:
            raise RuntimeError(f"partial download for {label}: {n} of {totals[label]}")
    if json.loads(get(API + "version"))["dataTimestamp"] != version["dataTimestamp"]:
        raise RuntimeError("registry updated during the fetch; delete data/snapshot and rerun")
    other = []
    for name, url, is_json in (("mesh_desc2026.gz", MESH_URL, False), ("worldbank_countries.json", WB_URL, True), ("mesh_supp2026.gz", SUPP_URL, False)):
        raw = get(url, is_json)
        (OUT / name).write_bytes(raw)
        other.append({"file": name, "url": url, "bytes": len(raw), "sha256": hashlib.sha256(raw).hexdigest()})
    manifest = {"api": version, "fetched_utc": datetime.datetime.now(datetime.timezone.utc).isoformat(timespec="seconds"),
                "api_url": API + "studies", "filter_advanced": ADVANCED, "queries": queries, "fields": FIELDS,
                "totals": totals, "responses": files, "other_files": other}
    (OUT / "manifest.json").write_text(json.dumps(manifest, indent=1), encoding="utf-8")
    print(version, totals, len(files))


if __name__ == "__main__":
    main()
