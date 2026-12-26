"""Fix the population (identifiers only; no article file is read).
Arm A: PubMed "Retracted Publication" in the PMC open-access subset.
Arm B: Retraction Watch retractions with a PMID that PubMed does NOT tag, with a PMCID
       (open-access status is checked at run time). Pilot PMIDs are removed."""
import csv, datetime, io, json, pathlib, urllib.parse
from common import EUTILS, RW_CSV, fetch, pilot_set

ROOT = pathlib.Path(__file__).resolve().parent.parent
TAGGED = '"Retracted Publication"[pt]'
OA = TAGGED + ' AND pubmed pmc open access[filter]'


def esearch(term, lo, hi):
    q = dict(db="pubmed", term=term, retmax=9999, retmode="json", datetype="pdat",
             mindate=lo.strftime("%Y/%m/%d"), maxdate=hi.strftime("%Y/%m/%d"))
    j = json.loads(fetch(EUTILS + "esearch.fcgi", urllib.parse.urlencode(q).encode()))["esearchresult"]
    if int(j["count"]) <= 9999:
        return set(j["idlist"])
    if lo >= hi:
        raise SystemExit("more than 9999 records on one day")
    mid = lo + (hi - lo) // 2
    return esearch(term, lo, mid) | esearch(term, mid + datetime.timedelta(days=1), hi)


def pmcids(pmids):
    out, ids = {}, sorted(pmids, key=int)
    for i in range(0, len(ids), 300):
        q = dict(db="pubmed", id=",".join(ids[i:i + 300]), retmode="json")
        res = json.loads(fetch(EUTILS + "esummary.fcgi", urllib.parse.urlencode(q).encode()))["result"]
        for p in ids[i:i + 300]:
            for a in res.get(p, {}).get("articleids", []):
                if a["idtype"] == "pmc":
                    out[p] = a["value"]
    return out


def main():
    lo, hi = datetime.date(1800, 1, 1), datetime.date(2027, 12, 31)
    tagged, oa = esearch(TAGGED, lo, hi), esearch(OA, lo, hi)
    pilot = pilot_set(oa)
    # Retraction Watch: keep PMID only; names and other columns are never written.
    rows = csv.DictReader(io.StringIO(fetch(RW_CSV).decode("utf-8", "replace")))
    rw = {r["OriginalPaperPubMedID"].strip() for r in rows if r["RetractionNature"].strip() == "Retraction"}
    rw = {p for p in rw if p.isdigit() and int(p) > 0}
    rw_only = rw - tagged - pilot
    a_map, b_map = pmcids(oa - pilot), pmcids(rw_only)
    out = ROOT / "data" / "sample.csv"
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["arm", "pmid", "pmcid"])
        for arm, ids, m in (("A", oa - pilot, a_map), ("B", rw_only, b_map)):
            for p in sorted(ids, key=int):
                if arm == "A" or p in m:
                    w.writerow([arm, p, m.get(p, "")])
    counts = dict(date=str(datetime.date.today()), pubmed_tagged=len(tagged), tagged_in_pmc_oa=len(oa),
                  pilot_removed=len(pilot), armA=len(oa - pilot), armA_without_pmcid=len(oa - pilot) - len(a_map),
                  rw_retraction_pmids=len(rw), rw_not_tagged=len(rw_only), armB_with_pmcid=len(b_map))
    (ROOT / "data" / "sample_counts.json").write_text(json.dumps(counts, indent=1), encoding="utf-8")
    print(counts)


if __name__ == "__main__":
    main()
