"""Recompute the reported counts and intervals from the saved files, without importing src/.
Journal identifiers are not in records.csv, so they are fetched once (NLM IDs only) and saved."""
import collections, csv, datetime, json, math, pathlib, random, time, urllib.parse, urllib.request
import xml.etree.ElementTree as ET

S = pathlib.Path(__file__).resolve().parent.parent
R = S / "results"
rows = list(csv.DictReader(open(R / "records.csv", encoding="utf-8")))
main = json.loads((R / "primary.json").read_text())
jfile = R / "article_journals.csv"
if not jfile.exists():
    ids = ",".join(r["article_pmid"] for r in rows)
    data = urllib.parse.urlencode({"db": "pubmed", "id": ids, "retmode": "xml", "tool": "correction-abstract-study"}).encode()
    time.sleep(1)
    with urllib.request.urlopen("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi", data=data, timeout=120) as h:
        root = ET.fromstring(h.read())
    with open(jfile, "w", newline="") as f:
        w = csv.writer(f); w.writerow(["article_pmid", "nlm_journal_id"])
        for a in root.findall("PubmedArticle"):
            w.writerow([a.findtext("MedlineCitation/PMID"), a.findtext("MedlineCitation/MedlineJournalInfo/NlmUniqueID")])
journal = {r["article_pmid"]: r["nlm_journal_id"] for r in csv.DictReader(open(jfile))}


def wilson(k, n):
    z = 1.959963984540054; p = k / n; d = 1 + z * z / n
    m = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [m - h, m + h]


k, n = sum(r["state"] == "old" for r in rows), len(rows)
cl = collections.defaultdict(list)
for r in rows:
    cl[journal[r["article_pmid"]]].append(r["state"] == "old")
groups = [(sum(cl[j]), len(cl[j])) for j in sorted(cl)]
rng = random.Random(61)
est = sorted(sum(g[0] for g in d) / sum(g[1] for g in d) for d in (rng.choices(groups, k=len(groups)) for _ in range(5000)))
ci = [est[125], est[4874]]
frame = set((S / "data" / "main_frame_pmcids.txt").read_text().split())
used = set()
for f in ("pilot_pmcids.txt", "validation_pmcids.txt", "fullframe_pmcids.txt"):
    used |= set((S / "pilot" / f).read_text().split())
big = max(cl, key=lambda j: len(cl[j]))
rest = [v for j, g in cl.items() if j != big for v in g]
gap = sorted((datetime.date.fromisoformat(main["access_date"]) - datetime.date.fromisoformat(r["notice_date"])).days / 365.25 for r in rows)
out = {"n": n, "k_old": k, "k_new": n - k, "proportion_old": k / n, "ci_wilson": wilson(k, n), "ci_journal_bootstrap": ci,
       "journals": len(cl), "frame": len(frame), "frame_excluded_as_development": len(frame & used),
       "frame_screened": len(frame - used), "development_ids_listed": len(used),
       "notices_with_pair_and_pmid": main["flow"]["fetched"] - sum(main["flow"].get(x, 0) for x in
           ("not_a_correction", "too_recent_or_undated", "no_old_new_number_pair", "no_notice_pmid")),
       "posthoc_largest_journal_articles": len(cl[big]), "posthoc_without_largest_journal": [sum(rest), len(rest)],
       "posthoc_median_years_notice_to_access": gap[len(gap) // 2],
       "posthoc_notice_before_2022": [sum(r["state"] == "old" for r in rows if r["notice_date"] < "2022"),
                                     sum(r["notice_date"] < "2022" for r in rows)]}
out["matches_primary_json"] = {"k": k == main["k_old"], "n": n == main["n"],
                              "wilson": all(abs(a - b) < 1e-9 for a, b in zip(out["ci_wilson"], main["ci_wilson"])),
                              "bootstrap": all(abs(a - b) < 1e-9 for a, b in zip(ci, main["ci_journal_bootstrap"]))}
(R / "recomputed.json").write_text(json.dumps(out, indent=1))
print(json.dumps(out, indent=1))
