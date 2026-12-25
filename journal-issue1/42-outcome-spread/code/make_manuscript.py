"""Builds manuscript.md and supplement.md. Every result and count is read from results/*.json.
Written after the analysis; it is not part of the frozen protocol code."""
import json
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
R = json.loads((ROOT / "results/results.json").read_text(encoding="utf-8"))
C = json.loads((ROOT / "results/counts.json").read_text(encoding="utf-8"))
F = C["flow"]
V2 = json.loads((ROOT / "results/results_v3.json").read_text(encoding="utf-8"))
C2 = json.loads((ROOT / "results/counts_v3.json").read_text(encoding="utf-8"))
M = json.loads((ROOT / "data/manifest.json").read_text(encoding="utf-8"))
H = json.loads((ROOT / "results/posthoc.json").read_text(encoding="utf-8"))
HP, HR = H["planned"], H["revised"]
RB = json.loads((ROOT / "results/robustness.json").read_text(encoding="utf-8"))
AU = RB["audit"]
EX = json.loads((ROOT / "results/extra_sensitivity.json").read_text(encoding="utf-8"))
CVA = "change CV ratio on absolute means"
CV = "CV ratio, final values"
VR = "variability ratio, change from baseline"
P, S, Q, N = R["primary"], R["sensitivity"], R["secondary"], R["negative_control"]


def n(x):
    return f"{x:,}"


def est(d):
    return f"{d['ratio']:.3f} ({d['low']:.3f} to {d['high']:.3f})"


def pi(d):
    return f"{d['pi_low']:.2f} to {d['pi_high']:.2f}"


a, b = P[CV], P[VR]
assert a["verdict"] == b["verdict"] == "no material change", "text below assumes both verdicts"
bnd = S[VR]["bounded scales excluded"]
assert bnd["verdict"] == "inconclusive"
pp = N["placebo-placebo"]["variability ratio"]
fv = Q["variability ratio, final values"]
rf = Q["variability ratio on mean ratio, final values"]["slope_on_ln_mean_ratio"]
rc = Q["variability ratio on mean ratio, change"]["slope_on_ln_mean_ratio"]
others = [v for k, block in S.items() for name, v in block.items() if not (k == VR and name == "bounded scales excluded")]
assert all(v["verdict"] == "no material change" for v in others), "a sensitivity verdict differs; rewrite the text"

a2, b2 = V2["primary"][CV], V2["primary"][VR]
bnd2 = V2["sensitivity"][VR]["bounded scales excluded"]
assert a2["verdict"] == a["verdict"] and b2["verdict"] == b["verdict"] and bnd2["verdict"] == bnd["verdict"]

cva = HP[CVA]
assert cva["high"] < 0.90 and HR[CVA]["high"] < 0.90, "text assumes the mean-scaled change ratio is material"
big = "change SD ratio, standardised difference above 0.5"
bign = "change SD ratio, difference above 0.5, no bounded scales"

def pc(x, d=0):
    from decimal import Decimal, ROUND_HALF_UP
    q = Decimal(1).scaleb(-d)
    return f"{(Decimal(repr(100 * x)).quantize(q, rounding=ROUND_HALF_UP))}%"


def key(block, start):
    (k,) = [k for k in block if k.startswith(start)]
    return block[k]


rw, rwa, rwd = AU["rate_wrong"], AU["rate_wrong_excluding_arguable"], AU["rate_wrong_or_doubtful"]
CT = RB["contamination_v3"]
CTc, CTs = CT["CV ratio, final values"], CT["SD ratio, changes"]
NL = RB["null_planned"]
NZ = RB["near_zero_planned"]
MP, MR = RB["margins_planned"], RB["margins_revised"]
b3, b3p = S[VR]["ratios beyond 3-fold excluded"], b
s5, s8 = NL["subsets"]["change SD ratio, standardised difference above 0.5"], NL["subsets"]["change SD ratio, standardised difference above 0.8"]
v05 = lambda d: verdict_at(d["low"], d["high"], 0.95, 1.05)


def verdict_at(lo, hi, low, high):
    if lo >= low and hi <= high:
        return "no material change"
    if hi < low or lo > high:
        return "material"
    return "inconclusive"


assert abs(CTc["removed: 9 rows judged wrong"]["ratio"] - CTc["all"]["ratio"]) <= 0.001
assert abs(CTs["removed: 9 rows judged wrong"]["ratio"] - CTs["all"]["ratio"]) <= 0.001
assert s5["label_swap_null"]["ratio_97.5"] < HP[big]["ratio"] and s5["equal_true_sd_null"]["ratio_97.5"] < HP[big]["ratio"] < s5["predicted_from_mean_sd_link"]["ratio"]
assert MP["primary: CV ratio, final values"]["verdict_0.95_1.05"] == "no material change"
assert MP["primary: variability ratio, change from baseline"]["verdict_0.95_1.05"] == "inconclusive"

abstract = f"""**Background.** If a treatment helps some patients much more than others, outcomes may spread out more in the treated group than in the placebo group. We compared spread across placebo-controlled trials with results posted on ClinicalTrials.gov.

**Methods.** Randomised parallel-group trials; one primary continuous outcome per trial, automatically extracted. The protocol and code were deposited publicly on the day of analysis, before the planned comparison. We pooled the ratio of coefficients of variation (final values) and of standard deviations (changes from baseline) in multilevel models. No material change meant a 95% interval within 0.90 to 1.10 (0.95 to 1.05 added after review).

**Results.** The extraction failed its audit. An AI check of 80 rows judged {AU['wrong']} wrong in kind ({pc(rw['rate'])}; exact 95% CI {pc(rw['ci_low'])} to {pc(rw['ci_high'])}; planned limit 4 of 80), no person has checked any row, so all results are provisional. Of {n(F['trials downloaded'])} trials, {n(C['eligible trials'])} were eligible. The coefficient-of-variation ratio for final values was {est(a)} ({n(a['trials'])} trials) and the standard deviation ratio for changes {est(b)} ({n(b['trials'])}): no material change at 0.90 to 1.10; at 0.95 to 1.05 the second was inconclusive. Removing the flagged trials in the 80 sampled rows moved neither ratio by more than 0.001; unsampled errors are unbounded. Post hoc, the change ratio scaled by the absolute mean change was {est(cva)}, but in {pc(NZ['share_of_same_direction_not_above_half_sd'])} of the {n(NZ['same_direction'])} trials used a mean change lay within half a standard deviation of zero, where that ratio is unstable. The log standard deviation ratio rose with the log mean ratio (slope {rf['estimate']:.2f} for final values), so the coefficient-of-variation ratio over-corrects. Where groups differed by more than 0.5 standard deviations the change ratio was {est(HP[big])}, above arm-label swapping or equal-spread nulls (97.5th percentiles {s5['label_swap_null']['ratio_97.5']:.2f}, {s5['equal_true_sd_null']['ratio_97.5']:.2f}) and below the {s5['predicted_from_mean_sd_link']['ratio']:.2f} predicted by the mean-spread link.

**Conclusions.** Until a person checks the extraction these results are not findings about spread. If it holds, relative spread did not differ materially for final values, and for changes the answer depends on the scale of the ratio. Neither shows equal effects across patients.""" 

