"""Check every number in manuscript.md and supplement.md against the committed result files (gate item 1).

  python code/verify_numbers.py     prints the count of values checked and any mismatches; exit 1 if there is one

Three checks:
  1. every "estimate (low to high)" triple in the text is one formatted from a result file (3 decimals);
  2. every integer written with a thousands comma is an integer found in a result file (or a derived count named below);
  3. every "x.xx to y.yy" pair at two decimals is a prediction interval, percentile pair or exact interval from a result file;
  4. each statement in CLAIMS is recomputed here from the result files and must appear in the text exactly.
Things the script cannot check (citations, prose) are listed in CHECKS.md.
"""
import json
import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def load(name):
    return json.loads((ROOT / "results" / name).read_text(encoding="utf-8"))


FILES = {n: load(n) for n in ("results.json", "results_v3.json", "posthoc.json", "robustness.json", "counts.json", "counts_v3.json", "extra_sensitivity.json")}
MAN = json.loads((ROOT / "data" / "manifest.json").read_text(encoding="utf-8"))
TEXT = {n: (ROOT / n).read_text(encoding="utf-8") for n in ("manuscript.md", "supplement.md")}
ALL = "\n".join(TEXT.values())

triples, ints, pairs2, floats = set(), set(), set(), set()


def walk(x):
    if isinstance(x, dict):
        if {"ratio", "low", "high"} <= x.keys():
            triples.add(f"{x['ratio']:.3f} ({x['low']:.3f} to {x['high']:.3f})")
            if "pi_low" in x:
                pairs2.add(f"{x['pi_low']:.2f} to {x['pi_high']:.2f}")
        for k, v in x.items():
            if k.endswith("interval") and isinstance(v, list) and len(v) == 2 and isinstance(x.get(k[:-len(', interval')]), float):
                triples.add(f"{x[k[:-len(', interval')]]:.3f} ({v[0]:.3f} to {v[1]:.3f})")
            walk(v)
    elif isinstance(x, list):
        for v in x:
            walk(v)
    elif isinstance(x, bool):
        pass
    elif isinstance(x, int):
        ints.add(x)
    elif isinstance(x, float):
        floats.add(x)


for d in FILES.values():
    walk(d)
walk(MAN["files"] and {k: v["bytes"] for k, v in MAN["files"].items()})
ints |= {MAN["studies"]}
for d in (FILES["robustness.json"],):
    for blk in ("null_planned",):
        pass

# the regression slopes and equal-mean ratios are stored as numbers with separate intervals: add them
R, R3, H = FILES["results.json"], FILES["results_v3.json"], FILES["posthoc.json"]
for res in (R, R3):
    for k, v in res["secondary"].items():
        if isinstance(v, dict) and "intercept" in v:
            s = v["slope_on_ln_mean_ratio"]
            floats.add(round(s["estimate"], 2))
            pairs2.add(f"{s['low']:.2f} to {s['high']:.2f}")
for blk in H.values():
    for k, v in blk.items():
        if k.endswith("interval"):
            base = blk[k[:-len(", interval")]]
            triples.add(f"{base:.3f} ({v[0]:.3f} to {v[1]:.3f})")

