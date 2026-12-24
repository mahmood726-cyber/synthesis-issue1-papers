# Recovery of registry-confirmed effect estimates from trial abstracts: evaluation, revision and retest of a rule-based extractor

[OWNER TO CONFIRM: authors, affiliations, ORCID]

**Article type:** Research (evaluation study).

**Keywords:** Data Extraction; Randomized Controlled Trials as Topic; ClinicalTrials.gov; Information Storage and Retrieval; Abstracts.

## Abstract

**Background.** Programs that read effect estimates from trial reports are offered as aids to meta-analysis. We tested a rule-based extractor against values confirmed by a trial registry, revised it and tested it again.

**Methods.** A reference value was an estimate with both 95% confidence limits printed in a PubMed abstract and agreeing with a primary-outcome analysis posted on ClinicalTrials.gov. Recall is conditional on this rule: only values printed with an interval beside the estimate count, the comparator looks for the same pattern, and 3,062 of 3,917 eligible registry analyses had no such printed value. The extractor also reads full texts, so this is not its overall recall. We ran the frozen extractor once on abstracts indexed 2022 to 2026 against a simple pattern-matching comparator, run on dash-cleaned text (planned) and unaltered text (post hoc). We revised the extractor using these abstracts and compared old and revised versions once on abstracts indexed 2015 to 2021. Two outcomes were primary (first-evaluation recall; change in recall from the revision); all other comparisons are secondary or post hoc.

**Results.** In the first evaluation (855 values, 628 abstracts) the extractor recovered 52.5% and the expression 72.3% (difference -19.8 points, 95% CI -23.5 to -16.3); on unaltered text the expression recovered 57.1% (difference -4.6, -9.8 to 0.4). The extractor gave a number not in the abstract for 15 of 833 values returned. In the retest (1,030 values, 766 abstracts) the old version recovered 55.2% and the revised one 66.2% (difference +11.0 points, 95% CI +9.0 to +13.1). The revised version was behind the expression with replaced characters (70.1%) and ahead of it on unaltered text (51.0%). The revision added a fault: the same numbers appeared under two measure types in 64 cases (3 before) (post hoc).

**Conclusions.** The first version recovered fewer values than a regular expression given cleaned-up characters. A revision improved recall on new abstracts, beating the expression on unaltered but not cleaned text, and introduced conflicting measure types. The results concern values printed with an interval and registered, not overall accuracy. No person has checked any reference value.

## Introduction

Data extraction is a slow step in systematic reviews. ClinicalTrials.gov holds structured results, and programs have been written to take data from the registry itself [1]. Other systems read published abstracts [2], and recent work combines rules with a language model to take arm-level counts from full reports [3]. A systematic review of automated extraction found that reports covered few data elements and that no unified framework existed [4]. Small studies of a language model report accuracy near 96% for 160 data elements from ten trial reports [5], a different task and measure from the one used here. Ratios, confidence intervals and P values have been extracted from large numbers of MEDLINE abstracts with text patterns [6,7]. A rule-based extractor is attractive because it is cheap and gives the same output every time. Its usefulness depends on how often it returns the estimate a reader would take from the text.

Posted registry analyses offer a reference that was entered separately from the abstract. We asked how often a frozen rule-based extractor returns values that are printed in an abstract and confirmed by the registry, whether it does better than the simplest reasonable alternative, and whether a revision prompted by its failures also works on other abstracts. What is new here is that recall is measured against registry entries. A PubMed search of four queries, run for the protocol of 16 December 2026 (the search record is kept with the study files), found no earlier study that did this; other databases were not searched.

## Methods

The plan was fixed and hashed before the extractor was run on any study abstract, and amended twice, also before any extraction. It was not registered. The study folder is not under version control, so the order of events rests on SHA-256 hashes (PROTOCOL.sha256, AMENDMENT_1.sha256, AMENDMENT_2.sha256, FREEZE.json, and the .sha256 files of the retest) and on file times, which have no independent time stamp. The files were written on 16 December 2026 in this order: protocol 12:04, amendments 12:37 and 12:46, freeze of code and reference 12:47, first run 12:49; retest plan 13:37, retest amendment 14:21, retest version record 14:24, retest test data 14:43, retest runs 14:46 to 14:50. The software versions are git commits: 6427e00 (15 July 2026), and 0c40869 (16 December 2026, 14:11 UTC) and d91b22d (16 December 2026, 14:23 UTC), both made after the retest plan was hashed; the version record was written at 14:24, a minute after d91b22d. File times are local and commit times are UTC, and the offset between them was not recorded, so no ordering at the level of minutes is claimed. We report this study following STARD 2015 [8], adapted to a study of recall against a registry standard (Table A2).