THIRD = (ROOT / "third_sample.txt").read_text(encoding="utf-8").strip()
words = len(re.sub(r"\*\*[A-Za-z]+\.\*\*", "", abstract).split())
assert words <= 350, words

t1 = "\n".join(
    f"| {label} | {n(d['trials'])} | {n(d['sponsors'])} | {est(d)} | {d['df']:.0f} | {pi(d)} | {d['tau2_sponsor']:.3f} | {d['tau2_trial']:.3f} |"
    for label, d in (("Coefficient-of-variation ratio, final values", a), ("Standard deviation ratio, changes", b)))

names = ["bounded scales excluded", "standard errors excluded", "groups matched by exact arm label only",
         "placebo or vehicle wording only", "ratios beyond 3-fold excluded", "skewed outcomes excluded"]
t2 = "\n".join("| " + " | ".join([nm.capitalize()] + [
    f"{est(S[k][nm])}; {n(S[k][nm]['trials'])}" if S[k].get(nm) else "not planned" for k in (CV, VR)]) + " |"
    for nm in names)

areas = sorted(set(Q[f"{CV}, by area"]) | set(Q[f"{VR}, by area"]))
t3 = "\n".join("| " + " | ".join([k] + [
    f"{est(Q[m + ', by area'][k])}; {n(Q[m + ', by area'][k]['trials'])}" if k in Q[m + ", by area"] else "too few"
    for m in (CV, VR)]) + " |" for k in areas)

drop = [("Trials downloaded", F["trials downloaded"]),
        ("Excluded: no primary outcome posted as a mean with SD or SE", F["trial excluded: no primary mean with SD or SE"]),
        ("Excluded: not parallel-group", F["trial excluded: not parallel-group"]),
        ("Excluded: no eligible row with both groups", F["trial excluded: no eligible row with both groups"]),
        ("Excluded: no identifiable placebo group", F["trial excluded: no identifiable placebo group"]),
        ("Excluded: cross-over wording", F["trial excluded: cross-over wording"]),
        ("Excluded: cluster wording", F["trial excluded: cluster wording"]),
        ("Eligible trials", C["eligible trials"])]
assert drop[0][1] - sum(v for _, v in drop[1:-1]) == drop[-1][1], "flow does not add up"
t4 = "\n".join(f"| {k} | {n(v)} |" for k, v in drop)
_ex_rows = []
for _lab, _blk in (("Last eligible primary outcome (revised rules)", EX["last_outcome"]),
                   ("Trimmed: 5% at each end removed, planned extraction", EX["trimmed_planned"]),
                   ("Trimmed: 5% at each end removed, revised extraction", EX["trimmed_revised"])):
    _cells = []
    for _k in (CV, VR):
        _d = _blk[_k]
        _cells.append(f"{est(_d)}; {n(_d['trials'])}; {_d['verdict']}")
    _ex_rows.append("| " + " | ".join([_lab] + _cells) + " |")
t_extra = "\n".join(_ex_rows)

rows5 = [CVA, "change CV ratio, both means above 0.5 SD", "change CV ratio, both means above 1.0 SD",
         "change: SD ratio at equal means", "final: SD ratio at equal means", big, bign,
         "change SD ratio, standardised difference above 0.8", "change SD ratio, difference above 0.8, no bounded scales",
         "final CV ratio, standardised difference above 0.5", "final CV ratio, standardised difference above 0.8"]


def cell(block, k):
    v = block[k]
    if isinstance(v, dict):
        return f"{est(v)}; {n(v['trials'])}"
    lo, hi = block[k + ", interval"]
    return f"{v:.3f} ({lo:.3f} to {hi:.3f})"


t5 = "\n".join(f"| {k[0].upper() + k[1:]} | {cell(HP, k)} | {cell(HR, k)} |" for k in rows5)

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

fig_rows = [("Final values: CV ratio", a, a2), ("Changes: SD ratio", b, b2), ("Changes: CV ratio (post hoc)", HP[CVA], HR[CVA]),
            ("Changes: SD ratio, difference > 0.5 (post hoc)", HP[big], HR[big]),
            ("Changes: same, no bounded scales (post hoc)", HP[bign], HR[bign])]
fig, ax = plt.subplots(figsize=(8, 3.6), dpi=300)
ax.axvspan(0.90, 1.10, color="0.9")
ax.axvline(1, color="0.5", lw=0.8)
for i, (_, x, y) in enumerate(fig_rows):
    for d, off, mark, col in ((x, -0.14, "o", "black"), (y, 0.14, "s", "tab:blue")):
        ax.plot([d["low"], d["high"]], [i + off] * 2, color=col, lw=1.2)
        ax.plot(d["ratio"], i + off, mark, color=col, ms=4)
ax.set_yticks(range(len(fig_rows)), [r[0] for r in fig_rows])
ax.invert_yaxis()
ax.set_xscale("log")
ax.set_xticks([0.8, 0.9, 1.0, 1.1, 1.2, 1.3], ["0.8", "0.9", "1.0", "1.1", "1.2", "1.3"])
ax.minorticks_off()
ax.set_xlabel("Ratio, treatment / placebo")
fig.tight_layout()
fig.savefig(ROOT / "figure1.png")

# ---- tables added after the review of 22-23 December 2026
fl = AU["flagged"]
t_flag = "\n".join(f"| {r['row']} | {r['nct']} | {r['type']} | {r['reason']}{' (most arguable call)' if r['arguable'] else ''} |"
                   for r in fl if r["verdict"] == "wrong")
