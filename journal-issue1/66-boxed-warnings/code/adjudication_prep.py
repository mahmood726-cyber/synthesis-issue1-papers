"""Prepare the adjudication material for 'generic lacks' (A) and 'generic adds' (B) groups.
Writes adjudication/material.json (contains label text; NOT for release) from results/main.json.
Usage: python adjudication_prep.py results/main.json adjudication/material.json
"""
import gzip, json, re, sys, io, time
import urllib.request
import xml.etree.ElementTree as ET
import boxlib as B
from load import load
import splxml as X

res = json.load(open(sys.argv[1], encoding="utf-8"))
groups, index, as_of = load("../data", ("main",))
rows = [r for r in res["rows"] if r["result"] in ("generic lacks", "generic adds")]
want = set()
for r in rows:
    want |= set(r["ref"]) | set(r["discordant"])
lab = {}
for x in B.read_jsonl("../data/labels.jsonl.gz"):
    if x["set_id"] in want:
        o = lab.get(x["set_id"])
        if o is None or int(x["version"]) > int(o["version"]):
            lab[x["set_id"]] = x

def plain(blob):
    root = ET.fromstring(blob)
    return " ".join(" ".join(root.itertext()).split())

out = []
for i, r in enumerate(sorted(rows, key=lambda r: (r["result"], r["group"])), 1):
    code = ("A" if r["result"] == "generic lacks" else "B") + f"{i:02d}"
    item = {"code": code, "result": r["result"], "ref_days_stable": r.get("ref_days_stable"), "labels": []}
    item["ref_openfda_box"] = " ".join(" ".join(lab[s]["boxed_warning"]) for s in r["ref"] if s in lab)[:1500]
    for s in r["discordant"]:
        x = lab.get(s, {})
        t = plain(X.current_xml(s))
        item["labels"].append({"set_id": s, "effective": x.get("effective_time"), "version": x.get("version"),
                               "openfda_box": " ".join(x.get("boxed_warning", []))[:1200],
                               "n_chars": len(t),
                               "head": t[:300],
                               "has_boxed_word": bool(re.search(r"boxed warning", t, re.I)),
                               "warning_hits": [m.group(0) for m in re.finditer(r".{80}\bWARNING\b.{120}", t)][:3]})
    out.append(item)
json.dump(out, open(sys.argv[2], "w", encoding="utf-8"), indent=1)
print(len(out), "groups", sum(len(o["labels"]) for o in out), "labels")
