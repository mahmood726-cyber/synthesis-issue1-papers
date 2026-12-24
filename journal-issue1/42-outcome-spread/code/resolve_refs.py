"""Resolve every DOI in manuscript.md against the Crossref registry (read-only GET requests) and compare the registered
first author, year and title with the reference as written.

  python code/resolve_refs.py     writes results/reference_check.json; exits 1 if any reference fails
"""
import json
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def norm(s):
    s = re.sub(r"<[^>]+>", "", s).lower().replace("\u00e9", "e").replace("\u00f3", "o")
    s = re.sub("[\u2010-\u2015-]", " ", s)
    return re.sub(r"[^a-z0-9 ]", "", s)


def fetch(doi):
    url = "https://api.crossref.org/works/" + urllib.parse.quote(doi)
    last = None
    for i in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "reference-check/1.0"})
            return json.loads(urllib.request.urlopen(req, timeout=60).read())["message"], None
        except urllib.error.HTTPError as e:
            if e.code == 404:
                return None, "DOI not registered (404)"
            last = f"HTTP {e.code}"
        except (OSError, ValueError) as e:
            last = str(e)
        time.sleep(3 * (i + 1))
    return None, last


def main():
    text = (ROOT / "manuscript.md").read_text(encoding="utf-8")
    refs = text.split("## References")[1].strip().splitlines()
    out = []
    for line in refs:
        m = re.match(r"(\d+)\. (.*?) doi:(\S+)$", line.strip())
        if not m:
            out.append({"line": line, "status": "NO DOI FOUND"})
            continue
        num, body, doi = int(m[1]), m[2], m[3]
        msg, err = fetch(doi)
        row = {"ref": num, "doi": doi, "status": "FAIL", "problems": []}
        if msg is None:
            row["problems"].append(err)
        else:
            title = norm((msg.get("title") or [""])[0])
            years = {(msg.get(k, {}).get("date-parts") or [[None]])[0][0] for k in ("issued", "published-print", "published-online")}
            years.discard(None)
            year = min(years, key=lambda y: abs(y - int(re.search(r"\b(19|20)\d\d\b", body)[0]))) if years else None
            fam = norm((msg.get("author") or [{}])[0].get("family", ""))
            row.update(registered_title=(msg.get("title") or [""])[0], registered_year=year,
                       registered_first_author=(msg.get("author") or [{}])[0].get("family"))
            first = norm(body.split(" ")[0])
            if fam and first not in fam and fam not in norm(body.split(",")[0]):
                row["problems"].append("first author differs")
            words = [w for w in title.split() if len(w) > 3][:6]
            if not all(w in norm(body) for w in words):
                row["problems"].append("title words not all in reference")
            yr = re.search(r"\b(19|20)\d\d\b", body)
            if year and yr and abs(int(yr[0]) - year) > 1:
                row["problems"].append(f"year differs ({yr[0]} vs {year})")
            if not row["problems"]:
                row["status"] = "RESOLVED, details agree"
        out.append(row)
        print(row["status"], doi, row["problems"], flush=True)
        time.sleep(0.5)
    n_ok = sum(r["status"].startswith("RESOLVED") for r in out)
    summary = {"checked_on": time.strftime("%Y-%m-%d"), "references": len(out), "resolved_and_agree": n_ok, "rows": out}
    (ROOT / "results" / "reference_check.json").write_text(json.dumps(summary, indent=1, ensure_ascii=False), encoding="utf-8")
    print(n_ok, "of", len(out))
    sys.exit(0 if n_ok == len(out) else 1)


if __name__ == "__main__":
    main()
