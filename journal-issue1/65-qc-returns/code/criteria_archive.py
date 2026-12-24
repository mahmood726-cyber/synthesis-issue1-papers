"""Added at independent review (post hoc). Did the published results QC review criteria document change across the study
years? Reads the Internet Archive's capture index for NLM's PDF and checks the date printed on one capture per year.
usage: python criteria_archive.py   (needs network and pypdf)"""
import hashlib
import http.client
import io
import json
import pathlib
import re
import time
import urllib.request

import pypdf

PDF = "prsinfo.clinicaltrials.gov/ResultsDetailedReviewItems.pdf"
ROOT = pathlib.Path(__file__).resolve().parent.parent


def get(url):
    for attempt in range(4):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "registry-study/0.1"}), timeout=120) as r:
                return r.read()
        except http.client.IncompleteRead as e:
            if attempt == 3:
                return e.partial  # the archive holds a cut-off copy
            time.sleep(5)
        except Exception:
            if attempt == 3:
                raise
            time.sleep(10 * (attempt + 1))


index = get("http://web.archive.org/cdx/search/cdx?url=%s&output=json&fl=timestamp,statuscode,digest&from=2019" % PDF)
captures = [c for c in json.loads(index)[1:] if c[1] in ("200", "-")]  # "-" = unchanged repeat capture
main = max({c[2] for c in captures}, key=[c[2] for c in captures].count)
same = [c[0] for c in captures if c[2] == main]
checked = {}
for year in sorted({t[:4] for t in same}):
    ts = next(c[0] for c in captures if c[2] == main and c[0].startswith(year) and c[1] == "200") \
        if any(c[2] == main and c[0].startswith(year) and c[1] == "200" for c in captures) else None
    if ts:
        data = get("http://web.archive.org/web/%sid_/https://%s" % (ts, PDF))
        text = pypdf.PdfReader(io.BytesIO(data)).pages[0].extract_text()
        checked[ts] = {"sha256": hashlib.sha256(data).hexdigest(),
                       "printed_date": re.search(r"\d{1,2} [A-Z][a-z]+ 20\d\d", text).group(0)}
        time.sleep(3)
partial = {}
full = get("http://web.archive.org/web/%sid_/https://%s" % (min(same), PDF))
for t, _, d in [c for c in captures if c[2] != main]:
    data = get("http://web.archive.org/web/%sid_/https://%s" % (t, PDF))
    partial[t] = {"bytes": len(data), "full_bytes": len(full), "is_truncated_copy": full.startswith(data)}
out = {"url": PDF, "captures_total": len(captures), "captures_same_digest": len(same), "first": min(same), "last": max(same),
       "other_digests": [c for c in captures if c[2] != main], "checked": checked, "other_digest_check": partial}
with open(ROOT / "results" / "criteria_archive.json", "w", encoding="utf-8") as f:
    json.dump(out, f, indent=1)
print(json.dumps(out, indent=1))
