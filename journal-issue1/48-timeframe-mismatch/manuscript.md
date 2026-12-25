# How often does a registered primary-outcome time frame exceed the registered study interval? An exploratory analysis of ClinicalTrials.gov records

Authors: [OWNER TO CONFIRM: names, affiliations, ORCID]

## Abstract

**Background.** Each primary outcome on ClinicalTrials.gov has a registered time frame, and each study has registered start and primary completion dates. A time frame much longer than the interval between those dates cannot have been observed within the record, so the record is internally inconsistent in at least one field, if the time frame is counted from each participant's entry (the registry's own definition was not retrieved). A short PubMed search found no earlier report.

**Methods.** Exploratory, descriptive analysis of one registry snapshot (AACT, 17 December 2026). We included non-withdrawn interventional studies with an actual start date and an actual primary completion date. A rule-based parser read the longest duration in each primary-outcome time frame. A study was flagged when that duration exceeded the registered interval by more than 31 days. The analysis plan was written after a preliminary run had shown an approximate rate, so it is post hoc disclosed and not pre-specified. We ran sensitivity analyses, synthetic and shuffled-interval controls, and a provisional reading of 90 records by one AI reader.

**Results.** Of 183,235 eligible studies, 137,711 (75.2%) had a parseable time frame, and 8,117 were flagged (5.89%, 95% interval 5.77 to 6.02). The flagged share was 8.8% with no tolerance and 3.0% with a 183-day tolerance. Shuffling intervals among studies gave 14.9%. In the provisional reading, 44 of 59 flagged records were judged inconsistent (74.6%, 95% interval 62.2 to 83.9) and 15 were unclear, all with open-ended wording such as "up to"; none of 31 unflagged records was judged inconsistent. Studies with posted results were flagged less often (3.0%) than those without (6.8%).

**Conclusions.** About one in seventeen studies with a parseable time frame fails a mechanical consistency rule. The provisional agreement with a reader was below the 0.8 level set in advance, and no human validation exists, so the flag is not shown to identify true inconsistencies. The count is a screening signal for registry users and not an error rate. We cannot say which field is wrong or whether any evidence synthesis is affected.

**Keywords:** ClinicalTrials.gov; trial registration; registry data quality; outcome time frame; meta-research

## Introduction

ClinicalTrials.gov holds registration and results information for interventional studies, and its records are widely reused in research on trial conduct and reporting [1,2,3]. Reuse requires knowing how reliable individual fields are, and published guidance lists the limits of the database for research use [4]. Earlier work has examined the accuracy of recruitment status and completion against the true state of trials [5], and the agreement between registered and published outcomes [6,7]; one such study also assessed time points [7]. Those comparisons need a second source, such as a publication or a literature search.

A single record offers a check that needs no second source. Every primary outcome carries a free-text time frame, and every study carries a start date and a primary completion date. If the time frame is counted from the start of each participant's participation, then a time frame longer than the whole registered interval cannot have been completed within that interval. At least one of the three fields is then wrong, or the time frame does not mean what the rule assumes. We searched PubMed with several wordings and found no report that compared these fields (Supplement S2); the search was short and not systematic.

We asked one descriptive question: among interventional studies with actual start and primary completion dates, what proportion have a primary-outcome time frame whose upper bound exceeds the registered interval by more than 31 days? The study is exploratory. It also asks how stable that proportion is to the rule, and how far a rule-based flag agrees with a human reading of the record.

## Methods

### Status of the analysis plan
A draft analysis plan (Draft 1, 18 December 2026) defined the question, population and parser rules, but was never frozen. On 24 December 2026 a short preliminary run with a cruder parser, on the same snapshot, gave a flagged share of 6.57% among 86,800 studies, and a spot check of 25 records. The numbers were known to the authors before the plan used here was written. This plan (the post hoc analysis plan, Supplement) fixed the implementation choices, the controls and the reporting rules, and was hashed before the full analysis was run. Because the approximate answer was known, the study is exploratory and descriptive, and no hypothesis test is reported. Table 1 lists what was fixed when. There is no public timestamp; the order rests on local file times and hashes that a reader cannot verify independently.

**Table 1. Status of each element.**

