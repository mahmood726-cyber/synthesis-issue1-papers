# Supplement, study 78

Everything below is generated from files in this folder (results/results.json, results/second_results.json, results/second_stage1.json, results/counts_extra.json); numbers are not typed by hand. Regenerate the S1 table with `python -I code/compare_second.py`.

## Supplement S1. Agreement between the first program and the independent second program

The second program (independent/build_second.py, independent/second.js) was written from the protocol text by a separate instance of the same kind of model, without reading the first program's code, data or results; its isolation was by instruction only. It was run on 22 December 2026 on the AACT snapshot of 17 December 2026. Sample size differs between the programs (cause: rule implementations, mainly the first program's narrower word list for baseline group titles, see S6); the verdicts do not.

**Table S1. Counts and verdicts from the first program and the independent second program.**

| Quantity | First program | Second program |
|---|---|---|
| main: measures | 20,414 | 20,341 |
| main: gross (p<1e-4) observed | 71 | 71 |
| main: gross expected | 2.059 | 2.051 |
| main: body observed | 945 | 948 |
| main: body expected | 1,021 | 1,018 |
| main: body ratio | 0.9251 | 0.9314 |
| main: body ratio CI low | 0.8642 | 0.868 |
| main: body ratio CI high | 0.9903 | 0.9947 |
| positive control: measures | 561 | 521 |
| positive control: gross (p<1e-4) observed | 48 | 35 |
| positive control: gross expected | 0.05655 | 0.05254 |
| positive control: body observed | 74 | 71 |
| positive control: body expected | 28.07 | 26.07 |
| positive control: body ratio | 2.636 | 2.723 |
| positive control: body ratio CI low | 2.099 | 2.09 |
| positive control: body ratio CI high | 3.311 | 3.357 |
| negative control: measures | 2,581 | 2,570 |
| negative control: gross (p<1e-4) observed | 1 | 1 |
| negative control: gross expected | 0.2611 | 0.26 |
| negative control: body observed | 108 | 108 |
| negative control: body expected | 129.2 | 128.7 |
| negative control: body ratio | 0.8357 | 0.8392 |
| negative control: body ratio CI low | 0.6872 | 0.6752 |
| negative control: body ratio CI high | 1.016 | 1.003 |
| main: gross excess per 1,000 (first: delta*1000) | 3.377 | 3.39 |
| main: gross excess CI low per 1,000 | 2.383 | 2.392 |
| main: gross excess CI high per 1,000 | 4.563 | 4.581 |
| main: observed p<0.000001 | 37 | 37 |
| main: observed p<0.0001 | 71 | 71 |
| main: observed p<0.001 | 117 | 116 |
| main: observed p<0.01 | 308 | 308 |
| main: observed p<0.05 | 1,016 | 1,019 |
| synthetic null: gross observed (first: 1 draw; second: pooled 4 draws) | 3 | 12 |
| synthetic null: body ratio (first: 1 draw; second: pooled 4 draws) | 1.04 | 0.9685 |

Verdicts (first program / second program):

- main tail {'first': 'excess', 'second': 'excess', 'same': True}
- main body {'first': 'consistent with chance', 'second': 'consistent with chance', 'same': True}
- positive control tail {'first': 'excess', 'second': 'excess', 'same': True}
- positive control body {'first': 'excess', 'second': 'excess', 'same': True}
- negative control tail {'first': 'inconclusive', 'second': 'inconclusive', 'same': True}
- negative control body {'first': 'consistent with chance', 'second': 'consistent with chance', 'same': True}

The synthetic-null rows are not a like-for-like comparison: the first program used one draw, the second four pooled draws. The second program's own flag `consistent_with_chance_body` for its pooled synthetic null is False (pooled body ratio 0.969, interval 0.938 to 0.999).

### Second program: stage 2 self-validation (12 checks, all pass: True)

- t df=10, t=2.228139 two-sided p (table: 0.05): pass
- t df=30, t=2.042272 two-sided p (table: 0.05): pass
- t df=1e6, t=1.959964 two-sided p (normal 0.05): pass
- t df=1 (Cauchy) P(|T|>1) = 0.5: pass
- t df=2 closed form P(|T|>2)=1-2/sqrt(6): pass
- t df=5 P(T>2.015048)=0.05 (table): pass
- tCrit(0.05, df=10) = 2.228139: pass
- null P(p<0.05), no rounding, equals edge: pass
- null P(p<0.05), negligible rounding (u/SE ~ 7e-4) ~ 0.05: pass
- null P(p<0.05) with strong rounding vs Monte Carlo (400k draws, tol 4 sd): pass
- null P(p<1e-4) with strong rounding vs Monte Carlo (tol 4 sd of MC): pass
- strong rounding inflates P(p<0.05) above nominal: pass