**Software.** rct-extractor-v2 at commit 6427e00 (15 July 2026), called as `extract(abstract, specialty="auto")`. It was not changed during the first evaluation. Who wrote it and who is responsible for it is stated once, under Declarations. It applies several hundred text patterns and chooses a disease profile from the abstract. Only its abstract-text route and only its effect estimates were tested. The software's README describes it first as a reader of RCT PDFs, and it also accepts full text and PDF tables, so recall on abstracts is not its overall recall. [OWNER TO CONFIRM: whether abstracts were a secondary interface of the tool]

**Records.** PubMed query `clinicaltrials.gov[si] AND random*[tiab] AND hasabstract`, entry dates 1 January 2022 to 15 December 2026, downloaded on 16 December 2026. We excluded records whose PMID, PMCID or NCT number appeared in any file or file name of the local software folder, and kept records naming one NCT number whose trial had posted results.

**Reference.** From each trial we took posted primary-outcome analyses with two groups, a two-sided 95% confidence interval and a hazard ratio, odds ratio, risk ratio, rate ratio, mean difference or risk difference. A reference value required the estimate and both limits to appear, in that order, within 160 characters in an abstract mentioning a confidence interval, each agreeing with the registry after rounding or truncation. Ratios needed two decimals and differences one decimal in each number. Reciprocal or sign-reversed forms were also accepted. A value printed in several records counted once. Because the rule needs an interval printed beside the estimate, the reference leaves out values with no printed interval, and the comparator, which also needs an interval, searches for the same pattern; this favours the comparator and bounds recall at values printed with an interval.

**Outcomes and comparator.** The primary outcome was exact recovery of all three printed numbers. Secondary outcomes were the measure type, reversed direction, wrong limits, and values not traceable to the abstract. The comparator replaced typographic dashes and middle-dot decimal points with plain characters and then applied one regular expression for "estimate, confidence interval, two limits" (printed in the appendix). Both steps were written and hashed before the run. It assigns no measure type. The extractor does its own character replacement. The run on unaltered text was added after the first results were seen (post hoc).

**Analysis.** Proportions in the text have Wilson 95% intervals, which treat values as independent. Because an abstract can hold several values (mean 1.36), differences and the rows of Table 1 and Table A1 use intervals from resampling abstracts (2,000 draws); the table intervals were added after the main analysis (post hoc). The paired comparison used the exact McNemar test, which also ignores clustering. Table 7 lists which comparisons were planned and which are post hoc; there is no adjustment for multiplicity.

**Revision and retest.** After the first results we wrote and hashed a retest plan, and then revised the extractor. The abstracts and misses of the first evaluation served as development data. The revision made the extractor read a plain "difference" without the word "mean", read bracketed abbreviations such as "[HR]", keep minus signs, and stop cutting a number to fit a unit. It was made by the author with an AI assistant in two commits (the plan had named one), the later ending at d91b22d. On the development data, recovery rose from 449 to 570 of 855, which is not evidence of improvement. The test set used the same query, exclusions and reference rule, with entry dates 1 January 2015 to 31 December 2021. Its abstracts were not read before the single run of each version. Downloading of the test records had begun before the second commit was written (130 of 553 downloaded files were on disk then), and file times cannot show that none of these was opened. The primary retest outcome was the difference in exact recall, revised minus old, with abstracts resampled 2,000 times; improvement would be claimed only if the interval lay above zero. One amendment, made before scoring, added the expression on unaltered text. The run and analysis scripts were hashed before the test set was complete.

**Amendments.** (1) The first window, after the date of the frozen commit, gave 26 reference values, below the planned minimum of 100, so it was extended back to 2022 and the exclusion widened. (2) A check of the reference showed that bare whole numbers could match by rounding, so all three numbers of a difference were then required to have a decimal.

## Results