t_doubt = "\n".join(f"| {r['row']} | {r['nct']} | {r['type']} | {r['reason']} |" for r in fl if r["verdict"] == "doubtful")
assert t_flag.count("\n") + 1 == AU["wrong"] and t_doubt.count("\n") + 1 == AU["doubtful"]


def span(d):
    return f"{d['ratio']:.3f} ({d['low']:.3f} to {d['high']:.3f}), {d['verdict']}"


rows_c = []
for label, blk in (("CV ratio, final values", CTc), ("SD ratio, changes", CTs)):
    r11, r20 = key(blk, "random removal of 11"), key(blk, "random removal of 20")
    w11 = [v for k, v in blk.items() if k.startswith("worst case, 11")]
    w20 = [v for k, v in blk.items() if k.startswith("worst case, 20")]
    rows_c += [
        f"| {label} | Latest revised extraction, all trials | {n(blk['all']['trials'])} | {span(blk['all'])} |",
        f"| {label} | The {AU['wrong']} trials judged wrong removed | {n(blk['removed: 9 rows judged wrong']['trials'])} | {span(blk['removed: 9 rows judged wrong'])} |",
        f"| {label} | The {AU['wrong']} wrong and {AU['doubtful']} doubtful trials removed | {n(blk['removed: 9 wrong and 12 doubtful']['trials'])} | {span(blk['removed: 9 wrong and 12 doubtful'])} |",
        f"| {label} | {pc(rw['rate'])} of trials removed at random, 100 draws | about {n(round(blk['all']['trials'] * (1 - rw['rate'])))} | middle 95% of estimates {r11['ratio_2.5']:.3f} to {r11['ratio_97.5']:.3f}; same verdict in {pc(r11['share_same_verdict'])} of draws |",
        f"| {label} | {pc(rw['ci_high'])} of trials removed at random, 100 draws | about {n(round(blk['all']['trials'] * (1 - rw['ci_high'])))} | middle 95% of estimates {r20['ratio_2.5']:.3f} to {r20['ratio_97.5']:.3f}; same verdict in {pc(r20['share_same_verdict'])} of draws |",
        f"| {label} | Worst case: the {pc(rw['rate'])} of trials with the highest, or the lowest, effects removed | {n(w11[0]['trials'])} | {w11[0]['ratio']:.3f} ({w11[0]['low']:.3f} to {w11[0]['high']:.3f}), {w11[0]['verdict']}; or {w11[1]['ratio']:.3f} ({w11[1]['low']:.3f} to {w11[1]['high']:.3f}), {w11[1]['verdict']} |",
        f"| {label} | Worst case: the {pc(rw['ci_high'])} with the highest, or the lowest, effects removed | {n(w20[0]['trials'])} | {w20[0]['ratio']:.3f} ({w20[0]['low']:.3f} to {w20[0]['high']:.3f}), {w20[0]['verdict']}; or {w20[1]['ratio']:.3f} ({w20[1]['low']:.3f} to {w20[1]['high']:.3f}), {w20[1]['verdict']} |"]
t_cont = "\n".join(rows_c)

nc = NL["label_swap_full_sample"]
t_null = "\n".join([
    f"| Negative control, arm labels swapped at random in every trial: CV ratio, final values | {nc['CV ratio, final values']['ratio_2.5']:.3f} to {nc['CV ratio, final values']['ratio_97.5']:.3f} | CI excluded 1 in {pc(nc['CV ratio, final values']['share_ci_excludes_1'])} of {NL['replicates']} replicates |",
    f"| Negative control: SD ratio, changes | {nc['SD ratio, changes']['ratio_2.5']:.3f} to {nc['SD ratio, changes']['ratio_97.5']:.3f} | CI excluded 1 in {pc(nc['SD ratio, changes']['share_ci_excludes_1'])} of {NL['replicates']} replicates |"] + [
    f"| Subset with standardised difference above {k}: observed {est(sb['observed'])}, {sb['observed']['trials']} trials | label swap {sb['label_swap_null']['ratio_2.5']:.3f} to {sb['label_swap_null']['ratio_97.5']:.3f}; equal true SD {sb['equal_true_sd_null']['ratio_2.5']:.3f} to {sb['equal_true_sd_null']['ratio_97.5']:.3f} | predicted from the mean-spread link {sb['predicted_from_mean_sd_link']['ratio']:.3f} |"
    for k, sb in ((0.5, s5), (0.8, s8))])

t_marg = "\n".join(
    f"| {name} | {v['ratio']:.3f} ({v['low']:.3f} to {v['high']:.3f}) | {v['verdict_0.90_1.10']} | {v['verdict_0.95_1.05']} |"
    for name, v in MP.items())

t_dev = """| Version | When (UTC; 17 December 2026 rows are repository commit times, later rows are dates) | Trigger | Change | Result of the AI check of 80 sampled rows |
|---|---|---|---|---|
| Frozen rules (`extract.py`) | frozen 18:51; planned results committed 19:04 | none | none | First sample: numbers matched in 80 of 80; at least 10 trials wrong in kind (limit 4) |
| Revised rules, version 2 (`extract_v2.py`) | 19:38, before the revised analysis was run | The first check | Pre-treatment measurements excluded; more wording for change scores; post-treatment rows treated as levels; clock times ignored; Bayesian and repeated-measures model estimates excluded | Second sample: 3 clearly wrong, 3 doubtful in a first AI check; a separate AI review judged the limit exceeded |
| Revised rules, version 3 (`extract_v3.py`) | 20:28, before it was run | The separate AI review | Rows naming a change used where present; baseline rows imply levels; shift outcomes are changes; means adjusted for baseline and before-treatment values excluded | Third sample: 9 wrong, 12 doubtful (limit 4); no further revision |
| Post hoc analyses (`posthoc.py`) | 20:28 | An AI reviewer had computed some of them first | Mean-scaled change ratio, ratio at equal means, subsets by standardised difference | not applicable |
| Post hoc robustness analyses (`robustness.py`) | 23 December 2026, local commit on 25 December 2026 | Independent review | Flagged-row table, contamination bounds, null simulations, narrower margin | not applicable |
| Post hoc sensitivity analyses (`extra_sensitivity.py`, Table E) | 25 December 2026, local commit | Second independent review | Last instead of first eligible primary outcome; 5% trimming at each end | not applicable |"""

