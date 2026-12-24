"""Post hoc, exploratory: why are reference triplets missed? Changes no frozen file or result."""
import json, random, re, sys, collections
sys.path[:0] = ["code", "data/engine"]; sys.dont_write_bytecode = True
from lib import score_triplet, normalise
T = json.load(open("data/reference.json", encoding="utf-8"))
R = {r["pmid"]: r for r in json.load(open("data/records.json", encoding="utf-8"))}
O = json.load(open("results/outputs.json", encoding="utf-8"))
rows = [(t, score_triplet(t["class"], t["printed"], O[t["pmid"]]["extractor"])["outcome"]) for t in T]
res = json.load(open("results/results.json"))
for name in ("class", "specialty", "structured"):
    print(name, {k: (v["triplets"], round(v["recall"]["p"], 2), round(v["baseline_recall"]["p"], 2)) for k, v in res["strata"][name].items()})
def feat(t):
    w = R[t["pmid"]]["text"][max(0, t["start"] - 10):t["start"] + 90]
    return {"middle_dot": bool(re.search("\\d\u00b7\\d", w)), "unicode_dash_or_minus": bool(re.search("[\u2212\u2013\u2012]", w)),
            "percent_sign": "%" in w, "square_bracket": "[" in w, "word_to": bool(re.search(r"\sto\s", w))}
for k in feat(T[0]):
    for v in (True, False):
        s = [o for t, o in rows if feat(t)[k] is v]
        print(k, v, len(s), round(sum(o == "match" for o in s) / max(1, len(s)), 3))
print("abstracts with zero effects:", sum(not O[p]["extractor"] for p in {t["pmid"] for t in T}), "of", len({t["pmid"] for t in T}))
print("effects per abstract:", sorted(collections.Counter(len(O[p]["extractor"]) for p in {t["pmid"] for t in T}).items()))
for t, o in random.Random(5).sample([x for x in rows if x[1] == "not_returned"], 10):
    w = R[t["pmid"]]["text"][max(0, t["start"] - 90):t["start"] + 80]
    print("\n", t["pmid"], t["class"], t["printed"], "|", w, "\n   got:", [(e["type"], e["est"], e["lo"], e["hi"]) for e in O[t["pmid"]]["extractor"]], O[t["pmid"]]["specialty"])
