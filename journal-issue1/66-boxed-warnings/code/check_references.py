"""Resolve every reference of manuscript.md by program (writes results/reference_check.json).

DOI references: Crossref (journal articles) or DataCite (registrations, datasets); compares title start, first
author (Crossref only), volume (Crossref only) and year (within one). PMID references: NCBI E-utilities must
return the same DOI. 21 CFR references: the eCFR API must return the section and a phrase the text relies on.
No retry after 401/403; generic client name.
"""
import re
import sys
import unicodedata

import requests

from common import RESULTS, ROOT, write_json

H = {"User-Agent": "reference-check/1.0"}


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]", "", re.sub(r"<[^>]+>", "", s))


def get(url, **kw):
    r = requests.get(url, headers=H, timeout=90, **kw)
    if r.status_code in (401, 403):
        raise SystemExit(f"{r.status_code} from {url}: stop")
    return r


text = (ROOT / "manuscript.md").read_text(encoding="utf-8")
refs = re.findall(r"^(\d+)\. (.+)$", text.split("## References")[1], re.M)
out, bad = [], 0
CFR = {"201.57": ("201", "Certain contraindications or serious warnings, particularly those that may lead to death"),
       "314.94": ("314", "must be the same as the labeling approved for the reference listed drug")}
for n, ref in refs:
    rec = {"ref": int(n)}
    doi = re.search(r"doi:(\S+)\s*$", ref)
    cfr = re.search(r"21 CFR (\d+\.\d+)", ref)
    if cfr:
        part, phrase = CFR[cfr.group(1)]
        r = get("https://www.ecfr.gov/api/versioner/v1/full/2026-12-01/title-21.xml", params={"part": part, "section": cfr.group(1)})
        body = " ".join(re.sub(r"<[^>]+>", " ", r.text).split())
        rec.update(kind="eCFR", ok=r.status_code == 200 and phrase in body, status=r.status_code)
    elif doi:
        d = doi.group(1)
        r = get("https://api.crossref.org/works/" + d)
        rec.update(doi=d)
        if r.status_code == 200:
            m = r.json()["message"]
            year = int(m["issued"]["date-parts"][0][0])
            checks = {"title_start": norm(m["title"][0])[:30] in norm(ref),
                      "first_author": norm(m["author"][0]["family"]) in norm(ref.split(",")[0]),
                      "volume": f";{m['volume']}:" in ref or f";{m['volume']}" in ref if m.get("volume") else True,
                      "year_within_one": any(f"{year + k}" in ref for k in (-1, 0, 1))}
            rec.update(kind="Crossref", checks=checks, ok=all(checks.values()), title=m["title"][0], year=year)
        else:
            r = get("https://api.datacite.org/dois/" + d)
            if r.status_code == 200:
                a = r.json()["data"]["attributes"]
                checks = {"title_start": norm(a["titles"][0]["title"])[:30] in norm(ref),
                          "year_within_one": any(f"{int(a['publicationYear']) + k}" in ref for k in (-1, 0, 1))}
                rec.update(kind="DataCite", checks=checks, ok=all(checks.values()), title=a["titles"][0]["title"],
                           year=a["publicationYear"])
            else:
                rec.update(kind="none", ok=False, status=r.status_code)
        pm = re.search(r"PMID: (\d+)", ref)
        if pm:
            e = get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi",
                    params={"db": "pubmed", "term": f"{d}[doi]", "retmode": "json"}).json()["esearchresult"]["idlist"]
            rec["pmid_matches_doi"] = pm.group(1) in e
            rec["ok"] = rec["ok"] and rec["pmid_matches_doi"]
    else:
        rec.update(kind="unresolvable", ok=False)
    bad += not rec["ok"]
    out.append(rec)
write_json(RESULTS / "reference_check.json", out)
print(len(out), "references,", bad, "to inspect")
for o in out:
    if not o["ok"]:
        print(o)
sys.exit(1 if bad else 0)
