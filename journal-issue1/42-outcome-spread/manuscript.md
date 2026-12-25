# Do active treatments change the spread of outcomes? A meta-epidemiological study of placebo-controlled trials in a trial registry

**Authors:** [OWNER TO CONFIRM]
**Affiliations, ORCID, corresponding author:** [OWNER TO CONFIRM]

## Abstract

**Background.** If a treatment helps some patients much more than others, outcomes may spread out more in the treated group than in the placebo group. We compared spread across placebo-controlled trials with results posted on ClinicalTrials.gov.

**Methods.** Randomised parallel-group trials; one primary continuous outcome per trial, automatically extracted. The protocol and code were deposited publicly on the day of analysis, before the planned comparison. We pooled the ratio of coefficients of variation (final values) and of standard deviations (changes from baseline) in multilevel models. No material change meant a 95% interval within 0.90 to 1.10 (0.95 to 1.05 added after review).

**Results.** The extraction failed its audit. An AI check of 80 rows judged 9 wrong in kind (11%; exact 95% CI 5% to 20%; planned limit 4 of 80), no person has checked any row, so all results are provisional. Of 17,944 trials, 3,328 were eligible. The coefficient-of-variation ratio for final values was 1.012 (0.989 to 1.037) (1,291 trials) and the standard deviation ratio for changes 1.051 (1.020 to 1.082) (1,883): no material change at 0.90 to 1.10; at 0.95 to 1.05 the second was inconclusive. Removing the flagged trials in the 80 sampled rows moved neither ratio by more than 0.001; unsampled errors are unbounded. Post hoc, the change ratio scaled by the absolute mean change was 0.865 (0.838 to 0.893), but in 39% of the 1,585 trials used a mean change lay within half a standard deviation of zero, where that ratio is unstable. The log standard deviation ratio rose with the log mean ratio (slope 0.35 for final values), so the coefficient-of-variation ratio over-corrects. Where groups differed by more than 0.5 standard deviations the change ratio was 1.094 (1.037 to 1.155), above arm-label swapping or equal-spread nulls (97.5th percentiles 1.05, 1.01) and below the 1.13 predicted by the mean-spread link.

**Conclusions.** Until a person checks the extraction these results are not findings about spread. If it holds, relative spread did not differ materially for final values, and for changes the answer depends on the scale of the ratio. Neither shows equal effects across patients.

## Background

Trials report average differences. The same average benefit can arise from a similar effect in everyone or from large effects in some and none in others. If an effect were the same for every patient, on the scale measured, the treated and control groups would have the same standard deviation. Differences in spread have therefore been used as a signal of effects that differ between patients [1].

The signal has been examined within particular fields, for example antipsychotic drugs [3,4] and antidepressants [5]. Across medicine, Cortés and colleagues reviewed 208 parallel trials with any type of control and estimated a treated-to-control variance ratio of 0.89 (95% CI 0.81 to 0.97), about 0.94 (0.90 to 0.98) as a standard deviation ratio [6]. In 174 placebo-controlled diabetes trials, Kuss and colleagues found slightly more spread of HbA1c under treatment (difference in log standard deviations 0.037, 95% CI 0.004 to 0.069) [13]. Kulinskaya and Hoaglin have described within-trial variance ratios in Cochrane data [2].

We asked a narrower question at larger scale: in placebo-controlled trials registered with results, is the spread of the primary continuous outcome different under active treatment? Because treatments also move the mean, and the standard deviation often grows with the mean, we used a mean-scaled ratio for final values.

## Methods

