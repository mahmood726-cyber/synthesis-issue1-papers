# Supplement

## Warning on the tables
Tables S1 to S3 are provisional. They have not been checked by a person against the registry. Do not use them to plan a trial.

## S1. Amendment to the protocol (17 December 2026)
Made after the development check and after a first table had been produced; the release check had not started.

- Where a row title lists participant numbers and the row has no denominator of its own, the listed numbers are used; a row whose list cannot be matched to the arms is not used.
- Titles or rows containing minimum, maximum, maximal, peak, lowest, highest or nadir are not used.
- A measure whose whole time frame is "baseline" or "screening", or a row naming baseline with only week or day 0, is classed as baseline.
- A row classed as change is re-classed as a value at a time point when every arm mean is above 60 mmHg, 5.5 percentage points of HbA1c or 200 m.
- Groups whose title starts with "before", "baseline" or "pre-treatment" are not used as arms.
- A month is counted as 4 weeks, and numbers from one to twelve written as words are read in time frames.
- "High blood pressure" counts as hypertension.
- After reading counts of excluded units (not the sample): more spellings of mmHg, mg/dL, mmol/L and metres are recognised, and "change in HbA1c (%)" is read as a change in percentage points.

## S1b. Second amendment (17 December 2026)
Made after a second development check of 100 other rows; the release check had not started.

- Added check: a row is not used when the participants summed over its arms exceed, by more than one tenth, the number in the trial's baseline table. This removes crossover comparisons, factorial designs and combined columns counted as extra arms. The margin was set after seeing counts and a few removed rows.
- A value at a time point or at baseline must have every arm mean in a range a level can take (systolic pressure 60 to 260 mmHg, diastolic 35 to 160 mmHg, LDL cholesterol 30 to 400 mg/dL, HbA1c 3.5 to 16 percentage points, walk distance 100 to 900 m). Otherwise it is classed as change if the measure's title, time frame or description speaks of a change or difference, and is not used if not.
- A row whose title names another measure and not the outcome is not used, and very-low-density lipoprotein is not read as LDL cholesterol.
- Lists written as "(n=..; n=..)" are read; a list that cannot be read makes the row unusable.
- A column headed total, overall or all participants is not counted as an arm when there are other columns.
- Fields outside the release rule: a time point in the title is used first; hours after dosing are converted; ambulatory readings named only in the description set the blood pressure setting; "CKD" and diabetic kidney disease count as chronic kidney disease.

## S1c. Third amendment (17 December 2026)
Made after a third development check of 100 other rows; the release check had not started.

- A title or row that names a goal is not used. Small dense LDL is not read as LDL cholesterol, and a row naming phospholipid or free cholesterol is not used.
- Lists of participant numbers written without brackets are read; a list that does not match the arms, or contains a thousands separator, makes the row unusable.
- A column headed entire, or all groups, arms, treated or enrolled, is not counted as an arm; nor is a column headed all, combined or pooled whose number is the sum of at least two others.
- A baseline value from a least-squares estimate is not used, nor is a value or baseline row from standard errors in which every arm repeats the same mean and standard error.
- When a title lists several measures and the row names something else, the row is not used (found while comparing outputs, not in the sample).
- Fields outside the release rule: early withdrawal visits are not used; "non-diabetic" and diabetes risk are not counted as diabetes; times given in minutes or hours after an event are classed as up to 12 weeks.

## S1d. Fourth amendment (17 December 2026)
Made before any row of the release check had been answered. The release sample is read by one member of the study lead's team who did not write or test the rules, not by the study lead. The sample, the five items, the release rule and the extraction rules are unchanged.

## S2. Departures and points of interpretation
- The protocol does not say which rows make up the sampling pool. All samples are drawn from trial values in a listed population. The release sample omits any trial and outcome in an earlier sample or read while the rules were revised.
- The release sample is drawn with seed 7; the protocol said seed 2. The seed-2 and seed-4 sheets were drawn under earlier rules and none of their rows was answered.
- The release check is read by a member of the study lead's team, not by the study lead (Amendment 4, made before any row had been answered).
- A third development check and a holdout measurement, both read by the AI assistant, are not in the protocol. The holdout does not replace the release check.
- Rows read while the first amendment was tried were not logged, so a later sample may contain some of them.
- The release sheet asks about follow-up band, blood pressure setting and population as secondary items. The release rule is unchanged.
- The two comparisons of SDs are ratios of row medians. The protocol asked for the difference between change and value SDs and did not fix the measure.
- The release-check sheet shows the group figures behind each SD. The checker verifies these inputs, not the pooling arithmetic, which is covered by a program test.