| Element | Status | Evidence |
|---|---|---|
| Question, population, definitions of interval, flag and tolerance | Written 18 December, before any data were tabulated; used with the departures listed in Supplement S1 | Draft analysis plan (Draft 1) |
| Approximate flagged share with a cruder parser | Known before this plan | Preliminary note of 24 December |
| Parser implementation choices, controls, reporting rules | Fixed before the full run | Post-hoc-disclosed plan and hash file |
| Correction of the thousands-separator rule in the parser | After the full run and after reading 90 records | Supplement S1 (changed 8 of 8,125 flags) |
| Provisional reading and open-ended-wording analysis | After the full run | Reported as post hoc |
| Check of age and eligibility phrases read as durations (parser 1.2 sensitivity) | After the full run, after an AI review | Supplement S9 (post hoc) |
| Human validation by two raters | Not done | Sheet prepared for later use |

### Data
We used the AACT flat-file snapshot of 17 December 2026 [1]: the studies, design_outcomes, sponsors, designs, calculated_values and outcomes tables. The snapshot held 616,515 studies, of which 470,517 were interventional.

### Population
Interventional studies with start date type ACTUAL, primary completion date type ACTUAL, and overall status other than WITHDRAWN; start on or before primary completion; and at least one primary outcome row with a non-empty time frame. Studies with only estimated dates were analysed separately.

### Interval, parser and flag
The interval I is the number of days from the start date to the primary completion date. A parser written from the plan read each primary-outcome time frame: text was lower-cased and normalised, number words from one to twelve and twenty-four were converted, common abbreviations were expanded, and durations written as a number followed by hours, days, weeks, months or years were converted to days (month 30.4375 days, year 365.25 days). Compound durations such as "1 year and 6 months" were summed. Durations preceded within 40 characters by words showing age, dose or recurrence (for example "aged", "every", "before"), or near "mg", were set aside. A time frame was parseable if at least one duration remained. The upper bound U was the largest remaining duration. An outcome was flagged when U exceeded I plus 31 days; the tolerance allows for dates given only to the month. A study was flagged when any of its parseable primary outcomes was flagged. The denominator was studies with at least one parseable time frame. The primary estimand is the flagged proportion with a Wilson 95% interval.

The rule treats event windows ("within 30 days of surgery") as durations, does not read phrasing with the unit first ("week 12") in the primary analysis, and treats a phrase such as "up to 3 years" as a duration of 3 years. These are known sources of disagreement with a human reading and are examined below.

### Sensitivity analyses
Tolerance of 0, 92 and 183 days; first-listed primary outcome only; studies with interval over 90 days; months of 30 or 31 days; unit-first phrasing also read; any event phrase making a text unparseable; studies with estimated primary completion dates; studies registered after or on or before primary completion; the interval taken from the AACT field actual_duration; the time frames of results-posted outcomes among studies with results. Descriptive strata: lead sponsor class, five-year start band, phase, masking and results posting. No model was fitted.

### Controls
A synthetic positive control wrote, for 20,000 random studies, a time frame longer than the interval by more than 400 days and passed it through the parser and rule. A synthetic negative control wrote a time frame equal to the interval in days. A shuffled-interval reference permuted intervals among studies within five-year start bands (200 shuffles, seed 48), keeping each study's time frame; it gives the flagged share expected if time frames were unrelated to study duration. The first two test only that the code runs, and are reported in Supplement S8.

### Provisional reading
One AI reader (the same model family that drafted the plan and code; neither independent nor human) read 60 flagged and 30 unflagged parseable studies, drawn at random (seed 48) and shown in random order with the start date, primary completion date, interval and the time frame that gave the longest duration, but not the flag status. The reader judged whether the time frame, read as a person would, requires data collection beyond the interval: Yes, No, or Unclear. Items with an open-ended or event-driven phrase ("up to", "through study completion, an average of") were treated as Unclear. Because the reader compares the text with the interval, the reading is blinded to the label only in a limited sense. The agreement with the flag is reported as the share of flagged records judged Yes; we call it provisional agreement and not a positive predictive value. A rule set before the run required the paper to say the flag was not shown to identify true inconsistencies if this share was below 0.8.