The search returned 47,256 records. We excluded 2,433 found in the software folder, 2,253 without exactly one NCT number and 27 without text. 9,727 records, from 7,000 trials, had posted results; 32,816 were dropped for lack of them. These trials held 10,611 primary analyses, of which 3,917 were eligible (5,515 had another or unclear measure, 839 no two-sided 95% interval, 340 not two groups). The reference had 855 values in 628 abstracts. Of the 3,917 eligible registry analyses, 855 (21.8%) had a matching printed value; the other 3,062 had none (or repeated a value already counted), for example because the abstract did not print that analysis or printed it without an interval beside the estimate. All recall figures below are conditional on a value being printed with an interval and say nothing about those 3,062 analyses.

**Recovery.** The extractor recovered 449/855 (52.5%); 95% CI 49.2 to 55.8 (by resampling abstracts 48.4 to 56.8). The regular expression recovered 618/855 (72.3%); 95% CI 69.2 to 75.2 (by resampling abstracts 68.4 to 76.0). Only the extractor recovered 11 values and only the regular expression 180 (exact McNemar P = 1.6e-40). No value was returned reversed, although the design gave little chance to see it, as almost all reference values were in the registry's orientation; 28/855 (3.3%) had the right estimate with wrong or missing limits, and 378/855 (44.2%) were not returned. The extractor returned nothing from 192 of 628 abstracts.

**Table 1.** Recovery by registry measure type; 95% intervals (%) from resampling abstracts.

| Measure | Reference values | Extractor | Regular expression | Correct type among recovered (every copy) |
|---|---|---|---|---|
| Mean difference | 336 | 56/336 (16.7%; 12 to 21) | 166/336 (49.4%; 43 to 56) | 55/56 |
| Hazard ratio | 285 | 240/285 (84.2%; 79 to 89) | 261/285 (91.6%; 88 to 95) | 240/240 |
| Risk difference | 84 | 33/84 (39.3%; 24 to 55) | 51/84 (60.7%; 47 to 75) | 0/33 |
| Odds ratio | 76 | 58/76 (76.3%; 61 to 90) | 72/76 (94.7%; 89 to 99) | 58/58 |
| Risk ratio | 45 | 41/45 (91.1%; 81 to 98) | 42/45 (93.3%; 84 to 100) | 37/41 |
| Rate ratio | 29 | 21/29 (72.4%; 50 to 92) | 26/29 (89.7%; 76 to 100) | 20/21 |

The gap was largest for mean differences. Risk differences were never given the correct type (0 of 33 recovered). Post hoc, for ratios the extractor recovered 360/435 (82.8%) and the expression 401/435 (92.2%); for mean and risk differences 89/420 (21.2%) and 217/420 (51.7%). Either method or both recovered 629/855 (73.6%).

**Effect of character clean-up (post hoc).**

**Table 2.** Recovery by comparator input, first evaluation (post hoc except the first row).

| Comparator input | Expression | Extractor | Difference, points (95% CI) |
|---|---|---|---|
| Dashes and middle dots replaced (planned) | 618/855 (72.3%) | 449/855 (52.5%) | -19.8 (-23.5 to -16.3) |
| Unaltered text | 488/855 (57.1%) | 449/855 (52.5%) | -4.6 (-9.8 to 0.4) |

On unaltered text only the extractor recovered 122 values and only the expression 161 (exact McNemar P = 0.024, which ignores clustering within abstracts; the clustered interval includes zero).

**Table 3.** Sensitivity analyses.

| Analysis | Values | Extractor | Regular expression | Difference (95% CI), points |
|---|---|---|---|---|
| Values printed in the registry's orientation only | 853 | 52.6% | 72.2% | -19.6 (-23.0 to -16.0) |
| Passage of at most 100 characters | 855 | 52.5% | 72.3% | -19.8 (-23.5 to -16.3) |
| Passage of at most 250 characters | 855 | 52.5% | 72.2% | -19.6 (-23.4 to -16.1) |
| First value per abstract only | 628 | 58.1% | 76.9% | -18.8 (-22.1 to -15.6) |

**Records after the frozen commit.** For abstracts indexed from 16 July 2026, which were indexed after the frozen code was written (an earlier online version could have been seen), there were 24 values in 16 abstracts: the extractor recovered 9 and the regular expression 9. For earlier abstracts the figures were 440 and 609 of 831. The recent subset is too small to compare the methods.

