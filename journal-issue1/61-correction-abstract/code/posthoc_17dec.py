"""Post hoc descriptions added on 17 December 2026 after an AI review. Not in the protocol.
Saves counts only (no abstract or notice text) to results/posthoc_17dec.json.
  size of change   |new - old| / |old| from results/records.csv (signs were not kept)
  marks            current PubMed abstracts containing "[corrected]"
  notice statement notices of old-shown articles that say the article (paper, version) has been corrected"""
import csv, datetime, json, pathlib, re, statistics, sys

S = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(S / "src"))
import eutils as E  # frozen, read only

SAYS = re.compile(r"\b(?:article|paper|publication|manuscript|original version|PDF|HTML)s?\b[^.;]{0,60}?"
                  r"\b(?:has|have) (?:now |since |also |both )*been (?:now )?(?:corrected|updated|amended|fixed)\b", re.I)
num = lambda v: float(v.replace(",", "").rstrip("%"))

rows = list(csv.DictReader(open(S / "results" / "records.csv", encoding="utf-8")))
old = [r for r in rows if r["state"] == "old"]


def size(subset):
    rel = [abs(num(r["new"]) - num(r["old"])) / abs(num(r["old"])) for r in subset if num(r["old"]) != 0]
    return {"articles": len(subset), "with_nonzero_old": len(rel), "median_percent": 100 * statistics.median(rel),
            "under_5_percent": sum(x < 0.05 for x in rel), "at_least_20_percent": sum(x >= 0.20 for x in rel)}


abstracts = E.fetch_pubmed([r["article_pmid"] for r in rows])
assert len(abstracts) == len(rows) and all(a["abstract"] for a in abstracts.values())
marks = {s: sum("[corrected]" in abstracts[r["article_pmid"]]["abstract"].lower() for r in rows if r["state"] == s)
         for s in ("old", "new")}
want = {r["notice_pmcid"] for r in old}
says = {}
for pmcid, art in E.fetch_pmc(sorted(want, key=int), batch=20):
    if pmcid in want:
        says[pmcid] = bool(SAYS.search(" ".join(" ".join(art.itertext()).split())))
assert set(says) == want
out = {"run_date": datetime.date.today().isoformat(), "size_old_shown": size(old), "size_all": size(rows),
       "corrected_mark": marks, "old_shown_notices_saying_corrected": [sum(says.values()), len(says)]}
(S / "results" / "posthoc_17dec.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out, indent=1))
