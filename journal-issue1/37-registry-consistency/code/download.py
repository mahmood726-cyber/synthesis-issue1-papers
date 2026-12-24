"""One dated snapshot of the cohort (PROTOCOL.md section 2)."""
import gzip
import hashlib
import json
import sys
import time

import requests

from common import RAW, ROOT, write_json

API = "https://clinicaltrials.gov/api/v2"
QUERY = {"filter.advanced": "AREA[StudyType]INTERVENTIONAL AND AREA[DesignAllocation]RANDOMIZED",
         "aggFilters": "results:with", "pageSize": "1000"}


def get(url, params=None):
    for attempt in range(6):
        try:
            r = requests.get(url, params=params, timeout=300,
                             headers={"User-Agent": "registry-consistency-study/1.0"})
            r.raise_for_status()
            json.loads(r.content)
            return r.content
        except (requests.RequestException, ValueError) as e:
            print("retry", attempt + 1, type(e).__name__, str(e)[:200], flush=True)
            time.sleep(5 * 2 ** attempt)
    sys.exit("download failed")


def main():
    if RAW.exists() and any(RAW.iterdir()):
        sys.exit("data/raw is not empty; move it away before a new snapshot")
    RAW.mkdir(parents=True, exist_ok=True)
    started = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
    before = json.loads(get(API + "/version"))
    token, total, pages, ids = None, None, [], []
    while True:
        params = dict(QUERY)
        if token:
            params["pageToken"] = token
        else:
            params["countTotal"] = "true"
        body = get(API + "/studies", params)
        d = json.loads(body)
        if total is None:
            total = d["totalCount"]
        name = "page_%03d.json.gz" % (len(pages) + 1)
        with open(RAW / name, "wb") as fh:
            fh.write(gzip.compress(body, 6, mtime=0))
        pages.append({"file": name, "n": len(d["studies"]),
                      "sha256_gz": hashlib.sha256((RAW / name).read_bytes()).hexdigest(),
                      "sha256_json": hashlib.sha256(body).hexdigest()})
        ids += [s["protocolSection"]["identificationModule"]["nctId"] for s in d["studies"]]
        print(name, len(ids), "/", total, flush=True)
        token = d.get("nextPageToken")
        if not token:
            break
    after = json.loads(get(API + "/version"))
    manifest = {"query": QUERY, "started_utc": started,
                "finished_utc": time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime()),
                "version_before": before, "version_after": after, "totalCount": total,
                "n_downloaded": len(ids), "n_unique": len(set(ids)), "pages": pages}
    write_json(ROOT / "results" / "snapshot.json", manifest)
    if before != after:
        sys.exit("dataTimestamp changed during download: start again")
    if not (len(ids) == len(set(ids)) == total):
        sys.exit("NCT numbers not unique or do not match totalCount")
    print("OK", total, before["dataTimestamp"])


if __name__ == "__main__":
    main()
