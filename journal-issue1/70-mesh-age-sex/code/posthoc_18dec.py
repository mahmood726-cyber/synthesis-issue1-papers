"""Post hoc analyses added 18 December 2026 after an independent panel review. Not pre-specified.
usage: python code/posthoc_18dec.py  -> results/posthoc_18dec.json
Does not write the human-check sheet. Abstracts are fetched into memory only and are not stored."""
import collections as C, json, re, time, urllib.parse
import analyze, fetch, lib

YEARS = analyze.YEARS
STATE = {
    "female": r"\bwom[ae]n\b|\bfemales?\b|\bgirls?\b|\bmothers?\b|pregnan|postpartum|maternal|menopaus|\bgestation|\blactat|\bparturient",
    "male": r"\bmen\b|\bman\b|\bmales?\b|\bboys?\b|\bfathers?\b|prostat",
    "child": r"child|pa?ediatric|infant|neonat|newborn|adolescen|toddler|preterm|\bboys?\b|\bgirls?\b|school|\byoung people|\bteen",
    "older": r"\bolder\b|elderly|geriatric|\bseniors?\b|\baged\b|\bage[sd]? (of )?(6[5-9]|[7-9]\d)|\b(6[5-9]|[7-9]\d) years|\b(6[5-9]|[7-9]\d) and (older|over)|nursing home|frail",
}


def stated(text, doms):
    return any(re.search(STATE[d], text, re.I) for d in doms)


def main():
    import json as j
    trials = j.load(open(analyze.path("data", "frame.json"), encoding="utf-8"))
    records = analyze.load("records_main.json.gz")
    base = analyze.load("baseline_main.json.gz")
    rows, _ = analyze.build(trials, records, base, "main")
    out = {}

    # A. trials with no primary completion date: apply no date rule to them (the second program's reading)
    t2 = {n: dict(t, completion=(t["completion"] or "1900-01")) for n, t in trials.items()}
    rows2, flow2 = analyze.build(t2, records, base, "main")
    prim = analyze.prop([r for r in rows2 if r["method"] == "Automated"])
    out["no_completion_date_rule_skipped"] = {
        "trials_without_completion_date_in_main": sum(t["completion"] is None for n, t in trials.items() if not lib.is_pilot(n)),
        "selected_reports": len(rows2), "primary": prim, "verdict": lib.verdict(prim["lower"], prim["upper"]),
        "coprimary": analyze.contrast(rows2, {"Automated"}, analyze.by_trial("year")),
        "added_trials": len({r["nct"] for r in rows2} - {r["nct"] for r in rows})}

    # B. method by publication period (all reports), to show how far method and time are tied
    per = {"2005-2018": lambda y: y <= "2018", "2019-2022": lambda y: "2019" <= y <= "2022", "2023-2026": lambda y: y >= "2023"}
    out["by_period_method"] = {p: {m: analyze.prop([r for r in rows if r["method"] == m and f(r["year"])])
                                   for m in ("Automated", "Curated", "Manual")} for p, f in per.items()}

    # C. do the flagged reports state the group in title or abstract? (crude keyword proxy; text kept in memory only)
    by = {r["pmid"]: r for r in rows}
    flagged = [r for r in rows if r["miss"]]
    texts = {}
    pm = [r["pmid"] for r in flagged]
    import xml.etree.ElementTree as ET
    for i in range(0, len(pm), 100):
        body = urllib.parse.urlencode({"db": "pubmed", "retmode": "xml", "id": ",".join(pm[i:i + 100])}).encode()
        for a in ET.fromstring(fetch.call(fetch.EF, body)).findall("PubmedArticle"):
            art = a.find("MedlineCitation/Article")
            texts[a.findtext("MedlineCitation/PMID")] = lib._text(art.find("ArticleTitle")) + " " + " ".join(
                lib._text(x) for x in art.findall("Abstract/AbstractText"))
        time.sleep(0.4)
    res = {}
    for m in ("Automated", "Curated", "Manual"):
        fl = [r for r in flagged if r["method"] == m]
        st = [r for r in fl if stated(texts.get(r["pmid"], ""), r["missing"])]
        n_all = sum(r["method"] == m for r in rows)
        res[m] = {"flagged": len(fl), "texts_found": sum(r["pmid"] in texts for r in fl), "group_stated_in_title_or_abstract": len(st),
                  "all_reports": n_all, "flagged_and_stated_per_all": lib.wilson(len(st), n_all)}
    out["flagged_reports_stating_group"] = res
    out["note"] = "keyword proxy on title and abstract; not a reading of the paper; no text stored"
    with open(analyze.path("results", "posthoc_18dec.json"), "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1, sort_keys=True, default=list)
    print(json.dumps(out, indent=1, sort_keys=True, default=list))


if __name__ == "__main__":
    main()