### Reporting and software
The report follows STROBE [8] with the RECORD items [9] (Supplement S5). Analyses used Python with DuckDB, pandas and NumPy. All code, the plan, hashes and aggregate results are in the study repository [OWNER TO CONFIRM: repository address]. Individual trials are not named or listed.

## Results

### Cohort
Of 470,517 interventional studies, 183,884 had actual start and primary completion dates and were not withdrawn (Figure 1). One had a start date after primary completion and was excluded. 880 had a start and completion on the same day; they were kept, with an interval of 0 days. 648 had no primary outcome with a time frame and were excluded, leaving 183,235 studies with a time frame and 438,713 primary-outcome rows. Of these rows, 303,019 were parseable; 106,121 had digits but no duration written as a number followed by a unit, 23,371 had no digit, 4,662 had only durations set aside by the exclusion words, 1,198 were event-anchored and 342 were discharge or procedure phrases. 137,711 studies (75.2% of those with a time frame) formed the denominator. The median interval was 552 days (quartiles 236 to 1,094).

![Figure 1. Flow of studies from the snapshot to the flagged set. The denominator is studies with at least one parseable primary-outcome time frame.](figures/figure1.png)

### Primary estimand
8,117 of 137,711 studies were flagged: 5.89% (95% interval 5.77 to 6.02). Among the flagged, the median interval was 275 days and the median upper bound 548 days; 22.5% had an interval under 90 days, against 8.1% of unflagged studies. By the ratio of upper bound to interval, 2,873 were up to 1.5, 3,047 were 1.5 to 3, 1,524 were over 3 to 12, and 673 were over 12. At outcome level, 15,560 of 303,019 parseable primary outcomes were flagged (5.13%).

### Sensitivity analyses
The flagged share depends strongly on the tolerance and less on the other rules (Table 2, Figure 2). It was 8.8% with no tolerance, 4.3% with 92 days and 3.0% with 183 days. Reading unit-first phrasing enlarged the denominator to 161,685 and gave 5.3%. The time frames of results-posted outcomes were the same, study by study, as the design_outcomes time frames in all 32,243 studies with results, so that analysis adds no independent information in this snapshot. The interval from actual_duration agreed with the date-based interval within 31 days for 134,813 of 137,711 studies, and was longer in the other 2,898.

**Table 2. Flagged share under each analysis.**

| Analysis | Studies | Flagged | Percent (95% interval) |
|---|---|---|---|
| Primary, tolerance 31 days | 137,711 | 8,117 | 5.89 (5.77 to 6.02) |
| Tolerance 0 days | 137,711 | 12,058 | 8.76 (8.61 to 8.91) |
| Tolerance 92 days | 137,711 | 5,864 | 4.26 (4.15 to 4.37) |
| Tolerance 183 days | 137,711 | 4,103 | 2.98 (2.89 to 3.07) |
| First-listed primary outcome only | 137,711 | 7,231 | 5.25 (5.13 to 5.37) |
| Interval over 90 days | 125,012 | 6,244 | 4.99 (4.88 to 5.12) |
| Unit-first phrasing also read | 161,685 | 8,524 | 5.27 (5.16 to 5.38) |
| Any event phrase makes text unparseable | 134,549 | 7,480 | 5.56 (5.44 to 5.68) |
| Month 30 days, year 365 days | 137,711 | 7,874 | 5.72 (5.60 to 5.84) |
| Month 31 days, year 365 days | 137,711 | 8,497 | 6.17 (6.04 to 6.30) |
| Interval from AACT actual_duration | 137,711 | 7,988 | 5.80 (5.68 to 5.93) |
| Registered after primary completion | 26,619 | 2,185 | 8.21 (7.88 to 8.54) |
| Registered on or before primary completion | 111,092 | 5,932 | 5.34 (5.21 to 5.47) |
| Estimated primary completion dates (separate cohort) | 71,710 | 4,920 | 6.86 (6.68 to 7.05) |

![Figure 2. Flagged share (points) with 95% Wilson intervals under each analysis. The shaded band is the range over 200 shuffles of intervals among studies within start-year bands.](figures/figure2.png)

