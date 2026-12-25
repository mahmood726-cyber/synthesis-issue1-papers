# Signal-to-noise, achieved power and exaggeration of ratio-scale primary analyses posted on ClinicalTrials.gov: an exploratory analysis

**Article type:** Original research (meta-research).

**Authors:** [OWNER TO CONFIRM: names, affiliations, ORCID]

## Abstract

**Background.** A significant estimate from a trial whose true effect is small relative to its standard error tends to overstate the truth (the winner's curse). Van Zwet and colleagues and Sherry and colleagues estimated this for Cochrane and phase III oncology trials. We applied the approach to primary-outcome analyses posted in the ClinicalTrials.gov results database.

**Methods.** AACT snapshot of 17 December 2026; ratio-scale primary-outcome analyses with a 95% confidence interval, excluding non-inferiority or equivalence analyses. The z-value from the interval was modelled as signal plus standard normal noise, the signal a zero-mean normal mixture. Estimands: median achieved power, exaggeration of a just-significant estimate, and the probability of a wrong sign given significance; intervals came from a trial-level bootstrap. The headline is post hoc: results of an exploratory run were seen before the plan was written; a second implementation and further sensitivity analyses were added after review.

**Results.** The population had 7,985 analyses from 3,542 trials. Under the main fit median achieved power was 0.29 (95% CI 0.24 to 0.34, sampling error only); across the counting rules and mixture fits of the main population it ranged from 0.27 to 0.38 (the exact-p subset and risk or rate ratios lie outside this range). A just-significant estimate was expected to overstate the true effect by a factor of 1.27 (1.20 to 1.29 across the same fits); the chance of a wrong sign was about 1% (0.85% to 1.80% across Table 2). Median power was 0.52 in phase 3 and 0.15 in phase 2. In simulations the estimator recovered known power for zero-mean mixture and Laplace signals, but returned 0.27 against a true 0.80 when most signals sat at a fixed non-zero value. A second implementation agreed within 0.01 on the registry data.

**Conclusions.** Under this model, estimated median achieved power of posted ratio-scale primary analyses is low (0.52 in phase 3) and exaggeration modest. The figures depend on the model, may be too low if many trials, notably in phase 3, were designed for 80% power, and on which analyses sponsors posted and how they are counted.

**Keywords:** ClinicalTrials.gov; Randomized Controlled Trials as Topic; Statistical Power; Winner's Curse; Signal-to-Noise Ratio; Meta-research

## Background

An estimate that is selected because it crossed a significance threshold tends to overstate the true effect when the study was underpowered [5,6]. This is the winner's curse, also described as a Type M (magnitude) error, with the possibility of a Type S (sign) error [5]. How large the problem is depends on the distribution of the signal-to-noise ratio, the true effect divided by its standard error, across trials. Van Zwet, Schwab and Senn estimated that distribution from 23,551 trial-level estimates (pairs of estimate and standard error) in the Cochrane Database of Systematic Reviews and found a median achieved power of 13%, with a just-significant estimate expected to overestimate the true effect by a factor of 1.7 [1]. Van Zwet, Tian and Tibshirani evaluated a shrinkage estimator on the same source [2]. Sherry and colleagues applied the approach to 415 and then 632 published phase III oncology trials, reporting a median power of 49% with power below 80% in 65% of trials [3], a median exaggeration factor of 1.09, and a probability of at least 97% that a result with p of 0.05 or less has the correct sign [4].

Those populations are trials reviewed in Cochrane meta-analyses and trials published in oncology journals. We asked what the same quantities look like for analyses that sponsors posted as primary-outcome results in the ClinicalTrials.gov results database [7], a population that includes trials that never reach a journal and that is not filtered by a journal's selection. Published confidence intervals show an excess of results just past the significance threshold [8]; registry analyses are not exposed to that journal filter, but sponsors still choose what to post.

The method is not new; it is the one of [1,2,3,4]. On 24 and 25 December 2026 we searched PubMed and Europe PMC (title and abstract) and found no application to the posted-results population of ClinicalTrials.gov (the search record is in Supplement S10; Embase, Google Scholar, OSF and full texts were not searched, and a short screen cannot show absence). The contribution, if any, is the new population and the contrast with the two published ones. The work is exploratory and descriptive and makes no claim about any individual trial.

## Methods

### Timing and what was fixed when

This is not a pre-registered study. An exploratory run was made first on 24 December 2026. Before any plan was written we had seen the fitted results for 8,322 usable ratio-scale primary analyses (median power 0.275), subsets of them, the interval-versus-p consistency rates and the goodness-of-fit table. Therefore the primary population, the headline estimands and every result that repeats a number from the exploratory run are post hoc. After that, an analysis plan was written and hashed with SHA-256 together with the code and tests, and the registry analysis was run once from the hashed files. What the final run added and had not been seen: the non-inferiority exclusion, the cluster bootstrap, the difference-scale population, secondary outcomes, sponsor and phase subgroups, z from the reported p, the alternative grid, the free three-component fit and the simulations. Two analyses were added after the main results were seen (Supplement S1): a cold-start bootstrap for one subset, and the fit by number of analyses per trial. The study is not registered. Reporting follows STROBE [9] and RECORD [10] (Supplement S4).

### Data and populations

We used the AACT flat-file snapshot of 17 December 2026 (open registry data; no Cochrane study-level data). An analysis was kept if it had a point estimate, a 95% confidence interval and a parseable lower and upper limit. On the ratio scale (parameter type containing hazard ratio, odds ratio, risk ratio, relative risk or rate ratio) the z-value is the natural logarithm of the estimate divided by the standard error, with the standard error taken as (ln upper minus ln lower) divided by 2 x 1.96. On the difference scale (parameter type containing "difference", but not "ratio" or "median", and with an interval symmetric about the estimate) z is the estimate divided by the standard error derived the same way. The symmetry filter is needed because this Wald form assumes a symmetric interval: analyses whose estimate lies more than 10% of the interval width from its midpoint were excluded. The primary population P is ratio-scale, PRIMARY-outcome analyses that are not flagged non-inferiority or equivalence and do not have a one-sided interval. Several analyses per trial are allowed. Ratio and difference scales are fitted separately.

### Model and estimands

The observed z is modelled as signal plus standard normal noise, with the signal a mixture of zero-mean normal distributions on a fixed grid of 13 standard deviations (0.1 to 40), weights fitted by expectation-maximisation. From the fitted mixture we derive three estimands: the median achieved power; the exaggeration of a just-significant estimate, defined as 1.96 divided by the expected absolute true signal given z = 1.96 (a conditional expectation at the significance boundary, not an average over all significant results); and the probability that the sign of the estimate differs from that of the true effect given significance. We also report the share of analyses with power below 80%. Intervals are 95% percentile intervals from a trial-level (cluster) bootstrap, 1,000 resamples for P and 500 elsewhere. They describe sampling variability only and carry no allowance for model uncertainty. The fitted weights are weakly identified and are not reported as findings. Published figures [1-4] are used only as descriptive comparators; no test or verdict rule is attached.

### Sensitivity analyses and controls

Sensitivity analyses (S1 to S9, Table 2) changed how analyses are counted within trials (first, random, or weighted by 1/number of analyses), kept non-inferiority analyses, kept only the superiority label, dropped analyses whose significance by the interval and by the reported p disagreed, restricted to analyses with an exact reported p and recomputed z from that p, kept symmetric intervals only, and split by parameter type. A 25-point grid and a free three-component mixture were also fitted. Descriptive subgroups were lead sponsor class and phase, with secondary-outcome ratio analyses and difference-scale primary analyses as contrasts (Table 3). Controls were: known-truth simulations of four signal distributions (a null world, the fitted world, a two-point world with a non-zero fixed signal, and a Laplace world), 200 replicates each; reproduction of the exploratory run; and a cold-start bootstrap for P to check the warm-started bootstrap.

### Post hoc additions after review

A review of the draft (25 December 2026) led to further analyses that are not part of the frozen plan and change no frozen result (Supplement S6). (1) A second implementation of the estimator: direct maximum likelihood of the same zero-mean normal mixture on the same 13 standard deviations, using the unbinned absolute z-values and a quasi-Newton optimiser, with median power, exaggeration and sign-error probability computed exactly (no signal grid). It checks the code, not the model. (2) A fit that conditions on absolute z of at most 10 (and at most 5), a perturbation of the registry limits within half a unit of their last reported digit (20 draws), and a count of degenerate intervals. (3) A fit with one analysis per outcome, and a description of trials with four or more analyses. (4) The share of analyses flagged adjusted or stratified, by keyword in the parameter type and in free-text method fields, and a fit without them. (5) The exact read-out for every population in Tables 2 and 3, because the frozen 0.05 signal grid resolves median power only to about 0.02; differences below 0.02 are therefore not interpreted.

## Results

### Population

There were 87,140 primary-outcome analyses in the snapshot, and 39,838 of them have a point estimate and a 95% confidence interval. Of those, 8,322 ratio-scale analyses from 3,712 trials were usable (9.6% of all primary-outcome analyses). Of these, 337 were flagged non-inferiority or equivalence and none had a one-sided interval, leaving 7,985 analyses from 3,542 trials in P (Table 1). Trials differ greatly in how many analyses they contribute: 61.5% of trials contribute one analysis, the most contributes 376, and 44.7% of these analyses come from the 370 trials with four or more analyses.

**Table 1.** Selection of analyses from the AACT snapshot of 17 December 2026.

| Step | Analyses | Trials |
|---|---|---|
| Primary-outcome analyses in the snapshot | 87,140 |  |
| ... with an estimate and a 95% CI (any parameter type) | 39,838 |  |
| ... ratio scale, usable (exploratory-run definition) | 8,322 | 3,712 |
| ... minus non-inferiority or equivalence flagged | 337 |  |
| ... minus one-sided interval | 0 |  |
| Primary population P (ratio scale) | 7,985 | 3,542 |
| Difference-scale primary analyses D1 | 18,000 | 5,674 |
| Secondary-outcome ratio analyses X1 | 24,968 | 3,810 |

Of 5,219 analyses with an exact reported p, 3.1% disagreed in significance class with the interval-derived z (2.4% outside the 0.04 to 0.06 zone), and 6.0% of these had a reported p differing from the interval-derived p by a factor above 3. Only 2.1% of P had an interval asymmetric on the log scale. Of 21,599 difference-scale primary analyses, 3,165 were flagged non-inferiority or equivalence, none had a one-sided interval and 434 had an asymmetric interval, leaving the 18,000 of D1. About 65.4% of P has an exact reported p.

### Headline estimates

In P, 44.2% of analyses were significant at 0.05 by their own interval; the fitted model implied 42.8%. The median absolute z was 1.66, and 2.3% of analyses had absolute z above 10 (Figure 1). Median achieved power was 0.29 (95% CI 0.24 to 0.34). A just-significant estimate is expected to overstate the true effect by a factor of 1.27 (1.22 to 1.32). The chance that a significant estimate has the wrong sign was 1.24% (0.96% to 1.57%). 74.5% of analyses had power below 80% (72.3% to 76.8%). These intervals are bootstrap intervals for sampling error. They do not cover model uncertainty: across the counting and filtering variants of P (S1 to S6 and S8 in Table 2) and the two alternative mixture fits reported below, median power ranged from 0.27 to 0.38 and exaggeration from 1.20 to 1.29. The exact-p subset (S7) and risk or rate ratios (S9c) are reported separately and lie outside the power range, so the range is not a bound for every population in the registry. Over all rows of Table 2 the sign-error probability ranged from 0.85% to 1.80%. Because the sign-error probability is carried by mass near zero, which the model identifies least well (null-world simulation below), it is better read as about 1% to 2% than as 1.24%. The fit is an approximation: in the bin from 1 to 1.96 the observed count was 1,712 against 1,888 fitted, and the largest gap between observed and fitted counts in any absolute z bin was 2.2% of the analyses.

![Figure 1. Distribution of the absolute z-value of ratio-scale primary analyses in population P (bars, up to 8) and the fitted zero-mean normal mixture (line). The dashed line marks 1.96. Alt text: histogram of absolute z-values falling from left to right, with a smooth fitted curve close to the bars and a vertical dashed line at 1.96.](figures/figure1.png)

### Sensitivity analyses

Table 2 and Figure 2 give the sensitivity analyses. The estimates depend on how analyses are counted within trials: one analysis per trial gave median power 0.38 and 0.36 (first and random analysis) and trial weighting 0.34, against 0.29 for all analyses. Median power was 0.34 in trials with one analysis, 0.38 with two or three and 0.21 with four or more (Supplement S3). The cause was not tested. Trials with four or more analyses contribute 3,566 analyses on 1,205 outcomes, and 84.8% of their analyses belong to an outcome with two or more analyses, so most are repeated analyses of the same outcome (different comparisons, analysis sets, time points or subgroups, which the extract cannot separate; 3.2% mention a subgroup in the text fields). Keeping one analysis per outcome (4,880 outcomes) gave median power 0.35 and exaggeration 1.21. The replica reproduced the exploratory run (8,322 analyses; median power 0.27 against 0.275). Keeping only the superiority label, dropping analyses with inconsistent significance, keeping symmetric intervals and splitting by parameter type gave median power 0.20 to 0.31, with the lowest for risk or rate ratios, whose interval is wide.

**Table 2.** Headline estimates and sensitivity analyses for the primary population P (ratio scale, primary outcomes). Type S: probability that the sign of the estimate differs from that of the true effect, given significance at 0.05. "Not reliable": the fit put almost all weight on one component, so the bootstrap interval is degenerate and the power-below-80% share is not meaningful. Median power from the 0.05 signal grid is resolved only to about 0.02; exact read-outs are in Supplement S6.

| Analysis | Analyses | Trials | Share with absolute z above 1.96 | Median power (95% CI) | Exaggeration, just significant (95% CI) | Type S given significance | Power below 80% |
|---|---|---|---|---|---|---|---|
| Primary population P | 7,985 | 3,542 | 44.2% | 0.29 (0.24 to 0.34) | 1.27 (1.22 to 1.32) | 1.24% | 74.5% |
| S1 first analysis per trial | 3,542 | 3,542 | 48.1% | 0.38 (0.34 to 0.40) | 1.20 (1.18 to 1.23) | 0.85% | 71.9% |
| S2 random analysis per trial | 3,542 | 3,542 | 47.6% | 0.36 (0.32 to 0.38) | 1.21 (1.19 to 1.24) | 0.96% | 72.3% |
| S3 trial-weighted | 7,985 | 3,542 | 44.2% | 0.34 (0.32 to 0.38) | 1.22 (1.19 to 1.24) | 0.99% | 72.5% |
| S4 exploratory-run replica (incl. non-inferiority) | 8,322 | 3,712 | 43.4% | 0.27 (0.22 to 0.32) | 1.29 (1.24 to 1.34) | 1.35% | 75.3% |
| S5 superiority label only | 3,993 | 2,001 | 43.0% | 0.27 (0.21 to 0.31) | 1.29 (1.25 to 1.35) | 1.48% | 74.9% |
| S6 drop p-inconsistent | 7,823 | 3,483 | 44.1% | 0.29 (0.22 to 0.34) | 1.28 (1.23 to 1.34) | 1.39% | 74.1% |
| S7a exact-p subset, z from CI | 5,219 | 2,489 | 33.5% | 0.17 (interval not reliable) | 1.41 (interval not reliable) | 1.69% | 93.4% (not reliable) |
| S7b exact-p subset, z from p | 5,219 | 2,489 | 34.1% | 0.17 (interval not reliable) | 1.41 (interval not reliable) | 1.74% | 94.0% (not reliable) |
| S8 symmetric CI only | 7,816 | 3,486 | 43.8% | 0.29 (0.23 to 0.34) | 1.27 (1.22 to 1.33) | 1.28% | 75.0% |
| S9a hazard ratios | 2,983 | 1,722 | 44.6% | 0.31 (0.27 to 0.36) | 1.24 (1.20 to 1.28) | 1.20% | 74.5% |
| S9b odds ratios | 3,604 | 1,260 | 45.4% | 0.31 (0.22 to 0.40) | 1.26 (1.18 to 1.36) | 0.96% | 74.1% |
| S9c risk or rate ratios | 1,400 | 623 | 40.5% | 0.20 (0.09 to 0.31) | 1.43 (1.29 to 1.64) | 1.80% | 77.0% |

The exact-reported-p subset (S7) is not representative: its share significant is 33.5% against 64.5% for the rest (Supplement S3), presumably because analyses reported as "p < 0.001" are excluded. In this subset z from the interval and z from the reported p gave median power 0.17 and 0.17, so the two measurements agree, but the fit put 99.1% of the fitted weight on one component (standard deviation 1.5), so the bootstrap intervals are degenerate and are not reported. The 25-point grid gave median power 0.29 and exaggeration 1.27; the free three-component fit gave 0.34 and 1.22. The cold-start bootstrap (100 resamples) gave 0.23 to 0.35 for median power against 0.24 to 0.34 for the warm-started interval, within the 0.02 tolerance set in the plan; that tolerance equals the grid resolution and 100 resamples are fewer than 1,000, so the check detects only gross differences.

### Independent implementation, extreme values and rounding (post hoc)

The second implementation gave median power 0.295 and exaggeration 1.266 in P, against 0.288 and 1.270 from the frozen code, and 0.276 against 0.271 in the exploratory-run replica; the largest absolute difference in median power was 0.0065 and in exaggeration 0.0034 (Supplement S6). The difference in median power reflects the signal grid of the frozen code. In 20 simulated data sets from the fitted world the two estimators differed by at most 0.017 in median power, again the grid step. Both use the same model and the same mixture components, so agreement shows that the code is consistent, not that the model is right. Conditioning on absolute z of at most 10 gave median power 0.28 and exaggeration 1.27 (2.3% of P and 5.75% of D1 exceed 10; one D1 analysis exceeds 400). Of the analyses in P, 16 had an estimate equal to a limit, none had a zero-width interval (excluded by construction) and 102 had z of exactly zero. Registry limits are rounded (76.1% of lower limits have two or fewer decimals); at worst, rounding could move absolute z by more than 10% for 24.2% of analyses and could change the significance class of 4.0%, yet 20 random perturbations within the rounding gave median power between 0.29 and 0.30. Excluding 79 analyses whose parameter type indicates a logarithmic scale or "1 minus" ratio left median power 0.29.

### Subgroups and contrasts

Median power was 0.40 for industry lead sponsors and 0.16 for other lead sponsors, and 0.52 in phase 3 (including 2/3) and 0.15 in phase 2 (including 1/2) (Table 3). It was 0.20 for secondary outcomes and 0.31 on the difference scale. These are descriptive contrasts; none is adjusted for the others; sponsor class, phase and trial size are strongly associated and nothing here separates them.

**Table 3.** Descriptive subgroups of P and contrasts. No multiplicity adjustment; groups are not independent of each other.

| Analysis | Analyses | Trials | Share with absolute z above 1.96 | Median power (95% CI) | Exaggeration, just significant (95% CI) | Type S given significance | Power below 80% |
|---|---|---|---|---|---|---|---|
| G1 industry lead sponsor | 5,364 | 2,267 | 49.7% | 0.40 (0.30 to 0.50) | 1.20 (1.14 to 1.28) | 0.92% | 68.6% |
| G2 other lead sponsors | 2,621 | 1,275 | 33.0% | 0.16 (0.12 to 0.20) | 1.43 (1.37 to 1.52) | 2.16% | 86.7% |
| G3 phase 3 and 2/3 | 3,082 | 1,841 | 54.8% | 0.52 (0.48 to 0.58) | 1.13 (1.11 to 1.17) | 0.65% | 63.6% |
| G4 phase 2 and 1/2 | 1,259 | 634 | 29.2% | 0.15 (0.11 to 0.18) | 1.52 (1.40 to 1.67) | 1.91% | 89.0% |
| G5 phase 4 | 368 | 244 | 47.0% | 0.36 (0.27 to 0.42) | 1.20 (1.17 to 1.29) | 0.71% | 75.0% |
| G6 phase n/a, early or missing | 3,276 | 823 | 39.8% | 0.21 (0.14 to 0.31) | 1.36 (1.25 to 1.49) | 1.54% | 80.2% |
| X1 secondary outcomes, ratio scale | 24,968 | 3,810 | 37.0% | 0.20 (0.16 to 0.24) | 1.36 (1.30 to 1.44) | 1.52% | 80.6% |
| D1 primary outcomes, difference scale | 18,000 | 5,674 | 46.7% | 0.31 (0.22 to 0.38) | 1.40 (1.34 to 1.46) | 1.40% | 66.3% |

![Figure 2. Median achieved power (left) and exaggeration of a just-significant estimate (right) with 95% trial-level bootstrap intervals for the primary population, sensitivity analyses, subgroups and contrasts. Dashed lines: published figures for Cochrane trials [1] and phase III oncology [3] (power) and Cochrane (exaggeration), shown for orientation only; they come from different populations, scales and definitions, and no formal comparison is made. Alt text: two dot-and-whisker panels listing nineteen analyses from top to bottom; the phase 3 subgroup has the highest power and the phase 2 subgroup the highest exaggeration.](figures/figure2.png)

### Known-truth simulations

With 200 replicates per scenario of 7,985 analyses, the estimator recovered the truth in the null world, the fitted world and the Laplace world, and failed in the two-point world (Table 4). In the null world the mean estimated median power was 0.05 and the mean share significant was 0.05. In the two-point world, where 60% of the signals sit at 2.8 standard errors, the estimator estimated 0.27 where the truth was 0.80. The sign-error probability in the null world is not recovered (0.40 against 0.50). The exaggeration is undefined there because no true effect exists; the estimator nevertheless returned a mean of 22.6, which should be ignored. In the two-point world the true exaggeration is 0.89, below 1, because the signals at 2.8 standard errors lie above a just-significant estimate, so that estimate understates the typical true effect; the estimator returned 1.23. The sign-error probability in this world was also underestimated, 0.010 against a true 0.020, a factor of two, so the estimate of about 1% to 2% for the registry is itself uncertain in the direction of too low if the signals are of this kind.

**Table 4.** Known-truth simulations: truth, mean estimate over 200 replicates of 7,985 analyses, and Monte Carlo standard error. Exaggeration is undefined in the null world. Two-point world: 40% of signals at zero and 60% split equally between plus and minus 2.8; the Laplace world has scale 1.5.

| Scenario | Quantity | Truth | Mean estimate | MC SE |
|---|---|---|---|---|
| Null world (signal 0) | Median power | 0.050 | 0.050 | 0.000 |
| Null world (signal 0) | Type S | 0.500 | 0.403 | 0.001 |
| Fitted world | Median power | 0.288 | 0.289 | 0.001 |
| Fitted world | Exaggeration | 1.27 | 1.27 | 0.00 |
| Fitted world | Type S | 0.012 | 0.011 | 0.000 |
| Two-point world | Median power | 0.800 | 0.271 | 0.000 |
| Two-point world | Exaggeration | 0.89 | 1.23 | 0.00 |
| Two-point world | Type S | 0.020 | 0.010 | 0.000 |
| Heavy-tailed (Laplace) world | Median power | 0.183 | 0.182 | 0.001 |
| Heavy-tailed (Laplace) world | Exaggeration | 1.39 | 1.38 | 0.00 |
| Heavy-tailed (Laplace) world | Type S | 0.015 | 0.016 | 0.000 |

## Discussion

In ratio-scale primary analyses posted on the registry, the fitted median achieved power is 0.29 under the main fit and 0.27 to 0.38 across the counting and filtering variants and two alternative mixture fits (Table 2, excluding the exact-p subset and risk or rate ratios), with a just-significant estimate overstated by roughly a quarter and a small chance (about 1% to 2%) that a significant estimate has the wrong sign. The main-fit power is above the published Cochrane figure (13%) [1] and below the phase III oncology figure (49%) [3]; the exaggeration for a just-significant estimate (1.27) is below the Cochrane value of 1.7 [1]. The populations, scales, definitions and fitting differ (for example, the oncology figure 1.09 is a median over trials, not a value for a just-significant result [4]), and registry analyses mix hazard, odds and risk ratios that carry very different information (median power 0.31 for hazard and odds ratios, 0.20 for risk or rate ratios). We therefore do not call this a replication or a failure to replicate, and the comparison is by eye only.

Three results deserve more weight than the headline. First, the number depends on counting: trials with many analyses have low power (mostly repeated analyses of the same outcome), and one analysis per trial raises median power to 0.34 to 0.38. Second, the spread across phase and sponsor is wider than the spread across any method choice: median power of 0.52 in phase 3 and 0.15 in phase 2. The pooled figure describes a mixture of very different kinds of trial. Third, the model has limits that the simulations make concrete: it recovered power when the signal was a zero-mean mixture or Laplace and failed when the signal sat at a fixed non-zero value; as an illustration, not a finding, a registry dominated by trials designed for 80% power would resemble this failing case, and the estimates here would then be too low; this applies in particular to the phase 3 estimate (0.52), because phase 3 trials are often designed for at least 80% power. The real distribution is unknown. Differences between the grid fit (0.29) and the free three-component fit (0.34) show the size of the model-dependence in this population.

### Limitations

- Analyses posted in the results database are a filtered subset chosen by sponsors, and only ratio or difference analyses with a 95% interval are in scope. About 9.6% of primary-outcome analyses are ratio-scale and usable; the result does not describe all trials. We did not compare registry analyses with linked journal publications.
- The primary population, headline estimands and the exploratory-run numbers were seen before the plan was written. The study is exploratory; the intervals are bootstrap descriptions of sampling variability, not tests.
- The model assumes z is the signal plus standard normal noise, with a correct standard error and a zero-mean normal-mixture signal. The goodness of fit is approximate (above), the fitted weights are weakly identified, and the median power is read off a signal grid with step 0.05, so it is resolved only to about 0.02 (an exact read-out is in Supplement S6). The subset with an exact p was fitted by a single component, a sign that the mixture is poorly identified there.
- Several analyses per trial are dependent; the bootstrap resamples trials, but the headline depends on the counting rule, and repeated analyses of one outcome are not separated by analysis set or subgroup.
- z is computed from rounded limits; the rounding and extreme-value checks above suggest the effect is small, but they do not replace a check of parsed values against registry pages.
- Non-inferiority status is taken as entered by sponsors. Adjusted, stratified and "one minus relative risk" analyses were matched by parameter-type name only (2.7% of P by parameter type, 27.4% when method and description fields are also searched by keyword; excluding the latter left median power 0.29); a manual check of about 50 parsed z-values against registry pages has not been done.
- Median power is not a property of any trial; nothing here says that a given trial was underpowered or exaggerated, and nothing says why the figures differ from the Cochrane or oncology data.
- The novelty search covered PubMed and Europe PMC only.

## Conclusions

Under a zero-mean mixture model, ratio-scale primary analyses posted on ClinicalTrials.gov have an estimated median achieved power of 0.29 under the main fit (0.27 to 0.38 across the counting and filtering variants and two alternative fits of the main population), with modest exaggeration of just-significant estimates and a low sign-error rate; the estimates are low under this model, and may be lower than the truth if many trials were designed for 80% power. The figures rest on the model, which the simulations show can fail, on the analyses sponsors posted and on how analyses are counted, and they describe a mixture of trial types. They should not be applied to any single trial.

## Declarations

**Competing interests.** [OWNER TO CONFIRM] The corresponding author is the editor of the journal. A handling editor independent of the author, [OWNER TO CONFIRM: name], must handle this submission, and the author takes no part in decisions on it.

**Use of AI.** The analysis plan, code, tests, results checks and manuscript were drafted by an AI assistant (Claude) under the direction of the owner. The owner is responsible for the content. [OWNER TO CONFIRM wording]

**Funding.** [OWNER TO CONFIRM]

**Ethics.** The study uses publicly available aggregate registry data; no individual participant data. [OWNER TO CONFIRM statement]

**Data and code availability.** The AACT snapshot is open data. Code, plan, SHA-256 hashes, results files and the verification script are in the study folder; the public repository address and archive DOI are [OWNER TO CONFIRM].

**Author contributions.** [OWNER TO CONFIRM]

## References

1. van Zwet E, Schwab S, Senn S. The statistical properties of RCTs and a proposal for shrinkage. Stat Med. 2021;40(27):6107-6117. PMID: 34425632. doi:10.1002/sim.9173

2. van Zwet EW, Tian L, Tibshirani R. Evaluating a shrinkage estimator for the treatment effect in clinical trials. Stat Med. 2024;43(5):855-868. PMID: 38111969. doi:10.1002/sim.9992

3. Sherry AD, Msaouel P, Kupferman GS, Lin TA, Abi Jaoude J, Kouzy R, et al. Evidenced-Based Prior for Estimating the Treatment Effect of Phase III Randomized Trials in Oncology. JCO Precis Oncol. 2024;8:e2400363. PMID: 39348660. doi:10.1200/PO.24.00363

4. Sherry AD, Msaouel P, Miller AM, Lin TA, Abi Jaoude J, Kouzy R, et al. Reproducibility of statistically significant phase III oncology trials: An In Silico meta-epidemiological analysis. Eur J Cancer. 2025;226:115596. PMID: 40628175. doi:10.1016/j.ejca.2025.115596

5. Gelman A, Carlin J. Beyond Power Calculations: Assessing Type S (Sign) and Type M (Magnitude) Errors. Perspect Psychol Sci. 2014;9(6):641-51. PMID: 26186114. doi:10.1177/1745691614551642

6. Ioannidis JP. Why most discovered true associations are inflated. Epidemiology. 2008;19(5):640-8. PMID: 18633328. doi:10.1097/EDE.0b013e31818131e7

7. Zarin DA, Tse T, Williams RJ, Califf RM, Ide NC. The ClinicalTrials.gov results database--update and key issues. N Engl J Med. 2011;364(9):852-60. PMID: 21366476. doi:10.1056/NEJMsa1012065

8. Barnett AG, Wren JD. Examination of CIs in health and medical journals from 1976 to 2019: an observational study. BMJ Open. 2019;9(11):e032506. PMID: 31753893. doi:10.1136/bmjopen-2019-032506

9. von Elm E, Altman DG, Egger M, Pocock SJ, Gøtzsche PC, Vandenbroucke JP. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. PLoS Med. 2007;4(10):e296. PMID: 17941714. doi:10.1371/journal.pmed.0040296

10. Benchimol EI, Smeeth L, Guttmann A, Harron K, Moher D, Petersen I, et al. The REporting of studies Conducted using Observational Routinely-collected health Data (RECORD) statement. PLoS Med. 2015;12(10):e1001885. PMID: 26440803. doi:10.1371/journal.pmed.1001885
