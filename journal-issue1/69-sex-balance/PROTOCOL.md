# Study 69: are female/male splits between trial arms on ClinicalTrials.gov more lopsided than chance?

AI-drafted protocol, 17 December 2026. Frozen (PROTOCOL.sha256) before any outcome was computed in the primary sample.
It is a screen of registry entries in aggregate. It cannot show misconduct, no trial will be named or listed,
and no result will be read as evidence about any single trial.

## Question
Among randomised, parallel, two-arm trials with posted results, is the number with an exact two-sided p < 0.01
for sex by arm larger than the number expected if sex were allocated by chance?

## Eligibility (code/common.py is the definition)
Included: results posted; allocation RANDOMIZED; model PARALLEL; two arm groups, two flow groups, two baseline
groups (excluding Total); a baseline measure whose title starts "Sex" or "Gender", given as counts, with one class
containing one Female and one Male row; participant denominators for both groups.

Excluded: title or description indicating cluster randomisation or crossover, or stratification or minimisation by
sex (regular expressions in the code); a group title naming a sex; percentages instead of counts; female + male
above the denominator; an empty group; no females or no males in the trial.
Other or unknown sex is left out of the 2x2 table.

## Estimand
O / E. O = eligible trials with Fisher two-sided p < 0.01 (minimum-likelihood rule). E = sum over the same trials of
the exact probability of p < 0.01 under the hypergeometric distribution with that trial's arm sizes and female total.
E is computed trial by trial and is below 1% of trials because the test is discrete.

## Expected distribution
Under the null, O is a sum of independent Bernoulli variables with those probabilities (computed by exact
convolution; one-sided P(O >= observed) reported). Stratification by sex makes the true probability smaller than
the hypergeometric one (with sex-stratified permuted blocks, large imbalances are close to impossible), so E is an
upper bound for correctly run stratified trials. O/E below 1 is therefore possible, and an excess is judged
conservatively. Permuted blocks without sex stratification fix arm sizes and leave the calculation essentially
unchanged.

## Primary decision rule
95% interval for O/E: exact Poisson interval for O divided by E.
- "Excess" if the lower limit is above 1.5.
- "Consistent with chance" if the upper limit is below 1.2.
- Otherwise "inconclusive".

The thresholds were written in the shortlist before the pilot and have not been changed.
Power (pilot/power.json, E = 130): if the true ratio is 1.0, "consistent with chance" has probability 0.56;
if 1.26, "inconclusive" has 0.995; if 2.0, "excess" has 0.99. The estimate and interval are reported whatever the
verdict.

## Secondary (all descriptive, no verdict, no multiplicity adjustment)
Thresholds 0.05, 0.001 and 0.000001; primary ratio after removing p < 0.000001 (gross anomalies, plausibly entry
errors) from both O and E; baseline total equal to, or different from, the number started (post-randomisation
exclusion); trials without the word "cluster"; industry and other lead sponsors; under 100 and 100 or more
participants.

## Pilot (only trials outside the primary sample; pilot/*.json)
| Stratum | Trials | O (p<0.01) | E | O/E |
|---|---|---|---|---|
| Randomised, 3+ arms (first two groups) | 9,263 | 70 | 55.7 | 1.26 |
| Randomised crossover, two groups | 1,656 | 15 | 6.9 | 2.16 |
| Non-randomised parallel, two arms | 1,387 | 47 | 6.9 | 6.83 |
| Cluster wording, two arms | 127 | 10 | 1.1 | 8.96 |
| Stratified by sex, two arms | 11 | 0 | 0.06 | 0 |

In the 3+ arm stratum 7 trials had p < 0.000001 (expected about 0). The screen separates non-random from random
allocation. Crossover entries are not a clean null: groups are sequences and are often mislabelled or mis-entered.
The stratified stratum is too small to measure anything.

## Limits
1. Only trials with posted results; no claim about other trials.
2. An excess cannot be attributed to a cause: data entry, exclusions after randomisation, analysis-set baselines,
   unreported clusters, non-random allocation recorded as randomised, unrecorded sex-based allocation.
3. Cluster, crossover and stratification are detected from registry text only. A few missed cluster trials could
   create an excess by themselves.
4. Stratification by sex, often unreported, lowers O and can hide an excess. "Consistent with chance" does not
   mean every trial was randomised properly.
5. The test uses sex only; it has little power in small trials.
6. The registry is a moving source; the data timestamp is recorded at the run.
7. Trials are treated as independent.

## Run and reporting
`python code/run.py --run` once, after checking the hashes. Per-trial rows stay local (data/rows_private.csv) and
are never published. Any change after freezing goes into DEVIATIONS.md.

## Prior work (searched 17 December 2026: PubMed, Europe PMC, web)
No registry-wide screen of this kind was found. Nearest: baseline-table dispersion in 2,245 PubMed Central trials
(Barnett 2023, doi:10.12688/f1000research.123002.2); categorical baseline variables in trials with integrity
concerns (Bolland 2023, doi:10.1016/j.jclinepi.2022.12.018) and in spine journals (Bolland 2025,
doi:10.1098/rsos.240170). Carlisle's method concerns journal trials. Google Scholar and Embase were not searched.