**Output volume (post hoc).** From the same abstracts the extractor returned 833 values with intervals, of which 456/833 (54.7%) were reference values; the regular expression returned 1,601, of which 619/1,601 (38.7%) were. A value outside the reference is not necessarily wrong: abstracts report secondary outcomes, subgroups and within-group intervals that were not in the reference.

**Wrong values.** 15 extractor values contained a number that is not in the abstract: each was a wrong point estimate for a mean difference, with the last decimal digit lost (for example -5.33 returned as -5.3). In all 15 the correct value was returned as well, so a user would see two conflicting estimates.

**Retest of the revised extractor.** The search for 2015 to 2021 returned 45,489 records; 1,997 were excluded as found in the software folder and 2,022 for not naming exactly one trial, 28,774 for lack of posted results; 12,696 remained, from 9,277 trials with 14,737 primary analyses, of which 5,823 were eligible (7,561 had another measure, 1,102 no two-sided 95% interval, 251 not two groups; 48 repeated values were counted once). The reference had 1,030 values in 766 abstracts; the other 4,793 of the 5,823 eligible registry analyses had no matching printed value. The revised version recovered 682/1,030 (66.2%) against 569/1,030 (55.2%) for the old one: difference +11.0 points (95% CI +9.0 to +13.1). It recovered 113 values the old version missed and missed 0 that the old version recovered. No abstract was in both sets. 185 trials with a test value also appear somewhere in the development records, which contain every record of the first search, not only those with a reference value; Table 5 repeats the comparison without them (post hoc).

**Table 4.** Retest on 2015 to 2021 abstracts.

| Method | Reference values recovered | Distinct values returned | Distinct values in the reference | Values not in the abstract |
|---|---|---|---|---|
| Old extractor (6427e00) | 569/1,030 (55.2%) | 970 | 569/970 (58.7%) | 5 |
| Revised extractor (d91b22d) | 682/1,030 (66.2%) | 1,167 | 682/1,167 (58.4%) | 0 |
| Expression, characters replaced | 722/1,030 (70.1%) | 1,741 | 722/1,741 (41.5%) | 0 |
| Expression, unaltered text | 525/1,030 (51.0%) | 1,338 | 525/1,338 (39.2%) | 0 |

The last column corrects a fault in our scorer, noted before the run: it read the dash in text such as "8.0%-57.4" as a minus sign. Uncorrected, the counts of distinct values were 5, 2, 19 and 19; counted per returned copy they were 5, 2, 20 and 20 (the expression returned one untraceable value twice in each form). A distinct value is one (abstract, estimate, lower limit, upper limit) combination; the columns of Table 4 count distinct values, while the figures 974, 1,240, 1,747 and 1,344 in the saved results count every returned copy.

Against the expression with characters replaced, the revised version differed by -3.9 points (95% CI -6.8 to -0.9); against the expression on unaltered text, by +15.2 points (95% CI +11.4 to +19.5).

**Table 5.** Retest with all test values and without trials found in the development records (post hoc); recall (%; 95% interval from resampling abstracts) and differences in points (95% CI).

| | All test values (n = 1,030) | Without development trials (n = 768; 185 trials removed) |
|---|---|---|
| Old extractor (6427e00) | 569/1,030 (55.2%; 51.4 to 59.4) | 397/768 (51.7%; 47.6 to 56.1) |
| Revised extractor (d91b22d) | 682/1,030 (66.2%; 62.3 to 70.2) | 495/768 (64.5%; 60.3 to 68.5) |
| Expression, characters replaced | 722/1,030 (70.1%; 66.7 to 73.8) | 523/768 (68.1%; 64.2 to 72.1) |
| Expression, unaltered text | 525/1,030 (51.0%; 47.2 to 55.0) | 387/768 (50.4%; 45.7 to 54.9) |
| Revised minus old | +11.0 (+9.0 to +13.1) | +12.8 (+10.1 to +15.4) |
| Revised minus expression, characters replaced | -3.9 (-6.8 to -0.9) | -3.6 (-7.1 to -0.3) |
| Revised minus expression, unaltered text | +15.2 (+11.4 to +19.5) | +14.1 (+9.7 to +18.7) |

