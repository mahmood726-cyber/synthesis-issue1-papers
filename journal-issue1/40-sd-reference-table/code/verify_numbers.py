"""Check the numbers in manuscript.md and supplement.md against the saved results.

Values are recomputed here from data/rows.json, the dev-check file and the count file, not read from summary.json.
1. Each claim below is formatted from a recomputed value and must appear in the manuscript.
2. Every number left in the manuscript after removing the claims must be a protocol constant or a label.
3. Every row of Tables S1-S3 is recomputed from data/rows.json."""
import json, math, re, statistics
from collections import Counter, defaultdict

from common import RESULTS, ROOT, load, read_csv

rows = load(ROOT / "data" / "rows.json")
man = (ROOT / "manuscript.md").read_text(encoding="utf-8")
sup = (ROOT / "supplement.md").read_text(encoding="utf-8")


def q(values, p):
    return statistics.quantiles(values, n=100, method="inclusive")[p - 1]


groups = defaultdict(list)
for r in rows:
    for pop in r["populations"]:
        groups[(r["outcome"], pop, r["vtype"], r["setting"], r["follow_up"], r["unit"], r["source"])].append(r["sd"])
T = {k: {"trials": len(v), "p10": q(v, 10), "q1": q(v, 25), "median": statistics.median(v), "q3": q(v, 75), "p90": q(v, 90)}
     for k, v in groups.items() if len(v) >= 10}
src = {s: {k: v for k, v in T.items() if k[6] == s} for s in ("SD", "SE of mean", "SE of least squares mean")}
P = src["SD"]
spread = [v["p90"] / v["p10"] for v in P.values()]


def pairs(outcome=None):
    return [v["median"] / P[k[:2] + ("value",) + k[3:]]["median"] for k, v in P.items()
            if k[2] == "change" and k[:2] + ("value",) + k[3:] in P and outcome in (None, k[0])]


def vs_sd(source):
    return [v["median"] / P[k[:6] + ("SD",)]["median"] for k, v in src[source].items() if k[:6] + ("SD",) in P]


def exact_interval(x, n):
    """Clopper-Pearson, by bisection."""
    def solve(lo_count, hi_count, target):
        lo, hi = 0.0, 1.0
        for _ in range(100):
            mid = (lo + hi) / 2
            tail = sum(math.comb(n, i) * mid ** i * (1 - mid) ** (n - i) for i in range(lo_count, hi_count + 1))
            if (tail < target) == (hi_count == n):
                lo = mid
            else:
                hi = mid
        return lo
    return solve(x, n, .025), solve(0, x, .025)


counts = load(RESULTS / "counts.json")
dev = read_csv(RESULTS / "dev_check.csv")
ok, wrong = sum(d["correct"] == "1" for d in dev), sum(d["correct"] == "0" for d in dev)
faults = Counter(f for d in dev if d["correct"] == "0" for f in d["fault"].split(";"))
lo, hi = exact_interval(ok, len(dev))
KEY = ("outcome", "population", "value_type", "setting", "follow_up", "unit", "source")


def medians(path):
    return {tuple(r[f] for f in KEY): float(r["median"]) for r in read_csv(path)}


first, second, third = (medians(RESULTS / v / "table.csv") for v in ("v0", "v1", "v2"))
both = [k for k in third if k in T]
moved = [abs(round(T[k]["median"], 3) / third[k] - 1) for k in both]
dev2 = read_csv(RESULTS / "dev_check2.csv")
late = len(load(RESULTS / "dev_check_recheck.json")["accepted_but_wrong"])
ok2, wrong2 = sum(d["correct"] == "1" for d in dev2), sum(d["correct"] == "0" for d in dev2)
faults2 = Counter(f for d in dev2 if d["correct"] == "0" for f in d["fault"].split(";"))
lo2, hi2 = exact_interval(ok2, len(dev2))
missed = {name: sum(d[name] == "0" for d in dev2) for name in ("follow_up_ok", "setting_ok", "population_ok")}
studies = load(ROOT / "data" / "manifest.json")["studies"]
with_pop = [r for r in rows if r["populations"]]
trials, pop_trials = len({r["nct"] for r in rows}), len({r["nct"] for r in with_pop})
pr, se, ls = pairs(), vs_sd("SE of mean"), vs_sd("SE of least squares mean")
med = statistics.median


def wilson(x, n, z=1.959964):
    p, d = x / n, 1 + z * z / n
    centre, half = (p + z * z / (2 * n)) / d, z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return centre - half, centre + half


