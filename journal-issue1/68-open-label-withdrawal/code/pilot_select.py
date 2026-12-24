"""Pilot hold-out: two-arm candidates whose SHA-256(NCT id) mod 10 == 0. These never enter the main sample."""
import gzip
import hashlib
import json
import sys

ids = []
for line in gzip.open(sys.argv[1], "rt", encoding="utf-8"):
    p = json.loads(line)["protocolSection"]
    arms = p.get("armsInterventionsModule", {}).get("armGroups", [])
    nct = p["identificationModule"]["nctId"]
    if (sorted(a.get("type", "") for a in arms) == ["ACTIVE_COMPARATOR", "EXPERIMENTAL"]
            and int(hashlib.sha256(nct.encode()).hexdigest(), 16) % 10 == 0):
        ids.append(nct)
print("\n".join(ids))
