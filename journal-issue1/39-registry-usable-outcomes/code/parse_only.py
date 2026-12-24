"""Step 2: reading only. Snapshot hashes, unreadable values and the values of listed fields.

No usability rule is applied to any record.
"""
from collections import Counter

from common import RESULTS, iter_studies, read_count, read_num, read_p, verify_snapshot, write_json

present, bad, bad_strings, listed = Counter(), Counter(), {}, {}


def see(field, value, reader):
    if value is None:
        return
    present[field] += 1
    if reader(value) is None:
        bad[field] += 1
        bad_strings.setdefault(field, Counter())[str(value)[:60]] += 1


def tally(field, value):
    listed.setdefault(field, Counter())[str(value)[:80]] += 1


def main():
    man = verify_snapshot()
    n = 0
    for s in iter_studies():
        n += 1
        p = s.get("protocolSection") or {}
        design = p.get("designModule") or {}
        tally("interventionModel", (design.get("designInfo") or {}).get("interventionModel"))
        tally("sponsorClass", ((p.get("sponsorCollaboratorsModule") or {}).get("leadSponsor") or {}).get("class"))
        tally("phases", "/".join(design.get("phases") or []))
        see("resultsFirstPostDate.year",
            (((p.get("statusModule") or {}).get("resultsFirstPostDateStruct") or {}).get("date") or "")[:4] or None,
            read_count)
        for a in (p.get("armsInterventionsModule") or {}).get("armGroups") or []:
            tally("armType", a.get("type"))
        res = s.get("resultsSection") or {}
        for o in (res.get("outcomeMeasuresModule") or {}).get("outcomeMeasures") or []:
            if o.get("type") != "PRIMARY":
                continue
            for k in o:
                tally("outcomeKeys", k)
            tally("measure.paramType", o.get("paramType"))
            tally("measure.dispersionType", o.get("dispersionType"))
            tally("measure.typeUnitsAnalyzed", str(o.get("typeUnitsAnalyzed")).lower())
            tally("measure.denomUnitsSelected", str(o.get("denomUnitsSelected")).lower())
            blocks = [o] + list(o.get("classes") or [])
            for blk in blocks:
                for d in blk.get("denoms") or []:
                    tally("denoms.units", d.get("units"))
                    if str(d.get("units") or "").strip().lower() == "participants":
                        for c in d.get("counts") or []:
                            see("outcome.denom", c.get("value"), read_count)
            for cl in o.get("classes") or []:
                for cat in cl.get("categories") or []:
                    for m in cat.get("measurements") or []:
                        see("measurement.value", m.get("value"), read_num)
                        see("measurement.spread", m.get("spread"), read_num)
                        see("measurement.lowerLimit", m.get("lowerLimit"), read_num)
                        see("measurement.upperLimit", m.get("upperLimit"), read_num)
            for a in o.get("analyses") or []:
                for k in a:
                    tally("analysisKeys", k)
                tally("analysis.ciNumSides", a.get("ciNumSides"))
                tally("analysis.dispersionType", a.get("dispersionType"))
                tally("analysis.paramType.present", a.get("paramType") is not None)
                for k, r in (("paramValue", read_num), ("ciPctValue", read_num), ("ciLowerLimit", read_num),
                             ("ciUpperLimit", read_num), ("dispersionValue", read_num), ("pValue", read_p)):
                    see("analysis." + k, a.get(k), r)
    write_json(RESULTS / "parse_summary.json", {
        "n_records": n, "data_timestamp": man["version_before"]["dataTimestamp"],
        "raw_files_verified": len(man["pages"]),
        "fields": {k: {"present": present[k], "unreadable": bad[k]} for k in sorted(present)},
        "unreadable_most_common": {k: v.most_common(25) for k, v in bad_strings.items()},
        "listed_values": {k: dict(v.most_common(60)) for k, v in sorted(listed.items())},
    })
    print("records", n, "files verified", len(man["pages"]))
    for k in sorted(present):
        print(k, present[k], bad[k])
    for k, v in bad_strings.items():
        print(k, v.most_common(8))
    for k, v in sorted(listed.items()):
        print("==", k, v.most_common(25))


if __name__ == "__main__":
    main()