The gain of the revision, and its ranking against both forms of the expression, are the same with and without the development trials.

**Measure type and duplicates (post hoc).** The revised version returned 1,240 values, 1,167 of them distinct (73 extra copies; old version 4). In 64 cases the same numbers carried two different measure types (3 before), 46 of them reference values. Counting a value as correct when any copy had the registry's type, 660/682 were correct (533/569 before); requiring every copy to be correct, which is what matters to a user who cannot tell which to take, 614/682 (90.0%) against 530/569 (93.1%). Among the 150 registry mean differences recovered, 30 were labelled as risk differences (17 only so, 13 as both), against 2 of 76 before. Many were continuous outcomes written with a percent sign, such as HbA1c or percentage change in LDL cholesterol; a few were proportion differences that the registry itself had posted as mean differences. A user pooling such output could combine unlike measures.

Post hoc, the revision returned 205 values that the old version did not, of which 113 were in the reference, and dropped 8, none of which were. The others are not necessarily wrong, for the reason given above, but were not checked.

**Table 6.** Retest recovery by measure type (post hoc).

| Measure | Reference values | Old | Revised | Expression, replaced | Expression, unaltered |
|---|---|---|---|---|---|
| Hazard ratio | 407 | 333 | 342 | 366 | 269 |
| Mean difference | 373 | 76 | 150 | 159 | 121 |
| Risk difference | 87 | 36 | 62 | 50 | 21 |
| Odds ratio | 85 | 63 | 64 | 74 | 58 |
| Risk ratio | 51 | 40 | 43 | 50 | 40 |
| Rate ratio | 27 | 21 | 21 | 23 | 16 |

**Table 7.** Status of the comparisons. Two outcomes were primary; no adjustment was made for multiplicity, and P values for post hoc rows are descriptive only.

| Comparison | Status |
|---|---|
| Extractor exact recall, first evaluation | Primary, pre-specified |
| Extractor against the expression with characters replaced, first evaluation | Pre-specified secondary |
| Measure class, reversed, wrong-limit, not-returned and untraceable shares; Table 3; strata (Table 1, Table A1) | Pre-specified secondary, descriptive |
| Records indexed after the frozen commit | Pre-specified subset (Amendment 1), descriptive |
| Expression on unaltered text, first evaluation; ratio against difference split; either-method union; output volume; wrong-value detail | Post hoc |
| Intervals from resampling abstracts for Table 1 and Table A1 | Post hoc |
| Revised against old extractor, retest | Primary, pre-specified |
| Revised against the expression (both forms), share of returned values in the reference, untraceable values, measure class, retest | Pre-specified secondary (unaltered-text arm added by amendment before scoring) |
| Retest by measure type (Table 6); duplicates and strict measure type; values added and dropped; retest without development trials (Table 5) | Post hoc |

**Human check.** Not yet done. [OWNER TO COMPLETE: 40 missed reference values and 40 extractor values, results/human_check_sheet.csv]

## Discussion

A frozen rule-based extractor recovered about half of the effect estimates that abstracts printed with an interval and the registry confirmed. A regular expression recovered considerably more only when typographic dashes had first been replaced. The extractor did add information the expression does not give, namely a measure type that was usually correct for ratios, and in the first evaluation it returned fewer values with intervals than the expression (833 against 1,601), although the revised version returned 1,240 values in the retest, 73 of them extra copies. It also returned wrong point estimates. Neither method recovered enough to replace a human reader.

The revision shows that part of the shortfall was fixable with a few rules, and that the gain carried over to abstracts that played no part in making them. Post hoc, most of it came from mean and risk differences. It also made measure labels less reliable for mean differences, which must be fixed and tested on further abstracts before the revision is used. It did not close the gap with the expression on cleaned text, and about one reference value in three was still missed.

A simple baseline is worth reporting beside a large rule set, but its text preparation must be stated, since here it mattered more than the pattern. The records indexed after the code was written were too few to settle the comparison.