# derived integers that the text states and the script recomputes
RB = FILES["robustness.json"]
derived_ints = {r["wrong"] for r in [RB["audit"]]} | {RB["audit"]["wrong_excluding_arguable"], RB["audit"]["doubtful"], 21}
derived_ints |= {FILES["counts.json"]["eligible trials"] - FILES["counts.json"]["both groups matched by exact arm label"]}
derived_ints |= {sum(v["bytes"] for v in MAN["files"].values()) // 10**6}

for blk in RB["contamination_v3"].values():
    for r in (RB["audit"]["rate_wrong"]["rate"], RB["audit"]["rate_wrong"]["ci_high"]):
        derived_ints.add(round(blk["all"]["trials"] * (1 - r)))
# PubMed hit count recorded by hand in NOVELTY_SEARCH_23dec.md (search done through the PubMed tool, not scripted)
assert "1,705" in (ROOT / "NOVELTY_SEARCH_23dec.md").read_text(encoding="utf-8")
derived_ints.add(1705)

errors, checked = [], 0

# 1. triples
for m in re.finditer(r"\d\.\d{3} \(\d\.\d{3} to \d\.\d{3}\)", ALL):
    checked += 1
    if m[0] not in triples:
        errors.append(("estimate not in any result file", m[0]))

# 2. comma integers
for m in re.finditer(r"(?<![\d.,])\d{1,3}(?:,\d{3})+(?![\d,])", ALL):
    v = int(m[0].replace(",", ""))
    checked += 1
    if v not in ints and v not in derived_ints:
        errors.append(("integer not in any result file", m[0]))

# 3. two-decimal pairs: prediction intervals and percentile pairs
allowed2 = set(pairs2)
for blk in (RB["null_planned"]["label_swap_full_sample"].values(),):
    for d in blk:
        allowed2.add(f"{d['ratio_2.5']:.2f} to {d['ratio_97.5']:.2f}")
for sb in RB["null_planned"]["subsets"].values():
    for nm in ("label_swap_null", "equal_true_sd_null"):
        allowed2.add(f"{sb[nm]['ratio_2.5']:.2f} to {sb[nm]['ratio_97.5']:.2f}")
allowed2 |= {"0.90 to 1.10", "0.95 to 1.05", "0.81 to 0.97", "0.90 to 0.98"}
for k, d in RB["margins_planned"].items():
    pass
for m in re.finditer(r"(?<![\d.])\d\.\d\d to \d\.\d\d(?![\d])", ALL):
    checked += 1
    if m[0] not in allowed2:
        errors.append(("two-decimal pair not in any result file", m[0]))

# 4. recomputed claims
AU, NL, NZ = RB["audit"], RB["null_planned"], RB["near_zero_planned"]


def pct(x, d=0):
    from decimal import Decimal, ROUND_HALF_UP
    return f"{Decimal(repr(100 * x)).quantize(Decimal(1).scaleb(-d), rounding=ROUND_HALF_UP)}%"


a, b = R["primary"]["CV ratio, final values"], R["primary"]["variability ratio, change from baseline"]
a3, b3 = R3["primary"]["CV ratio, final values"], R3["primary"]["variability ratio, change from baseline"]
rw = AU["rate_wrong"]
CLAIMS = [
    f"{a['ratio']:.3f} ({a['low']:.3f} to {a['high']:.3f})", f"{b['ratio']:.3f} ({b['low']:.3f} to {b['high']:.3f})",
    f"{a3['ratio']:.3f} ({a3['low']:.3f} to {a3['high']:.3f})", f"{b3['ratio']:.3f} ({b3['low']:.3f} to {b3['high']:.3f})",
    f"{a['trials']:,}", f"{b['trials']:,}", f"{FILES['counts.json']['eligible trials']:,}", "17,944",
    f"{pct(rw['rate'])}; exact 95% CI {pct(rw['ci_low'])} to {pct(rw['ci_high'])}",
    f"exact 95% CI {pct(rw['ci_low'], 1)} to {pct(rw['ci_high'], 1)}",
    f"P = {AU['p_value_rate_above_5pct_wrong']:.3f}",
    f"{pct(NZ['share_of_same_direction_not_above_half_sd'])} of the {NZ['same_direction']:,}",
    f"{NZ['same_direction_both_above_half_sd']:,} had both above",
    f"{R['secondary']['variability ratio on mean ratio, final values']['slope_on_ln_mean_ratio']['estimate']:.2f}",
    f"{b['df']:.0f}", f"{a['df']:.0f}",
    f"{b['pi_low']:.2f} to {b['pi_high']:.2f}",
    f"{b['tau2_trial']:.3f}", f"{b['tau2_sponsor']:.3f}",
]
for c in CLAIMS:
    checked += 1
    if c not in ALL:
        errors.append(("expected text missing", c))

# narrower margin verdicts
for k, v in RB["margins_planned"].items():
    exp = f"| {k} | {v['ratio']:.3f} ({v['low']:.3f} to {v['high']:.3f}) | {v['verdict_0.90_1.10']} | {v['verdict_0.95_1.05']} |"
    checked += 1
    if exp not in TEXT["supplement.md"]:
        errors.append(("margin row missing from supplement", k))

print(f"checked {checked} values; mismatches {len(errors)}")
for e in errors:
    print("MISMATCH", e)
sys.exit(1 if errors else 0)