### Strata
Table 3 gives descriptive strata, including phase. Sponsor, masking and phase labels are AACT codes; the legend follows the table. Studies with posted results were flagged less often than those without (3.0% against 6.8%), as were studies with masking (double 4.3%, triple 3.8%, quadruple 3.5%, against 7.0% for no masking). Studies registered after primary completion were flagged more often (8.2% against 5.3%). The strata overlap and were not adjusted for each other, so none is read as a cause.

**Table 3. Flagged share by stratum (primary analysis).**

| Stratum | Studies | Flagged | Percent |
|---|---|---|---|
| Lead sponsor: FED | 1,335 | 28 | 2.1 |
| Lead sponsor: INDIV | 59 | 1 | 1.7 |
| Lead sponsor: INDUSTRY | 32,727 | 1,818 | 5.6 |
| Lead sponsor: NETWORK | 944 | 105 | 11.1 |
| Lead sponsor: NIH | 1,373 | 83 | 6.0 |
| Lead sponsor: OTHER | 98,312 | 5,884 | 6.0 |
| Lead sponsor: OTHER_GOV | 2,948 | 198 | 6.7 |
| Lead sponsor: UNKNOWN | 13 | 0 | 0.0 |
| Start years: 2000-2004 | 799 | 55 | 6.9 |
| Start years: 2005-2009 | 3,591 | 207 | 5.8 |
| Start years: 2010-2014 | 13,520 | 681 | 5.0 |
| Start years: 2015-2019 | 53,902 | 2,754 | 5.1 |
| Start years: 2020-2024 | 57,812 | 3,706 | 6.4 |
| Start years: 2025-2029 | 7,888 | 691 | 8.8 |
| Start years: before 2000 | 199 | 23 | 11.6 |
| Results posted: no | 105,468 | 7,145 | 6.8 |
| Results posted: yes | 32,243 | 972 | 3.0 |
| Masking: not recorded | 230 | 12 | 5.2 |
| Masking: DOUBLE | 17,065 | 726 | 4.3 |
| Masking: none (open label) | 77,587 | 5,429 | 7.0 |
| Masking: QUADRUPLE | 10,609 | 367 | 3.5 |
| Masking: SINGLE | 23,460 | 1,251 | 5.3 |
| Masking: TRIPLE | 8,760 | 332 | 3.8 |
| Phase: not applicable or not recorded | 82,948 | 4,898 | 5.9 |
| Phase: EARLY_PHASE1 | 1,812 | 139 | 7.7 |
| Phase: PHASE1 | 15,508 | 865 | 5.6 |
| Phase: PHASE1/PHASE2 | 4,607 | 361 | 7.8 |
| Phase: PHASE2 | 15,096 | 952 | 6.3 |
| Phase: PHASE2/PHASE3 | 1,631 | 70 | 4.3 |
| Phase: PHASE3 | 8,739 | 564 | 6.5 |
| Phase: PHASE4 | 7,370 | 268 | 3.6 |

Legend for Table 3. Sponsor classes are the AACT codes: NIH (National Institutes of Health), FED (other United States federal agency), INDUSTRY, INDIV (individual), NETWORK (network or cooperative group), OTHER (all other sponsors, including universities), OTHER_GOV and UNKNOWN as coded by AACT (definitions to be checked against the AACT documentation). Masking "not recorded" is a missing value; "none (open label)" is the registry value NONE. Phase "not applicable or not recorded" pools studies with no phase value, because the analysis file read the registry value NA as missing, so the two cannot be separated here (Supplement S1).

### Controls
Two synthetic software controls (Supplement S8) test only that the code runs and are not evidence of validity. With intervals shuffled among studies the flagged share was 14.9% (range 14.7 to 15.1%), against 5.9% observed. Time frames are therefore related to study duration among studies with a parseable time frame. This does not show that the flagged records are errors, because a tail would also arise from legitimate heterogeneity such as maximum follow-up wording.

### Provisional reading
Of the 90 records read, 59 were flagged under the corrected parser (60 were flagged when drawn; one flagged by the earlier parser was no longer flagged, and is counted as unflagged). Table 4 gives the judgements. 44 of 59 flagged records (74.6%, 95% interval 62.2 to 83.9) were judged inconsistent and 15 unclear; none was judged consistent. All 15 unclear records had open-ended or event-driven wording. None of 31 unflagged records was judged inconsistent (upper 95% limit 11.0%). The agreement of 74.6% is below the 0.8 level set in advance. If all unclear records were counted as inconsistent it would be 100%, and so the data do not exclude a high true agreement.