**Limitations.** The reference contains only values printed in an abstract and matching a posted primary analysis, found by a rule requiring a nearby confidence interval. That rule and the comparator were written by the same author and share this assumption, which favours the comparator and bounds recall at values printed with an interval; analyses whose values are not printed that way are not in the denominator. Wilson intervals and McNemar tests in the text ignore clustering of values within abstracts (the table intervals and the intervals for differences resample abstracts). The reference itself has not yet been checked by a person. Most abstracts predate the frozen commit; we can only say their identifiers were not found in the software folder, and compressed files were not searched. Trials were linked by one route, PubMed's registry identifier. Full texts and PDF tables were not tested, although the software also accepts them. The developer of the software is the author of this study. The comparator's precision for measure type cannot be assessed because it reports none. The retest abstracts are older than the development abstracts, come from the same source and reference rule, and may have been available when the software was first written; the result says nothing about other kinds of text. The revision was made and tested by the same author and AI assistant. No person has checked any retest value; the planned human check covers only the first evaluation. The registry's measure type, used as the standard for type, is itself sometimes wrong. The first evaluation's comparison with the unaltered-text expression, the post hoc subsets and the measure-type analyses of the retest were chosen after results were seen (Table 7).

## Declarations

**Competing interests.** The author wrote the software under test and is the editor of the journal to which this is submitted; an independent editor is required. [OWNER TO CONFIRM]

**Funding.** [OWNER TO CONFIRM]  **Ethics.** Published abstracts and public aggregate registry records only; no participant-level data.

**Data and code.** Code, plans, amendments, PMIDs, NCT numbers, reference values and the revised extractor (now on a local branch only) will be released; abstract text will not be redistributed, and files holding it (records, raw downloads, extractor outputs including the development outputs, check sheet) and the local working copy of the extractor will be withheld; the revised extractor will be released from its own repository. Run with Python 3.13. Checks that every number in this text matches the saved results are in code/verify_numbers.py; the reference check is in code/check_references.py and its log in results/reference_resolution_log.json. [OWNER TO CONFIRM: repository]

**Use of AI.** An AI model (Claude) helped design the study, write the code, run the analysis and draft this text. [OWNER TO CONFIRM wording and responsibility]

## References

1. Pradhan R, Hoaglin DC, Cornell M, Liu W, Wang V, Yu H. Automatic extraction of quantitative data from ClinicalTrials.gov to conduct meta-analyses. J Clin Epidemiol. 2019;105:92-100. doi:10.1016/j.jclinepi.2018.08.023. PMID 30257185.
2. Nye BE, Nenkova A, Marshall IJ, Wallace BC. Trialstreamer: mapping and browsing medical evidence in real-time. Proc Conf. 2020;2020:63-69. doi:10.18653/v1/2020.acl-demos.9. PMID 34136886.
3. Lu Y, Wang C, O'Connor AM. Automated approaches to extracting arm-level numerical results from published studies for meta-analysis. Campbell Syst Rev. 2026;22(4):18911803261500439. doi:10.1177/18911803261500439. PMID 43069828.
4. Jonnalagadda SR, Goyal P, Huffman MD. Automating data extraction in systematic reviews: a systematic review. Syst Rev. 2015;4:78. doi:10.1186/s13643-015-0066-7. PMID 26073888.
5. Gartlehner G, Kahwati L, Hilscher R, Thomas I, Kugley S, Crotty K, et al. Data extraction for evidence synthesis using a large language model: a proof-of-concept study. Res Synth Methods. 2024;15(4):576-589. doi:10.1002/jrsm.1710. PMID 38432227.
6. Georgescu C, Wren JD. Algorithmic identification of discrepancies between published ratios and their reported confidence intervals and P-values. Bioinformatics. 2018;34(10):1758-1766. doi:10.1093/bioinformatics/btx811. PMID 29309530.
7. Barnett AG, Wren JD. Examination of CIs in health and medical journals from 1976 to 2019: an observational study. BMJ Open. 2019;9(11):e032506. doi:10.1136/bmjopen-2019-032506. PMID 31753893.
8. Bossuyt PM, Reitsma JB, Bruns DE, Gatsonis CA, Glasziou PP, Irwig L, et al. STARD 2015: an updated list of essential items for reporting diagnostic accuracy studies. BMJ. 2015;351:h5527. doi:10.1136/bmj.h5527. PMID 26511519.

## Appendix

Comparator expression (case-insensitive), where N is `-?(digits with optional decimals)`:

