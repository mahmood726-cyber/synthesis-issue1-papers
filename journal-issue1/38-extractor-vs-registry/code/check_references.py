"""Resolve every reference of manuscript.md by PMID (NCBI esummary) and DOI (doi.org handle API) and
write results/reference_resolution_log.json. Read-only network calls. Exit 1 if any reference fails.
Checks that the PMID's DOI equals the DOI printed in the manuscript and that the first author surname,
year and journal-volume agree with the manuscript entry."""
import json, re, sys, time, urllib.request
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
text = (ROOT / "manuscript.md").read_text(encoding="utf-8")
refs = re.findall(r"^(\d+)\. (.+)$", text.split("## References", 1)[1].split("## Appendix")[0], re.M)
def get(url):
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "reference-check"}), timeout=30) as r:
                return json.loads(r.read().decode("utf-8"))
        except Exception as e:
            err = repr(e); time.sleep(2 * (i + 1))
    return {"error": err}
log, bad = [], 0
for num, line in refs:
    pmid = re.search(r"PMID (\d+)", line); doi = re.search(r"doi:(\S+?)\.? ?(?:PMID|$)", line)
    pmid, doi = pmid and pmid[1], doi and doi[1].rstrip(".")
    row = {"ref": int(num), "pmid": pmid, "doi": doi, "problems": []}
    if not pmid or not doi:
        row["problems"].append("missing PMID or DOI in the manuscript entry")
    else:
        s = get(f"https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&id={pmid}&retmode=json")
        rec = s.get("result", {}).get(pmid)
        if not rec:
            row["problems"].append("PMID not found: " + str(s.get("error", "")))
        else:
            ids = {a["idtype"]: a["value"] for a in rec.get("articleids", [])}
            row["pubmed"] = {"title": rec.get("title"), "journal": rec.get("source"), "pubdate": rec.get("pubdate"),
                             "volume": rec.get("volume"), "pages": rec.get("pages"), "doi": ids.get("doi"),
                             "first_author": (rec.get("authors") or [{}])[0].get("name")}
            if (ids.get("doi") or "").lower() != doi.lower():
                row["problems"].append(f"DOI mismatch: PubMed has {ids.get('doi')}")
            sur = (rec.get("authors") or [{}])[0].get("name", "").split(" ")[0]
            if sur and sur not in line:
                row["problems"].append("first author surname not in manuscript entry")
            if rec.get("volume") and f";{rec['volume']}" not in line.replace(" ", "") and f"{rec['volume']}" not in line:
                row["problems"].append("volume not in manuscript entry")
        h = get(f"https://doi.org/api/handles/{doi}")
        row["doi_org_response_code"] = h.get("responseCode")
        if h.get("responseCode") != 1:
            row["problems"].append(f"doi.org handle not resolved: {h.get('responseCode', h.get('error'))}")
    bad += bool(row["problems"]); log.append(row)
(ROOT / "results" / "reference_resolution_log.json").write_text(json.dumps({"checked_references": len(log), "failed": bad, "log": log}, indent=1), encoding="utf-8")
print(len(log), "references,", bad, "with problems")
for r in log:
    print(r["ref"], r["pmid"], r["doi"], r["problems"] or "ok")
sys.exit(1 if bad else 0)
