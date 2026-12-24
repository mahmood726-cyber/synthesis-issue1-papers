"""Post hoc analyses added after review on 17 December 2026 (labelled post hoc in the article).
Usage: python posthoc.py RESULTDIR
The split of code A (results/code_A_subtype.csv) was made by hand by an AI from the two readers' notes.
"""
import collections
import csv
import datetime
import json
import statistics
import sys
import urllib.parse
import urllib.request

WINDOW = ("AREA[DesignAllocation]RANDOMIZED AND AREA[DesignMasking]NONE AND "
          "AREA[PrimaryCompletionDate]RANGE[2018-01-01,2025-12-31]")


def count(query):
    url = "https://clinicaltrials.gov/api/v2/studies?" + urllib.parse.urlencode(
        {"filter.advanced": query, "aggFilters": "results:with", "countTotal": "true", "pageSize": 1, "fields": "NCTId"})
    with urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "research-client"}), timeout=60) as r:
        return json.load(r)["totalCount"]


def main(resultdir):
    def rows(name):
        with open(resultdir + "/" + name, encoding="utf-8-sig") as f:
            return list(csv.DictReader(f))
    trials = rows("open_trials.csv")
    flagged = [r for r in trials if r["after"] == "True"]
    gaps = sorted(int(r["gap_days"]) for r in flagged)
    q = statistics.quantiles(gaps, n=4, method="inclusive")
    out = {"delay_days": {"median": q[1], "q1": q[0], "q3": q[2], "within_30": sum(g <= 30 for g in gaps), "n": len(gaps)}}
    strata = collections.defaultdict(lambda: [0, 0])
    for r in trials:
        key = "%s|%s" % ("industry" if r["sponsor_class"] == "INDUSTRY" else "OTHER" if r["sponsor_class"] == "OTHER" else "rest",
                         "stand-alone" if r["standalone_only"] == "True" else "combined")
        strata[key][0] += r["after"] == "True"
        strata[key][1] += 1
    out["sponsor_by_form"] = {k: {"k": a, "n": b} for k, (a, b) in sorted(strata.items())}
    sub = collections.Counter(r["subtype"] for r in rows("code_A_subtype.csv"))
    out["code_A_subtype"] = dict(sub)
    reading = json.load(open(resultdir + "/reading.json", encoding="utf-8"))
    a = reading["both"]["A"]
    p = len(flagged) / len(trials)
    out["no_documented_sap_date_by_pcd"] = {"p": p * (1 - a["p"]), "lo": p * (1 - a["hi"]), "hi": p * (1 - a["lo"])}
    s = sub["stated_earlier_version"]
    n = a["n"]
    z = 1.959963984540054
    c = (s / n + z * z / (2 * n)) / (1 + z * z / n)
    h = z * ((s / n * (1 - s / n) + z * z / (4 * n)) / n) ** 0.5 / (1 + z * z / n)
    out["no_sap_date_stated_versions_only"] = {"p": p * (1 - s / n), "lo": p * (1 - c - h), "hi": p * (1 - c + h)}
    p1, p2 = ({r["nct"]: r for r in rows("reading_pass%d.csv" % i)} for i in (1, 2))
    out["unsure"] = [sum(r["unsure"] == "yes" for r in x.values()) for x in (p1, p2)]
    return out


if __name__ == "__main__":
    result = main(sys.argv[1])
    result["api_counts"] = {"open_label_randomised_with_results_in_window": count(WINDOW),
                            "of_which_with_sap_flag": count(WINDOW + " AND AREA[LargeDocHasSAP]true")}
    with open(sys.argv[1] + "/posthoc.json", "w", encoding="utf-8") as f:
        json.dump(result, f, indent=1)
    print(json.dumps(result, indent=1))
