# Study 82: signal-to-noise, achieved power and exaggeration of primary analyses posted on ClinicalTrials.gov

Analysis plan, written 24 December 2026 by an AI assistant for the owner. **This is a post-hoc-disclosed plan, not a pre-registration.**
Nothing has been published or sent. The study is exploratory and descriptive; no hypothesis is tested and no verdict rule is attached to any estimate.

## 1. What was seen before this plan was written (disclosure)
A kill test (`KILL_TEST_24dec.md`, `code/kill_test.py`, `kill_test_results.json`, `run.log`, 24 December 2026) was run first. Before this plan existed the author had seen:
the counts of analyses and outcomes in the 17 December 2026 AACT snapshot; 8,322 usable ratio-scale primary analyses from 3,712 trials; the fitted mixture
results for the first 5,000 analyses, all 8,322, one analysis per trial, superiority-labelled only and |z| <= 10 (median power 0.255 to 0.350, share with power below 80%
72.5% to 76.6%, Type S given significance 0.94% to 1.48%, mean exaggeration among significant results 1.13 to 1.15); the |z| quantiles; the rates at which
CI-derived and reported significance disagree (3.98% in 5,502 analyses with an exact p); and the goodness-of-fit table. Before writing this plan the author also looked at the
value counts (labels only, no outcome values) of `param_type`, `non_inferiority_type`, `ci_n_sides`, `ci_percent`, study `phase` and sponsor `agency_class`.
Consequently the primary population, the headline estimands and every result that repeats a kill-test number are **not** pre-specified, blind or confirmatory.
What is new in the final run and was not seen: the non-inferiority exclusion, the one-sided exclusion, the cluster bootstrap intervals, the difference-scale population,
secondary outcomes, subgroups by sponsor and phase, the exact-p-based z, the alternative grid, the free three-component fit, the simulation controls and the exaggeration
definition below. The code and this plan were written before any of these were run on the registry data. The code was tested on synthetic data and a small synthetic AACT zip only.