dev3, hold = read_csv(RESULTS / "dev_check3.csv"), read_csv(RESULTS / "holdout.csv")
ok3, okh = sum(d["correct"] == "1" for d in dev3), sum(d["correct"] == "1" for d in hold)
faults3 = Counter(f for d in dev3 if d["correct"] == "0" for f in d["fault"].split(";"))
missed3 = {name: sum(d[name] == "0" for d in dev3) for name in ("follow_up_ok", "setting_ok", "population_ok")}
missedh = sum(d[name] == "0" for d in hold for name in ("follow_up_ok", "setting_ok", "population_ok"))
lo3, hi3 = exact_interval(ok3, len(dev3))
low, high = wilson(okh, len(hold))

sup_claims = [
    f"in {sum(x < 1 for x in pr)} of {len(pr)} comparable groups (median ratio {med(pr):.2f})",
    f"In {len(pr)} pairs of rows",
    f"at a time point in {sum(x < 1 for x in pr)}; the median ratio was {med(pr):.2f} (range {min(pr):.2f} to {max(pr):.2f})",
    f"{med(pairs('SBP')):.2f} for systolic pressure ({len(pairs('SBP'))} pairs), "
    f"{med(pairs('DBP')):.2f} for diastolic pressure ({len(pairs('DBP'))}), "
    f"{med(pairs('HBA1C')):.2f} for HbA1c ({len(pairs('HBA1C'))}) and {med(pairs('LDL')):.2f} for LDL cholesterol ({len(pairs('LDL'))})",
]
claims = [
    f"({studies:,}; 16 December 2026)",
    f"{len(rows):,} trial values from {trials:,} trials; {len(with_pop):,}, from {pop_trials:,} trials,",
    f"{len(P)} groups of at least 10 trials", f"{med(spread):.2f} times the 10th (range {min(spread):.2f} to {max(spread):.2f}; {max(float(r['p90']) / float(r['p10']) for r in __import__('csv').DictReader(open(RESULTS / 'figure1_data.csv', encoding='utf-8'))):.2f} from tabulated percentiles)",
    f"showed that {late} of the accepted rows",
    f"{ok} of {len(dev)} rows were accepted (exact 95% interval {100 * lo:.1f}% to {100 * hi:.1f}%)",
    f"Among the {wrong} wrong rows, the number of participants was wrong in {faults['n']}, the value type in {faults['value type']}, "
    f"the outcome in {faults['outcome']} and the SD in {faults['SD']}",
    f"{ok2} of {len(dev2)} rows were correct (exact 95% interval {100 * lo2:.1f}% to {100 * hi2:.1f}%)",
    f"Among the {wrong2} wrong rows, the number of participants was wrong in {faults2['n']}, the value type in {faults2['value type']}, "
    f"the outcome in {faults2['outcome']} and the SD in {faults2['SD']}",
    f"the follow-up band was wrong or uninformative in {missed['follow_up_ok']} rows, the setting in {missed['setting_ok']} "
    f"and the list of populations was incomplete in {missed['population_ok']}",
    "In the second check about one row in eight was wrong" if round(len(dev2) / wrong2) == 8 else "BAD",
    f"the table had {len(first)} rows under the first rules, {len(second)} after the first amendment, {len(third)} after the second "
    f"and {len(T)} after the third; {len(both)} rows were in both",
    f"In the three development checks {ok}, {ok2} and {ok3} of 100 rows were accepted",
    f"On the holdout, {okh} of {len(hold)} rows were judged correct (Wilson 95% interval {100 * low:.1f}% to {100 * high:.1f}%), an estimate",
    f"{ok3} of {len(dev3)} rows were correct (exact 95% interval {100 * lo3:.1f}% to {100 * hi3:.1f}%)",
    f"Among the {len(dev3) - ok3} wrong rows, the outcome was wrong in {faults3['outcome']}, the number of participants in {faults3['n']} "
    f"and the SD in {faults3['SD']}",
    f"the follow-up band was wrong or uninformative in {missed3['follow_up_ok']} rows and the list of populations was wrong for the row in {missed3['population_ok']}",
    f"On the holdout, {okh} of {len(hold)} rows were judged correct (Wilson 95% interval {100 * low:.1f}% to {100 * high:.1f}%). "
    f"The {len(hold) - okh} wrong row" if missed3["setting_ok"] == 0 and missedh == 0 else "BAD",
    f"was {100 * med(moved):.2f}%, the largest {100 * max(moved):.1f}%, and {sum(m > .05 for m in moved)} changed by more than 5%",
    f"Of {studies:,} studies", f"found {counts['rows matching an outcome']:,} result rows",
    "Fifty-eight rows had at least 10 trials" if len(P) == 58 else "BAD",
    f"A further {len(src['SE of least squares mean'])} rows", f"and {len(src['SE of mean'])} on standard errors of means",
    f"a median of {med(spread):.2f} (range {min(spread):.2f} to {max(spread):.2f})",
    f"a {med(spread):.2f}-fold difference", f"about a {med(spread) ** 2:.1f}-fold difference",
    f"(median ratio {med(se):.2f}, range {min(se):.2f} to {max(se):.2f}, {len(se)} groups)",
    f"median ratio of {med(ls):.2f} (range {min(ls):.2f} to {max(ls):.2f}, {len(ls)} groups)",
]
pc = [v["median"] for k, v in P.items() if k[0] == "LDL" and k[2] == "percent change"]
claims.append(f"The {sum(k[0] == 'LDL' for k in P)} LDL rows include three of percent change, with median SDs of "
              f"{min(pc):.2f} to {max(pc):.2f}" if len(pc) == 3 else "BAD")

