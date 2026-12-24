"""Post hoc, exploratory: output volume of both methods, and values not found in the abstract."""
import json, sys
sys.path[:0] = ["code"]; sys.dont_write_bytecode = True
from lib import traceable
T = json.load(open("data/reference.json", encoding="utf-8"))
R = {r["pmid"]: r for r in json.load(open("data/records.json", encoding="utf-8"))}
O = json.load(open("results/outputs.json", encoding="utf-8"))
P = sorted({t["pmid"] for t in T})
print("abstracts", len(P), "extractor values with interval", sum(None not in (e["est"], e["lo"], e["hi"]) for p in P for e in O[p]["extractor"]),
      "baseline values", sum(len(O[p]["baseline"]) for p in P))
ref = {}
for t in T:
    ref.setdefault(t["pmid"], []).append(tuple(map(float, t["printed"])))
for m in ("extractor", "baseline"):
    n = k = 0
    for p in P:
        for e in O[p][m]:
            if None in (e["est"], e["lo"], e["hi"]): continue
            n += 1; k += (float(e["est"]), float(e["lo"]), float(e["hi"])) in ref[p]
    print(m, "share of returned values that are a registry-confirmed triplet:", k, "/", n, round(k / n, 3))
bad = [(p, e) for p in P for e in O[p]["extractor"] if None not in (e["est"], e["lo"], e["hi"]) and not traceable(e, R[p]["text"])]
for p, e in bad:
    print(p, e["type"], e["est"], e["lo"], e["hi"], "|", (e["source"] or "")[:110])
