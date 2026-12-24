# Protocol 42: do randomised treatments change the spread of outcomes, not only the average?

Drafted and completed by an AI system, 17 December 2026, **before any treatment-versus-placebo comparison of standard
deviations, coefficients of variation or means was computed, printed or looked at**. Frozen by FREEZE.md (file
hashes and a local git commit). It is not yet publicly deposited, so the timestamp is not externally verifiable.

The code in `code/` is part of this protocol. Where a sentence here and the code disagree, the code governs and the
difference must be reported as a deviation.

## Question
In placebo-controlled trials across medicine, does the variability of continuous outcomes differ between the treatment
and placebo groups?

## Prior work and claim
See NOVELTY.md. A cross-medicine variance-ratio review of 208 published trials with any control exists (Cortés et al.,
PMID 31143439). This study is larger, registry-based, placebo-controlled and mean-scaled. No "first" claim.

## Data
ClinicalTrials.gov API v2, one download on 17 December 2026: randomised interventional studies with posted results and
a placebo-comparator arm (query, API data timestamp and SHA-256 of every file in `data/manifest.json`; 17,944 studies).
Raw files are kept locally and are not committed.

## Eligibility and extraction (`rules.py`, `extract.py`)

**Trial.** Allocation randomised, study type interventional, intervention model exactly PARALLEL, at least one arm of
registry type PLACEBO_COMPARATOR. Excluded if the brief or official title says cross-over, or an arm label describes a
sequence ("then", "sequence", "placebo first", "followed by placebo", "first intervention"), or the titles or
descriptions say cluster-randomised. Healthy-volunteer and early-phase trials are not excluded.

**Outcome.** Primary outcome measures in registry order; the first with at least one eligible row is used (one
comparison per trial). Parameter type MEAN with dispersion "Standard Deviation" or "Standard Error"; analysed units, if
stated, are participants. Titles starting with a baseline/screening/pre-treatment value, or naming an open-label or
extension study, period or phase, are skipped. Rows are excluded if they are counts or percentages of people, counts of
events ("number(s)/count(s)/frequency of", lesion/episode/event/attack/seizure/exacerbation counts, annualised rates),
pharmacokinetic, described as model-adjusted (least-squares, adjusted or marginal means), or a baseline value (the row
names baseline, screening or pre-treatment and has no word for change or a later time).

**Row.** Among eligible rows of the chosen measure: if every row title states a time, the latest; otherwise the first.

**Placebo group** (results groups are not linked to protocol arms in the registry, so in this order): (a) title equals
the label of a placebo-comparator arm; (b) title is a placebo word with no other intervention name; (c) "X + placebo"
where another group is "X + something"; (d) two results groups and two arms, one of them placebo-comparator, and the
other group is identified. A placebo group is kept only if its title or a placebo-comparator arm (label, description,
intervention names) says placebo, vehicle, sugar pill, sham, saline, sodium chloride, sterile water or dextrose. With
several placebo groups, the one with most analysed.

**Treatment group.** Matched by exact label to an EXPERIMENTAL arm, or by an intervention name found only in
experimental arms, or by rule (d); if none, a group matched to an ACTIVE_COMPARATOR arm. Total, overall, "all ...",
pooled, open-label, extension, run-in, baseline, untreated, non-randomised, healthy-control and placebo-then-drug
sequence groups are never used. With several treatment groups: most analysed; if tied, the highest dose written in the
titles when all tied titles give one in the same unit family; otherwise the first.

**Numbers.** At least 10 analysed per group; SD or SE greater than zero. SD = SE x square root of the number analysed
for that row.

**Change or final value.** The row title decides if it names a change (change, reduction, decrease, increase,
difference from baseline, improvement, gain, delta, ratio to baseline, fold change) or an end value; then the outcome
title and unit; then an explicit "change from baseline" in the time frame or description; otherwise final value.

## Primary estimands (two, each judged separately)
1. **CV ratio, final values**: ln of the treatment/placebo ratio of coefficients of variation, with the small-sample
   correction and variance of Nakagawa et al. (2015; arms independent, no mean-SD correlation term). Needs both means
   above zero and a unit that is not a z-score, T-score, standard deviation score, logarithm, temperature in degrees,
   decibel, logMAR or dioptre.
2. **Variability ratio, change from baseline**: ln(SD treatment / SD placebo) with the same correction;
   variance 1/(2(n1-1)) + 1/(2(n0-1)). Means near zero or negative do not matter here.

**Model.** ln ratio = mean + sponsor effect + trial effect + sampling error (lead sponsor name; REML). Standard error:
CR2 cluster-robust on sponsor with Satterthwaite degrees of freedom. Results are back-transformed. A 95% prediction
interval uses t on the same degrees of freedom and sqrt(sponsor variance + trial variance + SE squared).