manuscript = f"""# Do active treatments change the spread of outcomes? A meta-epidemiological study of placebo-controlled trials in a trial registry

**Authors:** [OWNER TO CONFIRM]
**Affiliations, ORCID, corresponding author:** [OWNER TO CONFIRM]

## Abstract

{abstract}

## Background

Trials report average differences. The same average benefit can arise from a similar effect in everyone or from large effects in some and none in others. If an effect were the same for every patient, on the scale measured, the treated and control groups would have the same standard deviation. Differences in spread have therefore been used as a signal of effects that differ between patients [1].

The signal has been examined within particular fields, for example antipsychotic drugs [3,4] and antidepressants [5]. Across medicine, Cortés and colleagues reviewed 208 parallel trials with any type of control and estimated a treated-to-control variance ratio of 0.89 (95% CI 0.81 to 0.97), about 0.94 (0.90 to 0.98) as a standard deviation ratio [6]. In 174 placebo-controlled diabetes trials, Kuss and colleagues found slightly more spread of HbA1c under treatment (difference in log standard deviations 0.037, 95% CI 0.004 to 0.069) [14]. Kulinskaya and Hoaglin have described within-trial variance ratios in Cochrane data [7].

We asked a narrower question at larger scale: in placebo-controlled trials registered with results, is the spread of the primary continuous outcome different under active treatment? Because treatments also move the mean, and the standard deviation often grows with the mean, we used a mean-scaled ratio for final values.

## Methods

**Protocol.** An AI system wrote the protocol and code. They were hashed, committed and deposited publicly (https://github.com/mahmood726-cyber/synthesis-outcome-spread-protocol, tag v1.0) before any treatment-placebo comparison of standard deviations, coefficients of variation or means was computed on the data. The statement that the deposit preceded the comparison rests on the authors' record, on the repository commit times and on the creation time of the public repository (18:58 UTC on 17 December 2026) as noted at the time; that creation time is the owner's repository record, not an external timestamp [OWNER TO CONFIRM]. The same AI system froze the protocol and later analysed the data. The freeze, the three versions of the extraction rules and the analyses all fell within one calendar day, 17 December 2026 (repository commits 18:51 to 20:39 UTC), so the pre-specification is thinner than a protocol deposited well before data collection. Before the deposit, the extraction code had read arm values to apply eligibility rules (group size, non-zero dispersion, sign of the mean), and extraction rules had been refined using counts and registry titles and descriptions. The study follows the reporting items for meta-epidemiological research [13] (completed checklist in the supplement). It has no registered protocol.

**Data.** One download on 17 December 2026 through the ClinicalTrials.gov API version 2 of the registry and its results database [8] of randomised interventional studies with posted results and a placebo-comparator arm. The registry query is stored in the data manifest (filter: randomised, interventional, with a placebo-comparator arm and results posted; registry data timestamp 17 December 2026 10:00 UTC), with the SHA-256 of each of the 36 downloaded files. The registry changes over time, so a new download will not reproduce these files exactly (Data and code availability).

**Eligibility.** Parallel-group randomised trials with a placebo-comparator arm. We used the first primary outcome, in registry order, posted as a mean with a standard deviation or standard error for both a placebo group and a treatment group of at least 10 participants each. Counts, percentages, pharmacokinetic measures and model-adjusted means were excluded by text rules. One comparison was taken per trial; with several treatment groups, the largest. Placebo groups had to be described as something inert. Standard errors were converted to standard deviations. The full rules, including how results groups were linked to protocol arms, are in the protocol.

**Estimands.** For final values with positive means on a ratio-compatible unit, the log ratio of coefficients of variation, treatment over placebo, with small-sample correction [9]. For changes from baseline, whose means can be near zero or negative, the log ratio of standard deviations. Each was judged separately.

**Model and decision rule.** Sponsor and trial random effects, fitted by restricted maximum likelihood, with cluster-robust (CR2) standard errors by sponsor and Satterthwaite degrees of freedom [10,11]. Ratios of 0.90 to 1.10 were set in advance as no material change: an interval wholly inside met that rule, wholly outside was material, and otherwise the result was inconclusive. After review we also report the verdicts at a narrower margin of 0.95 to 1.05 (post hoc). Verdicts are provisional while the extraction is unchecked. No adjustment was made for having two primary ratios.

**Checks.** A second implementation in R, using metafor [12], re-derived both primary ratios and agreed within the planned tolerance of 0.001. It was written by the same AI system and used the same extracted data, so it checks the model and not the extraction. The protocol set a limit of 4 wrong rows in 80 randomly drawn group rows, above which the extraction rules would be revised. A human check is planned: [HUMAN CHECK NOT YET DONE].

**Deviations from the protocol (Table D).** The planned error limit was 4 wrong rows in 80, above which the rules would be revised. The rules were revised twice, after results were seen, and still failed the limit in the latest AI-checked sample (Results, Extraction audit). We did not revise them again. The planned results remain primary and the latest revision is shown beside them.

**Table D. Versions of the extraction rules and analyses.**

{t_dev}

**Analyses added after review (post hoc).** For changes from baseline: the ratio of coefficients of variation using absolute means, where both groups changed in the same direction; the standard deviation ratio expected at equal means, from the regression of the log standard deviation ratio on the log mean ratio; and subsets defined by the observed standardised mean difference. An AI reviewer had computed some of these before we specified them. Selecting on observed differences can bias the result. After the independent review of 22 to 23 December 2026 we added (all post hoc): a table of the rows the AI check judged wrong, with an exact binomial interval for the wrong-in-kind rate; bounds on contamination (removal of the flagged trials, random removal at the observed and upper-limit rates, and worst-case removal of the most extreme effects, applied to the latest revised extraction); a negative control and two null simulations (200 replicates each, planned extraction): random swapping of the treatment and placebo labels within each trial, and simulation of equal true spread in both arms with the observed means and group sizes and selection on the simulated standardised difference; the verdicts at 0.95 to 1.05; and the share of trials with a mean change near zero.

## Results

**Extraction audit.** The extraction failed its own audit, and every estimate below is provisional. In the latest sample of 80 rows, an AI check against the raw registry records found the numbers copied correctly in all 80 but judged {AU['wrong']} rows wrong in kind ({pc(rw['rate'], 1)}; exact 95% CI {pc(rw['ci_low'], 1)} to {pc(rw['ci_high'], 1)}), against a planned limit of 4 of 80 (5%); one-sided exact P = {AU['p_value_rate_above_5pct_wrong']:.3f} for a rate above 5%. Setting aside the three most arguable calls leaves {AU['wrong_excluding_arguable']} ({pc(rwa['rate'], 1)}; {pc(rwa['ci_low'], 1)} to {pc(rwa['ci_high'], 1)}; P = {AU['p_value_rate_above_5pct_wrong_excluding_arguable']:.2f}), still above 4 but not statistically distinguishable from 5%. Counting the {AU['doubtful']} doubtful rows as wrong would give {AU['wrong'] + AU['doubtful']} ({pc(rwd['rate'], 1)}; {pc(rwd['ci_low'], 1)} to {pc(rwd['ci_high'], 1)}). The check was done by an AI system, not a person, and the three samples were different random draws; Table A lists the rows judged wrong, and the doubtful rows are in the supplement.

**Table A. Rows judged wrong in kind by the AI check of the third sample.**

| Row | Trial | Type posted | Reason |
|---|---|---|---|
{t_flag}

**Trials.** Table 1 shows the flow. The {n(C['eligible trials'])} eligible trials came from {n(C['sponsors'])} sponsors. Both groups were matched to protocol arms by exact label in {n(C['both groups matched by exact arm label'])}; the rest were linked by the other planned rules.

**Table 1. Flow of trials.**

| Step | Trials |
|---|---|
{t4}

**Primary results (Table 2).** Provisionally, both planned ratios met the rule for no material change at 0.90 to 1.10. The ratio for changes from baseline was above 1, with an interval excluding 1, so absolute spread was slightly greater under treatment, inside the margin set in advance. At the narrower margin of 0.95 to 1.05 (post hoc) the final-value ratio still met the rule, but the change ratio (upper limit {b['high']:.3f}) was inconclusive (Table M, supplement). Prediction intervals were wide. This is partly real variation: the estimated variances between sponsors and between trials are not negligible. It is also partly implausible registry values: with ratios beyond 3-fold excluded the change ratio was {est(b3)}, the variance between trials fell from {b['tau2_trial']:.3f} to {b3['tau2_trial']:.3f} and the prediction interval narrowed from {pi(b)} to {pi(b3)}, but this exclusion also removes any true extreme differences, so we cannot say how much of the width is error. The degrees of freedom are the Satterthwaite values of the cluster-robust model.

**Table 2. Primary results, treatment relative to placebo.**

| Ratio | Trials | Sponsors | Estimate (95% CI) | Degrees of freedom | 95% prediction interval | Variance between sponsors | Variance between trials |
|---|---|---|---|---|---|---|---|
{t1}

**Revised extraction (deviation).** The latest rules gave {n(C2['eligible trials'])} eligible trials. The coefficient-of-variation ratio was {est(a2)} in {n(a2['trials'])} trials and the change-from-baseline ratio {est(b2)} in {n(b2['trials'])}; without bounded scales the latter was {est(bnd2)} in {n(bnd2['trials'])} trials. All three provisional verdicts were unchanged.

**Secondary results.** The unscaled standard deviation ratio for final values was {est(fv)} in {n(fv['trials'])} trials. The log standard deviation ratio rose with the log ratio of means: slope {rf['estimate']:.2f} (95% CI {rf['low']:.2f} to {rf['high']:.2f}) for final values and {rc['estimate']:.2f} ({rc['low']:.2f} to {rc['high']:.2f}) for changes. A coefficient-of-variation ratio assumes a slope of 1, so it over-corrects for the observed relation. Results by therapy area are in Table 3; by outcome type and drug in the supplement. These are many comparisons without adjustment and should be read as descriptive.

**Table 3. Primary ratios by therapy area (estimate, 95% CI; trials).**

| Therapy area | Coefficient-of-variation ratio | Standard deviation ratio, changes |
|---|---|---|
{t3}

**Sensitivity analyses (Table 4).** Every planned analysis but one provisionally met the same rule as the primary. Excluding bounded scales, the change-from-baseline ratio was {est(bnd)}: its interval crosses 1.10, so it is inconclusive.

**Table 4. Sensitivity analyses (estimate, 95% CI; trials).**

| Analysis | Coefficient-of-variation ratio | Standard deviation ratio, changes |
|---|---|---|
{t2}

**Negative control.** Comparing two placebo groups within {pp['trials']} trials gave {est(pp)}. This interval is too wide to show whether the method is free of bias. The other planned control, duplicate same-treatment groups, had too few pairs.

**Scale and size of effect (post hoc, Table 5).** The change-from-baseline result depended on the scale. Relative to the absolute mean change, treatment groups were less spread; this remained material or inconclusive when means near zero were removed by requiring both to exceed half a standard deviation. The standard deviation ratio expected at equal means was {HP['change: SD ratio at equal means']:.3f} for changes and {HP['final: SD ratio at equal means']:.3f} for final values. In trials whose groups differed more on average, the change standard deviation ratio was higher. In {pc(NZ['share_of_same_direction_not_above_half_sd'])} of the {n(NZ['same_direction'])} change-from-baseline trials whose two mean changes had the same sign, the mean change in at least one group was within 0.5 standard deviations of zero ({n(NZ['same_direction_both_above_half_sd'])} had both above). The mean-scaled ratio is unstable for these trials, which is why the first row of Table 5 should not be read as a finding on its own. Figure 1 shows the main estimates.

**Contamination, nulls and margins (post hoc).** Removing the {AU['wrong']} trials judged wrong changed neither primary ratio by more than 0.001 in the latest revised extraction (Table B). Random removal of trials at the observed wrong rate, or at its upper exact limit, kept the final-value verdict in every draw and the change verdict in {pc(key(CTs, 'random removal of 11')['share_same_verdict'])} and {pc(key(CTs, 'random removal of 20')['share_same_verdict'])} of draws. Contamination concentrated in the most extreme effects could move the verdicts: removing the most extreme {pc(rw['rate'])} of trials at either end gave change ratios from {[v for k, v in CTs.items() if k.startswith('worst case, 11')][0]['ratio']:.3f} to {[v for k, v in CTs.items() if k.startswith('worst case, 11')][1]['ratio']:.3f}. The negative control and the subset nulls are in Table N. Swapping arm labels at random gave ratios centred on 1 with the confidence interval excluding 1 in {pc(nc['CV ratio, final values']['share_ci_excludes_1'])} and {pc(nc['SD ratio, changes']['share_ci_excludes_1'])} of replicates, so the model's intervals are close to calibrated under that null. The rise of the change standard deviation ratio with the cut-off (1.094 and 1.141, and 1.194 and 1.258 without bounded scales, which were not simulated) is not what selection on the size of the difference alone produces: neither null reached the observed ratios in the two main subsets, and the highest values reached by either null were {max(s5['label_swap_null']['ratio_97.5'], s5['equal_true_sd_null']['ratio_97.5']):.2f} and {max(s8['label_swap_null']['ratio_97.5'], s8['equal_true_sd_null']['ratio_97.5']):.2f} at the 97.5th percentile. The observed ratios were, however, below what the link between mean and spread in the same trials predicts ({s5['predicted_from_mean_sd_link']['ratio']:.2f} and {s8['predicted_from_mean_sd_link']['ratio']:.2f}), so the rise is compatible with the mean-spread relation rather than with a greater spread of true effects. The nulls assume normally distributed data and, for the equal-spread null, independence of spread from the mean; they do not model sponsor clustering.

**Table B. Contamination bounds, latest revised extraction (estimate, 95% CI, verdict).**

| Ratio | Scenario | Trials | Result |
|---|---|---|---|
{t_cont}

**Table N. Negative control and nulls, planned extraction.**

| Analysis | 2.5th to 97.5th percentile of the null | Comparison |
|---|---|---|
{t_null}

**Outcome choice and trimming (post hoc, Table E).** Taking the last instead of the first eligible primary outcome changed the outcome used in {n(EX['last_outcome']['trials_with_different_outcome'])} of {n(EX['last_outcome']['eligible_last'])} trials; both verdicts at 0.90 to 1.10 were unchanged. Removing the 5% of trials at each end of the log ratio, which also removes some real extremes and so narrows the intervals, left both verdicts unchanged in both extractions. These checks do not address extraction errors that lie within the trimmed range.

**Table E. One-outcome and trimmed sensitivity analyses (estimate, 95% CI; trials; verdict at 0.90 to 1.10).**

| Analysis | CV ratio, final values | Variability ratio, change from baseline |
|---|---|---|
{t_extra}

**Table 5. Post hoc analyses, planned and latest revised extraction (estimate, 95% CI; trials).**

| Analysis | Planned | Revised |
|---|---|---|
{t5}

![Treatment-to-placebo ratios of outcome spread on a log scale, with the margin of 0.90 to 1.10 shaded. The final-value ratio and the change standard deviation ratio lie inside the margin; the change ratio scaled by the mean lies below it; the ratios for trials with larger mean differences lie around or above its upper edge.](figure1.png)

**Figure 1.** Main estimates with 95% confidence intervals, planned (circles) and latest revised extraction (squares). The shaded band is the margin for no material change.

## Discussion

All statements here are provisional because the extraction failed its audit and no person has checked it. If the extraction holds, the average relative spread of the primary final-value outcome under treatment was close to that under placebo. For changes from baseline the answer depends on what is held fixed. Standard deviations were similar, a little higher under treatment (inside 0.90 to 1.10 but not inside 0.95 to 1.05), and close to equal after adjustment for the difference in means; relative to the mean change, spread was lower under treatment, as has been reported for antipsychotic trials (a coefficient of variation ratio of 0.86 for total symptoms in the review cited [4]). That mean-scaled ratio is unstable for the large share of trials with a mean change near zero. Among trials with larger average differences, standard deviations were higher under treatment by an amount our rule cannot call immaterial or material. Selection on the size of the difference did not by itself produce this rise in our simulations, but the rise was smaller than the link between mean and spread in the same trials predicts. We therefore do not read it as evidence that true effects spread out where treatments work; that explanation, which we raised before the simulations, is untested.

The earlier cross-medicine estimate of 0.89 is a variance ratio, about 0.94 (0.90 to 0.98) as a standard deviation ratio [6]; our change-from-baseline standard deviation ratio (1.051, 1.020 to 1.082) lies on the other side of 1. The studies differ in source, years, comparators and outcome selection, and we cannot say which explains the gap. In a targeted PubMed search on 23 December 2026 (strings and PMIDs in the supplement) we found within-field analyses and the cross-medicine reviews cited here but no earlier analysis that used registry results across all specialties or that compared mean-scaled and unscaled spread in the same trials. The search was limited to PubMed titles and abstracts, so this is not a claim of absolute novelty. For research, the main implication is that registry results should not be used for analyses of spread without a person-checked extraction sample; the study has no direct implication for clinical practice.

**What this does not show.** Equal standard deviations do not imply equal effects. Effects can differ between patients without changing the spread, for example if those who benefit most start from the worst values. Nor does unequal spread alone show differing effects, because scale limits and links between mean and variance can produce it. The average over trials also says nothing about a particular trial; the prediction intervals are wide.

**Bounded scales.** Many outcomes are rating scales with a floor and a ceiling, which can compress spread when a group moves towards one end. Without them, change-from-baseline outcomes showed more spread under treatment, and the estimate was above 1.10 with an interval crossing it (inconclusive at 0.90 to 1.10, material at 0.95 to 1.05).

**Limitations.** Each is classed F (addressed by analysis or text in this version), H (needs a person) or X (fundamental to the design or data, or cannot be fixed after the fact).

- **H, and X if the check still fails.** Extraction was automated, all three versions failed the planned error limit on an AI check, the revisions were made after results were seen, and no person has checked any version. If a person's check of the latest sample still finds more than 4 wrong rows, the paper cannot make a finding about outcome spread and must be recast as a report of why registry extraction fails.
- **F.** Relative and absolute measures of spread disagree for changes from baseline, and neither is scale-free across mixed outcomes; both are reported, with the mean-spread slope.
- **F.** Selection on observed differences can bias the subsets; null simulations were added, but they assume normal data and do not model sponsor clustering.
- **X.** Averaging across unlike drugs and diseases, including treatments with little effect, can hide differences in particular ones.
- **F.** Implausible values posted in the registry remain in the primary data; their influence is shown by the 3-fold exclusion, by 5% trimming at each end (Table E) and by the contamination bounds, which cannot bound errors that the AI check missed.
- **X.** About 8 in 10 downloaded trials contributed nothing, mostly because no primary outcome was posted as a mean with a standard deviation or error. The results do not describe all placebo-controlled trials, and unregistered trials and trials without posted results are absent.
- **H.** The registry does not link results groups to protocol arms; {n(C['eligible trials'] - C['both groups matched by exact arm label'])} of the {n(C['eligible trials'])} eligible trials were linked by rules other than an exact label, and a person should spot-check them.
- **H.** Change and final values were told apart from free text. Mislabelled standard errors and standard deviations, and count outcomes missed by the text rules, may remain.
- **F.** One outcome per trial was used (the first eligible primary outcome in registry order), which may favour the scale the sponsor listed first. Using the last eligible primary outcome instead changed the outcome in {n(EX['last_outcome']['trials_with_different_outcome'])} trials and did not change either verdict (Table E).
- **F.** The planned negative control (two placebo groups) was uninformative; the arm-label swap gives a calibration of the pipeline's null but not of the extraction.
- **H.** The second implementation was written by the same AI system on the same extracted data, so it checks the model, not the eligibility rules; an independent reimplementation of the rules is needed.
- **F.** The margin of 0.90 to 1.10 is a judgement; verdicts at 0.95 to 1.05 are also given.
- **X.** Pre-specification was thin: protocol freeze, three rule versions and the analyses occurred on one calendar day, and one AI system did all of it.

## Data and code availability

Protocol, code and the data manifest: https://github.com/mahmood726-cyber/synthesis-outcome-spread-protocol (tag v1.0). The source data are public on ClinicalTrials.gov. The raw download is {len(M['files'])} compressed files ({sum(f['bytes'] for f in M['files'].values()) / 1e6:.0f} MB) taken on 17 December 2026 (registry data timestamp {M['api_version']['dataTimestamp']} UTC); they are not in the repository, only their SHA-256 values. Because the registry is updated continuously and the API gives no historical snapshot, running `code/download.py` again will give different files; the study can be re-run exactly only from the original files. We therefore plan to deposit the raw files and the extracted pairs in a public repository with a DOI: [REPOSITORY AND DOI TO BE ADDED, OWNER TO CONFIRM]. Results files (`results/*.json`) are in the repository. Licence: [OWNER TO CONFIRM].

## Relation to other work by the authors

A separate study from the same project, on reference values for standard deviations, uses the same registry and part of the same download code, with a different question, sample and analysis: [OWNER TO CONFIRM its status and citation].

## Declarations

**AI use:** An AI system (Claude, Anthropic) designed the study, wrote the code, ran the analysis and drafted this text: [OWNER TO CONFIRM model versions, and add the review actually done by the authors].
**Ethics:** Public summary data only; no individual participant data.
**Funding:** [OWNER TO CONFIRM]
**Competing interests:** [OWNER TO CONFIRM]. If the author submitting is an editor of the target journal, an independent editor must handle the paper.
**Contributions:** [OWNER TO CONFIRM]

## References

1. Mills HL, Higgins JPT, Morris RW, Kessler D, Heron J, Wiles N, et al. Detecting heterogeneity of intervention effects using analysis and meta-analysis of differences in variance between trial arms. Epidemiology. 2021;32:846-854. doi:10.1097/EDE.0000000000001401
2. Kulinskaya E, Hoaglin DC. Alternatives to mean-difference-based inference when arm-level variances differ within studies. Stat Med. 2026;45:e70859. doi:10.1002/sim.70859
3. Winkelbeiner S, Leucht S, Kane JM, Homan P. Evaluation of differences in individual treatment response in schizophrenia spectrum disorders. JAMA Psychiatry. 2019;76:1063. doi:10.1001/jamapsychiatry.2019.1530
4. McCutcheon RA, Pillinger T, Mizuno Y, Montgomery A, Pandian H, Vano L, et al. The efficacy and heterogeneity of antipsychotic response in schizophrenia: a meta-analysis. Mol Psychiatry. 2021;26:1310-1320. doi:10.1038/s41380-019-0502-5
5. Munkholm K, Winkelbeiner S, Homan P. Individual response to antidepressants for depression in adults: a meta-analysis and simulation study. PLoS One. 2020;15:e0237950. doi:10.1371/journal.pone.0237950
6. Cortés J, González JA, Medina MN, Vogler M, Vilaró M, Elmore M, et al. Does evidence support the high expectations placed in precision medicine? A bibliographic review. F1000Res. 2018;7:30. doi:10.12688/f1000research.13490.5
7. See reference 2.
8. Zarin DA, Tse T, Williams RJ, Califf RM, Ide NC. The ClinicalTrials.gov results database: update and key issues. N Engl J Med. 2011;364:852-860. doi:10.1056/NEJMsa1012065
9. Nakagawa S, Poulin R, Mengersen K, Reinhold K, Engqvist L, Lagisz M, et al. Meta-analysis of variation: ecological and evolutionary applications and beyond. Methods Ecol Evol. 2015;6:143-152. doi:10.1111/2041-210X.12309
10. Tipton E. Small sample adjustments for robust variance estimation with meta-regression. Psychol Methods. 2015;20:375-393. doi:10.1037/met0000011
11. Pustejovsky JE, Tipton E. Small-sample methods for cluster-robust variance estimation and hypothesis testing in fixed effects models. J Bus Econ Stat. 2018;36:672-683. doi:10.1080/07350015.2016.1247004
12. Viechtbauer W. Conducting meta-analyses in R with the metafor package. J Stat Softw. 2010;36(3). doi:10.18637/jss.v036.i03
13. Murad MH, Wang Z. Guidelines for reporting meta-epidemiological methodology research. Evid Based Med. 2017;22:139-142. doi:10.1136/ebmed-2017-110713
14. Kuss O, Opitz ME, Brandstetter LV, Schlesinger S, Roden M, Hoyer A. How amenable is type 2 diabetes treatment for precision diabetology? A meta-regression of glycaemic control data from 174 randomised trials. Diabetologia. 2023;66:1622-1632. doi:10.1007/s00125-023-05951-2
"""

