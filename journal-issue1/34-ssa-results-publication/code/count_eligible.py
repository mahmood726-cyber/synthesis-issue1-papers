"""Step 0 feasibility: count eligible trials. Requests NO outcome field (no results posting, no references)."""
import collections, json, pathlib, time, urllib.parse, urllib.request
from common import SSA, NAMES, ADVANCED
API = "https://clinicaltrials.gov/api/v2/studies"
FIELDS = "NCTId|LocationCountry|LeadSponsorClass|PrimaryCompletionDate|PrimaryCompletionDateType|OverallStatus|EnrollmentCount"

def get(url):
    for i in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "registry-research-client"})
            return json.load(urllib.request.urlopen(req, timeout=60))
        except Exception:
            if i == 4: raise
            time.sleep(2 ** i)

records, hits = {}, {}
for iso, names in SSA.items():
    for name in names:
        token = None
        while True:
            p = {"filter.advanced": f'{ADVANCED} AND AREA[LocationCountry]"{name}"', "pageSize": 1000,
                 "fields": FIELDS, "countTotal": "true"}
            if token: p["pageToken"] = token
            d = get(API + "?" + urllib.parse.urlencode(p))
            if "totalCount" in d: hits[name] = d["totalCount"]
            for s in d.get("studies", []):
                ps = s["protocolSection"]
                records[ps["identificationModule"]["nctId"]] = ps
            token = d.get("nextPageToken")
            if not token: break
            time.sleep(0.2)

def countries(ps):
    return [l.get("country") for l in ps.get("contactsLocationsModule", {}).get("locations", [])]

tally = collections.Counter()
for nct, ps in records.items():
    c = countries(ps)
    if not any(x in NAMES for x in c):
        tally["excluded_no_exact_ssa_country"] += 1; continue
    st = ps["statusModule"]; pcd = st.get("primaryCompletionDateStruct", {})
    if pcd.get("type") != "ACTUAL":
        tally["excluded_pcd_not_actual"] += 1; continue
    n = ps.get("designModule", {}).get("enrollmentInfo", {}).get("count")
    if n == 0:
        tally["excluded_zero_enrolment"] += 1; continue
    tally["eligible"] += 1
    cls = ps.get("sponsorCollaboratorsModule", {}).get("leadSponsor", {}).get("class", "MISSING")
    tally["class_" + cls] += 1
    tally["status_" + st["overallStatus"]] += 1
    tally["has_US_site" if "United States" in c else "no_US_site"] += 1
    tally["pcd_2017_01_18_or_later" if pcd["date"] >= "2017-01-18" else "pcd_earlier"] += 1
seen = collections.Counter(x for ps in records.values() for x in set(countries(ps)))
out = {"api": get("https://clinicaltrials.gov/api/v2/version"), "query": ADVANCED, "union_records": len(records),
       "tally": dict(sorted(tally.items())), "hits_by_query_name": hits,
       "ssa_country_strings_seen": {k: seen[k] for k in sorted(NAMES) if seen[k]},
       "other_strings_containing_congo_guinea_ivoire": sorted(k for k in seen if k and k not in NAMES and any(t in k for t in ("Congo","Guinea","Ivoire","Gambia","Tanzania","Swazi")))}
path = pathlib.Path(__file__).resolve().parent.parent / "eligibility_counts.json"
path.write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
print(json.dumps(out, indent=1))
