"""Step 5: draw the sample (PROTOCOL.md section 6) and fix who judges what, before any verdict."""
import gzip
import json
import random
import sys

from common import LOCAL, RESULTS, write_json

KEY = LOCAL / "sample_key.json"
PER_STRATUM, SHARED, ALONE = 35, 5, 15


def draw(rows):
    """{'items': {nct: {stratum, checkers, enters}}, 'order': {'1': [nct...], '2': [...]}, 'strata_n': {...}}"""
    pools = {h: sorted(r["nct"] for r in rows if r["stratum"] == h) for h in "ABN"}
    pick = random.Random("39-shared-verdict")
    items, mine = {}, {"1": [], "2": []}
    for h in "ABN":
        drawn = random.Random(f"39-{h}").sample(pools[h], min(PER_STRATUM, len(pools[h])))
        shared = drawn[:SHARED]
        rest = drawn[SHARED:]
        first = rest[:ALONE] if len(drawn) == PER_STRATUM else rest[0::2]
        second = rest[ALONE:] if len(drawn) == PER_STRATUM else rest[1::2]
        for nct in shared:
            items[nct] = {"stratum": h, "checkers": ["1", "2"], "enters": pick.choice(["1", "2"])}
        for c, lst in (("1", first), ("2", second)):
            for nct in lst:
                items[nct] = {"stratum": h, "checkers": [c], "enters": c}
            mine[c] += shared + lst
    for c in mine:
        random.Random(f"39-order-{c}").shuffle(mine[c])
    return {"items": items, "order": mine, "strata_n": {h: len(pools[h]) for h in "ABN"}}


def main():
    if KEY.exists():
        sys.exit("sample already drawn")
    with gzip.open(LOCAL / "trials.jsonl.gz", "rt", encoding="utf-8") as fh:
        rows = [json.loads(line) for line in fh]
    key = draw(rows)
    write_json(KEY, key)
    summary = {"strata_population": key["strata_n"],
               "sampled": {h: sum(i["stratum"] == h for i in key["items"].values()) for h in "ABN"},
               "n_trials": len(key["items"]),
               "shared": sum(len(i["checkers"]) == 2 for i in key["items"].values()),
               "per_checker": {c: len(v) for c, v in key["order"].items()}}
    write_json(RESULTS / "sample_summary.json", summary)
    print(summary)


if __name__ == "__main__":
    main()
