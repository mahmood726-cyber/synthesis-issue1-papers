# AI check of `human_check_80_v3.csv` (80 arm rows)

**This is an AI check, not the human check named in PROTOCOL.md.** It was done on 17 December 2026 by an AI system against the raw registry records in `data/raw/` (not the registry web pages, and no publications). It does not replace the planned human check.

## Counts

| Verdict | Rows | Trials |
|---|---|---|
| ok | 59 | 59 |
| wrong | 9 | 9 |
| doubtful | 12 | 12 |
| total | 80 | 80 |

**The error limit (no more than 4 wrong rows of 80) is not passed: 9 rows are wrong.** If the three most arguable calls (11, 40, 45) are set aside, 6 remain, still over the limit. If every doubtful row were wrong the count would be 21.

Numbers: n, mean and SD/SE (with the SE to SD conversion) match the posted group values in all 80 rows. In row 72 the group denominator (170) disagrees with the row label (159). The errors are in the kind of row, not in copying.

## Systematic patterns and suggested rules

Each rule uses text, labels or one arm's spread only, never a treatment-placebo difference. All would be a further post hoc deviation and need a new sample.

1. **Model means posted as `MEAN`** (rows 30, 32, 42; suspected 10, 48, 60, 62). Rule: exclude a measure whose description names cLDA / constrained longitudinal analysis, a (generalised) linear mixed model, predicted values, or means 'analysed by' ANCOVA; and exclude it when the same record posts the same outcome at another time as `LEAST_SQUARES_MEAN`. Do not use the statistical-analysis block alone: it often describes only the test. As a sensitivity, drop all trials whose analyses report LS means.
2. **SD/SE mislabelled or implausible** (row 4; suspected 28, 48). Rule: where the scale range is stated, flag SD above half the range or below 1/25 of it, and report the ratios without flagged trials.
3. **Wrong time point or period** (rows 15, 72; 3, 13, 21, 68, 80 doubtful). Rules: exclude a time frame that is only 'Baseline'; exclude rows after the randomised blinded period (open-label words in title, description or arm text, or 'change from Week N'); parse times written in words and 'immediate'; read 'Follow-up Week N' as follow-up, not week N, and prefer the last on-treatment row; prefer 'end of study/treatment' over 'worst case'; flag a row label whose 'n=' differs from the denominator used.
4. **Change composites classed as final** (row 11). Rule: SPID, TOTPAR and 'sum of pain intensity difference' are change scores.
5. **Censored times** (row 40; 37 doubtful). Rule: exclude measures naming Kaplan-Meier or censoring, and 'time to first event' outcomes.
6. **Active control registered as placebo** (row 45). Rule: delete the phrase 'placebo comparator' from group titles and arm labels before testing for inert wording, so the intervention or description must itself say placebo, vehicle, sham, saline and so on.

## Row by row

Row = data row order in the CSV (1-80).

