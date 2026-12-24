"""Pilot diagnostics (pooled over arms and masking; no arm contrast is computed)."""
import collections
import gzip
import json
import re
import sys

C = collections.Counter
types, periods, ngroups, match, units, miss = C(), C(), C(), C(), C(), C()
titles = []
ptitles = C()
num = lambda x: int(float(x["numSubjects"])) if str(x.get("numSubjects","")).replace(".","").isdigit() else 0
norm = lambda s: re.sub(r"[^a-z0-9]+", " ", (s or "").lower()).strip()
for line in gzip.open(sys.argv[1], "rt", encoding="utf-8"):
    s = json.loads(line)
    arms = s["protocolSection"].get("armsInterventionsModule", {}).get("armGroups", [])
    f = s.get("resultsSection", {}).get("participantFlowModule", {})
    g = f.get("groups", [])
    ngroups[len(g)] += 1
    per = f.get("periods", [])
    periods[len(per)] += 1
    for p in per:
        ptitles[norm(p.get("title"))] += 1
    units[(f.get("typeUnitsAnalyzed") or "")[:30].lower()] += 1
    a = {norm(x["label"]) for x in arms}
    t = {norm(x.get("title")) for x in g}
    m = "exact" if a == t and len(t) == 2 else "partial" if a & t else "none"
    match[(len(g) == 2, m)] += 1
    if m != "exact" and len(g) == 2 and len(titles) < 60:
        titles.append(([x["label"] for x in arms], [x.get("title") for x in g]))
    nc = 0
    has = False
    for p in per:
        ms = {m["type"]: sum(num(a) for a in m.get("achievements", []))
              for m in p.get("milestones", [])}
        nc += ms.get("NOT COMPLETED", max(ms.get("STARTED", 0) - ms.get("COMPLETED", 0), 0))
        for w in p.get("dropWithdraws", []):
            n = sum(num(r) for r in w.get("reasons", []))
            types[w.get("type", "")] += n
            has = True
    total = sum(num(r) for p in per for w in p.get("dropWithdraws", []) for r in w.get("reasons", []))
    miss["no non-completers" if nc == 0 else "non-completers, no reasons" if not has else
         "reasons sum = not completed" if total == nc else "reasons sum < not completed" if total < nc else
         "reasons sum > not completed"] += 1
for n, c in (("groups", ngroups), ("periods", periods), ("title match", match), ("units", units), ("reasons", miss)):
    print(n, c.most_common(12))
print("period titles", ptitles.most_common(25))
print("distinct reason types", len(types))
for k, v in types.most_common():
    if re.search(r"withdr|consent|subject|patient|participant|parent|guardian|decision|request|wish|refus|volunt|personal|own", k, re.I):
        print("  ", v, repr(k))
print("TITLES")
for t in titles:
    print(t)
