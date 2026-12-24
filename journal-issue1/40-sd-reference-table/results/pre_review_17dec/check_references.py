"""Resolve every reference DOI at Crossref and compare title, year, volume and first author."""
import re
import sys
import unicodedata

import requests

from common import RESULTS, ROOT


def norm(s):
    s = unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
    return re.sub(r"[^a-z0-9]", "", re.sub(r"<[^>]+>", "", s))


refs = re.findall(r"^\d+\. (.+?) doi:(\S+)\s*$", (ROOT / "manuscript.md").read_text(encoding="utf-8"), re.M)
out, bad = [], 0
for text, doi in refs:
    r = requests.get("https://api.crossref.org/works/" + doi, timeout=60,
                     headers={"User-Agent": "reference-check/1.0"})
    if r.status_code != 200:
        out.append({"doi": doi, "ok": False, "status": r.status_code})
        bad += 1
        continue
    m = r.json()["message"]
    title = norm(m["title"][0])
    year = str(m["issued"]["date-parts"][0][0])
    checks = {"title_start": title[:30] in norm(text),
              "first_author": norm(m["author"][0]["family"]) in norm(text.split(",")[0]),
              "volume": (m.get("volume") or "") + (":") in text + ":" if m.get("volume") else True,
              "year_within_one": any(str(int(year) + d) in text for d in (-1, 0, 1))}
    ok = all(checks.values())
    bad += not ok
    out.append({"doi": doi, "ok": ok, "checks": checks, "crossref_title": m["title"][0],
                "crossref_year": year, "crossref_volume": m.get("volume")})
(RESULTS / "reference_check.json").write_text(__import__("json").dumps(out, indent=1), encoding="utf-8")
print(len(out), "references,", bad, "to inspect")
for o in out:
    if not o["ok"]:
        print(o)
sys.exit(1 if bad else 0)
