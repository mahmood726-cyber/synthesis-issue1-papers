# Recovery of registry-confirmed effect estimates from trial abstracts: a rule-based extractor and a regular expression, and the effect of character clean-up

[OWNER TO CONFIRM: authors, affiliations, ORCID]

## Abstract

**Background.** Rule-based programs that read effect estimates from trial reports are offered as aids to meta-analysis. We tested one against values confirmed by a trial registry.

**Methods.** We froze one extractor (rct-extractor-v2, commit 6427e00) and ran it once on abstracts of randomised trials indexed in PubMed from January 2022 to 15 December 2026 and linked to ClinicalTrials.gov records with posted results. A reference value was an estimate with its 95% confidence limits that was printed in the abstract and agreed with a posted primary-outcome analysis. Records whose identifiers appeared in the software folder were excluded. The primary measure was the share of reference values returned exactly. The comparator was one short regular expression applied after replacing typographic dashes and middle-dot decimal points with plain characters. After seeing the results we also ran it on unaltered text.

**Results.** There were 855 reference values from 628 abstracts. The extractor returned 449/855 (52.5%) (cluster 95% CI 48.4 to 56.8) and the regular expression 618/855 (72.3%); difference -19.8 percentage points (95% CI -23.5 to -16.3). After the frozen commit, abstracts indexed after the code was written, both recovered 9 of 24. On unaltered text (post hoc) the expression recovered 488/855 (57.1%); difference -4.6 points (95% CI -9.8 to 0.4). Among values the extractor recovered, 416/449 (92.7%) had the correct measure type. Of its values with an interval, 15/833 (1.8%) contained a number that was not in the abstract.

**Conclusions.** The extractor recovered fewer values than a regular expression given cleaned-up characters. Most of that advantage came from the clean-up, not the expression; on unaltered text the two were not clearly different. The results concern values that are both printed and registered; they are not a measure of overall accuracy.

## Introduction

Data extraction is a slow step in systematic reviews. ClinicalTrials.gov holds structured results, and programs have been written to take data from the registry itself [1]. Other systems read published abstracts [2], and recent work combines rules with a language model to take arm-level counts from full reports [3]. Ratios, confidence intervals and P values have been extracted from large numbers of MEDLINE abstracts with text patterns [4,5]. A rule-based extractor is attractive because it is cheap and gives the same output every time. Its usefulness depends on how often it returns the estimate a reader would take from the text.

Posted registry analyses offer a reference that was entered separately from the abstract. We asked how often a frozen rule-based extractor returns values that are printed in an abstract and confirmed by the registry, and whether it does better than the simplest reasonable alternative. What is new here is that recall is measured against registry entries. A short PubMed search found no earlier study that did this; other databases were not searched.

## Methods

The plan was fixed and hashed before the extractor was run on any study abstract, and amended twice, also before any extraction. It was not registered, so the hashes have no independent time stamp.

**Software.** rct-extractor-v2 at commit 6427e00 (15 July 2026), called as `extract(abstract, specialty="auto")`. It was not changed during the study. It was written by the study's author. [OWNER TO CONFIRM] It applies several hundred text patterns and chooses a disease profile from the abstract; only the effect estimates from the abstract interface were tested.

**Records.** PubMed query `clinicaltrials.gov[si] AND random*[tiab] AND hasabstract`, entry dates 1 January 2022 to 15 December 2026, downloaded on 16 December 2026. We excluded records whose PMID, PMCID or NCT number appeared in any file or file name of the local software folder, and kept records naming one NCT number whose trial had posted results.

**Reference.** From each trial we took posted primary-outcome analyses with two groups, a two-sided 95% confidence interval and a hazard ratio, odds ratio, risk ratio, rate ratio, mean difference or risk difference. A reference value required the estimate and both limits to appear, in that order, within 160 characters in an abstract mentioning a confidence interval, each agreeing with the registry after rounding or truncation. Ratios needed two decimals and differences one decimal in each number. Reciprocal or sign-reversed forms were also accepted. A value printed in several records counted once.

**Outcomes and comparator.** The primary outcome was exact recovery of all three printed numbers. Secondary outcomes were the measure type, reversed direction, wrong limits, and values not traceable to the abstract. The comparator replaced typographic dashes and middle-dot decimal points with plain characters and then applied one regular expression for "estimate, confidence interval, two limits" (printed in the appendix). Both steps were written and hashed before the run. It assigns no measure type. The extractor does its own character replacement. The run on unaltered text was added after the results were seen, on a referee's finding.

