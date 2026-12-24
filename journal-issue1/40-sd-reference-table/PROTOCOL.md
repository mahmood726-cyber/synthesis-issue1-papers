# Paper 40 (S5): standard deviations posted on ClinicalTrials.gov, for planning cardiovascular and metabolic trials

16 December 2026. Written and hashed before any standard deviation was extracted or summarised. Seen beforehand: a probe of 100 records that printed only counts of measure type, dispersion type and unit strings for systolic blood pressure (code/probe.py); no values.

## Question
For five continuous outcomes, what is the distribution across trials of the between-participant standard deviation (SD), by population, value type and follow-up?

## Source and frame
ClinicalTrials.gov API v2, no account. Interventional, randomised studies with posted results (all of them; no condition query). Raw pages saved compressed with SHA-256 and the download time.

## Outcomes (primary and secondary outcome measures)
Systolic blood pressure, diastolic blood pressure, LDL cholesterol, HbA1c, six-minute walk distance. Matched on the outcome title. Excluded: proportions, counts, responders, time-to-event, ratios, titles naming more than one of these outcomes without a row that identifies which.

## Population (from the registry's condition list)
Hypertension; diabetes; dyslipidaemia; coronary or cerebrovascular disease; heart failure; pulmonary hypertension; peripheral artery disease; chronic kidney disease; obesity. A trial can count in several. Trials matching none are not in the tables.

## Strata
- Value type: value at a time point; change from baseline; percent change (LDL only). Baseline tables are a separate type.
- Follow-up from the time-frame text: up to 12 weeks; 13 to 26; 27 to 52; over 52; unclear.
- Blood pressure setting from the title: ambulatory; home; central; other or unstated.

## Extraction
- Reported measure MEAN with "Standard Deviation" is the primary source. MEAN with "Standard Error" is converted (SE x root n) and kept as a separate source. LEAST_SQUARES_MEAN with standard error is converted and reported separately as model-based. Intervals, medians and geometric means are counted and not used.
- n from the outcome measure's participant denominators. Arms with n under 10 are dropped.
- Units converted to mmHg; mg/dL (mmol/L x 38.67); HbA1c percentage points (mmol/mol / 10.929); metres (feet x 0.3048). Unrecognised units are counted and not used.
- Plausible SD ranges; values outside are excluded and counted: SBP 3 to 45; DBP 2 to 30; LDL 5 to 90 mg/dL or 5 to 60 percent; HbA1c 0.1 to 4; walk distance 15 to 250 m.
- One value per trial per cell: from the first listed primary measure, else the first secondary; within it the last reported time row; arms pooled as root of the degrees-of-freedom-weighted mean variance.

## Outcomes of the study
- Primary: for each outcome, population, value type and follow-up cell with at least 10 trials (SD source): number of trials, median SD, quartiles, 10th and 90th percentiles.
- Secondary: difference between change and value-at-time-point SDs; SD-source versus SE-derived medians in the same cells; counts excluded at each step.

## Checks and release rule
1. A development check: 100 random trial-cell rows (seed 1) read against the record by the AI assistant. Rules may then be changed by a dated amendment.
2. A release check after the rules are final: 100 other random rows (seed 2) read by the owner against the registry record. The table is released as a planning resource only if at least 95 are correct in outcome, value type, unit, SD and n. Otherwise it is reported as not reliable enough.

## Claims not to be made
The SDs describe trial populations that posted results, not patients in general. They are not a substitute for data from a population like the planned one. No claim of novelty beyond the searches run.