# Table 1
for label, value in [("Studies examined", studies), ("Result rows matching an outcome", counts["rows matching an outcome"]),
                     ("measure or dispersion type not used", counts["row: measure or dispersion type not used"]),
                     ("unit not recognised", counts["row: unit not used"]),
                     ("could not be matched to arms", counts["row: listed participant numbers cannot be matched"]),
                     ("mean not a possible level", counts["row: mean not a possible level"]),
                     ("more participants than the baseline table |", counts["row: more participants than the baseline table (overlapping groups)"]),
                     ("baseline value of a model estimate", counts["row: baseline value of a model estimate"]),
                     ("early withdrawal visit", counts["row: early withdrawal, not a planned time point"]),
                     ("repeated in every arm", counts["row: one standard error repeated in every arm"]),
                     ("re-classed from value to change", counts["row: value re-classed as change"]),
                     ("Arms excluded: fewer", counts["arm: under 10 participants"]),
                     ("outside the plausible range", counts["arm: outside plausible range"]),
                     ("Trial values (one per trial per group)", len(rows)), ("| Trials with a value |", trials),
                     ("but no listed population", trials - pop_trials), ("| Trial values in a listed population", len(with_pop)),
                     ("Trials with a value in a listed population", pop_trials), ("all sources |", len(T))]:
    line = next((x for x in man.splitlines() if x.startswith("|") and label in x), "")
    claims.append(line if line.endswith(f"| {value:,} |") else f"BAD {label} {value}")
# Table 2
for start, o in [("| Systolic", "SBP"), ("| Diastolic", "DBP"), ("| LDL", "LDL"), ("| HbA1c", "HBA1C"), ("| Six-minute", "WALK")]:
    every = [k for k in P if k[0] == o]
    ch = [P[k]["median"] for k in every if k[2] == "change"]
    pops = ", ".join(sorted({k[1].lower() for k in every}))
    want = f"| {len(every)} | {len(ch)} | {min(ch):.2f} | {max(ch):.2f} | {pops[0].upper() + pops[1:]} |"
    line = next((x for x in man.splitlines() if x.startswith(start) and x.endswith(want)), "")
    claims.append(line or f"BAD table 2 {o}: {want}")

# Post hoc analyses: sampling share, small rows and pass probabilities are recomputed here; the widened-range run
# (which re-reads the raw pages) is taken from results/posthoc.json, written by posthoc.py.
detail = defaultdict(list)
for r in rows:
    for pop in r["populations"]:
        detail[(r["outcome"], pop, r["vtype"], r["setting"], r["follow_up"], r["unit"], r["source"])].append(r)
share = [statistics.mean(1 / (2 * (r["n"] - r["arms"])) for r in detail[k])
         / statistics.variance(math.log(r["sd"]) for r in detail[k]) for k in P]
