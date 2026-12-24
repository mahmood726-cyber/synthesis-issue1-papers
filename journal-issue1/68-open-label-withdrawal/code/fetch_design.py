"""Design-only download (no results section): candidate trials and their masking and arm types.
usage: python fetch_design.py out.jsonl.gz"""
import gzip
import hashlib
import json
import re
import sys
import time
import urllib.parse
import urllib.request

API = "https://clinicaltrials.gov/api/v2/studies"
QUERY = ("AREA[StudyType]INTERVENTIONAL AND AREA[DesignAllocation]RANDOMIZED AND "
         "AREA[DesignInterventionModel]PARALLEL AND AREA[ArmGroupType]EXPERIMENTAL AND "
         "AREA[ArmGroupType]ACTIVE_COMPARATOR")
FIELDS = ("NCTId,DesignModule,ArmGroup,LeadSponsorClass,LeadSponsorName,Condition,ConditionBrowseModule,"
          "StartDate,PrimaryCompletionDate,CompletionDate,ResultsFirstPostDate")


def get(url):
    for attempt in range(5):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "registry-study/0.1"})
            with urllib.request.urlopen(req, timeout=120) as r:
                return json.load(r)
        except Exception:
            if attempt == 4:
                raise
            time.sleep(3 * 2 ** attempt)


def scrub(study):
    """Replace the lead sponsor name (sometimes a person) by a hash and remove e-mail addresses."""
    lead = study.get("protocolSection", {}).get("sponsorCollaboratorsModule", {}).get("leadSponsor")
    if lead and "name" in lead:
        key = " ".join(re.sub(r"[^a-z0-9]+", " ", lead.pop("name").lower()).split())
        lead["key"] = hashlib.sha256(key.encode()).hexdigest()[:12]
    return re.sub(r"[\w.+-]+@[\w-]+(?:\.[\w-]+)+", "[removed]", json.dumps(study))


def pages(params):
    token = None
    while True:
        p = dict(params, **({"pageToken": token} if token else {}))
        d = get(API + "?" + urllib.parse.urlencode(p))
        yield from d["studies"]
        token = d.get("nextPageToken")
        if not token:
            return
        time.sleep(0.2)


if __name__ == "__main__":
    n = 0
    with gzip.open(sys.argv[1], "wt", encoding="utf-8") as f:
        for s in pages({"filter.advanced": QUERY, "aggFilters": "results:with", "fields": FIELDS, "pageSize": 1000}):
            f.write(scrub(s) + "\n")
            n += 1
    print(n)
