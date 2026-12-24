"""Build the trial table from the saved snapshot (protocol sections 2-5). Sudan-only trials are flagged for the sensitivity analysis."""
import calendar, datetime, gzip, hashlib, json, pathlib
from common import NAMES
ROOT = pathlib.Path(__file__).resolve().parent.parent

def parse_date(s):
    """YYYY-MM-DD, or YYYY-MM taken as the last day of the month."""
    if not s: return None
    p = [int(x) for x in s.split("-")]
    if len(p) == 2: p.append(calendar.monthrange(*p)[1])
    return datetime.date(*p)

def add_months(d, n):
    y, m = divmod(d.month - 1 + n, 12)
    y += d.year; m += 1
    return datetime.date(y, m, min(d.day, calendar.monthrange(y, m)[1]))

def raw_records():
    man = json.loads((ROOT / "data/raw_ctgov/manifest.json").read_text(encoding="utf-8"))
    recs = {}
    for f in man["responses"]:
        raw = gzip.decompress((ROOT / "data/raw_ctgov" / f["file"]).read_bytes())
        assert hashlib.sha256(raw).hexdigest() == f["sha256_uncompressed"], f["file"]
        for s in json.loads(raw)["studies"]:
            recs[s["protocolSection"]["identificationModule"]["nctId"]] = s
    return man, recs

def load():
    man, recs = raw_records()
    trials, flow = [], {"retrieved": 0, "retrieved_sudan_only": 0, "excluded_no_exact_country": 0, "excluded_pcd_not_actual": 0, "excluded_zero_enrolment": 0}
    for nct, s in sorted(recs.items()):
        ps = s["protocolSection"]
        st = ps["statusModule"]; dm = ps.get("designModule", {}); cl = ps.get("contactsLocationsModule", {})
        countries = [l.get("country") for l in cl.get("locations", [])]
        ssa = sorted({NAMES[c] for c in countries if c in NAMES})
        sudan = "Sudan" in countries
        if not ssa and not sudan:
            flow["excluded_no_exact_country"] += 1; continue
        flow["retrieved" if ssa else "retrieved_sudan_only"] += 1
        pcd = st.get("primaryCompletionDateStruct", {})
        n = dm.get("enrollmentInfo", {}).get("count")
        if pcd.get("type") != "ACTUAL":
            if ssa: flow["excluded_pcd_not_actual"] += 1
            continue
        if n == 0:
            if ssa: flow["excluded_zero_enrolment"] += 1
            continue
        sp = ps.get("sponsorCollaboratorsModule", {}).get("leadSponsor", {})
        cls = sp.get("class", "UNKNOWN")
        group = {"INDUSTRY": "Industry", "NIH": "US federal", "FED": "US federal", "OTHER_GOV": "Other government",
                 "OTHER": "Academic and other", "NETWORK": "Academic and other", "INDIV": "Academic and other", "UNKNOWN": "Academic and other"}[cls]
        ov = ps.get("oversightModule", {})
        flags = [ov.get("isFdaRegulatedDrug"), ov.get("isFdaRegulatedDevice")]
        fda = "yes" if True in flags else ("no" if False in flags else "not recorded")
        ann = s.get("annotationSection", {}).get("annotationModule", {}).get("unpostedAnnotation", {})
        unposted = sorted(e["date"] for e in ann.get("unpostedEvents", []) if e.get("type") == "RELEASE" and e.get("date"))
        trials.append(dict(
            nct=nct, in_ssa=bool(ssa), sudan=sudan, pcd=parse_date(pcd["date"]), pcd_raw=pcd["date"],
            status=st["overallStatus"], sponsor=sp.get("name", ""), cls=cls, group=group,
            submitted=parse_date(st.get("resultsFirstSubmitDate")),
            posted=parse_date(st.get("resultsFirstPostDateStruct", {}).get("date")),
            has_results=bool(s.get("hasResults")), unposted=parse_date(unposted[0]) if unposted else None,
            us="United States" in countries, ssa_n=len(ssa), outside=any(c not in NAMES for c in countries),
            ssa_iso=ssa, phase="/".join(dm.get("phases", [])) or "NA", enrol=n,
            allocation=dm.get("designInfo", {}).get("allocation", "NA"), fda=fda,
            title=ps["identificationModule"].get("officialTitle") or ps["identificationModule"].get("briefTitle", ""),
            conditions=ps.get("conditionsModule", {}).get("conditions", []),
            interventions=[i.get("name", "") for i in ps.get("armsInterventionsModule", {}).get("interventions", [])],
            countries=sorted({c for c in countries if c}),
            officials=[o.get("name", "") for o in cl.get("overallOfficials", [])],
            refs=[(r.get("pmid"), r.get("type")) for r in ps.get("referencesModule", {}).get("references", [])],
        ))
    return man, trials, flow
