"""Post hoc prior-work search (PROTOCOL_POSTHOC.md, P6). Queries PubMed (esearch) and Europe PMC (journal articles and
preprints incl. medRxiv). Prints hit counts and the top titles for reading; writes results/prior_work_search.json."""
import sys
import datetime, json, pathlib, time, urllib.parse, urllib.request

ROOT = pathlib.Path(__file__).resolve().parents[1]
# (label, PubMed query, Europe PMC query)
QUERIES = [
    ("baseline p-values and integrity",
     '"baseline"[tiab] AND "p-values"[tiab] AND (randomised[tiab] OR randomized[tiab]) AND (integrity[tiab] OR fabrication[tiab] OR "non-random"[tiab])',
     'TITLE_ABS:"baseline" AND TITLE_ABS:"p-values" AND (TITLE_ABS:"randomised" OR TITLE_ABS:"randomized") AND (TITLE_ABS:"integrity" OR TITLE_ABS:"fabrication" OR TITLE_ABS:"non-random")'),
    ("registry baseline imbalance",
     '"ClinicalTrials.gov"[tiab] AND baseline[tiab] AND (imbalance[tiab] OR imbalances[tiab]) AND (randomised[tiab] OR randomized[tiab])',
     'TITLE_ABS:"ClinicalTrials.gov" AND TITLE_ABS:"baseline" AND (TITLE_ABS:"imbalance" OR TITLE_ABS:"imbalances") AND (TITLE_ABS:"randomised" OR TITLE_ABS:"randomized")'),
    ("sex or gender balance between arms",
     '(sex[tiab] OR gender[tiab]) AND (imbalance[tiab] OR "balance between"[tiab]) AND (arms[tiab] OR groups[tiab]) AND (randomised[tiab] OR randomized[tiab]) AND (baseline[tiab] AND (integrity[tiab] OR registry[tiab] OR "ClinicalTrials.gov"[tiab]))',
     'TITLE_ABS:"baseline" AND (TITLE_ABS:"sex" OR TITLE_ABS:"gender") AND (TITLE_ABS:"imbalance" OR TITLE_ABS:"balance between") AND (TITLE_ABS:"randomised" OR TITLE_ABS:"randomized") AND (TITLE_ABS:"integrity" OR TITLE_ABS:"registry" OR TITLE_ABS:"ClinicalTrials.gov")'),
    ("Carlisle non-random sampling",
     'Carlisle[au] AND (baseline[tiab] OR "non-random"[tiab]) AND (randomised[tiab] OR randomized[tiab])',
     'AUTH:"Carlisle JB" AND (TITLE_ABS:"baseline" OR TITLE_ABS:"non-random")'),
]


def get(url):
    for i in range(5):
        try:
            with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-client"}), timeout=60) as r:
                return json.load(r)
        except Exception:
            time.sleep(3 * (i + 1))
    raise SystemExit("failed: " + url)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    out = {"date": datetime.date.today().isoformat(), "searches": []}
    for label, qp, qe in QUERIES:
        pm = get("https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&retmax=0&term=" + urllib.parse.quote(qp))
        epmc = get("https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&pageSize=10&resultType=lite&query=" + urllib.parse.quote(qe))
        ppr = get("https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&pageSize=10&resultType=lite&query=" + urllib.parse.quote("(" + qe + ") AND SRC:PPR"))
        rec = {"label": label, "pubmed_query": qp, "europepmc_query": qe, "pubmed_count": int(pm["esearchresult"]["count"]), "europepmc_count": epmc["hitCount"],
               "europepmc_preprint_count": ppr["hitCount"],
               "top_titles": [(r.get("pubYear"), r.get("title"), r.get("pmid") or r.get("doi")) for r in epmc["resultList"]["result"]],
               "top_preprint_titles": [(r.get("pubYear"), r.get("title"), r.get("doi")) for r in ppr["resultList"]["result"]]}
        out["searches"].append(rec)
        time.sleep(1)
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results" / "prior_work_search.json").write_text(json.dumps(out, indent=1, ensure_ascii=False), encoding="utf-8")
    for s in out["searches"]:
        print(s["pubmed_count"], s["europepmc_count"], s["europepmc_preprint_count"])
        for t in s["top_titles"] + s["top_preprint_titles"]:
            print("  ", t)


if __name__ == "__main__":
    main()