**Table 4. Provisional reading (one AI reader).**

| Group | Yes | No | Unclear | Total |
|---|---|---|---|---|
| Flagged | 44 | 0 | 15 | 59 |
| Unflagged | 0 | 31 | 0 | 31 |

Note: 60 records were flagged when drawn; one of them is unflagged under the corrected parser and is counted in the unflagged row, so the flagged row has 59 and the unflagged row 31 (59 + 31 = 90).

### Age and eligibility phrases (post hoc)
Parser 1.1 reads a number followed by a unit as a duration unless age words come before it, so phrases such as "2 years of age" or "older than 65 years" are read as durations. After an AI review raised this, we wrote a post hoc parser 1.2 that also sets aside these phrases, and used it as a sensitivity analysis only; parser 1.1 stays primary. In 27 of the 8,117 flagged studies the duration that caused the flag was an age-like phrase of this kind, and in 7 it followed "over", "more than" or similar wording that can be either an age or a real duration (counted, not set aside). Under parser 1.2, 8,092 of 137,595 studies were flagged (5.88%, 95% interval 5.76 to 6.01); 25 studies flagged under 1.1 were not flagged and 116 left the denominator. The primary result is not materially changed. Other false-flag classes may exist that this check does not cover.

### Open-ended wording (post hoc)
After the reading, we counted flagged studies whose time-frame text contains a marker of open-ended wording ("up to", "approximately", "average", "until", "through", "maximum", "whichever", "expected", "anticipated", "till"). The list was written from the reading and the check is circular for the 90 records read. 2,960 of 8,117 flagged studies had such a marker, and 5,157 did not. Counting only the latter gives 3.74% of the denominator (95% interval 3.65 to 3.85). In the reading, 38 of the 38 flagged records without a marker were judged inconsistent; all 15 unclear records had a marker.

## Discussion

In this snapshot, 5.9% of studies with a parseable primary-outcome time frame had a time frame longer than the registered interval by more than 31 days. The figure moves from 3.0% to 8.8% across the tolerances tested, and is about 3.7% if open-ended wording is set aside. These figures describe a mechanical rule. They are not an error rate: no human validation was done, the single reader was an AI, and the provisional agreement (74.6%) was below the level we set. We therefore do not claim that the flagged records are wrong. In the reading, all 38 flagged records without an open-ended marker were judged inconsistent. That reading was by one AI reader that wrote the rule and saw the interval, and the marker list came from the same reading, so this is a hypothesis for human raters and not a finding.

The shuffled-interval reference shows that time frames are related to study duration: if they were unrelated, about 14.9% of studies would be flagged. This does not show that the flagged records are errors. Most studies with a parseable time frame were not flagged, and the flagged group is a minority; the flag is unvalidated and about a quarter of studies could not be parsed, so this says nothing about the registry as a whole. The rate was lower among studies with posted results, but studies with and without posted results differ in other ways, and the design cannot separate them. The rate was also higher among records registered after primary completion; the same caution applies.

The result does not say which field is wrong. A short interval may reflect an early or mistyped completion date, a start date entered after the fact, or a time frame copied from the protocol. Earlier work found that registry recruitment statuses are often out of date [5], which is one competing explanation; another is that registrants use "primary completion" loosely. We did not examine the editing history of the records, which would help separate these.

### Limitations
(1) No human validation: the provisional reading used one AI reader, drawn from the same model family as the author of the code, on 90 records; its agreement estimate has a wide interval and is not independent. A sheet for two human raters is prepared. (2) The analysis is post hoc disclosed; the approximate answer was known. (3) The parser reads 75.2% of studies with a time frame; the rest had no duration written as number then unit or other unparseable forms, so the result applies to studies whose registrants wrote durations that way, and unit-first phrasing changes the denominator. (4) The parser had one implementation error that was found after the full run and corrected (Supplement S1); the corrected and original runs differ by 8 flags. (5) Event windows and open-ended wording are read as durations and cause disagreement with a human reading. (6) The registry's own definition of the time frame field was not retrieved in this work, and the assumption that the time frame runs from each participant's start is ours. (7) Dates carry no information on whether the registrant gave only a month. (8) The snapshot holds the latest values only. (9) We restricted to actual dates; estimated-date records are reported separately and may change. (10) We did not search Embase or forward citations and the PubMed search was short. (11) The interval from actual_duration shares the start date and so is not an independent check. (12) Parser 1.1 reads some age and eligibility phrases as durations; a post hoc sensitivity parser changed the count only slightly (Results), but that check covers one false-flag class, and the only other error analysis is the 90-record reading.

