"""Post hoc sensitivity analysis (added 23 December 2026): trials either AI pass marked 'unsure'.
Usage: python code/sensitivity_unsure.py RESULTDIR   (writes sensitivity_unsure.json)"""
import csv, json, sys, io

def rows(d, name):
    with open(d + "/" + name, encoding="utf-8", newline="") as f:
        return {r["nct"]: r for r in csv.DictReader(f)}

def wilson(k, n):
    z = 1.959963984540054
    p = k / n
    c = (p + z * z / (2 * n)) / (1 + z * z / n)
    h = z * ((p * (1 - p) + z * z / (4 * n)) / n) ** 0.5 / (1 + z * z / n)
    return c - h, c + h

def main(d):
    p1, p2 = rows(d, "reading_pass1.csv"), rows(d, "reading_pass2.csv")
    res = json.load(open(d + "/results.json", encoding="utf-8"))
    ph = json.load(open(d + "/posthoc.json", encoding="utf-8"))
    ids = sorted(p1)
    assert len(ids) == 150 and set(ids) == set(p2)
    uns = [i for i in ids if p1[i]["unsure"] == "yes" or p2[i]["unsure"] == "yes"]
    agreed = {i: p1[i]["code"] for i in ids if p1[i]["code"] == p2[i]["code"]}
    a_all = [i for i in agreed if agreed[i] == "A"]
    a_sure = [i for i in a_all if i not in uns]
    # upper bound: every unsure trial counted as A
    a_up = set(a_all) | set(uns)
    k, n = res["open"]["primary"]["k"], res["open"]["primary"]["n"]
    out = {"trials_with_any_unsure_pass": len(uns), "agreed_A": len(a_all)}
    for name, a in (("unsure_treated_as_not_A", len(a_sure)), ("all_unsure_treated_as_A", len(a_up)), ("as_reported", len(a_all))):
        lo, hi = wilson(a, 150)
        out[name] = {"A": a, "share_A": a / 150, "implied_no_date": k / n * (1 - a / 150),
                     "lo": k / n * (1 - hi), "hi": k / n * (1 - lo)}
    return out

if __name__ == "__main__":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    d = sys.argv[1]
    out = main(d)
    with open(d + "/sensitivity_unsure.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))
