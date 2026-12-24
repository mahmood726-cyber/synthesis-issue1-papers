"""Post hoc: for each untraceable value, was the correct value also returned? And which pattern cut it?"""
import json, re, sys
sys.path[:0] = ["code", "data/engine"]; sys.dont_write_bytecode = True
from lib import traceable
import rct_extractor
R = {r["pmid"]: r for r in json.load(open("data/records.json", encoding="utf-8"))}
O = json.load(open("results/outputs.json", encoding="utf-8"))
P = sorted({t["pmid"] for t in json.load(open("data/reference.json", encoding="utf-8"))})
full = lambda e: None not in (e["est"], e["lo"], e["hi"])
bad = [(p, e) for p in P for e in O[p]["extractor"] if full(e) and not traceable(e, R[p]["text"])]
also = sum(any(full(x) and x is not e and (x["lo"], x["hi"]) == (e["lo"], e["hi"]) and traceable(x, R[p]["text"]) for x in O[p]["extractor"]) for p, e in bad)
print("untraceable", len(bad), "with the correct twin also returned", also)
