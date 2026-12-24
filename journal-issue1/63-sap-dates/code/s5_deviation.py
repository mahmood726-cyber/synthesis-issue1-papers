"""Deviation 1 (17 December 2026, technical fix): protocol section 6, S5, says "a separately posted protocol".
analyse.py counts any document with hasProtocol, which includes combined protocol and SAP files.
This script computes S5 as written. It changes no frozen file.
Usage: python s5_deviation.py DATADIR RESULTDIR
"""
import csv
import json
import sys

from analyse import check_freeze, load, parse, prop


def main(datadir, resultdir):
    check_freeze()
    out = {}
    for group in ("open", "masked"):
        with open("%s/%s_trials.csv" % (resultdir, group), encoding="utf-8") as f:
            rows = {r["nct"]: r for r in csv.DictReader(f)}
        for s in load("%s/%s.jsonl.gz" % (datadir, group)):
            r = rows.get(s["protocolSection"]["identificationModule"]["nctId"])
            if r is None:
                continue
            docs = s["documentSection"]["largeDocumentModule"]["largeDocs"]
            sep = [parse(d["date"]) for d in docs if d.get("hasProtocol") and not d.get("hasSap") and d.get("date")]
            r["sep"] = any(x.isoformat() <= r["pcd"] for x in sep)
        flagged = [r for r in rows.values() if r["after"] == "True"]
        out[group] = {"separate_protocol_dated_by_pcd": prop(list(rows.values()), "sep"),
                      "separate_protocol_dated_by_pcd_among_flagged": prop(flagged, "sep")}
    with open(resultdir + "/s5_deviation.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