| # | NCT | Role | n | Mean | SD | Type | Verdict | Reason |
|---|---|---|---|---|---|---|---|---|
| 1 | NCT01821560 | treatment | 22 | 7.76 | 5.159 | final | ok | Final value at Scan Day 2; SE converted; Baclofen is the only non-placebo arm. |
| 2 | NCT00489307 | placebo | 41 | 3.1 | 9.59 | change | ok | Numbers match; change value, placebo arm, eligible outcome and row. |
| 3 | NCT02037061 | treatment | 24 | 4 | 2.9 | final | doubtful | Row is 'immediate post op' while the time frame is 6 weeks and later rows exist; taken as first row because this label has no number. |
| 4 | NCT02226367 | treatment | 46 | 7.4 | 27.808 | change | **wrong** | SE is really an SD: posted 'SE' 4.1 (placebo 6.4) on a 0-30 craving scale gives SD 27.8 (47.9), not believable for the change score. |
| 5 | NCT01423617 | placebo | 45 | -0.56 | 2.45 | change | ok | Numbers match; change value, placebo arm, eligible outcome and row. |
| 6 | NCT03825042 | placebo | 40 | 3.46 | 13.08 | change | ok | Numbers match; change value, placebo arm, eligible outcome and row. |
| 7 | NCT03271151 | treatment | 78 | 288 | 226 | final | ok | Numbers match; final value, treatment arm, eligible outcome and row. |
| 8 | NCT00485589 | treatment | 194 | 0.27 | 2.908 | change | ok | Numbers match; change value, treatment arm, eligible outcome and row. |
| 9 | NCT02017444 | placebo | 12 | -0.3 | 5.9 | change | ok | Numbers match; change value, placebo arm, eligible outcome and row. |
| 10 | NCT00876343 | treatment | 197 | -10.5 | 8.421 | change | doubtful | Values may be ANCOVA-adjusted (description: 'by covariance analysis'); SE 0.6 in all arms, and one-figure SE makes the SD imprecise. |
| 11 | NCT00613938 | treatment | 278 | 143.7 | 96.52 | final | **wrong** | Value type: SPID48 is a sum of pain intensity differences from baseline, so it is a change score, not a final value. |
| 12 | NCT00385515 | treatment | 44 | 2.3 | 3.04 | final | ok | Numbers match; final value, treatment arm, eligible outcome and row. |
| 13 | NCT01802151 | treatment | 21 | 0.3 | 0.458 | final | doubtful | SE posted to one figure (0.1), so SD 0.46 is very imprecise; Week 6 is after the 4 weeks of dosing; placebo Week 1 'SE' 0.8 suggests mixed dispersions. |
| 14 | NCT00233103 | treatment | 22 | 13.7 | 9.7 | final | ok | Numbers match; final value, treatment arm, eligible outcome and row. |
| 15 | NCT05868577 | placebo | 20 | 47.5 | 17.7 | final | **wrong** | Baseline value: the outcome time frame is 'Baseline' (arms 46.7 v 47.5 before the injection). |
| 16 | NCT02638337 | treatment | 313 | -1.29 | 1.01 | change | ok | Change in 0-3 symptom severity; earlier primaries are LS means. |
| 17 | NCT01323192 | treatment | 143 | -12.5 | 9.27 | change | ok | Numbers match; change value, treatment arm, eligible outcome and row. |
| 18 | NCT00947882 | treatment | 102 | -5.88 | 5.97 | change | ok | Change score; unit says percentage change but values look like IPSS points (does not affect the ratio). |
| 19 | NCT01632215 | treatment | 18 | 0.3 | 0.8 | final | ok | Numbers match; final value, treatment arm, eligible outcome and row. |
| 20 | NCT02805907 | treatment | 53 | 20.49 | 4.13 | final | ok | Numbers match; final value, treatment arm, eligible outcome and row. |
| 21 | NCT00717769 | treatment | 119 | -6.7 | 6.82 | change | doubtful | Day 29 chosen although 'Follow-up Week 4' is later; the parser read it as 4 weeks. Day 29 is the end of treatment, but the stated row rule is not met. |
| 22 | NCT00689793 | placebo | 71 | 3.5 | 2.5 | final | ok | Numbers match; final value, placebo arm, eligible outcome and row. |
| 23 | NCT00870467 | placebo | 128 | 2.4 | 3.2 | change | ok | Numbers match; change value, placebo arm, eligible outcome and row. |
| 24 | NCT00257894 | placebo | 11 | 5.3 | 2.3 | final | ok | Numbers match; final value, placebo arm, eligible outcome and row. |
| 25 | NCT02499497 | treatment | 35 | -0.02 | 1.302 | change | ok | Numbers match; change value, treatment arm, eligible outcome and row; SE converted correctly. |
| 26 | NCT00546910 | placebo | 62 | 0.06 | 0.84 | change | ok | Numbers match; change value, placebo arm, eligible outcome and row. |
| 27 | NCT01335932 | treatment | 84 | -0.79 | 0.65 | change | ok | Change in IL-6; size suggests a log scale, not stated (allowed for the change-score ratio). |
| 28 | NCT01689779 | placebo | 32 | -2 | 4 | change | doubtful | Percent change in 25(OH)D with SD 4 (other arm 6) is implausibly small for between-person variation; may be an SE. |
| 29 | NCT02790788 | treatment | 46 | 78.4 | 21.3 | final | ok | Numbers match; final value, treatment arm, eligible outcome and row. |
| 30 | NCT01227265 | placebo | 158 | -0.8 | 2.388 | change | **wrong** | Model-adjusted: the description says the mean change comes from a constrained longitudinal data analysis (cLDA); the SE is a model SE. |
| 31 | NCT04469270 | treatment | 79 | -2.03 | 2.02 | change | ok | Numbers match; change value, treatment arm, eligible outcome and row. |
| 32 | NCT01393457 | treatment | 31 | 22.3 | 28 | final | **wrong** | Not a raw continuous mean: means of predicted probabilities from a generalised linear mixed model (unit mislabelled as number of screens). |
| 33 | NCT02432040 | treatment | 11 | -2.15 | 2.17 | change | ok | Numbers match; change value, treatment arm, eligible outcome and row. |
| 34 | NCT00486044 | placebo | 45 | -3.1 | 38.2 | change | ok | Numbers match; change value, placebo arm, eligible outcome and row. |
| 35 | NCT04529980 | placebo | 40 | 131.69 | 74.27 | final | ok | Numbers match; final value, placebo arm, eligible outcome and row. |
| 36 | NCT01892007 | placebo | 30 | 8.93 | 1.55 | final | ok | Latest row with both groups (7 weeks, 2 s list). |
| 37 | NCT02739542 | placebo | 43 | 77.81 | 32.19 | final | doubtful | Censored time to first event posted as mean and SD; not clearly an eligible continuous outcome. |
| 38 | NCT01612494 | placebo | 21 | 1.14 | 1.5 | change | ok | Numbers match; change value, placebo arm, eligible outcome and row. |
| 39 | NCT00455520 | placebo | 192 | 1.3 | 2.41 | change | ok | Numbers match; change value, placebo arm, eligible outcome and row. |
| 40 | NCT00708201 | placebo | 134 | 164.2 | 64.362 | final | **wrong** | Kaplan-Meier estimate of mean time with censoring (39 placebo, 17 drug censored); KM SE x sqrt(n) is not an SD. |
| 41 | NCT01765296 | placebo | 71 | -2.5 | 6.73 | change | ok | Numbers match; change value, placebo arm, eligible outcome and row. |
| 42 | NCT01154985 | placebo | 55 | -19.1 | 4.79 | change | **wrong** | Model means labelled SD: analyses give least-squares means; the SDs 4.79/4.80/4.45 match the SEs of the sibling LS-mean ALT outcome (month 3: 4.61/4.61/4.27). |
| 43 | NCT00895193 | placebo | 25 | 58.1 | 66.2 | final | ok | Time to flushing; non-flushers set to 360 min (censoring appears minor in this arm). |
| 44 | NCT00932022 | placebo | 49 | 57.8 | 275.3 | change | ok | Numbers match; change value, placebo arm, eligible outcome and row. |
| 45 | NCT00761930 | placebo | 34 | 2.273 | 0.328 | final | **wrong** | Arm role: the 'placebo comparator' is a marketed fluoride toothpaste (active control); it passed only because the group title repeats 'Placebo Comparator'. |
| 46 | NCT00334737 | treatment | 27 | 96.2 | 7.2 | final | ok | Numbers match; final value, treatment arm, eligible outcome and row. |
| 47 | NCT02006576 | treatment | 15 | -0.156 | 0.455 | change | ok | Numbers match; change value, treatment arm, eligible outcome and row. |
| 48 | NCT00826202 | placebo | 20 | 11.3 | 1.2 | final | doubtful | SD 1.2 (other arm 1.4) on a 0-36 scale with 15-20 people, analysed by mixed model: very probably SE or model SE. |
| 49 | NCT01887327 | placebo | 30 | 11.67 | 2.337 | final | ok | Numbers match; final value, placebo arm, eligible outcome and row. |
| 50 | NCT02960204 | placebo | 64 | -0.18 | 3.028 | change | ok | Numbers match; change value, placebo arm, eligible outcome and row. |
| 51 | NCT05023278 | treatment | 39 | 23.6 | 20.44 | final | ok | Numbers match; final value, treatment arm, eligible outcome and row. |
| 52 | NCT00664560 | placebo | 108 | -34 | 25.3 | change | ok | Numbers match; change value, placebo arm, eligible outcome and row. |
| 53 | NCT01190085 | treatment | 14 | 2.66 | 2.19 | final | doubtful | Description says the change in A-VAS (delta) was used; posted values may be changes, not final values. |
| 54 | NCT00254462 | placebo | 49 | -5.8 | 8.4 | change | ok | Numbers match; change value, placebo arm, eligible outcome and row; SE converted correctly. |
| 55 | NCT03180957 | placebo | 54 | 61.2 | 9.8 | final | ok | Numbers match; final value, placebo arm, eligible outcome and row. |
| 56 | NCT01406015 | placebo | 16 | -2 | 4.7 | change | ok | Numbers match; change value, placebo arm, eligible outcome and row. |
| 57 | NCT05593770 | treatment | 199 | 13.4 | 12.4 | final | ok | Oxygen-free days to day 28 (death = -1); record says the drug arm is pooled with another record (NCT04924660, not in pairs_v3). |
| 58 | NCT01877551 | placebo | 13 | 8 | 25.239 | change | ok | Numbers match; change value, placebo arm, eligible outcome and row; SE converted correctly. |
| 59 | NCT02616523 | placebo | 20 | 58 | 21 | final | ok | Unit 'mg' of fentanyl is probably mcg (does not affect the ratio). |
| 60 | NCT04267926 | treatment | 15 | 48.7 | 10.844 | final | doubtful | SEs 2.8/2.8/3.0 almost equal at every week despite n 16/15/14, with a mixed-model analysis: likely model estimates. |
| 61 | NCT00747214 | placebo | 27 | 9.6 | 74.15 | change | ok | Numbers match; change value, placebo arm, eligible outcome and row. |
| 62 | NCT04244253 | placebo | 109 | -9.5 | 8.352 | change | doubtful | MMRM trial posting mean (SE); the values may be least-squares means (not stated). |
| 63 | NCT02261974 | treatment | 108 | 4.16 | 4.988 | change | ok | Numbers match; change value, treatment arm, eligible outcome and row; SE converted correctly. |
| 64 | NCT02432456 | treatment | 45 | 5.7 | 2.1 | final | ok | Adult stratum only (elderly reported separately); first row. |
| 65 | NCT02445326 | treatment | 35 | 1.68 | 1.032 | final | ok | Numbers match; final value, treatment arm, eligible outcome and row. |
| 66 | NCT02006160 | treatment | 45 | 45.05 | 11.09 | final | ok | Numbers match; final value, treatment arm, eligible outcome and row. |
| 67 | NCT01847092 | placebo | 77 | 104.8 | 668 | change | ok | Numbers match; change value, placebo arm, eligible outcome and row. |
| 68 | NCT04310423 | treatment | 10 | 0.9 | 1.36 | final | doubtful | Row is One Hour; the latest is Four Hours. Times written in words are not parsed, so the first row was taken. |
| 69 | NCT05160532 | placebo | 10 | 24.9 | 14 | final | ok | Week 16 level, rightly classed final despite 'Change in' title; later weeks have under 10 on placebo. |
| 70 | NCT06182631 | placebo | 58 | 4.57 | 3.43 | final | ok | Post-intervention level; 'placebo' is a rubber band. |
| 71 | NCT04362501 | placebo | 17 | 27.1 | 23.089 | final | ok | SE converted; identical SE in both arms, nothing states a model. |
| 72 | NCT01698320 | placebo | 170 | -0.4 | 11.54 | change | **wrong** | Week 52 is in the open-label period (all on albuterol; change from Week 12), so there is no placebo contrast; n=170 used, row label says 159. |
| 73 | NCT01119963 | placebo | 77 | 29.5 | 2.74 | final | ok | Numbers match; final value, placebo arm, eligible outcome and row. |
| 74 | NCT01853553 | placebo | 32 | -0.4 | 4.7 | change | ok | Numbers match; change value, placebo arm, eligible outcome and row. |
| 75 | NCT00527605 | treatment | 114 | -17 | 21.41 | change | ok | Numbers match; change value, treatment arm, eligible outcome and row. |
| 76 | NCT03645421 | placebo | 15 | -0.25 | 7.24 | change | ok | Numbers match; change value, placebo arm, eligible outcome and row. |
| 77 | NCT01276223 | treatment | 107 | -6.2 | 15.1 | change | ok | Numbers match; change value, treatment arm, eligible outcome and row. |
| 78 | NCT00105521 | placebo | 95 | 1.6 | 3.3 | change | ok | Numbers match; change value, placebo arm, eligible outcome and row. |
| 79 | NCT03679598 | treatment | 29 | 10.0619 | 27.849 | change | ok | Numbers match; change value, treatment arm, eligible outcome and row. |
| 80 | NCT01890746 | treatment | 58 | -4.1 | 8.61 | change | doubtful | 'Worst post-baseline' row taken; the end-of-study row (listed first) was dropped because it is typed 'chnge' and not seen as a change row. |
