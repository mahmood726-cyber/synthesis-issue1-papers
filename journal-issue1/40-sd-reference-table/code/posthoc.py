"""Post hoc analyses added at review (17 December 2026). Not in the protocol; no extraction rule is changed.

1. How much of the between-trial spread of posted SDs sampling error alone could explain (normal theory).
2. How many table rows rest on fewer than 20 trials.
3. Plausible SD ranges widened twofold on each side, in memory only: what happens to the rows with a posted SD.
4. Operating characteristics of the release rule (at least 95 of 100 rows).
Writes results/posthoc.json. Step 3 reads all the raw pages and takes about as long as extract.py."""
import gzip, json, math, statistics
from collections import defaultdict

from common import RESULTS, ROOT, load
import extract

CELL = ("outcome", "population", "vtype", "setting", "follow_up", "unit")
FACTOR = 2


def primary(rows):
    g = defaultdict(list)
    for r in rows:
        if r["source"] == "SD":
            for p in r["populations"]:
                g[(r["outcome"], p, r["vtype"], r["setting"], r["follow_up"], r["unit"])].append(r)
    return {k: v for k, v in g.items() if len(v) >= 10}


def sampling(groups):
    share = []
    for v in groups.values():
        observed = statistics.variance(math.log(r["sd"]) for r in v)
        expected = statistics.mean(1 / (2 * (r["n"] - r["arms"])) for r in v)
        share.append(expected / observed)
    return {"rows": len(share), "median_share": statistics.median(share), "min_share": min(share), "max_share": max(share),
            "rows_over_half": sum(s > 0.5 for s in share)}


def pass_probability(p, n=100, need=95):
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(need, n + 1))


def widened_rows():
    extract.RANGE = {k: (lo / FACTOR, hi * FACTOR) for k, (lo, hi) in extract.RANGE.items()}
    rows = []
    for f in sorted((ROOT / "data" / "raw").glob("page_*.json.gz")):
        for study in json.loads(gzip.decompress(f.read_bytes()))["studies"]:
            nct, pops, cells = extract.trial_cells(study)
            for (outcome, vtype, source, sett, fu), r in cells.items():
                rows.append({"nct": nct, "populations": pops, "outcome": outcome, "vtype": vtype, "source": source,
                             "setting": sett, "follow_up": fu, "sd": r["sd"], "unit": r["unit"], "n": r["n"], "arms": r["arms"]})
    return rows


def main():
    base = primary(load(ROOT / "data" / "rows.json"))
    wide = primary(widened_rows())
    both = sorted(set(base) & set(wide))

    def stat(v, q):
        s = [r["sd"] for r in v]
        return statistics.median(s) if q == 50 else statistics.quantiles(s, n=100, method="inclusive")[q - 1]

    moved = {q: [abs(stat(wide[k], q) / stat(base[k], q) - 1) for k in both] for q in (10, 50, 90)}
    out = {"sampling": sampling(base),
           "rows_under_20_trials": sum(len(v) < 20 for v in base.values()),
           "range_widened": {"factor": FACTOR, "rows_before": len(base), "rows_after": len(wide), "rows_in_both": len(both),
                             **{f"p{q}": {"median_abs_change_percent": 100 * statistics.median(m), "max_abs_change_percent": 100 * max(m),
                                          "rows_over_5_percent": sum(x > 0.05 for x in m)} for q, m in moved.items()}},
           "release_pass_probability": {str(p): pass_probability(p) for p in (0.90, 0.92, 0.95, 0.97)}}
    (RESULTS / "posthoc.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