```
(-?(?:\d+(?:\.\d+)?|\.\d+))\s*%?\s*[;,(\[]?\s*(?:95\s*%\s*)?(?:CI|confidence interval(?:\s*[\[(]CI[\])])?)[,:=\s\[(]{0,6}(-?(?:\d+(?:\.\d+)?|\.\d+))\s*%?\s*(?:to|-|,|;)\s*(-?(?:\d+(?:\.\d+)?|\.\d+))
```

**Table A1.** Recovery by abstract structure and by orientation of the printed value; recovered values, with percentage and 95% interval (%) from resampling abstracts; intervals not given for fewer than 10 values.

| Stratum | Values | Extractor | Expression |
|---|---|---|---|
| Unstructured abstract | 64 | 33/64 (51.6%; 38 to 65) | 47/64 (73.4%; 61 to 85) |
| Structured abstract | 791 | 416/791 (52.6%; 48 to 57) | 571/791 (72.2%; 68 to 76) |
| Registry orientation | 853 | 449/853 (52.6%; 49 to 57) | 616/853 (72.2%; 69 to 76) |
| Sign reversed | 2 | 0/2 (not given) | 2/2 (not given) |

Recovery by rule-detected disease profile (many small groups) is in results/results.json.

**Table A2.** STARD 2015 items [8], adapted: index test = extractor (and comparator expression); reference standard = value printed in the abstract and confirmed by a posted registry analysis; unit = reference value.

| Item | Content | Where addressed |
|---|---|---|
| 1 | Identified as a study of accuracy (recall) | Title, Abstract |
| 2 | Structured summary | Abstract |
| 3 | Background; intended use of the index test | Introduction |
| 4 | Objectives and hypotheses | Introduction; no hypothesis beyond the planned primary outcomes (Table 7) |
| 5 | Planned before index test and reference standard performed? | Methods: plan hashed before the run; retrospective use of published abstracts |
| 6 | Eligibility criteria | Methods: Records, Reference |
| 7 | How eligible records were identified | Methods: Records (PubMed query) |
| 8 | Where and when identified | Methods: Records (dates, download date) |
| 9 | Consecutive, random or convenience series | All records matching the query with posted results; not sampled |
| 10a | Index test in replicable detail | Software (commit); comparator expression in the Appendix |
| 10b | Reference standard in replicable detail | Methods: Reference; PROTOCOL.md section 3 |
| 11 | Rationale for the reference standard | Methods: Reference (registry analysis printed in the abstract); limits in Limitations |
| 12a | Cut-offs or result categories of the index test | Not applicable: exact match of three numbers, no threshold |
| 12b | Cut-offs of the reference standard | Not applicable |
| 13a | Index test readers blind to the reference standard | Automated; the extractor never saw registry values; the revision saw development misses (Methods) |
| 13b | Reference assessors blind to the index test | Reference built and hashed before the run (FREEZE.json; retest TESTDATA.sha256) |
| 14 | Methods for accuracy and comparisons | Methods: Analysis; Table 7 |
| 15 | Handling of indeterminate results | Wrong limits and reversed values are separate outcomes (Results) |
| 16 | Handling of missing data | A crash counts as nothing returned (none occurred); abstracts without any effect reported |
| 17 | Analyses of variability, planned or exploratory | Table 1, Table 3, Table A1, Table 6; status in Table 7 |
| 18 | Sample size | No calculation; stop rule of 100 reference values in the protocol; 855 and 1,030 obtained |
| 19 | Flow diagram | Flow given in text (Results), no figure |
| 20 | Characteristics of the units | Structure and orientation in Table A1; disease profile in results/results.json |
| 21a | Severity of the target condition | Not applicable |
| 21b | Alternative diagnoses | Not applicable |
| 22 | Interval between tests | Not applicable |
| 23 | Cross tabulation of index and reference | Discordant pairs with McNemar tests (Results) |
| 24 | Estimates with precision | Results; Table 1, Table 5 |
| 25 | Adverse events | Not applicable |
| 26 | Limitations | Limitations |
| 27 | Implications | Discussion |
| 28 | Registration | Not registered (Methods) |
| 29 | Where the protocol can be accessed | PROTOCOL.md and amendments with hashes; [OWNER TO CONFIRM: repository] |
| 30 | Funding | [OWNER TO CONFIRM] |
