"""Counts, proportions and the frozen decision rule, from results/flags.csv."""
import csv, json, pathlib, random

ROOT = pathlib.Path(__file__).resolve().parent.parent
SIGNALS = ["link", "article_type", "title", "subject", "front_notice", "body_notice", "pi_or_meta"]


def verdict(p):
    return "unsafe for automated reuse" if p > 0.05 else "largely safe" if p < 0.01 else "intermediate"


def summarise(rows, arm):
    a = [r for r in rows if r["arm"] == arm]
    ok = [r for r in a if r["status"] == "ok"]
    n = len(ok)
    out_of_scope = [r for r in a if arm == "B" and r["status"] in ("not_open_access", "not_in_cloud", "no_pmcid")]
    status = {}
    for r in a:
        status[r["status"]] = status.get(r["status"], 0) + 1
    res = dict(listed=len(a), analysed=n, status=status)
    if not n:
        return res
    none = sum(r["any"] == "False" for r in ok)
    lost = len(a) - n - len(out_of_scope)
    res.update(no_signal=none, p=none / n, verdict=verdict(none / n) if arm == "A" else "not applied",
               p_if_unretrieved_unmarked=(none + lost) / (n + lost),
               present={k: sum(r[k] == "True" for r in ok) for k in SIGNALS},
               no_text_pipeline_signal=sum(r["text_pipeline"] == "False" for r in ok),
               link_is_only_signal=sum(r["link"] == "True" and not any(r[k] == "True" for k in SIGNALS[1:]) for r in ok),
               json_not_retracted=sum(r["is_retracted_json"] != "True" for r in ok),
               txt_without_marker=sum(r["txt_marker"] == "False" for r in ok),
               second_disagrees=sum(r["second_agrees"] != "True" for r in ok))
    return res


def main():
    with open(ROOT / "results" / "flags.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    out = {arm: summarise(rows, arm) for arm in ("A", "B")}
    (ROOT / "results" / "summary.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    rng = random.Random(71)
    ok = sorted((r for r in rows if r["arm"] == "A" and r["status"] == "ok"), key=lambda r: int(r["pmid"]))
    no = [r for r in ok if r["any"] == "False"]
    yes = [r for r in ok if r["any"] == "True"]
    pick = rng.sample(no, min(20, len(no))) + rng.sample(yes, min(10, len(yes)))
    rng.shuffle(pick)
    with open(ROOT / "results" / "human_check.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["pmcid", "url", "web_page_shows_retraction(y/n)", "file_says_retracted(y/n)"])
        for r in pick:
            w.writerow([r["pmcid"], f"https://pmc.ncbi.nlm.nih.gov/articles/{r['pmcid']}/", "", ""])
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