passing = [sum(math.comb(100, i) * p ** i * (1 - p) ** (100 - i) for i in range(95, 101)) for p in (.90, .92, .95, .97)]
w = load(RESULTS / "posthoc.json")["range_widened"]
claims += [
    f"Of the {len(P)} rows, {sum(v['trials'] < 20 for v in P.values())} rested on fewer than 20 trials",
    f"a median of {100 * med(share):.0f}% of the between-trial variance of the log SD (range {100 * min(share):.0f}% to {100 * max(share):.0f}% across rows)",
    f"correct with probability 0.90, 0.92, 0.95 or 0.97, the table would pass with probability "
    f"{passing[0]:.2f}, {passing[1]:.2f}, {passing[2]:.2f} or {passing[3]:.2f}",
    f"the same {w['rows_in_both']} rows had at least 10 trials" if w["rows_before"] == w["rows_after"] == w["rows_in_both"] == len(P) else "BAD widened",
    f"The median SD changed by more than 5% in {w['p50']['rows_over_5_percent']} row (largest change {w['p50']['max_abs_change_percent']:.1f}%), "
    f"the 90th percentile in {w['p90']['rows_over_5_percent']} row (largest {w['p90']['max_abs_change_percent']:.1f}%) and the 10th "
    f"percentile in {w['p10']['rows_over_5_percent']} rows (largest {w['p10']['max_abs_change_percent']:.1f}%)",
]
# Table 3: the change-from-baseline row with the most trials, per outcome
for start, o in [("| Systolic", "SBP"), ("| Diastolic", "DBP"), ("| LDL", "LDL"), ("| HbA1c", "HBA1C"), ("| Six-minute", "WALK")]:
    k = max((k for k in P if k[0] == o and k[2] == "change"), key=lambda k: P[k]["trials"])
    v = P[k]
    where = ", ".join([k[1]] + ([f"{k[3]} setting"] if k[3] else []) + [k[4]])
    want = (f"| {where} | {v['trials']} | {v['median']:.2f} | {v['q1']:.2f} to {v['q3']:.2f} | "
            f"{v['p10']:.2f} to {v['p90']:.2f} |")
    line = next((x for x in man.splitlines() if x.startswith(start) and x.endswith(want)), "")
    claims.append(line or f"BAD table 3 {o}: {want}")

# Second review (23 December 2026): within-trial comparison, resampling, weighting, sampling share by outcome.
# Within-trial pairs are recomputed here from rows.json; resampling and weighting results come from results/posthoc2.json.
p2 = load(RESULTS / "posthoc2.json")
cb, wt = p2["cluster_bootstrap_and_weighting"], p2["within_trial_change_vs_value"]
cells = defaultdict(dict)
for r in rows:
    if r["source"] == "SD" and r["vtype"] in ("change", "value"):
        cells[(r["nct"], r["outcome"], r["setting"], r["follow_up"], r["unit"])][r["vtype"]] = r["sd"]
wpairs = [(k, v["change"] / v["value"]) for k, v in cells.items() if "change" in v and "value" in v]
wr = [x for _, x in wpairs]
wby = lambda o: [x for k, x in wpairs if k[1] == o]
share_by = defaultdict(list)
for k in P:
    share_by[k[0]].append(share[list(P).index(k)])