## Decision rule (each of the two primary ratios)
95% interval wholly within 0.90 to 1.10 (limits included): "no material change in spread on average". Wholly below 0.90
or wholly above 1.10: "material". Otherwise "inconclusive". No multiplicity adjustment. The two verdicts are reported
side by side and are not combined. Equal average spread does **not** show that effects are equal between patients, and
unequal spread does not by itself show effects that differ between patients (scale limits and mean-variance links can
produce it). The paper will say both.

## Secondary (all reported; none changes a primary verdict)
- Each primary ratio by therapy area (first match in a fixed priority list of MeSH top-level condition terms), by
  outcome family (first matching keyword rule) and by intervention MeSH term. A trial with several intervention terms
  counts in each. A stratum is reported only with at least 10 trials and 5 sponsors.
- Variability ratio for final values (the plain ratio beside the CV ratio).
- Variability ratio regressed on the log ratio of means, separately for final and change outcomes, using trials whose
  two means are non-zero with the same sign.
- Sensitivities for each primary ratio: bounded scales excluded (title or unit says score, scale, points, index,
  questionnaire, inventory, VAS, rating or percent); trials with standard errors excluded; only groups matched by exact
  arm label; only placebo, vehicle or sugar-pill wording; ratios beyond 3-fold either way excluded; and, for the CV
  ratio only, skewed outcomes excluded (either mean under twice its SD).
- Negative controls: variability ratio for two placebo groups in one outcome (first in registry order over second), and
  for two groups with the same dosed treatment whose titles differ only by numbering or cohort/part labels. Reported
  if at least 10 pairs from 5 sponsors; otherwise "not estimable".

## Checks
- `check.R` (metafor `rma.mv` plus a closed-form CR2 written separately) re-derives the two primary ratios. Agreement
  required: ratio and limits within 0.001. It was written by the same AI system, and it reads the pairs produced by
  `extract.py`, so it checks the model, not the extraction.
- Human check (about 3 hours, not yet done): 80 arm rows drawn with seed "n4-2026-12" against the registry web page
  (`results/human_check_80.csv`, written by `analyse.py`). Also record whether group role and change/final are right.
  If more than 4 of 80 rows are wrong in any respect, extraction is revised and the revision reported as a deviation.

## Run order after the freeze
`python code/extract.py --values`, `python code/analyse.py`, `Rscript code/check.R data/pairs.json results/check.json`.
The first two refuse to run if a frozen file has changed.

## Eligible numbers seen before the freeze
In `results/counts.json` (counts only). Extraction rules were refined after looking at these counts and at outcome, row,
group and arm **titles and descriptions**; no mean, SD, SE or ratio was displayed.

## Known limits, accepted before results
Group roles are partly inferred from titles. Change and final values are told apart from text. Mislabelled SE/SD affects
both arms of a measure and largely cancels in a ratio only when group sizes are similar. Means of counts that the text
rules miss, and censored times posted as means, can remain. About 8 in 10 downloaded trials contribute nothing, mostly
because no primary outcome is posted as a mean with SD or SE, so results do not describe all placebo trials.

## Relation to study 40
Same source and part of the download code. The question, estimand, sample and analysis differ; both papers will say so.

## Changes from the draft of 17 December 2026
1. Title and question narrowed to placebo-controlled trials; prior cross-medicine work named.
2. Download restricted to studies with a placebo-comparator arm (query given).
3. Rules added for linking results groups to protocol arms (draft assumed the registry type was enough).
4. Placebo must also be named as something inert: excludes usual care, education and active comparators registered as
   placebo. Added sensitivity: placebo, vehicle or sugar pill only.
5. Active-comparator group allowed only when no experimental group is available.
6. Skipped group and outcome types listed (pooled, open-label, extension, baseline, sequence groups).
7. "Parallel-group" made exact; cross-over and cluster detected by stated words.
8. Row choice (latest stated time, else first) and dose tie-break defined.
9. "Percentages or counts posted as means", "least-squares means", pharmacokinetic outcomes turned into text rules.
10. Change/final classification defined; non-ratio units listed for the CV ratio.
11. Effect-size formulas, variance components, CR2/Satterthwaite correction and prediction interval specified.
12. "Mechanism" replaced by intervention MeSH term: the registry has no usable mechanism field.
13. "Active-same-dose duplicate groups" defined; minimum number to report added.
14. Minimum stratum size, mean-ratio covariate rule, and two further sensitivities (exact-label groups; beyond 3-fold)
    added; variability ratio for final values added as secondary.
15. Second implementation named, with an agreement tolerance; human-check failure rule added.
16. "Before freezing" list replaced: a second AI search was done (NOVELTY.md); a human second reader has not searched;
    public deposit is the owner's decision.
