"""Post hoc descriptions added after the main outcome was seen (17 December 2026). Not pre-specified.
usage: python code/posthoc_17dec.py   -> results/posthoc_17dec.json"""
import collections as C, json, random
import analyze, lib

SEX = {"Female", "Male"}


def main():
    with open(analyze.path("data", "frame.json"), encoding="utf-8") as f:
        trials = json.load(f)
    records = analyze.load("records_main.json.gz")
    rows, _ = analyze.build(trials, records, analyze.load("baseline_main.json.gz"), "main")
    by_pmid = {r["pmid"]: r for r in records}
    out = {}

    # why a trial has no selected report: first exclusion reason of each of its records
    selected = {r["nct"] for r in rows}
    baseline = analyze.load("baseline_main.json.gz")
    reasons = C.Counter()
    for nct, t in trials.items():
        if lib.is_pilot(nct) or nct in selected:
            continue
        if all(lib.baseline_contradicts(baseline.get(nct, []), d) for d in t["domains"]):
            continue
        for p in t["pmids"]:
            rec = by_pmid.get(p)
            reasons["not_returned" if rec is None else lib.eligible_report(rec, nct, t["completion"])] += 1
    out["records_of_trials_without_report"] = dict(reasons)

    # what the records lacking a tag carry instead
    detail = {}
    for m in ("Automated", "Manual", "Curated"):
        for d in ("female", "male", "child", "older"):
            miss = [r for r in rows if r["method"] == m and d in r["missing"]]
            mesh = [set(by_pmid[r["pmid"]]["mesh"]) for r in miss]
            x = {"lacking": len(miss), "no_Humans": sum("Humans" not in s for s in mesh),
                 "no_age_or_sex_tag": sum(not (s & (SEX | lib.CHILD_TAGS | {"Adult", "Young Adult", "Middle Aged", "Aged", "Aged, 80 and over"})) for s in mesh)}
            if d in SEX_DOMAINS:
                other = "Female" if d == "male" else "Male"
                x["opposite_sex_tag_only"] = sum(other in s for s in mesh)
            if d == "older":
                x["has_Middle_Aged_or_Adult"] = sum(bool(s & {"Middle Aged", "Adult"}) for s in mesh)
            if d == "child":
                x["has_an_adult_tag"] = sum(bool(s & {"Adult", "Young Adult", "Middle Aged", "Aged"}) for s in mesh)
            detail[m + "|" + d] = x
    out["lacking_detail"] = detail

    # per report (a report in two groups counted once) and description of the reports by method
    ages = lib.CHILD_TAGS | {"Adult", "Young Adult", "Middle Aged", "Aged", "Aged, 80 and over"}
    per = {}
    for m in ("Automated", "Manual", "Curated"):
        all_m = [r for r in rows if r["method"] == m]
        miss = [r for r in all_m if r["miss"]]
        per[m] = {"reports": len(all_m), "lacking": len(miss),
                  "lacking_with_no_age_or_sex_tag": sum(not (set(by_pmid[r["pmid"]]["mesh"]) & (SEX | ages)) for r in miss),
                  "female": sum("female" in r["domains"] for r in all_m), "male": sum("male" in r["domains"] for r in all_m),
                  "child": sum("child" in r["domains"] for r in all_m), "older": sum("older" in r["domains"] for r in all_m),
                  "posted_baseline": sum(r["confirmed"] for r in all_m), "single_linked_paper": sum(r["links"] == 1 for r in all_m),
                  "year_first": min(r["year"] for r in all_m), "year_last": max(r["year"] for r in all_m),
                  "published_2019_2022": sum(r["year"] in analyze.YEARS for r in all_m),
                  "journals": len({r["journal"] for r in all_m})}
    out["by_method_description"] = per

    # crude counts in the window of the co-primary contrast, and automated by year
    out["crude_2019_2022"] = {m: analyze.prop([r for r in rows if r["method"] == m and r["year"] in analyze.YEARS])
                              for m in ("Automated", "Manual", "Curated")}
    out["automated_by_year"] = {y: analyze.prop([r for r in rows if r["method"] == "Automated" and r["year"] == y])
                                for y in sorted({r["year"] for r in rows if r["method"] == "Automated"})}

    # primary interval allowing for clustering by journal (percentile bootstrap)
    groups = C.defaultdict(lambda: [0, 0])
    for r in rows:
        if r["method"] == "Automated":
            g = groups[r["journal"]]
            g[0] += r["miss"]
            g[1] += 1
    cl = [groups[k] for k in sorted(groups, key=str)]
    rng = random.Random(analyze.SEED)
    boot = []
    for _ in range(4000):
        s = rng.choices(cl, k=len(cl))
        boot.append(sum(a for a, _ in s) / sum(b for _, b in s))
    boot.sort()
    out["primary_journal_bootstrap"] = {"journals": len(cl), "lower": boot[99], "upper": boot[3899], "replicates": 4000}
    with open(analyze.path("results", "posthoc_17dec.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, sort_keys=True)
    print(json.dumps(out, sort_keys=True))


SEX_DOMAINS = {"female", "male"}
if __name__ == "__main__":
    main()
