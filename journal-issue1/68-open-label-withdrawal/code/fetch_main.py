"""Main sample flow download. usage: python fetch_main.py design.jsonl.gz main_flow.jsonl.gz
Refuses to run unless PROTOCOL.sha256 matches."""
import gzip
import json
import sys

import core
from fetch_flow import fetch

if __name__ == "__main__":
    if not core.check_frozen():
        sys.exit("protocol or code does not match PROTOCOL.sha256")
    ids = [s["protocolSection"]["identificationModule"]["nctId"]
           for s in map(json.loads, gzip.open(sys.argv[1], "rt", encoding="utf-8")) if core.eligible_design(s)]
    print(len(ids))
    fetch(ids, sys.argv[2])
