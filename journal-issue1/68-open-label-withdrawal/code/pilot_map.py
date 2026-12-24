"""Print similarity-mapped and unmapped pilot trials for hand checking (arm labels only, no counts)."""
import gzip
import json
import random
import sys

import core

sim, un = [], []
for line in gzip.open(sys.argv[1], "rt", encoding="utf-8"):
    s = json.loads(line)
    arms = core.arms_by_type(s)
    g = s.get("resultsSection", {}).get("participantFlowModule", {}).get("groups", [])
    if not all(core.drug_only(a) for a in arms) or core.placebo_labelled(arms[0]) or len(g) != 2:
        continue
    m = core.map_groups(arms, g)
    nct = s["protocolSection"]["identificationModule"]["nctId"]
    if m is None:
        un.append((nct, arms[0]["label"], arms[1]["label"], g[0]["title"], g[1]["title"]))
    elif m[2] == "similar":
        t = {x["id"]: x["title"] for x in g}
        sim.append((nct, arms[0]["label"], t[m[0]], arms[1]["label"], t[m[1]]))
random.seed(68)
for name, rows in (("SIMILAR C -> group | E -> group", sim), ("UNMAPPED C, E, g1, g2", un)):
    print(name, len(rows))
    for r in random.sample(rows, min(60 if name[0] == "S" else 15, len(rows))):
        print(" | ".join(x[:45] for x in r))