### Conclusion
A mechanical rule flags about one in seventeen studies with parseable time frames, and about one in twenty-seven when open-ended wording is set aside. The rule is a screening signal that registry users can apply, with the caveat that agreement with human reading is unproven. The flag needs two human raters and an examination of record history before it can be called an error count.

## Declarations

**Ethics.** The study used public registry records of studies, not data on individual participants. [OWNER TO CONFIRM: whether an ethics statement or exemption is required]

**Funding.** [OWNER TO CONFIRM: funding, or none]

**Competing interests.** [OWNER TO CONFIRM: the owner of this study is the editor of the intended journal. The manuscript must be handled by an independent editor, and the owner must take no part in editorial decisions on it. State any other interests.]

**Data availability.** The registry data are public (ClinicalTrials.gov; the AACT snapshot of 17 December 2026). The analysis plan, code, hash files and aggregate results are in the study repository. Files that carry registry identifiers or record text (the study-level flags and the reading sheets) are not published. [OWNER TO CONFIRM: public deposit and repository address]

**Use of artificial intelligence.** An AI assistant (Claude, Anthropic) wrote the analysis plan and code, ran the analysis, searched for earlier work, performed the provisional reading described above, and drafted this manuscript. [OWNER TO CONFIRM: the named authors have checked the work and take responsibility for it]

**Author contributions.** [OWNER TO CONFIRM]

## References

1. Tasneem A, Aberle L, Ananth H, et al. The database for aggregate analysis of ClinicalTrials.gov (AACT) and subsequent regrouping by clinical specialty. PLoS One. 2012;7(3):e33677. PMID: 22438982. doi:10.1371/journal.pone.0033677
2. Zarin DA, Tse T, Williams RJ, et al. The ClinicalTrials.gov results database--update and key issues. N Engl J Med. 2011;364(9):852-60. PMID: 21366476. doi:10.1056/NEJMsa1012065
3. Zarin DA, Tse T, Williams RJ, et al. Update on Trial Registration 11 Years after the ICMJE Policy Was Established. N Engl J Med. 2017;376(4):383-391. PMID: 28121511. doi:10.1056/NEJMsr1601330
4. Tse T, Fain KM, Zarin DA. How to avoid common problems when using ClinicalTrials.gov in research: 10 issues to consider. BMJ. 2018;361:k1452. PMID: 29802130. doi:10.1136/bmj.k1452
5. Jones CW, Safferman MR, Adams AC, et al. Discrepancies between ClinicalTrials.gov recruitment status and actual trial status: a cross-sectional analysis. BMJ Open. 2017;7(10):e017719. PMID: 29025842. doi:10.1136/bmjopen-2017-017719
6. Jones CW, Keil LG, Holland WC, et al. Comparison of registered and published outcomes in randomized controlled trials: a systematic review. BMC Med. 2015;13:282. PMID: 26581191. doi:10.1186/s12916-015-0520-3
7. Bargeri S, Basso G, Geraci I, et al. Substantial discrepancies exist between registered protocol and published manuscript in trials on exercise interventions for chronic low back pain: a metaresearch study. J Clin Epidemiol. 2024;173:111465. PMID: 39019348. doi:10.1016/j.jclinepi.2024.111465
8. von Elm E, Altman DG, Egger M, et al. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. Lancet. 2007;370(9596):1453-7. PMID: 18064739. doi:10.1016/S0140-6736(07)61602-X
9. Benchimol EI, Smeeth L, Guttmann A, et al. The REporting of studies Conducted using Observational Routinely-collected health Data (RECORD) statement. PLoS Med. 2015;12(10):e1001885. PMID: 26440803. doi:10.1371/journal.pmed.1001885