sh = lambda o: f"{100 * med(share_by[o]):.0f}%"
pct = lambda a, b: f"{a:.2f} to {b:.2f}"
q1w, q3w = q(wr, 25), q(wr, 75)
claims += [
    f"In {len({k[0] for k, _ in wpairs})} trials that posted both an SD of change and an SD of the value at a time point for the same outcome, setting and follow-up band, giving {len(wpairs)} pairs, the SD of change was lower in {sum(x < 1 for x in wr)} pairs",
    f"The median ratio of change to value was {med(wr):.2f} (quartiles {pct(q1w, q3w)}; 95% interval of the median {pct(*wt['median_ratio_ci_trial_bootstrap'])}, resampling trials)",
    f"{med(wby('SBP')):.2f} for systolic pressure ({len(wby('SBP'))} pairs), {med(wby('DBP')):.2f} for diastolic pressure ({len(wby('DBP'))}), "
    f"{med(wby('HBA1C')):.2f} for HbA1c ({len(wby('HBA1C'))}), {med(wby('WALK')):.2f} for walk distance ({len(wby('WALK'))}) and {med(wby('LDL')):.2f} for LDL cholesterol ({len(wby('LDL'))})",
    f"Within 72 trials that posted both, the SD of change from baseline was lower than the SD of the value at a time point in {sum(x < 1 for x in wr)} of {len(wr)} pairs (median ratio {med(wr):.2f}, 95% interval {pct(*wt['median_ratio_ci_trial_bootstrap'])})" if len({k[0] for k, _ in wpairs}) == 72 else "BAD 72",
    f"by a median of {100 * (1 - med(wr)):.0f}%",
    f"{sh('DBP')} for diastolic pressure, {sh('SBP')} for systolic pressure, {sh('WALK')} for six-minute walk distance, {sh('LDL')} for LDL cholesterol and {sh('HBA1C')} for HbA1c",
    f"raise the overall median share from {100 * med(share):.0f}% to {100 * med([min(1, 2 * x) for x in share]):.0f}%",
    f"we resampled the {cb['trials_resampled']} trials behind these rows {cb['replicates']:,} times",
    f"The median over rows of the ratio of the 90th to the 10th percentile was {cb['median_p90_p10_ratio']:.2f}, with a 95% interval of {pct(*cb['median_p90_p10_ratio_ci'])} over resamples",
    f"had a median ratio of upper to lower limit of {cb['all_rows']['median_p10_ci_upper_over_lower']:.2f}, and that of its 90th percentile {cb['all_rows']['median_p90_ci_upper_over_lower']:.2f}; "
    f"in rows with under 20 trials these were {cb['rows_under_20_trials']['median_p10_ci_upper_over_lower']:.2f} and {cb['rows_under_20_trials']['median_p90_ci_upper_over_lower']:.2f}",
    f"moved the 10th percentile by a median factor of {cb['all_rows']['median_weighted_over_unweighted_p10']:.2f} and the 90th percentile by {cb['all_rows']['median_weighted_over_unweighted_p90']:.2f}, "
    f"but in {int(cb['all_rows']['rows_weighted_change_over_10_percent'])} of the {len(P)} rows at least one of the two moved by more than 10% "
    f"(largest change {cb['all_rows']['max_abs_change_p10_percent']:.0f}% for the 10th and {cb['all_rows']['max_abs_change_p90_percent']:.0f}% for the 90th percentile); the median weighted ratio was {cb['all_rows']['median_ratio_p90_p10_weighted']:.2f}",
    f"The largest ratio is {max(spread):.2f} from unrounded percentiles; the percentiles tabulated to three decimals give "
    f"{max(float(r['p90']) / float(r['p10']) for r in read_csv(RESULTS / 'table_primary.csv')):.2f} (Figure 1)",
]
sup_mismatch = [c for c in sup_claims if c not in sup]
mismatch = [c for c in claims if c not in man] + sup_mismatch
if {k[1] for k in P} & {"Coronary or cerebrovascular disease", "Peripheral artery disease", "Chronic kidney disease"}:
    mismatch.append("a population said to be absent is present")
body = man.split("## References")[0]
for c in sorted(claims, key=len, reverse=True):
    body = body.replace(c, " ")
body = re.sub(r"\[PUBLIC PROTOCOL LINK AND DATE\]|1\.1 times|\[\d+(?:[-,]\d+)*\]|https?://\S+|seed \d|SHA-256|HbA1c|\d{1,2} December 2026|Wilson 95% interval|95% interval|Tables? S\d(?: and S\d)?|Tables? \d(?: and \d)?|Figure \d|since 2008|Amendment \d", " ", body)
allowed = {"100", "95", "10", "1", "2", "10th", "90th", "12", "13", "26", "27", "52", "17"}  # protocol constants; 17 = date of the post hoc additions
stray = [t for t in re.findall(r"(?<![\w.])\d[\d,]*(?:\.\d+)?(?:%|th)?", body) if t.rstrip(",") not in allowed]

# supplement tables
NAME = {"SBP": "Systolic BP", "DBP": "Diastolic BP", "LDL": "LDL cholesterol", "HBA1C": "HbA1c", "WALK": "Six-minute walk"}
n_rows = 0
for part, s in zip(re.split(r"^## Table S\d", sup, flags=re.M)[1:], ("SD", "SE of mean", "SE of least squares mean")):
    want = {"| " + " | ".join([NAME[k[0]], k[1], k[2], k[3] or "-", k[4], k[5], str(v["trials"])]
                              + [f"{round(v[c], 3):.2f}" for c in ("p10", "q1", "median", "q3", "p90")]) + " |" for k, v in src[s].items()}
    got = {x for x in part.splitlines() if x.startswith("| ") and not x.startswith("| Outcome")}
    n_rows += len(got)
    mismatch += sorted(want ^ got)

print("claims checked:", len(claims), "| supplement table rows:", n_rows, "of", len(T))
for m in mismatch:
    print("MISMATCH:", m)
if stray:
    print("UNTRACED NUMBERS:", stray)
total = len(mismatch) + len(stray) + (n_rows != len(T))
(RESULTS / "verify_numbers.json").write_text(json.dumps({"claims": len(claims), "table_rows": n_rows, "mismatches": total}), encoding="utf-8")
print("mismatches:", total)
raise SystemExit(1 if total else 0)
