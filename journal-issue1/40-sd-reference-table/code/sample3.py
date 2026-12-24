"""Third round: development sample (seed 5) and holdout (seed 6), leaving out every trial-outcome pair read before.
Usage: python code/sample3.py dev|holdout. Refuses to overwrite."""
import json, random, sys

from common import RESULTS, ROOT, load, read_csv


def seen_pairs(extra=()):
    seen = {(r["nct"], r["outcome"]) for name in ("v0/dev_check_sample.json", "dev_check2_sample.json") + tuple(extra)
            for r in load(RESULTS / name)}
    seen |= {(r["nct"], r["outcome"]) for name in ("v1/release_sample.csv", "v2/release_sample.csv", "read_while_revising.csv")
             for r in read_csv(RESULTS / name)}
    return seen


def main():
    which = sys.argv[1]
    seed, out, extra = {"dev": (5, "dev_check3_sample.json", ()),
                        "holdout": (6, "holdout_sample.json", ("dev_check3_sample.json",))}[which]
    if (RESULTS / out).exists():
        sys.exit(out + " exists; not overwritten")
    seen = seen_pairs(extra)
    if which == "holdout":
        seen |= {(r["nct"], r["outcome"]) for r in read_csv(RESULTS / "read_while_revising3.csv")}
    pool = [r for r in load(ROOT / "data" / "rows.json") if r["populations"] and (r["nct"], r["outcome"]) not in seen]
    (RESULTS / out).write_text(json.dumps(random.Random(seed).sample(pool, 100), indent=1), encoding="utf-8")
    print("pool", len(pool))


if __name__ == "__main__":
    main()