**Analysis.** Proportions have Wilson intervals. Because abstracts can hold several values, we also resampled abstracts (2,000 draws). The paired comparison used the exact McNemar test.

**Amendments.** (1) The first window, after the date of the frozen commit, gave 26 reference values, below the planned minimum of 100, so it was extended back to 2022 and the exclusion widened. (2) A check of the reference showed that bare whole numbers could match by rounding, so all three numbers of a difference were then required to have a decimal.

## Results

The search returned 47,256 records. We excluded 2,433 found in the software folder, 2,253 without exactly one NCT number and 27 without text. 9,727 records, from 7,000 trials, had posted results; 32,816 were dropped for lack of them. These trials held 10,611 primary analyses, of which 3,917 were eligible (5,515 had another or unclear measure, 839 no two-sided 95% interval, 340 not two groups). The reference had 855 values in 628 abstracts.

**Recovery.** The extractor recovered 449/855 (52.5%); 95% CI 49.2 to 55.8. The regular expression recovered 618/855 (72.3%); 95% CI 69.2 to 75.2. Only the extractor recovered 11 values and only the regular expression 180 (exact McNemar P = 1.6e-40). No value was returned reversed, although the design gave little chance to see it, as almost all reference values were in the registry's orientation; 28/855 (3.3%) had the right estimate with wrong or missing limits, and 378/855 (44.2%) were not returned. The extractor returned nothing from 192 of 628 abstracts.

Table 1. Recovery by registry measure type.

| Measure | Reference values | Extractor | Regular expression | Correct type among recovered |
|---|---|---|---|---|
| Mean difference | 336 | 56/336 (16.7%) | 166/336 (49.4%) | 56/56 |
| Hazard ratio | 285 | 240/285 (84.2%) | 261/285 (91.6%) | 240/240 |
| Risk difference | 84 | 33/84 (39.3%) | 51/84 (60.7%) | 4/33 |
| Odds ratio | 76 | 58/76 (76.3%) | 72/76 (94.7%) | 58/58 |
| Risk ratio | 45 | 41/45 (91.1%) | 42/45 (93.3%) | 38/41 |
| Rate ratio | 29 | 21/29 (72.4%) | 26/29 (89.7%) | 20/21 |

The gap was largest for mean differences. Risk differences were seldom given the correct type. Post hoc, for ratios the extractor recovered 360/435 (82.8%) and the expression 401/435 (92.2%); for mean and risk differences 89/420 (21.2%) and 217/420 (51.7%). Either method or both recovered 629/855 (73.6%).

**Effect of character clean-up (post hoc).**

| Comparator input | Expression | Extractor | Difference, points (95% CI) |
|---|---|---|---|
| Dashes and middle dots replaced (planned) | 618/855 (72.3%) | 449/855 (52.5%) | -19.8 (-23.5 to -16.3) |
| Unaltered text | 488/855 (57.1%) | 449/855 (52.5%) | -4.6 (-9.8 to 0.4) |

On unaltered text only the extractor recovered 122 values and only the expression 161 (exact McNemar P = 0.024, which ignores clustering within abstracts; the clustered interval includes zero).

Table 2. Sensitivity analyses.

| Analysis | Values | Extractor | Regular expression | Difference, 95% CI (points) |
|---|---|---|---|---|
| Values printed in the registry's orientation only | 853 | 52.6% | 72.2% | -23.0 to -16.0 |
| Passage of at most 100 characters | 855 | 52.5% | 72.3% | -23.5 to -16.3 |
| Passage of at most 250 characters | 855 | 52.5% | 72.2% | -23.4 to -16.1 |
| First value per abstract only | 628 | 58.1% | 76.9% | -22.1 to -15.6 |

**Records after the frozen commit.** For abstracts indexed from 16 July 2026, which were indexed after the frozen code was written (an earlier online version could have been seen), there were 24 values in 16 abstracts: the extractor recovered 9 and the regular expression 9. For earlier abstracts the figures were 440 and 609 of 831. The recent subset is too small to compare the methods.

**Output volume (post hoc).** From the same abstracts the extractor returned 833 values with intervals, of which 456/833 (54.7%) were reference values; the regular expression returned 1,601, of which 619/1,601 (38.7%) were. A value outside the reference is not necessarily wrong: abstracts report secondary outcomes, subgroups and within-group intervals that were not in the reference.

