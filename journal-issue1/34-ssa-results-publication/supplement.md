# Supplement

## S1. Departures from and clarifications of the protocol

All are dated 16 December 2026 unless the row says 17 December. The protocol was published unchanged before the outcome download (https://github.com/mahmood726-cyber/synthesis-ssa-results-protocol, tag v1.0, commit 0f2d0c2); this is a time stamp, not a registry entry.

| Departure or clarification | Reason | When | Effect |
|---|---|---|---|
| Publication date rules: a month only was taken as its last day, a year only as 31 December, a date range as its first month | Protocol silent | After the download, before the primary outcome was computed | Publication outcomes only |
| Standardisation weights taken from the two compared groups pooled | Protocol did not say which population | Same | Defines the primary contrast |
| A planned extra comparison of publication status with an earlier study was not done | That study's table gives no publication status | Same | None on reported results |
| Modified Poisson model fitted with code written for this study | A statistics library could not be used on the analysis computer | After the PubMed searches ended | Secondary model only |
| Human check of the publication linkage redesigned (Amendment 1, public, tag v1.1) | A review found faults in the first design | After automated results were known, before any human judgement | Publication outcomes only |
| Five industry sponsors with the most trials left out | Few sponsors lead many trials | After results (post hoc) | Smaller difference |
| Standardisation for phase and sites outside the region; results by phase "not applicable" | The groups ran different kinds of trials | After results (post hoc) | Smaller differences; primary result unchanged |
| Trials with other statuses counted and added back | Exclusion differed by sponsor group | After results (post hoc) | Difference slightly larger |
| Sponsor-bootstrap intervals added for percentages; no interval offered for US federal sponsors | Trials of one sponsor are not independent | After results (post hoc) | Wider intervals; Wilson intervals kept for other groups |
| Two publication outcomes not reported in the article | Human check not complete | After results | Two secondary outcomes absent |
| Trials with sites only in sub-Saharan Africa analysed separately (17 December) | The pre-specified difference there is unadjusted | After results (post hoc) | Difference depends on the kind of trial and on the target population; neither a general difference nor its absence established |
| Completion year added to standardisation; second Poisson model with sites outside the region; percentages with each sponsor counted once (17 December) | Other imbalances between the groups; few large sponsors | After results (post hoc) | Wider range of differences; primary result unchanged |
| Alternative target populations for every standardisation in Table 3; differences within trials with and without a drug-development phase and without the largest industry sponsors, for region-only trials (17 December) | Differences vary across strata, so one weighting is not enough | After results (post hoc) | Adjusted figures range widely; primary result changes little |
| "on ClinicalTrials.gov" added to the title (17 December) | Only that registry was studied | After results | None on estimates |
| Wording changed from "posted within" to "submitted within"; figures by date of public posting added for 12 months and by sponsor group (17 December) | The outcome dates results by submission; posting is later | After results | None on estimates |
| Region-only drug-phase difference without the largest industry sponsor (17 December) | One sponsor leads many of these trials | After results (post hoc) | Smaller difference, interval includes zero |
| PubMed identifiers removed from the trial-level file and the package (17 December) | The unreported publication outcomes could be computed from them | After results | Those outcomes cannot be computed from the package's files |
| Interaction between kind of trial and sponsor group estimated for region-only trials, with and without the largest industry sponsor (17 December) | The text said the difference depended on the kind of trial without estimating it | After results (post hoc) | Interval excludes zero with all sponsors and includes it without the largest |
| Flow figure, numbers at risk, missing data, more fields in the trial-level file | Fuller reporting | After results | None on estimates |

## S2. Snapshots

Cohort: registry snapshot 2026-12-15T10:00:05, fetched 2026-12-16. Trials with other statuses: snapshot 2026-12-16T10:00:05, fetched 2026-12-16.

## S3. Phase by sponsor group, n (%)

| Phase | Industry | US federal | Other government | Academic and other | All |
|---|---|---|---|---|---|
| EARLY_PHASE1 | 2 (0.1) | 0 (0.0) | 1 (0.8) | 10 (0.5) | 13 (0.4) |
| PHASE1 | 72 (5.2) | 26 (23.4) | 4 (3.4) | 64 (3.3) | 166 (4.7) |
| PHASE1/PHASE2 | 19 (1.4) | 16 (14.4) | 1 (0.8) | 40 (2.1) | 76 (2.2) |
| PHASE2 | 297 (21.6) | 25 (22.5) | 8 (6.7) | 175 (9.1) | 505 (14.3) |
| PHASE2/PHASE3 | 48 (3.5) | 7 (6.3) | 5 (4.2) | 55 (2.9) | 115 (3.3) |
| PHASE3 | 822 (59.7) | 15 (13.5) | 18 (15.1) | 174 (9.1) | 1029 (29.2) |
| PHASE4 | 68 (4.9) | 11 (9.9) | 26 (21.8) | 204 (10.6) | 309 (8.8) |
| NA | 50 (3.6) | 11 (9.9) | 56 (47.1) | 1200 (62.4) | 1317 (37.3) |

## S4. Outcomes in pre-specified subgroups, % of all trials in the subgroup

| Subgroup | Trials | Submitted within 36 months (primary) | Submitted within 12 months |
|---|---|---|---|
| US site | 1105 | 76.4 | 44.0 |
| No US site | 2425 | 20.9 | 9.7 |
| Completion before 2017-01-18 | 1760 | 35.8 | 16.4 |
| Completion from 2017-01-18 | 1770 | 40.7 | 24.4 |
| FDA-regulated: yes | 491 | 83.3 | 51.9 |
| FDA-regulated: no | 967 | 19.8 | 9.3 |
| FDA-regulated: not recorded | 2072 | 36.2 | 18.1 |
| Sites only in sub-Saharan Africa | 2052 | 16.6 | 6.7 |
| Sites also elsewhere | 1478 | 68.3 | 39.4 |

## S5. Modified Poisson regression for results submission within 36 months

Trials 3529, with results submitted 1350, lead sponsors 796. Reference levels: academic and other sponsor; no US site; phase not applicable; completed. Phase terms with few trials are imprecise. The US federal term rests on 10 sponsors, two of which lead most of the trials, so its interval is not informative.

| Term | Trials with term | Submitted | Risk ratio (95% CI) |
|---|---|---|---|
| Sponsor: Industry | 1378 | 968 | 2.02 (1.45 to 2.82) |
| Sponsor: Other government | 119 | 5 | 0.23 (0.08 to 0.63) |
| Sponsor: US federal | 110 | 62 | 2.03 (interval not informative) |
| US site | 1105 | 844 | 1.36 (1.15 to 1.61) |
| Phase: EARLY_PHASE1 | 13 | 1 | 0.57 (0.08 to 3.95) |
| Phase: PHASE1 | 166 | 42 | 1.09 (0.69 to 1.74) |
| Phase: PHASE1/PHASE2 | 76 | 36 | 1.90 (1.26 to 2.87) |
| Phase: PHASE2 | 505 | 232 | 1.54 (1.16 to 2.05) |
| Phase: PHASE2/PHASE3 | 115 | 50 | 1.42 (1.03 to 1.98) |
| Phase: PHASE3 | 1029 | 715 | 1.89 (1.45 to 2.46) |
| Phase: PHASE4 | 308 | 95 | 1.73 (1.32 to 2.25) |
| Log enrolment (per unit) |  |  | 0.97 (0.94 to 1.00) |
| Completion year (per year) |  |  | 1.06 (1.05 to 1.08) |
| More than one country | 1646 | 1055 | 1.50 (1.12 to 2.01) |
| Terminated | 258 | 156 | 0.97 (0.85 to 1.10) |

Post hoc: the same model with a term for any site outside sub-Saharan Africa.

| Term | Trials with term | Submitted | Risk ratio (95% CI) |
|---|---|---|---|
| Sponsor: Industry | 1378 | 968 | 1.98 (1.40 to 2.80) |
| Sponsor: Other government | 119 | 5 | 0.23 (0.08 to 0.64) |
| Sponsor: US federal | 110 | 62 | 2.01 (interval not informative) |
| US site | 1105 | 844 | 1.32 (1.11 to 1.57) |
| Phase: EARLY_PHASE1 | 13 | 1 | 0.57 (0.08 to 3.98) |
| Phase: PHASE1 | 166 | 42 | 1.10 (0.69 to 1.75) |
| Phase: PHASE1/PHASE2 | 76 | 36 | 1.92 (1.27 to 2.89) |
| Phase: PHASE2 | 505 | 232 | 1.56 (1.17 to 2.07) |
| Phase: PHASE2/PHASE3 | 115 | 50 | 1.43 (1.03 to 1.99) |
| Phase: PHASE3 | 1029 | 715 | 1.89 (1.45 to 2.46) |
| Phase: PHASE4 | 308 | 95 | 1.73 (1.33 to 2.25) |
| Log enrolment (per unit) |  |  | 0.97 (0.94 to 1.00) |
| Completion year (per year) |  |  | 1.06 (1.05 to 1.08) |
| More than one country | 1646 | 1055 | 1.34 (1.01 to 1.77) |
| Terminated | 258 | 156 | 0.97 (0.85 to 1.10) |
| Any site outside sub-Saharan Africa | 1478 | 1009 | 1.17 (0.87 to 1.58) |

Post hoc: the model restricted to trials with sites only in sub-Saharan Africa (2051 trials, 341 with results submitted, 560 lead sponsors). No trial there has a US site, so that term is dropped. The US federal interval is not informative.

| Term | Trials with term | Submitted | Risk ratio (95% CI) |
|---|---|---|---|
| Sponsor: Industry | 167 | 53 | 1.60 (0.99 to 2.58) |
| Sponsor: Other government | 107 | 3 | 0.16 (0.05 to 0.48) |
| Sponsor: US federal | 62 | 27 | 2.18 (interval not informative) |
| Phase: EARLY_PHASE1 | 12 | 1 | 0.68 (0.10 to 4.57) |
| Phase: PHASE1 | 116 | 27 | 1.49 (0.85 to 2.61) |
| Phase: PHASE1/PHASE2 | 55 | 20 | 2.28 (1.27 to 4.08) |
| Phase: PHASE2 | 231 | 63 | 1.66 (1.13 to 2.45) |
| Phase: PHASE2/PHASE3 | 52 | 8 | 1.23 (0.63 to 2.42) |
| Phase: PHASE3 | 190 | 48 | 2.13 (1.45 to 3.13) |
| Phase: PHASE4 | 220 | 30 | 1.29 (0.86 to 1.93) |
| Log enrolment (per unit) |  |  | 0.91 (0.86 to 0.97) |
| Completion year (per year) |  |  | 1.13 (1.09 to 1.17) |
| More than one country | 168 | 46 | 1.44 (1.08 to 1.91) |
| Terminated | 68 | 14 | 0.91 (0.54 to 1.56) |

## S6. Time to first results submission

Kaplan-Meier cumulative percentage; the interval in brackets treats trials as independent, the second resamples lead sponsors (post hoc). No interval is given for US federal sponsors.

| Sponsor group | Trials | Submissions | 12 months, % (95% CI); sponsor-bootstrap CI | 36 months | 60 months | Median |
|---|---|---|---|---|---|---|
| Industry | 1378 | 1119 | 41.5 (39.0 to 44.2); 34.3 to 47.2 | 70.2 (67.8 to 72.6); 64.2 to 75.1 | 76.9 (74.6 to 79.1); 71.0 to 81.4 | 16.3 months |
| US federal | 111 | 71 | 26.1 | 55.9 | 59.5 | 28.5 months |
| Other government | 119 | 5 | no events | 4.2 (1.8 to 9.8); 0.8 to 9.6 | 4.2 (1.8 to 9.8); 0.8 to 9.6 | not reached |
| Academic and other | 1922 | 373 | 6.1 (5.1 to 7.3); 4.2 to 8.1 | 16.4 (14.8 to 18.1); 12.6 to 20.3 | 18.6 (17.0 to 20.5); 14.6 to 22.8 | not reached |

Submissions dated before primary completion and counted at time zero: 3.

## S7. Sensitivity analyses

Standardised differences in S7 to S9 use the pooled mix of the two groups.

| Analysis | Trials | Primary outcome, all trials (%) | Standardised difference, points (95% CI) |
|---|---|---|---|
| Main analysis | 3530 | 38.2 | 34.2 (23.7 to 43.0) |
| Randomised trials only | 2863 | 38.9 | 35.3 (23.9 to 44.8) |
| Completed trials only | 3272 | 36.5 | 34.6 (24.1 to 43.4) |
| Unposted submissions also counted | 3530 | 39.0 | 32.7 (22.2 to 41.6) |
| Sudan added | 3545 | 38.1 | 34.2 (23.9 to 43.1) |
| South Africa-only trials excluded | 3154 | 40.0 | 37.6 (26.8 to 46.8) |
| Date first posted instead of submitted | 3530 | 35.3 | 34.5 (23.5 to 43.4) |
| Post hoc: five largest industry sponsors left out | 3116 | 32.9 | 26.7 (17.9 to 34.5) |

Counting unposted submissions recorded in the registry's annotation as meeting the outcome changed the primary outcome for 27 trials.

By date of public posting instead of submission, number and percentage (95% Wilson CI; no interval for US federal sponsors):

| Outcome | Industry | US federal | Other government | Academic and other | All trials |
|---|---|---|---|---|---|
| Publicly posted within 36 months | 922; 66.9% (64.4 to 69.3) | 58; 52.3% | 4; 3.4% (1.3 to 8.3) | 263; 13.7% (12.2 to 15.3) | 1247; 35.3% (33.8 to 36.9) |
| Publicly posted within 12 months | 121; 8.8% (7.4 to 10.4) | 3; 2.7% | 0; 0.0% (0.0 to 3.1) | 35; 1.8% (1.3 to 2.5) | 159; 4.5% (3.9 to 5.2) |

## S8. Standardised differences for secondary outcomes, industry minus academic and other

Percentage points (95% CI). Within 12 months: 25.5 (15.6 to 33.2).

## S9. Trials with other statuses (post hoc)

Trials, and in brackets the number with results submitted within 36 months of the recorded primary completion date (actual or estimated).

| Status | Industry | US federal | Other government | Academic and other | All |
|---|---|---|---|---|---|
| Active not recruiting | 23 (19) | 4 (4) | 0 (0) | 7 (2) | 34 (25) |
| Suspended | 0 (0) | 0 (0) | 0 (0) | 2 (0) | 2 (0) |
| Unknown | 13 (1) | 0 (0) | 25 (0) | 265 (1) | 303 (2) |

| Added to the cohort | Trials | Industry (%) | Academic and other (%) | All (%) | Standardised difference, points (95% CI) |
|---|---|---|---|---|---|
| Unknown or active, date actual | 3605 | 70.4 | 16.2 | 38.2 | 34.3 (24.1 to 43.3) |
| Unknown or active, any date | 3867 | 69.9 | 14.5 | 35.6 | 35.2 (25.0 to 44.0) |
| All other statuses, any date | 3869 | 69.9 | 14.5 | 35.6 | 35.2 (25.0 to 44.0) |

## S9a. Table 3 in full (post hoc except the first row and the first region-only row)

| Standardised for, or restricted to | Industry trials | Academic and other trials | Pooled mix | Industry mix | Academic and other mix |
|---|---|---|---|---|---|
| US site (pre-specified, primary) | 1378 | 1922 | 34.2 (23.7 to 43.0) | 36.6 (25.8 to 47.0) | 32.5 (20.9 to 42.0) |
| US site and any site outside sub-Saharan Africa | 1378 | 1922 | 26.3 (15.0 to 35.8) | 36.1 (24.3 to 47.4) | 19.2 (6.3 to 29.7) |
| US site and phase (all levels) | 1371 | 1922 | 22.0 (10.4 to 32.6) | 30.2 (9.2 to 47.9) | 16.2 (5.8 to 26.4) |
| US site and phase not applicable (yes or no) | 1378 | 1922 | 19.8 (10.1 to 29.6) | 24.3 (10.5 to 39.7) | 16.6 (6.4 to 26.5) |
| US site, outside sub-Saharan Africa and phase not applicable | 1378 | 1922 | 13.4 (4.0 to 23.2) | 22.8 (7.7 to 39.7) | 6.7 (-2.1 to 14.8) |
| US site, outside sub-Saharan Africa and phase (all levels) | 1370 | 1922 | 14.8 (3.6 to 25.4) | 28.6 (6.8 to 47.6) | 5.0 (-3.2 to 13.4) |
| US site and completion year | 1378 | 1922 | 38.4 (27.6 to 46.8) | 39.9 (29.7 to 49.4) | 37.3 (24.6 to 47.0) |
| US site, outside sub-Saharan Africa, phase not applicable and completion year | 1278 | 1638 | 20.6 (9.8 to 28.5) | 30.4 (15.8 to 44.0) | 13.0 (2.3 to 20.3) |
| US site, outside sub-Saharan Africa, phase (all levels) and completion year | 697 | 1404 | 18.9 (6.0 to 24.9) | 33.4 (13.0 to 46.7) | 11.7 (-0.7 to 17.5) |
| Only trials with phase not applicable, US site | 50 | 1200 | 8.8 (-4.7 to 23.1) | 18.9 (0.7 to 36.6) | 8.4 (-4.9 to 22.6) |
| Only trials with a drug-trial phase, US site | 1328 | 722 | 26.5 (14.4 to 38.7) | 24.5 (9.8 to 40.1) | 30.2 (17.2 to 41.2) |
| Sites only in sub-Saharan Africa: not adjusted (crude) | 167 | 1715 | 16.7 (3.0 to 28.5) | - | - |
| Sites only in sub-Saharan Africa: phase (all levels) | 167 | 1715 | 2.2 (-6.6 to 11.1) | 13.1 (-1.2 to 25.2) | 1.1 (-7.5 to 10.3) |
| Sites only in sub-Saharan Africa: phase not applicable (yes or no) | 167 | 1715 | 4.0 (-5.3 to 12.7) | 13.9 (-0.3 to 25.9) | 3.1 (-6.0 to 11.6) |
| Sites only in sub-Saharan Africa: completion year | 167 | 1715 | 19.1 (4.2 to 32.0) | 18.7 (4.8 to 30.4) | 19.2 (4.1 to 32.3) |
| Sites only in sub-Saharan Africa: phase not applicable and completion year | 167 | 1470 | 10.8 (-0.3 to 18.8) | 16.1 (1.8 to 28.1) | 10.2 (-0.8 to 18.0) |
| Sites only in sub-Saharan Africa: phase (all levels) and completion year | 162 | 1245 | 9.0 (-3.8 to 15.2) | 14.9 (-0.4 to 27.8) | 8.3 (-5.2 to 13.9) |
| Sites only in sub-Saharan Africa: only trials with a drug-development phase, not adjusted | 141 | 628 | 17.4 (0.6 to 30.7) | - | - |
| Sites only in sub-Saharan Africa: only trials with phase not applicable, not adjusted | 26 | 1087 | -5.2 (-14.4 to 5.8) | - | - |
| Sites only in sub-Saharan Africa: only trials with a drug-development phase, standardised for phase level | 141 | 628 | 12.9 (-1.3 to 27.2) | 16.5 (-0.4 to 30.1) | 12.1 (-2.1 to 27.3) |

## S10. STROBE checklist (cohort studies)

| Item | Topic | Where addressed |
|---|---|---|
| 1a | Design in title or abstract | Title; Abstract, Methods |
| 1b | Informative summary | Abstract |
| 2 | Background and rationale | Background, paragraphs 1 and 2 |
| 3 | Objectives | Background, last paragraph |
| 4 | Study design | Methods: Design and protocol |
| 5 | Setting, locations, dates | Methods: Data source and eligibility; Results: Trials |
| 6a | Eligibility, selection, follow-up | Methods: Data source and eligibility; Outcomes |
| 6b | Matching | Not applicable (no matching) |
| 7 | Variables | Methods: Variables; Outcomes |
| 8 | Data sources and measurement | Methods: Data source and eligibility; Variables |
| 9 | Bias | Methods: Analysis, last paragraph; Limitations |
| 10 | Study size | Methods: Data source and eligibility (all eligible trials) |
| 11 | Quantitative variables | Methods: Analysis (log enrolment, completion year, date split) |
| 12a | Statistical methods, confounding | Methods: Analysis; Post hoc analyses |
| 12b | Subgroups and interactions | Methods: Analysis; Post hoc analyses |
| 12c | Missing data | Methods: Analysis; Results: Trials |
| 12d | Loss to follow-up | Methods: Analysis (registry follow-up to the snapshot for every trial) |
| 12e | Sensitivity analyses | Methods: Analysis; Post hoc analyses |
| 13a | Numbers at each stage | Results: Trials; Figure 1 |
| 13b | Reasons for exclusion | Results: Trials; Figure 1; Trials with other statuses |
| 13c | Flow diagram | Figure 1 |
| 14a | Participant characteristics | Table 1; S3 |
| 14b | Missing data per variable | Results: Trials |
| 14c | Follow-up time | Results: Trials |
| 15 | Outcome numbers over time | Table 2; Figure 3; S6 |
| 16a | Unadjusted and adjusted estimates | Results: Primary contrast; Table 3; S5 |
| 16b | Category boundaries | Methods: Variables; Analysis (completion date split at 2017-01-18) |
| 16c | Absolute risk | Results are given as risk differences |
| 17 | Other analyses | Tables 3 and 4; S4, S7 to S9 |
| 18 | Key results | Discussion, first paragraph |
| 19 | Limitations | Limitations |
| 20 | Interpretation | Discussion |
| 21 | Generalisability | Discussion; Limitations |
| 22 | Funding | Declarations |