### Second program: stage 1 trial and measure filters (main split, both randomised and non-randomised)

Trials:
- interventional_parallel_results_both_alloc: 44,735
- in_main_split: 35,944
- exactly_two_design_groups: 24,895
- exactly_two_baseline_groups_ex_total: 23,163
- group_title_not_sex_age_race_cohort: 22,675
- no_cluster_or_crossover_wording: 22,186
- measure_keys_with_mean_rows: 35,115

Measures:
- k_two_arms: 34,895
- one_value_per_arm: 34,872
- sd_type: 33,092
- plain: 32,765
- n10: 30,191
- sd_res: 28,342
- sd_le_mean: 27,162
- rounding_ok: 23,888
- total_consistency_dropped: 2,365
- dup_dropped: 29
- strat_dropped: 655
- total_checked: 23,871

Kept: 20,862 measures from 11,871 trials (first program: 20,975 measures; 11,522 randomised plus 425 non-randomised trials).

### Second program: gross and moderate counts by variable family (main sample)

- age: gross O 26 / E 1.08; moderate ratio 0.94
- score: gross O 9 / E 0.21; moderate ratio 0.95
- other: gross O 19 / E 0.38; moderate ratio 0.99
- anthro: gross O 7 / E 0.25; moderate ratio 0.86
- lab: gross O 6 / E 0.10; moderate ratio 0.72
- bp: gross O 4 / E 0.03; moderate ratio 0.92

## Supplement S5. STROBE checklist (cross-sectional / meta-research adaptation)

Item numbers are those of the STROBE statement for cross-sectional studies. The unit of study is a registry record, not a person, so items on participants, follow-up, confounding and missing participant data are adapted or not applicable, as stated.

**Table S2. STROBE checklist items, where each is addressed and its status.**

| # | Item | Where | Status |
|---|---|---|---|
| 1a | Design in title or abstract | Title ("registry-wide screen"), Abstract | Met |
| 1b | Informative, balanced abstract | Abstract | Met |
| 2 | Background and rationale | Background | Met |
| 3 | Objectives, hypotheses | Background (last paragraph); Methods, Statistics | Met |
| 4 | Key elements of design | Methods, Protocol and Data and sample | Met |
| 5 | Setting, dates | Methods: AACT snapshot of 17 December 2026; run 18 December 2026 | Met |
| 6 | Eligibility, selection | Methods, Data and sample | Met |
| 7 | Variables, outcomes, definitions | Methods, Statistics (two co-primary estimands, margins) | Met |
| 8 | Sources of data, measurement | Methods, Data and sample; participant-count proxy stated | Met, with a stated limit |
| 9 | Bias | Methods (controls, n proxy, rounding); Limitations | Partly: the main threats are disclosed, not all removed |
| 10 | Study size | Results, Sample (all eligible records; no sample-size calculation) | Met |
| 11 | Quantitative variables | Methods, Statistics (rounding, thresholds) | Met |
| 12a-e | Statistical methods, subgroups, missing data, sensitivity | Methods, Statistics; Results (post hoc labelled) | Met; missing data handled by exclusion rules |
| 13 | Participants at each stage | Results, Sample; counts_extra.json (23,163 candidate trials; 2,479 dropped by the total-row check) | Met |
| 14 | Descriptive data | Table 1 | Met |
| 15 | Outcome data | Table 2 | Met |
| 16 | Main results, precision | Table 2; Results text | Met |
| 17 | Other analyses | Tables 3 and 4; sensitivity to n; uniformity | Met |
| 18 | Key results | Discussion, first paragraph | Met |
| 19 | Limitations | Discussion, Limitations | Met; the referee's F, H and X classes are in CHECKS.md |
| 20 | Interpretation | Discussion | Partly: see CHECKS.md items for the body deficit and companion-screen wording |
| 21 | Generalisability | Discussion, Limitations (one snapshot; registry results only) | Partly |
| 22 | Funding | Declarations | Open: owner to supply |

## Supplement S6. Why the two programs kept different measures (22 Dec 2026; source: results/second_diagnosis.json)

Of 20,975 measures kept by the first program (main and positive control) and 20,862 by the second, 20,635 were common; 340 were kept only by the first and 227 only by the second.

**Table S3. Measures kept by only one program, by the rule of the other program that removed them.**