## 2. Question
Among analyses posted as primary-outcome results on ClinicalTrials.gov, what is the distribution of the signal-to-noise ratio (true effect divided by its standard error),
and what follows for achieved power, the exaggeration of a just-significant estimate (winner's curse) and the chance that a significant estimate has the wrong sign?

## 3. Precedents and what is new
Method: van Zwet, Schwab and Senn 2021 (Cochrane, 23,551 trials); van Zwet, Tian and Tibshirani 2024; Sherry et al. 2024 and 2025 (phase III oncology, 415 and 632 trials).
The method is not new here. The only new element is the population: ratio-scale primary analyses that sponsors posted in the ClinicalTrials.gov results database, whether or not a journal paper exists.
Published figures serve as descriptive comparators only (from their PubMed abstracts; none of their data are used). Novelty search: `NOVELTY.md`.

## 4. Data
AACT flat files, snapshot of 17 December 2026 (`aact_flat_4565.zip`): `outcome_analyses`, `outcomes`, `studies`, `sponsors`. Open registry data; no Cochrane study-level data.
`outcome_analyses.outcome_id` joins to `outcomes.id`; PRIMARY is `outcomes.outcome_type`. `code/build.py` fails closed on missing columns, zero rows or unmatched outcomes.
Lead sponsor class: `sponsors.agency_class` where `lead_or_collaborator` = lead. Phase: `studies.phase`.

## 5. Populations
For every analysis with a point estimate, a 95% confidence interval (`ci_percent` = 95) and a parseable lower and upper limit:
- **Ratio scale**: `param_type` contains hazard ratio, odds ratio, risk ratio, relative risk or rate ratio (case-insensitive); estimate > 0, lower > 0, upper > lower. z = ln(estimate)/SE, SE = (ln upper - ln lower)/(2 x 1.959964).
- **Difference scale**: `param_type` contains "difference", not "ratio", not "median"; lower <= estimate <= upper, upper > lower. z = estimate/SE, SE = (upper - lower)/(2 x 1.959964). Only analyses whose interval is symmetric about the estimate (|estimate - midpoint| / width <= 0.1) are kept.
- **Primary population P** (the headline): ratio scale, PRIMARY outcome, `non_inferiority_type` not NON_INFERIORITY, EQUIVALENCE, NON_INFERIORITY_OR_EQUIVALENCE or its LEGACY form, and `ci_n_sides` not ONE_SIDED. Superiority, "superiority or other", other and missing labels stay in.
- All analyses in P are used (several per trial are common); dependence is handled by the trial-level bootstrap and by the one-per-trial sensitivity runs.
Everything is reported for the ratio scale and difference scale separately. They are never pooled into one fit.

## 6. Model and estimands
z = signal + N(0,1); signal ~ sum_k w_k N(0, s_k^2) over fixed SDs s = 0.1, 0.5, 1, 1.5, 2, 3, 4, 6, 8, 12, 16, 24, 40; weights by EM on |z| binned (width 0.02 to 10, 0.1 to 40, 1 to 400; |z| above 400 clipped), at most 2,000 iterations, tolerance 1e-8.
The weights are weakly identified; the quantities below are what is reported, never the weights as findings.
Three headline estimands for P (ratio scale), each with a trial-level cluster bootstrap 95% percentile interval (1,000 resamples of trials, seed 20261224, EM warm-started from the full-sample weights, at most 400 iterations, tolerance 1e-6):
1. **Median achieved power**: median over the fitted signal distribution of P(|z| > 1.959964 | signal).
2. **Exaggeration of a just-significant estimate**: 1.959964 / E[|signal| given z = 1.959964]. This follows the definition "factor by which the magnitude of the true effect is overestimated" of van Zwet et al. 2021 but is computed by this code from the fitted mixture, not copied from theirs.
3. **Type S**: probability that the sign of the estimate is opposite to the sign of the true effect, given |z| > 1.959964.
Descriptive extras: share of analyses with power below 80% and below 50%, observed share with |z| > 1.959964, model-implied share, goodness of fit (observed against fitted counts in |z| bins 0-1, 1-1.96, 1.96-3, 3-5, 5-10, above 10).
Comparison with published figures (13% median power, factor 1.7 for just-significant; 49% median power and 65% below 80%; exaggeration factor median 1.09, correct sign at least 97%) is by eye and wording only. No test, no equivalence margin and no "replicates" or "does not replicate" verdict is attached.
Those figures use different scales, populations and definitions (for example Sherry's exaggeration is a median over trials, not a just-significant value); the paper must say so.

## 7. Sensitivity analyses (all with the same estimands; bootstrap 500 resamples, seeds 20261225 and following)
S1 first analysis per trial (lowest analysis id). S2 one randomly chosen analysis per trial (seed 20261224). S3 all analyses with weight 1/(number of analyses in its trial).
S4 kill-test replica: P definition without the non-inferiority and one-sided exclusions (expected to give 8,322 analyses; it is a code reproduction check against the kill test, tolerance 0.01 on median power).
S5 only analyses labelled SUPERIORITY. S6 drop analyses with an exact reported p whose significance at 0.05 disagrees with the CI-derived z.
S7a analyses with an exact reported p ("=" or no modifier, 0 < p < 1), z from the CI; S7b the same analyses, |z| from the reported p (|z| = Phi^-1(1 - p/2)).
S8 symmetric intervals only (asymmetry <= 0.1 on the log scale). S9 by parameter type: hazard ratio; odds ratio; risk ratio, relative risk or rate ratio.
S10 (point estimate only) 25-point geometric grid 0.05 to 60; S11 (point estimate only) free three-component zero-mean mixture, maximum likelihood by Nelder-Mead from 12 seeded starts.
Subgroups of P (descriptive, no multiplicity adjustment, no tests): lead sponsor INDUSTRY and all other known classes; phase (PHASE3 and PHASE2/PHASE3; PHASE2 and PHASE1/PHASE2; PHASE4; rest and missing). A group with fewer than 50 analyses is not fitted.
Contrast X1: SECONDARY-outcome ratio analyses with the P filters, to see whether the primary-outcome fit differs from the secondary-outcome fit.
D1: difference-scale primary analyses (section 5).
Consistency block (P, analyses with an exact p): disagreement of significance class between CI-derived z and reported p, with and without the 0.04 to 0.06 zone; share where the reported p differs from the CI-derived p by a factor above 3 and above 10; share with asymmetric intervals.

## 8. Controls
- **Known-truth simulation (positive control for the estimator)**: n = size of P, 200 replicates per scenario, seed 20261224 + 40: (a) null world, signal exactly 0, truth median power 0.05; (b) fitted world, signal drawn from the fitted P mixture; (c) two-point world, signal 0 with probability 0.4 and +-2.8 with probability 0.3 each; (d) heavy-tailed world, Laplace signal with scale 1.5. For each: truth, mean estimate, bias and Monte Carlo SE of the four estimands. Reading rule: the estimator is called "calibrated" in a scenario only if the absolute bias of median power is at most 0.03; the others are reported as they are. Scenarios (c) and (d) are misspecification checks and are expected to show some bias.
- **Negative control (no signal)**: scenario (a) must give median power near 0.05 and share significant near 0.05; if not, the estimator is flagged.
- **Code reproduction**: S4 against the kill test (n = 8,322 expected).
- **Bootstrap check**: 100 cold-start resamples (no warm start) for P; if either end of the median-power interval moves by more than 0.02 against the warm-start interval, the warm-start intervals are described as too narrow.
- **Measurement check**: S7a against S7b (z from CI against z from reported p on the same analyses).
No data-based positive control with known true effects exists in the registry; this is said in the paper. Cochrane data are not used.

## 9. Human step (not done by the code)
About 50 parsed z-values to be checked against the registry pages by a person (`human_steps.md`). The result is not used in the paper unless it is done and reported separately.

## 10. Reading rules for claims
Statements allowed: description of the fitted distribution of z-values in this population and the implied power, exaggeration and sign probabilities, conditional on the model and on the analyses that sponsors chose to post.
Not allowed: causal statements about why power differs from Cochrane or oncology data; statements about all trials; statements about publication bias, selective reporting or sponsor behaviour; any claim that a particular trial is underpowered or exaggerated.
Posted-results analyses are a filtered subset (about 60% of registered trials with results; sponsors choose which analyses to post); the scope is ratio and difference analyses with a 95% CI only (about 9.5% of primary analyses are ratio-scale with a 95% CI).

## 11. Limits stated in advance
Weakly identified mixture weights; model assumes z = signal + standard normal noise (correct SE, normal approximation); analyses per trial dependent; some analyses may not be independent treatment contrasts (heavy tail); adjusted, stratified and "1 minus relative risk" types matched by name only; non-inferiority flag taken as entered by sponsors; no comparison with journal publications; novelty search covers PubMed and Europe PMC (title and abstract) only.
