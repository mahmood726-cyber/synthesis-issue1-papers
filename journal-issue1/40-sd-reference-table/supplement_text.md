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

<<TABLE_S1>>

## Table S2. SDs derived from standard errors of means (provisional)

<<TABLE_S2>>

## Table S3. SDs derived from standard errors of least squares means (provisional, model-based)

<<TABLE_S3>>
