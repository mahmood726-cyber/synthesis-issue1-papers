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

## S2. Departures and points of interpretation
- The protocol does not say which rows make up the sampling pool. All samples are drawn from trial values in a listed population. The release sample omits any trial and outcome in an earlier sample or read while the rules were revised.
- The release sample is drawn with seed 7; the protocol said seed 2. The seed-2 and seed-4 sheets were drawn under earlier rules and none of their rows was answered.
- The release check is read by a member of the owner's team, not by the owner (Amendment 4, made before any row had been answered).
- A third development check and a holdout measurement, both read by the AI assistant, are not in the protocol. The holdout does not replace the release check.
- Rows read while the first amendment was tried were not logged, so a later sample may contain some of them.
- The release sheet asks about follow-up band, blood pressure setting and population as secondary items. The release rule is unchanged.
- The two comparisons of SDs are ratios of row medians. The protocol asked for the difference between change and value SDs and did not fix the measure.
- The release-check sheet shows the group figures behind each SD. The checker verifies these inputs, not the pooling arithmetic, which is covered by a program test.

## S3. Searches for earlier work
PubMed, 17 December 2026, searches for: standard deviations from ClinicalTrials.gov results for sample size calculation; assumed against observed SD; SDs from pilot or external data; and databases or distributions of SDs across trials. Several queries returned nothing or were refused by the service's rate limit and were not all repeated. One web search for a database of SDs extracted from ClinicalTrials.gov found guidance on choosing SDs but no such database. These searches were not systematic.

## S4. Reporting items (STROBE, adapted to a study of records)

| Item | Where |
|---|---|
| 1 Title and abstract | Title; structured abstract |
| 2, 3 Background and objectives | Introduction |
| 4 to 6 Design, setting, selection | Methods: Protocol, Records |
| 7, 8 Variables and data sources | Methods: Extraction |
| 9 Bias | Methods: Accuracy checks; Limitations |
| 10 Study size | All eligible records; no size calculation |
| 11, 12 Quantitative variables and statistics | Methods: Extraction |
| 13, 14 Records flow and description | Results: Coverage, Table 1 |
| 15 to 17 Main and other results | Results; Tables 2 and S1 to S3 |
| 18 to 21 Key results, limitations, interpretation, generalisability | Discussion; Limitations |
| 22 Funding | Declarations (owner to confirm) |

## Table S1. Posted SDs: distribution across trials (provisional)
P10, Q1, Q3 and P90 are the 10th, 25th, 75th and 90th percentiles.

<<TABLE_S1>>

## Table S2. SDs derived from standard errors of means (provisional)

<<TABLE_S2>>

## Table S3. SDs derived from standard errors of least squares means (provisional, model-based)

<<TABLE_S3>>