**Protocol.** An AI system wrote the protocol and code. They were hashed, committed and deposited publicly (https://github.com/mahmood726-cyber/synthesis-outcome-spread-protocol, tag v1.0) before any treatment-placebo comparison of standard deviations, coefficients of variation or means was computed on the data. The statement that the deposit preceded the comparison rests on the authors' record, on the repository commit times and on the creation time of the public repository (18:58 UTC on 17 December 2026) as noted at the time; that creation time is the owner's repository record, not an external timestamp [OWNER TO CONFIRM]. The same AI system froze the protocol and later analysed the data. The freeze, the three versions of the extraction rules and the analyses all fell within one calendar day, 17 December 2026 (repository commits 18:51 to 20:39 UTC), so the pre-specification is thinner than a protocol deposited well before data collection. Before the deposit, the extraction code had read arm values to apply eligibility rules (group size, non-zero dispersion, sign of the mean), and extraction rules had been refined using counts and registry titles and descriptions. The study follows the reporting items for meta-epidemiological research [12] (completed checklist in the supplement). It has no registered protocol.

**Data.** One download on 17 December 2026 through the ClinicalTrials.gov API version 2 of the registry and its results database [7] of randomised interventional studies with posted results and a placebo-comparator arm. The registry query is stored in the data manifest (filter: randomised, interventional, with a placebo-comparator arm and results posted; registry data timestamp 17 December 2026 10:00 UTC), with the SHA-256 of each of the 36 downloaded files. The registry changes over time, so a new download will not reproduce these files exactly (Data and code availability).

**Eligibility.** Parallel-group randomised trials with a placebo-comparator arm. We used the first primary outcome, in registry order, posted as a mean with a standard deviation or standard error for both a placebo group and a treatment group of at least 10 participants each. Counts, percentages, pharmacokinetic measures and model-adjusted means were excluded by text rules. One comparison was taken per trial; with several treatment groups, the largest. Placebo groups had to be described as something inert. Standard errors were converted to standard deviations. The full rules, including how results groups were linked to protocol arms, are in the protocol.

**Estimands.** For final values with positive means on a ratio-compatible unit, the log ratio of coefficients of variation, treatment over placebo, with small-sample correction [8]. For changes from baseline, whose means can be near zero or negative, the log ratio of standard deviations. Each was judged separately.

**Model and decision rule.** Sponsor and trial random effects, fitted by restricted maximum likelihood, with cluster-robust (CR2) standard errors by sponsor and Satterthwaite degrees of freedom [9,10]. Ratios of 0.90 to 1.10 were set in advance as no material change: an interval wholly inside met that rule, wholly outside was material, and otherwise the result was inconclusive. After review we also report the verdicts at a narrower margin of 0.95 to 1.05 (post hoc). Verdicts are provisional while the extraction is unchecked. No adjustment was made for having two primary ratios.

**Checks.** A second implementation in R, using metafor [11], re-derived both primary ratios and agreed within the planned tolerance of 0.001. It was written by the same AI system and used the same extracted data, so it checks the model and not the extraction. The protocol set a limit of 4 wrong rows in 80 randomly drawn group rows, above which the extraction rules would be revised. A human check is planned: [HUMAN CHECK NOT YET DONE].

**Deviations from the protocol (Table D).** The planned error limit was 4 wrong rows in 80, above which the rules would be revised. The rules were revised twice, after results were seen, and still failed the limit in the latest AI-checked sample (Results, Extraction audit). We did not revise them again. The planned results remain primary and the latest revision is shown beside them.

**Table D. Versions of the extraction rules and analyses.**

| Version | When (UTC; 17 December 2026 rows are repository commit times, later rows are dates) | Trigger | Change | Result of the AI check of 80 sampled rows |
|---|---|---|---|---|
| Frozen rules (`extract.py`) | frozen 18:51; planned results committed 19:04 | none | none | First sample: numbers matched in 80 of 80; at least 10 trials wrong in kind (limit 4) |
| Revised rules, version 2 (`extract_v2.py`) | 19:38, before the revised analysis was run | The first check | Pre-treatment measurements excluded; more wording for change scores; post-treatment rows treated as levels; clock times ignored; Bayesian and repeated-measures model estimates excluded | Second sample: 3 clearly wrong, 3 doubtful in a first AI check; a separate AI review judged the limit exceeded |
| Revised rules, version 3 (`extract_v3.py`) | 20:28, before it was run | The separate AI review | Rows naming a change used where present; baseline rows imply levels; shift outcomes are changes; means adjusted for baseline and before-treatment values excluded | Third sample: 9 wrong, 12 doubtful (limit 4); no further revision |
| Post hoc analyses (`posthoc.py`) | 20:28 | An AI reviewer had computed some of them first | Mean-scaled change ratio, ratio at equal means, subsets by standardised difference | not applicable |
| Post hoc robustness analyses (`robustness.py`) | 23 December 2026, local commit on 25 December 2026 | Independent review | Flagged-row table, contamination bounds, null simulations, narrower margin | not applicable |
| Post hoc sensitivity analyses (`extra_sensitivity.py`, Table E) | 25 December 2026, local commit | Second independent review | Last instead of first eligible primary outcome; 5% trimming at each end | not applicable |

**Analyses added after review (post hoc).** For changes from baseline: the ratio of coefficients of variation using absolute means, where both groups changed in the same direction; the standard deviation ratio expected at equal means, from the regression of the log standard deviation ratio on the log mean ratio; and subsets defined by the observed standardised mean difference. An AI reviewer had computed some of these before we specified them. Selecting on observed differences can bias the result. After the independent review of 22 to 23 December 2026 we added (all post hoc): a table of the rows the AI check judged wrong, with an exact binomial interval for the wrong-in-kind rate; bounds on contamination (removal of the flagged trials, random removal at the observed and upper-limit rates, and worst-case removal of the most extreme effects, applied to the latest revised extraction); a negative control and two null simulations (200 replicates each, planned extraction): random swapping of the treatment and placebo labels within each trial, and simulation of equal true spread in both arms with the observed means and group sizes and selection on the simulated standardised difference; the verdicts at 0.95 to 1.05; and the share of trials with a mean change near zero.

## Results

**Extraction audit.** The extraction failed its own audit, and every estimate below is provisional. In the latest sample of 80 rows, an AI check against the raw registry records found the numbers copied correctly in all 80 but judged 9 rows wrong in kind (11.3%; exact 95% CI 5.3% to 20.3%), against a planned limit of 4 of 80 (5%); one-sided exact P = 0.018 for a rate above 5%. Setting aside the three most arguable calls leaves 6 (7.5%; 2.8% to 15.6%; P = 0.21), still above 4 but not statistically distinguishable from 5%. Counting the 12 doubtful rows as wrong would give 21 (26.3%; 17.0% to 37.3%). The check was done by an AI system, not a person, and the three samples were different random draws; Table A lists the rows judged wrong, and the doubtful rows are in the supplement.

**Table A. Rows judged wrong in kind by the AI check of the third sample.**

| Row | Trial | Type posted | Reason |
|---|---|---|---|
| 4 | NCT02226367 | change | SE is really an SD: posted 'SE' 4.1 (placebo 6.4) on a 0-30 craving scale gives SD 27.8 (47.9), not believable for the change score. |
| 11 | NCT00613938 | final | Value type: SPID48 is a sum of pain intensity differences from baseline, so it is a change score, not a final value. (most arguable call) |
| 15 | NCT05868577 | final | Baseline value: the outcome time frame is 'Baseline' (arms 46.7 v 47.5 before the injection). |
| 30 | NCT01227265 | change | Model-adjusted: the description says the mean change comes from a constrained longitudinal data analysis (cLDA); the SE is a model SE. |
| 32 | NCT01393457 | final | Not a raw continuous mean: means of predicted probabilities from a generalised linear mixed model (unit mislabelled as number of screens). |
| 40 | NCT00708201 | final | Kaplan-Meier estimate of mean time with censoring (39 placebo, 17 drug censored); KM SE x sqrt(n) is not an SD. (most arguable call) |
| 42 | NCT01154985 | change | Model means labelled SD: analyses give least-squares means; the SDs 4.79/4.80/4.45 match the SEs of the sibling LS-mean ALT outcome (month 3: 4.61/4.61/4.27). |
| 45 | NCT00761930 | final | Arm role: the 'placebo comparator' is a marketed fluoride toothpaste (active control); it passed only because the group title repeats 'Placebo Comparator'. (most arguable call) |
| 72 | NCT01698320 | change | Week 52 is in the open-label period (all on albuterol; change from Week 12), so there is no placebo contrast; n=170 used, row label says 159. |

**Trials.** Table 1 shows the flow. The 3,328 eligible trials came from 1,126 sponsors. Both groups were matched to protocol arms by exact label in 2,472; the rest were linked by the other planned rules.

**Table 1. Flow of trials.**

| Step | Trials |
|---|---|
| Trials downloaded | 17,944 |
| Excluded: no primary outcome posted as a mean with SD or SE | 10,287 |
| Excluded: not parallel-group | 2,088 |
| Excluded: no eligible row with both groups | 1,235 |
| Excluded: no identifiable placebo group | 932 |
| Excluded: cross-over wording | 58 |
| Excluded: cluster wording | 16 |
| Eligible trials | 3,328 |

**Primary results (Table 2).** Provisionally, both planned ratios met the rule for no material change at 0.90 to 1.10. The ratio for changes from baseline was above 1, with an interval excluding 1, so absolute spread was slightly greater under treatment, inside the margin set in advance. At the narrower margin of 0.95 to 1.05 (post hoc) the final-value ratio still met the rule, but the change ratio (upper limit 1.082) was inconclusive (Table M, supplement). Prediction intervals were wide. This is partly real variation: the estimated variances between sponsors and between trials are not negligible. It is also partly implausible registry values: with ratios beyond 3-fold excluded the change ratio was 1.030 (1.018 to 1.042), the variance between trials fell from 0.160 to 0.030 and the prediction interval narrowed from 0.42 to 2.61 to 0.73 to 1.46, but this exclusion also removes any true extreme differences, so we cannot say how much of the width is error. The degrees of freedom are the Satterthwaite values of the cluster-robust model.

**Table 2. Primary results, treatment relative to placebo.**

| Ratio | Trials | Sponsors | Estimate (95% CI) | Degrees of freedom | 95% prediction interval | Variance between sponsors | Variance between trials |
|---|---|---|---|---|---|---|---|
| Coefficient-of-variation ratio, final values | 1,291 | 571 | 1.012 (0.989 to 1.037) | 395 | 0.61 to 1.69 | 0.020 | 0.048 |
| Standard deviation ratio, changes | 1,883 | 728 | 1.051 (1.020 to 1.082) | 563 | 0.42 to 2.61 | 0.054 | 0.160 |

**Revised extraction (deviation).** The latest rules gave 3,283 eligible trials. The coefficient-of-variation ratio was 1.018 (0.993 to 1.043) in 1,333 trials and the change-from-baseline ratio 1.057 (1.024 to 1.092) in 1,877; without bounded scales the latter was 1.131 (1.078 to 1.188) in 588 trials. All three provisional verdicts were unchanged.

**Secondary results.** The unscaled standard deviation ratio for final values was 0.989 (0.966 to 1.012) in 1,445 trials. The log standard deviation ratio rose with the log ratio of means: slope 0.35 (95% CI 0.20 to 0.49) for final values and 0.13 (0.08 to 0.18) for changes. A coefficient-of-variation ratio assumes a slope of 1, so it over-corrects for the observed relation. Results by therapy area are in Table 3; by outcome type and drug in the supplement. These are many comparisons without adjustment and should be read as descriptive.

**Table 3. Primary ratios by therapy area (estimate, 95% CI; trials).**

| Therapy area | Coefficient-of-variation ratio | Standard deviation ratio, changes |
|---|---|---|
| Cardiovascular | 0.974 (0.911 to 1.041); 86 | 1.033 (0.968 to 1.103); 169 |
| Digestive | 1.012 (0.797 to 1.285); 32 | 1.058 (0.917 to 1.220); 49 |
| Endocrine, metabolic and nutritional | 1.061 (0.985 to 1.144); 106 | 1.090 (0.983 to 1.209); 324 |
| Eye | 0.976 (0.860 to 1.108); 24 | 1.023 (0.973 to 1.075); 62 |
| Immune | 1.434 (1.028 to 2.000); 21 | too few |
| Infection | 0.937 (0.763 to 1.150); 11 | 1.101 (0.988 to 1.228); 13 |
| Mental and behavioural | 1.037 (1.004 to 1.070); 329 | 1.008 (0.960 to 1.059); 417 |
| Musculoskeletal | 0.945 (0.832 to 1.072); 36 | 0.997 (0.961 to 1.033); 61 |
| Neurological | 0.953 (0.879 to 1.033); 73 | 1.038 (1.004 to 1.072); 144 |
| Oncology | 1.126 (1.016 to 1.248); 48 | 1.073 (0.964 to 1.194); 73 |
| Other or unclassified | 0.998 (0.952 to 1.046); 385 | 1.107 (1.023 to 1.199); 234 |
| Respiratory | 1.010 (0.955 to 1.068); 81 | 1.067 (0.982 to 1.158); 159 |
| Skin | 0.984 (0.861 to 1.124); 28 | 1.005 (0.906 to 1.114); 104 |
| Urogenital | 0.930 (0.810 to 1.068); 31 | 1.041 (0.949 to 1.142); 69 |

**Sensitivity analyses (Table 4).** Every planned analysis but one provisionally met the same rule as the primary. Excluding bounded scales, the change-from-baseline ratio was 1.128 (1.074 to 1.185): its interval crosses 1.10, so it is inconclusive.

**Table 4. Sensitivity analyses (estimate, 95% CI; trials).**

| Analysis | Coefficient-of-variation ratio | Standard deviation ratio, changes |
|---|---|---|
| Bounded scales excluded | 0.992 (0.956 to 1.030); 571 | 1.128 (1.074 to 1.185); 592 |
| Standard errors excluded | 1.018 (0.992 to 1.044); 1,097 | 1.050 (1.023 to 1.077); 1,606 |
| Groups matched by exact arm label only | 0.998 (0.972 to 1.025); 1,014 | 1.057 (1.022 to 1.094); 1,345 |
| Placebo or vehicle wording only | 1.016 (0.994 to 1.039); 1,216 | 1.052 (1.020 to 1.085); 1,849 |
| Ratios beyond 3-fold excluded | 1.018 (0.998 to 1.039); 1,250 | 1.030 (1.018 to 1.042); 1,834 |
| Skewed outcomes excluded | 0.990 (0.962 to 1.019); 577 | not planned |

**Negative control.** Comparing two placebo groups within 62 trials gave 1.087 (0.777 to 1.522). This interval is too wide to show whether the method is free of bias. The other planned control, duplicate same-treatment groups, had too few pairs.

**Scale and size of effect (post hoc, Table 5).** The change-from-baseline result depended on the scale. Relative to the absolute mean change, treatment groups were less spread; this remained material or inconclusive when means near zero were removed by requiring both to exceed half a standard deviation. The standard deviation ratio expected at equal means was 1.005 for changes and 0.991 for final values. In trials whose groups differed more on average, the change standard deviation ratio was higher. In 39% of the 1,585 change-from-baseline trials whose two mean changes had the same sign, the mean change in at least one group was within 0.5 standard deviations of zero (963 had both above). The mean-scaled ratio is unstable for these trials, which is why the first row of Table 5 should not be read as a finding on its own. Figure 1 shows the main estimates.

**Contamination, nulls and margins (post hoc).** Removing the 9 trials judged wrong changed neither primary ratio by more than 0.001 in the latest revised extraction (Table B). Random removal of trials at the observed wrong rate, or at its upper exact limit, kept the final-value verdict in every draw and the change verdict in 84% and 73% of draws. Contamination concentrated in the most extreme effects could move the verdicts: removing the most extreme 11% of trials at either end gave change ratios from 0.964 to 1.150. The negative control and the subset nulls are in Table N. Swapping arm labels at random gave ratios centred on 1 with the confidence interval excluding 1 in 4% and 4% of replicates, so the model's intervals are close to calibrated under that null. The rise of the change standard deviation ratio with the cut-off (1.094 and 1.141, and 1.194 and 1.258 without bounded scales, which were not simulated) is not what selection on the size of the difference alone produces: neither null reached the observed ratios in the two main subsets, and the highest values reached by either null were 1.05 and 1.06 at the 97.5th percentile. The observed ratios were, however, below what the link between mean and spread in the same trials predicts (1.13 and 1.18), so the rise is compatible with the mean-spread relation rather than with a greater spread of true effects. The nulls assume normally distributed data and, for the equal-spread null, independence of spread from the mean; they do not model sponsor clustering.

**Table B. Contamination bounds, latest revised extraction (estimate, 95% CI, verdict).**

| Ratio | Scenario | Trials | Result |
|---|---|---|---|
| CV ratio, final values | Latest revised extraction, all trials | 1,333 | 1.018 (0.993 to 1.043), no material change |
| CV ratio, final values | The 9 trials judged wrong removed | 1,328 | 1.018 (0.993 to 1.043), no material change |
| CV ratio, final values | The 9 wrong and 12 doubtful trials removed | 1,321 | 1.017 (0.993 to 1.042), no material change |
| CV ratio, final values | 11% of trials removed at random, 100 draws | about 1,183 | middle 95% of estimates 1.011 to 1.024; same verdict in 100% of draws |
| CV ratio, final values | 20% of trials removed at random, 100 draws | about 1,063 | middle 95% of estimates 1.008 to 1.030; same verdict in 100% of draws |
| CV ratio, final values | Worst case: the 11% of trials with the highest, or the lowest, effects removed | 1,183 | 0.960 (0.940 to 0.979), no material change; or 1.085 (1.065 to 1.105), inconclusive |
| CV ratio, final values | Worst case: the 20% with the highest, or the lowest, effects removed | 1,062 | 0.927 (0.908 to 0.946), no material change; or 1.121 (1.102 to 1.141), material |
| SD ratio, changes | Latest revised extraction, all trials | 1,877 | 1.057 (1.024 to 1.092), no material change |
| SD ratio, changes | The 9 trials judged wrong removed | 1,873 | 1.058 (1.025 to 1.093), no material change |
| SD ratio, changes | The 9 wrong and 12 doubtful trials removed | 1,868 | 1.058 (1.025 to 1.093), no material change |
| SD ratio, changes | 11% of trials removed at random, 100 draws | about 1,666 | middle 95% of estimates 1.047 to 1.067; same verdict in 84% of draws |
| SD ratio, changes | 20% of trials removed at random, 100 draws | about 1,496 | middle 95% of estimates 1.041 to 1.074; same verdict in 73% of draws |
| SD ratio, changes | Worst case: the 11% of trials with the highest, or the lowest, effects removed | 1,666 | 0.964 (0.946 to 0.981), no material change; or 1.150 (1.117 to 1.183), material |
| SD ratio, changes | Worst case: the 20% with the highest, or the lowest, effects removed | 1,496 | 0.919 (0.897 to 0.942), inconclusive; or 1.192 (1.156 to 1.230), material |

**Table N. Negative control and nulls, planned extraction.**

| Analysis | 2.5th to 97.5th percentile of the null | Comparison |
|---|---|---|
| Negative control, arm labels swapped at random in every trial: CV ratio, final values | 0.981 to 1.019 | CI excluded 1 in 4% of 200 replicates |
| Negative control: SD ratio, changes | 0.974 to 1.024 | CI excluded 1 in 4% of 200 replicates |
| Subset with standardised difference above 0.5: observed 1.094 (1.037 to 1.155), 612 trials | label swap 0.961 to 1.052; equal true SD 0.990 to 1.010 | predicted from the mean-spread link 1.132 |
| Subset with standardised difference above 0.8: observed 1.141 (1.066 to 1.220), 347 trials | label swap 0.934 to 1.064; equal true SD 0.985 to 1.012 | predicted from the mean-spread link 1.184 |

**Outcome choice and trimming (post hoc, Table E).** Taking the last instead of the first eligible primary outcome changed the outcome used in 878 of 3,283 trials; both verdicts at 0.90 to 1.10 were unchanged. Removing the 5% of trials at each end of the log ratio, which also removes some real extremes and so narrows the intervals, left both verdicts unchanged in both extractions. These checks do not address extraction errors that lie within the trimmed range.

**Table E. One-outcome and trimmed sensitivity analyses (estimate, 95% CI; trials; verdict at 0.90 to 1.10).**

| Analysis | CV ratio, final values | Variability ratio, change from baseline |
|---|---|---|
| Last eligible primary outcome (revised rules) | 1.007 (0.980 to 1.034); 1,327; no material change | 1.046 (1.017 to 1.076); 1,875; no material change |
| Trimmed: 5% at each end removed, planned extraction | 1.021 (1.005 to 1.037); 1,163; no material change | 1.029 (1.019 to 1.040); 1,695; no material change |
| Trimmed: 5% at each end removed, revised extraction | 1.025 (1.009 to 1.042); 1,201; no material change | 1.034 (1.024 to 1.044); 1,691; no material change |

**Table 5. Post hoc analyses, planned and latest revised extraction (estimate, 95% CI; trials).**

| Analysis | Planned | Revised |
|---|---|---|
| Change CV ratio on absolute means | 0.865 (0.838 to 0.893); 1,585 | 0.835 (0.809 to 0.863); 1,568 |
| Change CV ratio, both means above 0.5 SD | 0.905 (0.878 to 0.933); 963 | 0.877 (0.850 to 0.904); 890 |
| Change CV ratio, both means above 1.0 SD | 0.957 (0.926 to 0.988); 528 | 0.944 (0.905 to 0.985); 428 |
| Change: SD ratio at equal means | 1.005 (0.977 to 1.034) | 1.012 (0.984 to 1.041) |
| Final: SD ratio at equal means | 0.991 (0.968 to 1.014) | 0.997 (0.975 to 1.021) |
| Change SD ratio, standardised difference above 0.5 | 1.094 (1.037 to 1.155); 612 | 1.103 (1.044 to 1.165); 614 |
| Change SD ratio, difference above 0.5, no bounded scales | 1.194 (1.093 to 1.305); 206 | 1.203 (1.100 to 1.315); 212 |
| Change SD ratio, standardised difference above 0.8 | 1.141 (1.066 to 1.220); 347 | 1.161 (1.084 to 1.243); 349 |
| Change SD ratio, difference above 0.8, no bounded scales | 1.258 (1.088 to 1.454); 118 | 1.279 (1.101 to 1.487); 122 |
| Final CV ratio, standardised difference above 0.5 | 1.015 (0.949 to 1.085); 373 | 1.043 (0.979 to 1.111); 391 |
| Final CV ratio, standardised difference above 0.8 | 1.014 (0.912 to 1.128); 196 | 1.035 (0.935 to 1.145); 204 |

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
- **H.** The registry does not link results groups to protocol arms; 856 of the 3,328 eligible trials were linked by rules other than an exact label, and a person should spot-check them.
- **H.** Change and final values were told apart from free text. Mislabelled standard errors and standard deviations, and count outcomes missed by the text rules, may remain.
- **F.** One outcome per trial was used (the first eligible primary outcome in registry order), which may favour the scale the sponsor listed first. Using the last eligible primary outcome instead changed the outcome in 878 trials and did not change either verdict (Table E).
- **F.** The planned negative control (two placebo groups) was uninformative; the arm-label swap gives a calibration of the pipeline's null but not of the extraction.
- **H.** The second implementation was written by the same AI system on the same extracted data, so it checks the model, not the eligibility rules; an independent reimplementation of the rules is needed.
- **F.** The margin of 0.90 to 1.10 is a judgement; verdicts at 0.95 to 1.05 are also given.
- **X.** Pre-specification was thin: protocol freeze, three rule versions and the analyses occurred on one calendar day, and one AI system did all of it.

## Data and code availability

Protocol, code and the data manifest: https://github.com/mahmood726-cyber/synthesis-outcome-spread-protocol (tag v1.0). The source data are public on ClinicalTrials.gov. The raw download is 36 compressed files (64 MB) taken on 17 December 2026 (registry data timestamp 2026-12-17T10:00:07 UTC); they are not in the repository, only their SHA-256 values. Because the registry is updated continuously and the API gives no historical snapshot, running `code/download.py` again will give different files; the study can be re-run exactly only from the original files. We therefore plan to deposit the raw files and the extracted pairs in a public repository with a DOI: [REPOSITORY AND DOI TO BE ADDED, OWNER TO CONFIRM]. Results files (`results/*.json`) are in the repository. Licence: [OWNER TO CONFIRM].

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
7. Zarin DA, Tse T, Williams RJ, Califf RM, Ide NC. The ClinicalTrials.gov results database: update and key issues. N Engl J Med. 2011;364:852-860. doi:10.1056/NEJMsa1012065
8. Nakagawa S, Poulin R, Mengersen K, Reinhold K, Engqvist L, Lagisz M, et al. Meta-analysis of variation: ecological and evolutionary applications and beyond. Methods Ecol Evol. 2015;6:143-152. doi:10.1111/2041-210X.12309
9. Tipton E. Small sample adjustments for robust variance estimation with meta-regression. Psychol Methods. 2015;20:375-393. doi:10.1037/met0000011
10. Pustejovsky JE, Tipton E. Small-sample methods for cluster-robust variance estimation and hypothesis testing in fixed effects models. J Bus Econ Stat. 2018;36:672-683. doi:10.1080/07350015.2016.1247004
11. Viechtbauer W. Conducting meta-analyses in R with the metafor package. J Stat Softw. 2010;36(3). doi:10.18637/jss.v036.i03
12. Murad MH, Wang Z. Guidelines for reporting meta-epidemiological methodology research. Evid Based Med. 2017;22:139-142. doi:10.1136/ebmed-2017-110713
13. Kuss O, Opitz ME, Brandstetter LV, Schlesinger S, Roden M, Hoyer A. How amenable is type 2 diabetes treatment for precision diabetology? A meta-regression of glycaemic control data from 174 randomised trials. Diabetologia. 2023;66:1622-1632. doi:10.1007/s00125-023-05951-2