# one reference list without the duplicate entry 7
manuscript = manuscript.replace("7. See reference 2.\n", "")
manuscript = manuscript.replace("in Cochrane data [7].", "in Cochrane data [2].")
for old in range(8, 15):
    manuscript = manuscript.replace(f"\n{old}. ", f"\n{old - 1}. ")
for old, new in (("[8]", "[7]"), ("[9]", "[8]"), ("[10,11]", "[9,10]"), ("[12]", "[11]"), ("[13]", "[12]"), ("[14]", "[13]")):
    manuscript = manuscript.replace(old, new)

sup = ["# Supplement: primary ratios by outcome type and by drug", "",
       "Estimate (95% CI); trials; sponsors. Strata are shown with at least 10 trials and 5 sponsors. No adjustment for multiple comparisons.", ""]
for m in (CV, VR):
    for by in ("family", "drugs"):
        sup += [f"## {m.capitalize()}, by {'outcome type' if by == 'family' else 'intervention term'}", "",
                "| Stratum | Estimate (95% CI) | Trials | Sponsors |", "|---|---|---|---|"]
        sup += [f"| {k} | {est(v)} | {v['trials']} | {v['sponsors']} |" for k, v in Q[f"{m}, by {by}"].items()]
        sup.append("")

sup += ["# Supplement part 2: audit, margins, literature search and reporting checklist", "",
        "## Rows the AI check judged doubtful (third sample)", "", "| Row | Trial | Type posted | Reason |", "|---|---|---|---|", t_doubt, "",
        "## Table M. Verdicts at the planned margin (0.90 to 1.10) and the narrower margin (0.95 to 1.05, post hoc), planned extraction", "",
        "| Analysis | Estimate (95% CI) | Verdict at 0.90 to 1.10 | Verdict at 0.95 to 1.05 |", "|---|---|---|---|", t_marg, "",
        "## Registry query", "",
        f"ClinicalTrials.gov API version 2, `studies` endpoint, registry data timestamp {M['api_version']['dataTimestamp']} UTC, downloaded 17 December 2026. Filter: `{M['query']['filter.advanced']}`; aggregate filter `{M['query']['aggFilters']}`; {M['studies']:,} studies returned.", "",
        "## Literature search (23 December 2026, PubMed, titles and abstracts only)", "",
        "| String | Hits |", "|---|---|",
        "| variability ratio treatment placebo meta-analysis variance heterogeneity of treatment effect | 13 |",
        "| coefficient of variation ratio randomised trials treatment arm placebo arm individual response | 1 |",
        "| antipsychotic heterogeneity of response variability ratio coefficient of variation meta-analysis | 2 (PMIDs 31471576, 31766049) |",
        "| differences in variance between trial arms | 1,705 (first 15 read; PMID 34432720) |",
        '| "variability ratio" OR "coefficient of variation ratio" OR "log variability ratio" randomized trials | 19 |',
        "| treatment effect heterogeneity \"variance ratio\" placebo-controlled trials ClinicalTrials.gov | 0 |", "",
        "Comparators identified (PMIDs): 31143439, 37338539, 34432720, 43135957, 31158853, 31471576, 31766049, 35524614, 32853222, 33175895, 32750615, 36247926, 33482243, 34374418, 39613126, 38285880. EMBASE, PsycINFO, Scopus and preprint servers were not searched.", "",
        "## Completed reporting checklist: meta-epidemiological studies (Murad and Wang [13], Table 1)", "",
        "Item wording follows Table 1 of the guideline. Status: Met, Partly met, Not applicable, or Owner (needs the owner).", "",
        "| Item | Where | Status |", "|---|---|---|"] + [
    f"| {a} | {b_} | {c} |" for a, b_, c in [
        ("Title: identify as a meta-epidemiologic study", "Title", "Met"),
        ("Abstract: structured summary (background, goal, sources, selection, synthesis, results, limitations, conclusions, implications)", "Abstract", "Partly met: limitations are given as the extraction failure; implications are in the Discussion"),
        ("Rationale in the context of what is known", "Background", "Met"),
        ("Objectives and the hypothesis tested", "Background, last paragraph; Abstract", "Met: hypothesis is that the treatment-to-placebo ratio of spread differs from 1"),
        ("Protocol: whether it exists and where", "Methods, Protocol", "Met: public deposit, tag v1.0; not registered; timing caveat stated"),
        ("Eligibility criteria with rationale", "Methods, Eligibility", "Met"),
        ("Information sources, dates of coverage, search date", "Methods, Data; Registry query above", "Met"),
        ("Full search strategy", "Registry query above", "Met: registry filter, not a bibliographic search"),
        ("Study selection process (reviewers)", "Methods, Eligibility", "Not applicable: automated; the AI check is described in Methods and Results"),
        ("Data collection process", "Methods; Table D", "Partly met: automated rules, AI check only; human check not done"),
        ("Data items and assumptions", "Methods, Eligibility and Estimands", "Partly met: full rules are in the protocol and code"),
        ("Risk of bias in individual studies", "not assessed", "Not applicable to this question; stated here"),
        ("Summary measures with meaning and direction", "Methods, Estimands", "Met"),
        ("Synthesis methods, assumptions, additional analyses with prespecified or post hoc status", "Methods, Model; post hoc paragraph", "Met"),
        ("Results: study selection numbers, flow, inter-reviewer agreement", "Table 1; Table A", "Partly met: no second human reviewer; AI-check error rate given with exact interval"),
        ("Study characteristics with citations", "Tables 3 and supplement", "Partly met: per-trial data to be deposited with the raw files [OWNER TO CONFIRM]"),
        ("Risk of bias within studies", "not assessed", "Not applicable"),
        ("Results of individual studies", "Deposit of extracted pairs", "Owner: deposit pending"),
        ("Synthesis of results with precision and consistency; validity of assumptions", "Table 2 (with degrees of freedom, variances, prediction intervals); Table N", "Met"),
        ("Additional analyses", "Tables 3, 4, 5, B, N, M", "Met"),
        ("Summary of evidence and comparison with existing knowledge; certainty", "Discussion", "Met: certainty stated as provisional"),
        ("Limitations at the methodology level", "Limitations (classed F, H, X)", "Met"),
        ("Conclusions, implications for research and practice", "Discussion, Abstract", "Met"),
        ("Funding and role of funders", "Declarations", "Owner: [OWNER TO CONFIRM]")]]
(ROOT / "manuscript.md").write_text(manuscript, encoding="utf-8")
(ROOT / "supplement.md").write_text("\n".join(sup), encoding="utf-8")
print("abstract words", words, "| manuscript words", len(manuscript.split()))
