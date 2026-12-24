"""Second development check: 100 rows (seed 3) under the Amendment 1 rules; no trial-outcome pair from the seed-1 or seed-2 samples."""
import json, random, sys

from common import RESULTS, ROOT, load, read_csv


def main():
    out = RESULTS / "dev_check2_sample.json"
    if out.exists():
        sys.exit(out.name + " exists; not overwritten")
    seen = {(r["nct"], r["outcome"]) for r in load(RESULTS / "v0" / "dev_check_sample.json")}
    seen |= {(r["nct"], r["outcome"]) for r in read_csv(RESULTS / "release_sample.csv")}
    pool = [r for r in load(ROOT / "data" / "rows.json") if r["populations"] and (r["nct"], r["outcome"]) not in seen]
    out.write_text(json.dumps(random.Random(3).sample(pool, 100), indent=1), encoding="utf-8")
    print("pool", len(pool))


if __name__ == "__main__":
    main()
