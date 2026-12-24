"""Step 3: parsing only. Unreadable values per field and effect-type strings. No rule is run."""
from collections import Counter

from common import RESULTS, effect_class, iter_studies, read_count, read_num, read_p, write_json

present, bad, bad_strings = Counter(), Counter(), {}
types = Counter()


def see(field, value, reader):
    if value is None:
        return
    present[field] += 1
    if reader(value) is None:
        bad[field] += 1
        bad_strings.setdefault(field, Counter())[str(value)[:60]] += 1


def denoms(where, lst):
    for d in lst or []:
        if str(d.get("units", "")).strip().lower() == "participants":
            for c in d.get("counts", []):
                see(where, c.get("value"), read_count)


def categories(where, m):
    if m.get("paramType") != "COUNT_OF_PARTICIPANTS":
        return
    for cl in m.get("classes") or []:
        denoms(where + ".classDenom", cl.get("denoms"))
        for cat in cl.get("categories") or []:
            for x in cat.get("measurements") or []:
                see(where + ".categoryValue", x.get("value"), read_count)


n = 0
for s in iter_studies():
    n += 1
    res = s.get("resultsSection") or {}
    for o in (res.get("outcomeMeasuresModule") or {}).get("outcomeMeasures") or []:
        if o.get("type") != "PRIMARY":
            continue
        denoms("outcome.denom", o.get("denoms"))
        categories("outcome", o)
        for a in o.get("analyses") or []:
            if a.get("paramType") is not None:
                types[a["paramType"]] += 1
            see("analysis.paramValue", a.get("paramValue"), read_num)
            see("analysis.ciLowerLimit", a.get("ciLowerLimit"), read_num)
            see("analysis.ciUpperLimit", a.get("ciUpperLimit"), read_num)
            see("analysis.ciPctValue", a.get("ciPctValue"), read_num)
            see("analysis.pValue", a.get("pValue"), read_p)
    for g in (res.get("adverseEventsModule") or {}).get("eventGroups") or []:
        for k in ("deathsNumAffected", "deathsNumAtRisk", "seriousNumAffected", "seriousNumAtRisk",
                  "otherNumAffected", "otherNumAtRisk"):
            see("adverseEvents." + k, g.get(k), read_count)
    base = res.get("baselineCharacteristicsModule") or {}
    denoms("baseline.denom", base.get("denoms"))
    for m in base.get("measures") or []:
        denoms("baseline.measureDenom", m.get("denoms"))
        categories("baseline", m)
    for per in (res.get("participantFlowModule") or {}).get("periods") or []:
        for ms in per.get("milestones") or []:
            if ms.get("type") in ("STARTED", "COMPLETED", "NOT COMPLETED"):
                for a in ms.get("achievements") or []:
                    see("flow.numSubjects", a.get("numSubjects"), read_count)

write_json(RESULTS / "parse_summary.json", {
    "n_records": n,
    "fields": {k: {"present": present[k], "unreadable": bad[k]} for k in sorted(present)},
    "unreadable_most_common": {k: v.most_common(30) for k, v in bad_strings.items()},
})
write_json(RESULTS / "paramtype_mapping.json",
           {s: {"class": effect_class(s), "analyses": c} for s, c in types.items()})
by_class = Counter()
for s, c in types.items():
    by_class[effect_class(s)] += c
print("records", n)
for k in sorted(present):
    print(k, present[k], bad[k])
print("distinct paramType", len(types), dict(by_class))
for k, v in bad_strings.items():
    print(k, v.most_common(8))
for cl in ("excluded", "ratio", "difference", "unknown"):
    print("==", cl, [(s, c) for s, c in types.most_common() if effect_class(s) == cl][:30])