| Rule that removed the measure in the other program | Only first program kept (main / positive control) | Only second program kept |
|---|---|---|
| Group-title rule (age bands, years, months, comparison signs, bare cohort: second program only) | 110 / 45 (gross p<1e-4: 1 / 12) | 0 |
| Cluster or crossover wording (different regular expressions) | 84 / 1 | 162 |
| Stratification wording (second program also read arm descriptions; different word lists) | 75 / 3 | 54 / 9 |
| Total-row mean tolerance | 19 / 0 | 0 |
| Duplicate measure within a trial | 3 / 0 | 2 / 0 |

Gross measures (p<1e-4) in the discordant sets: first-only 14 (main 1, positive control 13), second-only 1 (main). Hence the main gross counts agree (71 and 71) by cancellation of 1 against 1, and the positive-control counts differ by 13 (48 against 35).

Rerun of the frozen analysis (code/analyse.py unchanged) on the first program's measures, post hoc:

**Table S4. Rerun of the frozen analysis on the first program's measures after removing trials failing the second program's group-title rule (post hoc).**

| Sample | Main measures | Main gross O / E | Excess per 1,000 | Main moderate ratio | Positive control measures | Positive control gross O |
|---|---|---|---|---|---|---|
| Frozen result (first program) | 20,414 | 71 / 2.06 | 3.4 (2.4 to 4.6) | 0.93 (0.86 to 0.99) | 561 | 48 |
| Trials removed by the second program's group-title rule | 20,304 | 70 / 2.05 | 3.3 (2.4 to 4.5) | 0.93 (0.86 to 0.99) | 516 | 36 |
| Measures kept by both programs | 20,123 | 70 / 2.03 | 3.4 (2.4 to 4.6) | 0.93 (0.87 to 0.99) | 512 | 35 |

All verdicts (tail and body, three strata) are the same in the three rows.

## Supplement S7. Post hoc calibration of the null with rounding of the standard deviations, and cluster-robust sponsor test (source: results/posthoc2.json)

Gross (p<1e-4) count per rounding stratum, main sample: observed, expected from the frozen null, and expected from 1,000 simulated draws in which means and standard deviations are rounded as written.

**Table S5. Gross count per rounding stratum: observed, frozen expected and simulated expected (post hoc).**

| Stratum | Measures | Observed | Frozen expected | Simulated expected (SD rounded) |
|---|---|---|---|---|
| All | 20,414 | 71 | 2.06 | 2.08 |
| Rounding-insensitive (round ratio at most 0.1) | 10,430 | 16 | 1.04 | 1.07 |
| Rounding-sensitive (above 0.1) | 9,984 | 55 | 1.02 | 1.01 |
| Round ratio 0.1 to 0.25 | 6,969 | 24 | 0.70 | 0.69 |
| Round ratio above 0.25 | 3,015 | 31 | 0.31 | 0.33 |
| Smaller SD under 30 units of its last decimal | 1,289 | 24 | 0.13 | 0.12 |
| Smaller SD 30 units or more | 19,125 | 47 | 1.93 | 1.96 |

Industry against other lead sponsors: difference 3.8 per 1,000 (1.8 to 5.7); z 3.75 (clustered by trial), 3.28 (clustered by lead sponsor name); permutation p 0.0004 and 0.0015. Post hoc, unadjusted.

## Supplement S8. Post hoc normality and skewness sensitivity (22 Dec 2026; source: results/posthoc3.json)

Main sample, gross tail (p below 0.0001). The gamma-sampled null draws raw samples (arms of up to 300 participants) from a gamma distribution with the measure's common mean and pooled standard deviation, rounds means and standard deviations as written, and recomputes the pooled t-test p. Monte Carlo error of the all-measures simulated expected count: 0.13. Non-negative variables are assumed; bounded scores, mixtures and ties are not modelled.

**Table S6. Gross counts by coefficient of variation under the pooled and Welch tests, and expected counts under normal and skewed nulls (post hoc).**

| Stratum (CV = pooled SD over absolute mean) | Measures | Gross observed (pooled t) | Gross observed (Welch) | Expected, frozen normal null | Expected, gamma-sampled null (100 draws) |
|---|---|---|---|---|---|
| CV 0.5 to < 1 | 2014 | 4 | 3 | 0.20 | 0.12 |
| CV < 0.5 | 18380 | 67 | 64 | 1.85 | 1.60 |
| CV >= 1 | 20 | 0 | 0 | 0.00 | 0.00 |
| all | 20414 | 71 | 67 | 2.06 | 1.72 |
