"""Fetch participant flow for a list of NCT ids.
usage: python fetch_flow.py ids.txt out.jsonl.gz"""
import gzip
import sys
import time

from fetch_design import pages, scrub

FIELDS = "NCTId,ArmGroup,DesignModule,ParticipantFlowModule"


def fetch(ids, out):
    with gzip.open(out, "wt", encoding="utf-8") as f:
        for i in range(0, len(ids), 200):
            for s in pages({"filter.ids": ",".join(ids[i:i + 200]), "fields": FIELDS, "pageSize": 200}):
                f.write(scrub(s) + "\n")
            time.sleep(0.2)


if __name__ == "__main__":
    fetch(open(sys.argv[1]).read().split(), sys.argv[2])
