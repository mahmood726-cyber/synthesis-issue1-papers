"""Deviation D1 (see DEVIATIONS.md): same per-file logic as the frozen run.py (run.one is imported unchanged),
executed by a small thread pool because one sequential stream would take about 13 hours.
Refuses to start unless the frozen files are unchanged. Resumable; writes the same results/flags.csv format."""
import csv, pathlib, sys
from concurrent.futures import ThreadPoolExecutor
import run

WORKERS = int(sys.argv[1]) if len(sys.argv) > 1 else 6


def safe(row):
    try:
        return run.one(row)
    except BaseException as e:  # SystemExit from a 401/403 is recorded; the main thread then stops
        return dict(arm=row["arm"], pmid=row["pmid"], pmcid=row["pmcid"], status="error:" + type(e).__name__)


def main():
    run.verify_freeze()
    out = run.ROOT / "results" / "flags.csv"
    with open(out, encoding="utf-8") as f:
        kept = [r for r in csv.DictReader(f) if r["status"] and not r["status"].startswith("error:")]
    done = {(r["arm"], r["pmid"]) for r in kept}
    with open(run.ROOT / "data" / "sample.csv", encoding="utf-8") as f:
        todo = [r for r in csv.DictReader(f) if (r["arm"], r["pmid"]) not in done]
    with open(out, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=run.FIELDS)
        w.writeheader(); w.writerows(kept)
        refused = 0
        with ThreadPoolExecutor(WORKERS) as ex:
            for i, res in enumerate(ex.map(safe, todo), 1):
                w.writerow(res)
                if res["status"] == "error:Refused":
                    refused += 1
                    if refused >= 1:
                        f.flush(); ex.shutdown(cancel_futures=True); raise SystemExit("HTTP 401/403: stopped")
                if i % 100 == 0:
                    f.flush(); print(i, "of", len(todo), flush=True)


if __name__ == "__main__":
    main()