- Added at the second review (23 December 2026), post hoc: trial-level resampling intervals, size-weighted percentiles, sampling share by outcome, the within-trial comparison of change and value SDs and Figure 1. Population, follow-up and setting accuracy were made co-reported items for the release check (the release sheet already asked them). No extraction rule was changed.
- Added after review, post hoc and not in the protocol: the estimate of sampling error in the spread of SDs, the count of rows with fewer than 20 trials, the run with plausible ranges widened twofold, the pass probabilities of the release rule and Table 3. No extraction rule was changed for them.

## S2b. Order of events and sampling details (moved from Methods)
- Before the protocol: a probe of 100 records that printed only counts of measure types and unit strings.
- 16 December 2026: protocol written and its SHA-256 hash recorded, before any SD was extracted or summarised. No external time stamp; not registered.
- 17 December 2026: four amendments, all made after tables had been produced. The first three each followed a development check. The protocol and the first two amendments were made public (https://github.com/mahmood726-cyber/synthesis-sd-reference-protocol, tag v1.0) after the first two development checks and before the release check. The third amendment was hashed on the same day, before the holdout was read, and was added to the same repository (tag v1.1) after the holdout was read and before the release check. The fourth amendment (tag v1.2), made before any release-check row had been answered, changed who reads the release sample, from the study lead to a member of the study lead's team who did not write or test the rules.
- Samples: development check 1 seed 1; check 2 seed 3; check 3 seed 5; holdout seed 6; release check seed 7 (the protocol named seed 2). The seed-4 sheet was unused.
- Post hoc analyses of 23 December 2026 (code/posthoc2.py, results/posthoc2.json): trials were resampled with replacement across all rows at once (seed 20261223, 2,000 resamples, percentile intervals); the within-trial comparison used a separate trial resampling (seed 20261224, 2,000 resamples). Weighted percentiles place each value at (cumulative weight minus half its weight) divided by total weight, with weight the number of participants, and interpolate linearly. Unweighted percentiles are the inclusive method. Figure 1 data are in results/figure1_data.csv.
- Row-level comparison of change and value SDs (the protocol's comparison, ratio of row medians; the two rows of a pair can contain different trials): the median SD for change from baseline was lower than that for the value at a time point in 13 of 14 comparable groups (median ratio 0.91). In 14 pairs of rows that differed only in value type, both with posted SDs, the median SD for change was lower than for the value at a time point in 13; the median ratio was 0.91 (range 0.70 to 1.02). By outcome the median ratio was 0.90 for systolic pressure (5 pairs), 0.93 for diastolic pressure (4), 0.78 for HbA1c (4) and 0.94 for LDL cholesterol (1); walk distance had no pair.

## S3. Searches for earlier work
PubMed, 17 December 2026, searches for: standard deviations from ClinicalTrials.gov results for sample size calculation; assumed against observed SD; SDs from pilot or external data; and databases or distributions of SDs across trials. Several queries returned nothing or were refused by the service's rate limit and were not all repeated. One web search for a database of SDs extracted from ClinicalTrials.gov found guidance on choosing SDs but no such database. A second search on the same day (PubMed and two web search tools) looked for automated extraction from ClinicalTrials.gov, distributions of SDs across trials for blood pressure, HbA1c and walk distance, and sample size methods that allow for an uncertain SD. It found software that copies registry data for meta-analysis and no published table of SDs across registry trials for these outcomes. Embase and Google Scholar were not searched. These searches were not systematic.

## S4. Reporting items (STROBE, adapted to a study of records)

| Item | Where |
|---|---|
| 1a Design in title or abstract | Title; Abstract, Methods |
| 1b Informative abstract | Abstract |
| 2 Background | Introduction |
| 3 Objectives | Introduction, last paragraph; no hypothesis |
| 4 Study design | Methods: Protocol, Records |
| 5 Setting and dates | Methods: Records; Data and code availability (records as posted on 16 December 2026) |
| 6 Eligibility and selection | Methods: Records, Extraction |
| 7 Variables | Methods: Extraction |
| 8 Data sources and measurement | Methods: Records, Extraction, Accuracy checks |
| 9 Bias | Methods: Accuracy checks; Discussion: Limitations |
| 10 Study size | All eligible records; no size calculation. Accuracy samples of 100 rows |
| 11 Quantitative variables | Methods: Extraction (units, plausible ranges, follow-up bands) |
| 12a Statistical methods | Methods: Extraction; Post hoc analyses |
| 12b Subgroups | Methods: Extraction (groups by population, value type, setting, follow-up, source) |
| 12c Missing data | Methods: Extraction (rows not used); Table 1 |
| 12d Sampling strategy | Not applicable to the records (all taken); random samples for accuracy checks |
| 12e Sensitivity analyses | Methods: Post hoc analyses |
| 13 Numbers at each step | Results: Coverage, Table 1. No flow diagram |
| 14a Characteristics | Results: Coverage, Provisional distributions. Trial characteristics such as phase, size and region were not extracted: not reported |
| 14b Missing data per variable | Table 1; follow-up band may be unclear |
| 14c Follow-up time | Follow-up bands, Tables S1 to S3 |
| 15 Outcome data | Tables 3 and S1 to S3 |
| 16 Main results | Results: Provisional distributions; unadjusted percentiles |
| 17 Other analyses | Results: Change against value; Spread, sampling error and plausible ranges |
| 18 Key results | Discussion |
| 19 Limitations | Discussion: Limitations |
| 20 Interpretation | Discussion |
| 21 Generalisability | Discussion: Limitations (only trials with posted results) |
| 22 Funding | Declarations (to be confirmed) |

## Table S1. Posted SDs: distribution across trials (provisional)
P10, Q1, Q3 and P90 are the 10th, 25th, 75th and 90th percentiles.

| Outcome | Population | Value type | Setting | Follow-up | Unit | Trials | P10 | Q1 | Median | Q3 | P90 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Diastolic BP | Diabetes | baseline | other or unstated | not applicable | mmHg | 21 | 7.68 | 8.11 | 8.59 | 11.10 | 11.85 |
| Diastolic BP | Diabetes | change | other or unstated | 13 to 26 weeks | mmHg | 26 | 7.96 | 8.27 | 8.68 | 9.00 | 10.67 |
| Diastolic BP | Diabetes | change | other or unstated | 27 to 52 weeks | mmHg | 27 | 7.71 | 8.50 | 8.87 | 9.52 | 10.33 |
| Diastolic BP | Diabetes | change | other or unstated | over 52 weeks | mmHg | 15 | 8.40 | 8.94 | 9.46 | 10.00 | 10.48 |
| Diastolic BP | Diabetes | change | other or unstated | up to 12 weeks | mmHg | 16 | 6.28 | 7.50 | 8.98 | 10.02 | 10.57 |
| Diastolic BP | Diabetes | value | other or unstated | 13 to 26 weeks | mmHg | 14 | 7.96 | 8.49 | 9.47 | 10.69 | 11.41 |
| Diastolic BP | Diabetes | value | other or unstated | up to 12 weeks | mmHg | 10 | 7.17 | 8.02 | 8.80 | 10.14 | 11.43 |
| Diastolic BP | Hypertension | baseline | other or unstated | not applicable | mmHg | 23 | 6.79 | 7.86 | 8.45 | 9.88 | 11.83 |
| Diastolic BP | Hypertension | change | ambulatory | up to 12 weeks | mmHg | 20 | 4.99 | 5.85 | 6.92 | 7.88 | 10.47 |
| Diastolic BP | Hypertension | change | other or unstated | 13 to 26 weeks | mmHg | 19 | 8.41 | 8.82 | 9.46 | 10.68 | 12.34 |
| Diastolic BP | Hypertension | change | other or unstated | 27 to 52 weeks | mmHg | 14 | 7.96 | 9.97 | 10.20 | 11.16 | 13.35 |
| Diastolic BP | Hypertension | change | other or unstated | up to 12 weeks | mmHg | 73 | 6.89 | 7.62 | 9.02 | 9.76 | 10.44 |
| Diastolic BP | Hypertension | value | other or unstated | 13 to 26 weeks | mmHg | 15 | 7.42 | 8.68 | 10.00 | 11.25 | 12.41 |
| Diastolic BP | Hypertension | value | other or unstated | up to 12 weeks | mmHg | 25 | 7.12 | 7.79 | 9.94 | 10.51 | 10.85 |
| Diastolic BP | Obesity | change | other or unstated | 27 to 52 weeks | mmHg | 11 | 7.69 | 8.42 | 9.05 | 10.07 | 10.31 |
| Diastolic BP | Obesity | change | other or unstated | over 52 weeks | mmHg | 21 | 8.69 | 9.00 | 9.33 | 9.99 | 10.34 |
| HbA1c | Diabetes | baseline | - | not applicable | %-points | 98 | 0.66 | 0.80 | 1.04 | 1.43 | 1.90 |
| HbA1c | Diabetes | change | - | 13 to 26 weeks | %-points | 179 | 0.60 | 0.77 | 0.95 | 1.09 | 1.42 |
| HbA1c | Diabetes | change | - | 27 to 52 weeks | %-points | 109 | 0.72 | 0.85 | 1.00 | 1.25 | 1.82 |
| HbA1c | Diabetes | change | - | over 52 weeks | %-points | 48 | 0.80 | 0.89 | 1.13 | 1.47 | 2.01 |
| HbA1c | Diabetes | change | - | up to 12 weeks | %-points | 97 | 0.45 | 0.57 | 0.77 | 0.95 | 1.28 |
| HbA1c | Diabetes | value | - | 13 to 26 weeks | %-points | 90 | 0.65 | 0.84 | 1.07 | 1.59 | 1.80 |
| HbA1c | Diabetes | value | - | 27 to 52 weeks | %-points | 58 | 0.47 | 0.89 | 1.38 | 1.69 | 1.90 |
| HbA1c | Diabetes | value | - | over 52 weeks | %-points | 20 | 0.54 | 0.88 | 1.36 | 1.82 | 2.10 |
| HbA1c | Diabetes | value | - | up to 12 weeks | %-points | 61 | 0.62 | 0.86 | 1.09 | 1.44 | 1.81 |
| HbA1c | Obesity | change | - | 13 to 26 weeks | %-points | 10 | 0.20 | 0.23 | 0.52 | 0.85 | 1.37 |
| HbA1c | Obesity | change | - | 27 to 52 weeks | %-points | 20 | 0.22 | 0.27 | 0.49 | 0.94 | 1.31 |
| HbA1c | Obesity | change | - | over 52 weeks | %-points | 19 | 0.26 | 0.27 | 0.30 | 0.84 | 1.08 |
| LDL cholesterol | Diabetes | baseline | - | not applicable | mg/dL | 10 | 25.82 | 27.64 | 31.60 | 36.05 | 39.77 |
| LDL cholesterol | Diabetes | change | - | 13 to 26 weeks | mg/dL | 13 | 19.94 | 22.55 | 27.47 | 33.01 | 37.65 |
| LDL cholesterol | Diabetes | change | - | up to 12 weeks | mg/dL | 13 | 18.98 | 19.51 | 23.07 | 27.34 | 32.34 |
| LDL cholesterol | Dyslipidaemia | baseline | - | not applicable | mg/dL | 15 | 22.29 | 24.95 | 34.55 | 44.24 | 61.08 |
| LDL cholesterol | Dyslipidaemia | change | - | up to 12 weeks | mg/dL | 17 | 21.37 | 25.45 | 30.16 | 31.11 | 36.65 |
| LDL cholesterol | Dyslipidaemia | percent change | - | 13 to 26 weeks | percent | 14 | 17.14 | 21.63 | 24.67 | 28.70 | 30.07 |
| LDL cholesterol | Dyslipidaemia | percent change | - | 27 to 52 weeks | percent | 16 | 16.99 | 19.58 | 26.16 | 32.06 | 33.65 |
| LDL cholesterol | Dyslipidaemia | percent change | - | up to 12 weeks | percent | 50 | 13.22 | 15.88 | 18.48 | 23.68 | 26.38 |
| LDL cholesterol | Dyslipidaemia | value | - | up to 12 weeks | mg/dL | 14 | 22.24 | 26.12 | 31.94 | 34.17 | 37.84 |
| Systolic BP | Diabetes | baseline | other or unstated | not applicable | mmHg | 24 | 11.14 | 13.60 | 14.84 | 16.47 | 17.61 |
| Systolic BP | Diabetes | change | other or unstated | 13 to 26 weeks | mmHg | 31 | 11.59 | 12.50 | 13.49 | 15.06 | 18.05 |
| Systolic BP | Diabetes | change | other or unstated | 27 to 52 weeks | mmHg | 35 | 11.32 | 12.69 | 13.90 | 16.48 | 17.46 |
| Systolic BP | Diabetes | change | other or unstated | over 52 weeks | mmHg | 16 | 12.53 | 13.33 | 14.40 | 15.17 | 17.46 |
| Systolic BP | Diabetes | change | other or unstated | up to 12 weeks | mmHg | 22 | 8.84 | 9.61 | 12.37 | 13.37 | 17.67 |
| Systolic BP | Diabetes | value | other or unstated | 13 to 26 weeks | mmHg | 15 | 12.08 | 14.16 | 15.06 | 16.94 | 19.41 |
| Systolic BP | Diabetes | value | other or unstated | up to 12 weeks | mmHg | 12 | 8.86 | 12.51 | 13.86 | 16.78 | 20.36 |
| Systolic BP | Hypertension | baseline | other or unstated | not applicable | mmHg | 28 | 6.95 | 8.21 | 11.79 | 16.64 | 19.00 |
| Systolic BP | Hypertension | change | ambulatory | up to 12 weeks | mmHg | 22 | 8.58 | 9.66 | 10.32 | 14.29 | 15.91 |
| Systolic BP | Hypertension | change | other or unstated | 13 to 26 weeks | mmHg | 25 | 12.12 | 13.53 | 15.00 | 18.00 | 21.38 |
| Systolic BP | Hypertension | change | other or unstated | 27 to 52 weeks | mmHg | 15 | 11.49 | 12.06 | 16.03 | 18.05 | 19.51 |
| Systolic BP | Hypertension | change | other or unstated | up to 12 weeks | mmHg | 76 | 8.83 | 11.34 | 13.70 | 15.77 | 17.36 |
| Systolic BP | Hypertension | value | other or unstated | 13 to 26 weeks | mmHg | 18 | 10.91 | 14.50 | 15.84 | 18.09 | 19.57 |
| Systolic BP | Hypertension | value | other or unstated | 27 to 52 weeks | mmHg | 14 | 14.56 | 15.72 | 16.70 | 19.07 | 20.75 |
| Systolic BP | Hypertension | value | other or unstated | up to 12 weeks | mmHg | 26 | 9.41 | 11.98 | 15.15 | 16.88 | 17.87 |
| Systolic BP | Obesity | change | other or unstated | 27 to 52 weeks | mmHg | 17 | 11.49 | 12.00 | 14.60 | 16.89 | 18.38 |
| Systolic BP | Obesity | change | other or unstated | over 52 weeks | mmHg | 21 | 11.13 | 13.42 | 13.71 | 14.51 | 15.00 |
| Six-minute walk | Heart failure | baseline | - | not applicable | m | 10 | 92.31 | 105.21 | 113.00 | 132.38 | 155.59 |
| Six-minute walk | Pulmonary hypertension | baseline | - | not applicable | m | 10 | 74.14 | 76.08 | 83.36 | 99.18 | 105.78 |
| Six-minute walk | Pulmonary hypertension | change | - | 13 to 26 weeks | m | 21 | 39.68 | 49.15 | 64.79 | 75.83 | 83.64 |
| Six-minute walk | Pulmonary hypertension | change | - | up to 12 weeks | m | 10 | 45.38 | 50.98 | 57.57 | 69.32 | 74.12 |

## Table S2. SDs derived from standard errors of means (provisional)

| Outcome | Population | Value type | Setting | Follow-up | Unit | Trials | P10 | Q1 | Median | Q3 | P90 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Diastolic BP | Hypertension | change | other or unstated | up to 12 weeks | mmHg | 10 | 6.18 | 6.77 | 7.90 | 9.67 | 12.35 |
| HbA1c | Diabetes | baseline | - | not applicable | %-points | 21 | 0.78 | 0.83 | 0.91 | 0.98 | 1.15 |
| HbA1c | Diabetes | change | - | 13 to 26 weeks | %-points | 60 | 0.72 | 0.81 | 0.93 | 1.08 | 1.55 |
| HbA1c | Diabetes | change | - | 27 to 52 weeks | %-points | 15 | 0.66 | 0.80 | 0.90 | 1.13 | 1.78 |
| HbA1c | Diabetes | change | - | up to 12 weeks | %-points | 33 | 0.46 | 0.61 | 0.75 | 1.08 | 1.23 |
| HbA1c | Diabetes | value | - | 13 to 26 weeks | %-points | 11 | 0.92 | 0.97 | 1.16 | 1.21 | 1.29 |
| HbA1c | Diabetes | value | - | 27 to 52 weeks | %-points | 10 | 0.71 | 0.90 | 1.17 | 1.65 | 1.73 |

## Table S3. SDs derived from standard errors of least squares means (provisional, model-based)

| Outcome | Population | Value type | Setting | Follow-up | Unit | Trials | P10 | Q1 | Median | Q3 | P90 |
|---|---|---|---|---|---|---|---|---|---|---|---|
| Diastolic BP | Diabetes | change | other or unstated | 13 to 26 weeks | mmHg | 17 | 6.98 | 7.39 | 7.76 | 8.46 | 9.41 |
| Diastolic BP | Diabetes | change | other or unstated | 27 to 52 weeks | mmHg | 11 | 7.16 | 7.21 | 8.13 | 8.46 | 8.66 |
| Diastolic BP | Hypertension | change | ambulatory | up to 12 weeks | mmHg | 32 | 4.37 | 5.04 | 6.69 | 7.36 | 8.96 |
| Diastolic BP | Hypertension | change | other or unstated | up to 12 weeks | mmHg | 67 | 7.45 | 7.95 | 8.65 | 9.09 | 9.64 |
| Diastolic BP | Obesity | change | other or unstated | over 52 weeks | mmHg | 11 | 7.16 | 7.68 | 8.15 | 8.61 | 8.86 |
| HbA1c | Diabetes | change | - | 13 to 26 weeks | %-points | 240 | 0.67 | 0.77 | 0.90 | 1.05 | 1.33 |
| HbA1c | Diabetes | change | - | 27 to 52 weeks | %-points | 99 | 0.81 | 0.87 | 0.98 | 1.14 | 1.41 |
| HbA1c | Diabetes | change | - | over 52 weeks | %-points | 26 | 0.77 | 0.97 | 1.10 | 1.24 | 1.47 |
| HbA1c | Diabetes | change | - | up to 12 weeks | %-points | 81 | 0.45 | 0.59 | 0.75 | 0.89 | 1.06 |
| HbA1c | Diabetes | value | - | 13 to 26 weeks | %-points | 13 | 0.71 | 0.83 | 0.91 | 1.05 | 1.22 |
| HbA1c | Diabetes | value | - | 27 to 52 weeks | %-points | 11 | 0.81 | 0.88 | 1.02 | 1.20 | 1.43 |
| LDL cholesterol | Diabetes | change | - | 13 to 26 weeks | mg/dL | 14 | 21.59 | 24.71 | 26.85 | 28.30 | 32.93 |
| LDL cholesterol | Diabetes | change | - | up to 12 weeks | mg/dL | 11 | 21.83 | 23.42 | 24.39 | 25.16 | 26.56 |
| LDL cholesterol | Dyslipidaemia | change | - | up to 12 weeks | mg/dL | 22 | 19.67 | 23.44 | 28.16 | 33.39 | 39.23 |
| LDL cholesterol | Dyslipidaemia | percent change | - | 13 to 26 weeks | percent | 37 | 18.53 | 22.23 | 27.57 | 31.32 | 35.38 |
| LDL cholesterol | Dyslipidaemia | percent change | - | 27 to 52 weeks | percent | 13 | 28.32 | 30.37 | 34.37 | 36.23 | 41.00 |
| LDL cholesterol | Dyslipidaemia | percent change | - | up to 12 weeks | percent | 82 | 14.36 | 17.63 | 21.58 | 25.09 | 30.88 |
| Systolic BP | Diabetes | change | other or unstated | 13 to 26 weeks | mmHg | 27 | 10.77 | 11.08 | 11.95 | 13.08 | 15.67 |
| Systolic BP | Diabetes | change | other or unstated | 27 to 52 weeks | mmHg | 15 | 10.42 | 11.30 | 12.79 | 13.54 | 14.41 |
| Systolic BP | Diabetes | change | other or unstated | up to 12 weeks | mmHg | 14 | 12.89 | 13.12 | 13.88 | 15.44 | 16.22 |
| Systolic BP | Hypertension | change | ambulatory | up to 12 weeks | mmHg | 34 | 7.11 | 8.20 | 10.17 | 12.04 | 13.34 |
| Systolic BP | Hypertension | change | other or unstated | 13 to 26 weeks | mmHg | 12 | 10.79 | 12.31 | 13.52 | 15.10 | 16.09 |
| Systolic BP | Hypertension | change | other or unstated | up to 12 weeks | mmHg | 69 | 10.97 | 12.21 | 14.06 | 15.50 | 16.02 |
| Systolic BP | Obesity | change | other or unstated | over 52 weeks | mmHg | 13 | 10.34 | 11.28 | 11.74 | 12.64 | 12.98 |