**Wrong values.** 15 extractor values contained a number that is not in the abstract: each was a wrong point estimate for a mean difference, with the last decimal digit lost (for example -5.33 returned as -5.3). In 15 of them the correct value was returned as well, so a user would see two conflicting estimates.

**Human check.** Not yet done. [OWNER TO COMPLETE: 40 missed reference values and 40 extractor values, results/human_check_sheet.csv]

## Discussion

A frozen rule-based extractor recovered about half of the effect estimates that abstracts printed and the registry confirmed. A regular expression recovered considerably more only when typographic dashes had first been replaced. The extractor did add information the expression does not give, namely a measure type that was usually correct for ratios, and it produced less output to sift. It also returned wrong point estimates. Neither method recovered enough to replace a human reader.

A simple baseline is worth reporting beside a large rule set, but its text preparation must be stated, since here it mattered more than the pattern. The records indexed after the code was written were too few to settle the comparison.

**Limitations.** The reference contains only values printed in an abstract and matching a posted primary analysis, found by a rule requiring a nearby confidence interval. That rule and the comparator were written by the same author and share this assumption, which favours the comparator. The reference itself has not yet been checked by a person. Most abstracts predate the frozen commit; we can only say their identifiers were not found in the software folder, and compressed files were not searched. Trials were linked by one route, PubMed's registry identifier. Full texts and PDF tables were not tested, although the software also accepts them. The developer of the software is the author of this study. The comparator's precision for measure type cannot be assessed because it reports none.

## Declarations

**Competing interests.** The author wrote the software under test and is the editor of the journal to which this is submitted; an independent editor is required. [OWNER TO CONFIRM]

**Funding.** [OWNER TO CONFIRM]  **Ethics.** Published abstracts and public aggregate registry records only; no participant-level data.

**Data and code.** Code, plan, amendments, PMIDs, NCT numbers and reference values will be released; abstract text will not be redistributed, and files holding it (records, extractor outputs, check sheet) will be withheld. Run with Python 3.13. [OWNER TO CONFIRM: repository]

**Use of AI.** An AI model (Claude) helped design the study, write the code, run the analysis and draft this text. [OWNER TO CONFIRM wording and responsibility]

## References

1. Pradhan R, Hoaglin DC, Cornell M, Liu W, Wang V, Yu H. Automatic extraction of quantitative data from ClinicalTrials.gov to conduct meta-analyses. J Clin Epidemiol. 2019;105:92-100. doi:10.1016/j.jclinepi.2018.08.023. PMID 30257185.
2. Nye BE, Nenkova A, Marshall IJ, Wallace BC. Trialstreamer: mapping and browsing medical evidence in real-time. Proc Conf. 2020;2020:63-69. doi:10.18653/v1/2020.acl-demos.9. PMID 34136886.
3. Lu Y, Wang C, O'Connor AM. Automated approaches to extracting arm-level numerical results from published studies for meta-analysis. Campbell Syst Rev. 2026;22(4):18911803261500439. doi:10.1177/18911803261500439. PMID 43069828.
4. Georgescu C, Wren JD. Algorithmic identification of discrepancies between published ratios and their reported confidence intervals and P-values. Bioinformatics. 2018;34(10):1758-1766. doi:10.1093/bioinformatics/btx811. PMID 29309530.
5. Barnett AG, Wren JD. Examination of CIs in health and medical journals from 1976 to 2019: an observational study. BMJ Open. 2019;9(11):e032506. doi:10.1136/bmjopen-2019-032506. PMID 31753893.

## Appendix

Comparator expression (case-insensitive), where N is `-?(digits with optional decimals)`:

```
(-?(?:\d+(?:\.\d+)?|\.\d+))\s*%?\s*[;,(\[]?\s*(?:95\s*%\s*)?(?:CI|confidence interval(?:\s*[\[(]CI[\])])?)[,:=\s\[(]{0,6}(-?(?:\d+(?:\.\d+)?|\.\d+))\s*%?\s*(?:to|-|,|;)\s*(-?(?:\d+(?:\.\d+)?|\.\d+))
```

Table A1. Recovery by abstract structure and by orientation of the printed value.

| Stratum | Values | Extractor | Expression |
|---|---|---|---|
| Unstructured abstract | 64 | 33 | 47 |
| Structured abstract | 791 | 416 | 571 |
| Registry orientation | 853 | 449 | 616 |
| Sign reversed | 2 | 0 | 2 |

Recovery by rule-detected disease profile (many small groups) is in results/results.json.
