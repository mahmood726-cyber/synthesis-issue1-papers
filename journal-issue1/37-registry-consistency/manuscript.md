# Automated consistency checks of statistics and counts posted on ClinicalTrials.gov for randomised trials with posted results

Authors: [OWNER TO CONFIRM: names, affiliations, ORCID]

## Abstract

**Background.** Results posted on ClinicalTrials.gov are reused in research. The registry reviews submissions for inconsistencies. In PubMed searches we found no report of how often values within one posted record contradict each other.

**Methods.** We examined one snapshot (15 December 2026) of all randomised interventional studies with posted results, using 13 automated rules published before any was run. Eight strict rules (Tier A) flag values that do not fit their labels, such as a negative ratio, a p-value above 1 or a count above its total. Five screening rules (three Tier B rules and two screening signals) flag values that conflict but may have a legitimate reason. The planned primary outcome is the share of trials with a strict-rule contradiction confirmed by a person.

**Results.** Among 48,769 trials, strict rules flagged 61 (0.13%). A flag is not a confirmed error, and the count says nothing about errors the rules cannot detect. Coverage was limited: 35,090 of 107,211 primary outcomes (32.7%) had any posted statistical analysis, and 5,418 analyses whose effect type contains the word "ratio" were not recognised as ratios, against 9,396 analyses that were. A post hoc extension of the effect-type list raised the number of flagged trials to 71 (0.15%); the pre-specified figure is 61. This version reports no verdicts from the human check, so it gives no estimate of confirmed contradictions.

**Conclusions.** Strict rules flagged few records. A flag is not a confirmed error. How many contradictions the rules miss is unknown. These figures say nothing about the validity or conduct of any trial.

**Keywords:** ClinicalTrials.gov; trial registration; data accuracy; internal consistency; meta-research

## Introduction

The ClinicalTrials.gov results database holds tables of participant flow, baseline characteristics, outcome measures with statistical analyses, and adverse events [1,2]. These records are used to study research practice and to supplement publications [3]. Earlier work compared posted results with journal articles and with regulatory reviews and found discrepancies between sources [4,5], including in serious adverse events [6]. Problems in the registry's own data have also been described, for example in investigator names and roles [7]. Rule-based validation of registry metadata has found missing values, values outside the allowed sets and wrong numbers of entries [8].

Less is known about whether the values inside one results record agree with each other. Recalculation of ratios, intervals and p-values in MEDLINE abstracts has found discrepancies [9], as have checks of p-values against test statistics in journal articles [10,11]. The distribution of p-values posted on ClinicalTrials.gov has been studied [12], which is a different question from agreement among an estimate, its interval and its p-value.

The registry is not unchecked. Submissions pass automated validation and manual review, and reviewers treat inconsistencies within a record as major issues; more participants analysed than started is one published example [2]. Low rates are therefore expected for checked items. We asked: in what share of randomised trials with posted results does the record contain displayed values incompatible with their labels; how often does each kind of contradiction or implausibility occur; and how often is a flag confirmed by a person?

## Methods

### Protocol and amendments
The protocol was written on 16 December 2026 before any results field had been requested or any rule run, and published with its SHA-256 hash in a public repository before the download (`mahmood726-cyber/synthesis-registry-consistency-protocol`, commit aaae90e). It is not entered in a study registry. Code and the effect-type mapping were hashed after parsing and before the rules were run once. Three dated amendments concern only the human check and were written after the raw flag counts were known and before any verdict had been returned: Amendment 1 changed the sample and the calculation (commit 97c93c3), Amendment 2 replaced the single checker by two (commit fc800c9), and Amendment 3 added a third checker for a random subset and fixed how the sheets are joined ([OWNER TO CONFIRM: commit of Amendment 3, published before the first verdict was returned]). The supplement lists all departures. Table 1 separates what was fixed in advance from what was not.

**Table 1. What was fixed before the data and what was not.**

| Element | Status | Evidence |
|---|---|---|
| Thirteen rules, thresholds, tolerance, effect-type word lists, sampling frame, primary outcome, planned sensitivity analyses | Fixed before any results field was requested | Protocol published in a public repository, commit aaae90e |
| Parser fix for whole-number counts written with a zero decimal part | Changed after the download and before any rule was run | Supplement S1; parse summaries before and after are saved |
| Code and effect-type mapping | Frozen after parsing and before the rules were run once | File hashes in results/frozen_hashes.txt; no commit id was recorded |
| Count of zero ratios, which the protocol asks for | Script added after the freeze | Supplement S1 |
| Sample of the human check (one flag per Tier A trial, up to 8 trials per Tier B rule) and its analysis | Changed after raw flag counts were seen, before any verdict | Amendment 1, commit 97c93c3 |
| Two checkers, each judging half of the items | Changed before any verdict | Amendment 2, commit fc800c9 |
| Third checker for a random subset, and the joining rules | Added after the first two checkers had their items, before any verdict | Amendment 3, [OWNER TO CONFIRM: commit] |
| Wider ratio list for R3, R5 and R6; description of the C6 flags; recount of the Tier A denominator | Post hoc, after raw results and a review, before any verdict | Supplement S9; no commit id was recorded |
| Reading C6 and C7 as screening signals and not as rates | Post hoc | Supplement S1 |

### Data
We used the ClinicalTrials.gov API, version 2.0.5 (https://clinicaltrials.gov/api/v2), with the filters study type interventional, allocation randomised, and results posted. All records returned were included, with no exclusion by date, phase, sponsor or condition. The data time stamp was 2026-12-15T10:00:05 before and after the download on 16 December 2026. The number of unique records matched the reported total. Only current record versions were used.

### Reading values
Posted numbers are text. Signs, digits, thousands separators, decimal points and scientific notation were accepted, and for p-values a leading comparison operator. Other strings were counted as unreadable and not guessed. The registry's review criteria ask for a period as decimal mark and allow a comma only as thousands separator [15], and commas were read that way. Each reported number was given a tolerance of one unit in its last decimal place, to allow rounding or truncation; a value x with tolerance δ was treated as the range from x − δ to x + δ. Participant counts had no tolerance. The free-text effect type of each analysis was classed as ratio, difference, excluded (for example logarithmic scales or efficacy percentages) or unknown, by listed words.

### Rules
Table 2 lists the rules. R rules used posted analyses of primary outcomes; C rules used counts. Tier A rules flag displayed values that are incompatible with their labels. For example, a negative value shown under a ratio label may be a logarithm that was labelled wrongly; the record as displayed is still incompatible with its label. Tier B rules flag values that are implausible or conflict but may have a legitimate reason. Each rule applied only where every value it needed was readable. Full definitions and term lists are in the supplement. C2 and C3 used denominators in participants: that of the class where one was given, and otherwise that of the measure or, for baseline, of the module.

R5 compared an estimate with the centre of its logged interval, for hazard, odds and geometric mean ratios. R6 compared a p-value with the side of the null value on which the interval falls, for superiority comparisons with a two-sided 95% interval. Their exact conditions and exclusion lists are in the supplement (S3). C6 and C7 excluded crossover trials and records with group titles indicating pooled groups.

C6 and C7 compare tables in different parts of a record. They are reported as screening signals only, with no meaning as a prevalence (see Results).

### Human check
The sample holds one flag from every trial flagged by each Tier A rule, drawn with a fixed random seed; one flag from each of up to 8 flagged trials for each Tier B rule; and 20 eligible unflagged analyses or groups as controls. Each item is given one of four verdicts: confirmed, explained by the record, rule or reading error, or cannot decide. Two colleagues of the study owner, who are not AI systems, judge half of the items each, in a randomised order: items 1 to 57 and items 58 to 113. A third person, also not an AI system and not one of the first two, independently judges a random 30 of the 93 flagged items, drawn across both tiers and in proportion to the two halves. The checkers are colleagues of the owner and are not independent of the study; the check is not blind to the record. [OWNER TO CONFIRM: for each of the three checkers, relationship to the owner, training, authorship or acknowledgement, and competing interests] An AI assistant prepared the sheets and gives no verdict.

### Analysis
The primary estimate is the number of trials whose checked Tier A flag is confirmed by the first checker assigned to it, divided by the trials with at least one eligible Tier A check. Because every flagged trial is checked, it needs no model of rule precision and carries no sampling interval. A trial whose checked flag is not confirmed may have other flags that were not looked at, so an upper figure counting such trials is also given. If fewer than half of the flagged Tier A trials are confirmed, the automatic flags are described as not reliable without review.

Agreement between the third and the first checkers is given as the number of items with the same answer (confirmed or not), an exact (Clopper-Pearson) 95% interval [13], Cohen's kappa, and the full table of four verdicts. The third checker's verdicts do not change the primary estimate. Two sensitivity figures count a double-judged item as confirmed only if both confirm, or if either does. If agreement on double-judged Tier A items is below 80%, the verdicts are described as not reproducible and the primary figure is reported as that range.

For each Tier B rule the number of checked trials confirmed is given with an exact 95% interval [13]. Precision of the Tier B rules cannot be estimated usefully from this sample: with 4 of 8 confirmed, the interval runs from about 16% to 84%. Other planned sensitivity analyses are "cannot decide" counted as confirmed, tolerance of half a unit or none, and phase 3 with and without phase 2/3 trials. R6 thresholds of 0.045 and 0.055 are reported as raw flags. Comparisons by year, sponsor class and phase are descriptive, without tests.

Three analyses were added after a review of the results and before any verdict had been returned (post hoc). Analyses classed as unknown whose effect type contains the word "ratio" were passed to R3, R5 and R6 (R5 only for geometric, hazard or odds ratios). The C6 flags were described by three features. The Tier A denominator was recounted using only rules that raised a flag. Reporting follows STROBE where it applies to a study of records [14].

## Results

### Coverage
The snapshot held 48,769 trials with 107,211 primary outcomes. Of these outcomes, 35,090 (32.7%) had at least one posted analysis, and 20,920 trials (42.9%) had at least one. There were 66,125 analyses of primary outcomes. Of these, 19,995 gave no effect type; 25,648 were classed as differences, 9,396 as ratios, 523 as excluded and 10,563 as unknown. Of 4,179,493 values examined by the parser, 2,044 were unreadable. Every trial had at least one eligible Tier A check.

### Flags
Table 2 gives the flags per rule, and Table 3 the two screening signals, which are kept apart because they are not rates of problems. Three Tier A rules (R1, C2 and C4) and one Tier B rule (C5) raised none. C5 cannot raise a flag: the registry calculates "Not Completed" by subtracting "Completed" from "Started" (results data element definitions [16]). For R1, C2 and C4 we found no statement, in those definitions or in the review criteria, that submission checks block the pattern, and we have not established it. Their zeros are not read as findings about quality. Flags clustered within trials: R4 raised 116 flags in 16 trials, with 99 in one trial.

**Table 2. Rules, eligible units and flags raised. A: displayed values incompatible with their labels. B: implausible or conflicting. Counts are flags, not confirmed errors. C6 and C7 are in Table 3.**

| Rule | Tier | Flags when | Eligible units | Flags | Eligible trials | Trials flagged (%) |
|---|---|---|---|---|---|---|
| R1 | A | Lower limit above upper | 38,382 analyses | 0 | 12,148 | 0 (0.00) |
| R2 | A | Estimate outside interval | 38,382 analyses | 2 | 12,148 | 2 (0.02) |
| R3 | A | Negative ratio | 9,396 analyses | 47 | 4,243 | 24 (0.57) |
| R4 | A | p-value below 0 or above 1 | 50,191 analyses | 116 | 17,962 | 16 (0.09) |
| C1 | A | Affected above at risk (adverse events) | 376,019 group totals | 5 | 48,381 | 2 (<0.01) |
| C2 | A | Outcome count above number analysed | 284,417 counts | 0 | 8,849 | 0 (0.00) |
| C3 | A | Baseline count above denominator | 1,604,506 counts | 37 | 48,041 | 17 (0.04) |
| C4 | A | Completed above started | 203,920 group periods | 0 | 48,745 | 0 (0.00) |
| R5 | B | Estimate off the centre of its interval, log scale | 6,096 analyses | 45 | 2,613 | 33 (1.26) |
| R6 | B | p-value and interval on opposite sides | 13,022 analyses | 66 | 5,574 | 52 (0.93) |
| C5 | B | Completed plus not completed differs from started | 203,916 group periods | 0 | 48,744 | 0 (0.00) |

**Table 3. Screening signals (C6 and C7). These compare tables in different parts of a record, are not counted in the Tier A figures, and are not estimates of the share of trials with a problem.**

| Rule | Tier | Flags when | Eligible units | Flags | Eligible trials | Trials flagged (%) |
|---|---|---|---|---|---|---|
| C6 | B | Analysed above started (screening signal) | 89,071 outcomes | 4,273 | 42,184 | 1,831 (4.34) |
| C7 | B | Baseline total above started (screening signal) | 42,366 trials | 864 | 42,366 | 864 (2.04) |

At least one Tier A flag was raised in 61 of 48,769 trials (0.13%): 42 of 20,449 trials eligible for the analysis rules (0.21%) and 19 of 48,769 eligible for the count rules (0.04%). Under these rules, this list of effect types, this tolerance and this snapshot, no more than 61 trials can be confirmed. This limit applies to the pre-specified rules only; the post hoc extension below raises the count of flagged trials. A flag is not a confirmed contradiction.

C6 sums participants across the groups of an outcome, which counts a person more than once when groups are conditions, time points or periods. In a post hoc description, 2,151 of its 4,273 flags had analysed totals at least twice the number started, 1,763 had more outcome groups than flow groups in the first period, and 2,226 were in records with more than one flow period. The registry's review criteria accept a logical combination of flow counts, or an explanation. Many C6 flags may therefore be reading artefacts.

Zero ratios, which were counted and not flagged, appeared in 28 ratio analyses in 18 trials.

### Coverage of ratio analyses (post hoc)
Of the analyses classed as unknown, 5,418 had the word "ratio" in their effect type. Passing them to the rules added 24 R3 flags (10 further trials), 35 R5 flags and 3 R6 flags. With the added R3 trials, 71 trials (0.15%) had a Tier A flag. These added flags are not part of the human check. The word lists also match parts of words: "concentration" contains "ratio", so 12 analyses were excluded and 18 left unknown for that reason alone. Using only the Tier A rules that raised a flag, 48,766 trials were eligible instead of 48,769.

### Sensitivity analyses
Table 4 gives flagged trials under other tolerances and phases. These are flags, not checked results. R6 depended on its thresholds: it raised 66 flags at 0.01 and 0.20 and 131 at 0.045 and 0.055.

**Table 4. Trials with any Tier A flag under alternative specifications.**

| Specification | Trials with a Tier A flag (%) |
|---|---|
| Main | 61 (0.13) |
| Tolerance of half a unit | 62 (0.13) |
| No tolerance | 62 (0.13) |
| Phase 3, including phase 2/3 (12,006 trials) | 14 (0.12) |
| Phase 3 alone (10,917 trials) | 10 (0.09) |

### Descriptive comparisons
The share of trials with a Tier A flag by year results were first posted was 0.10% to 2012 (5 of 5,090), 0.06% for 2013-2016 (6 of 9,497), 0.09% for 2017-2019 (9 of 10,410) and 0.17% from 2020 (41 of 23,772). It was 0.14% for industry lead sponsors (31 of 22,646) and 0.12% for the class "other" (28 of 23,036). These counts are small and not tested. The supplement gives all classes and phases.

### Human check
The sample has 113 items: 61 Tier A flags (one in each flagged trial), 32 Tier B flags and 20 controls. Of the 93 flagged items, 30 were drawn for the third checker: 21 Tier A and 9 Tier B, 16 from the first half and 14 from the second. This version reports no verdicts.

## Discussion

Across 48,769 randomised trials with posted results, strict rules flagged 61 records. Without verdicts this is a count of flags and not an error rate.

Earlier studies of internal agreement report higher rates, but they measured different things. A like-for-like comparison is not possible, and the share of trials flagged here must not be set against their rates. In MEDLINE abstracts, discrepancies between ratios, their intervals and p-values were found in 5.6% to 7.5% of reported items, after allowing for rounding [9]. In papers in Nature and BMJ from 2001, about 11% of checked test statistics and p-values were incongruent [11], and in psychology journals half of papers using significance tests had at least one inconsistent p-value [10]. Those studies counted items and recalculated one value from others. Our strict rules test only impossibilities, such as a negative ratio or a p-value above 1, and count trials, not items. A record can pass them and still hold an estimate, interval and p-value that do not agree. A low flag rate is also what one would expect from a registry that validates and reviews submissions [2], but the study was not designed to measure the effect of that review.

For someone extracting results from the registry, the practical points are these. Check that each ratio is positive, that the estimate lies inside its interval, that the p-value lies between 0 and 1 and that counts do not exceed their totals. Do not treat an analysed total above the number started as an error before reading the group definitions and the analysis population. Most primary outcomes have no posted statistical analysis, so these checks on analyses cannot be applied to them at all.

### Limitations
No verdicts are reported here, so how many flags are correct is unknown. The rules have no measured sensitivity: they were tested on hand-written records, the 20 controls (14 baseline counts and 1 analysis among them) cannot detect missed problems in analyses, and the false-negative rate is unknown. Errors that are arithmetically consistent are invisible, so even a confirmed share is a lower bound for the kinds of error tested, not an error rate for the registry. Only one flag per trial is checked, and at most 8 trials per Tier B rule. The third checker sees only flagged items, without controls, which may incline them to confirm. The sampling and analysis of the check were changed after raw flag counts were seen. Posted analyses are optional for many outcomes, and free-text effect types lose analyses. A comma used as a decimal mark changes a value. Registry review has probably removed errors before posting. Only current record versions were examined. The novelty search used PubMed only. The protocol's public time stamp comes from a code repository, not a registry. The rules were designed and coded with AI assistance, and no independent person has reviewed the code.

Open limitations, by class. Needing a person (H): the verdicts of the human check, which decide the primary outcome and the precision of the rules; independent reading of the rule code; a second novelty search beyond PubMed; archiving of the code and the raw snapshot, and a decision on the registry's terms of use; the author, funding and competing-interest statements. Not curable by editing (X): the design cannot estimate the sensitivity of the rules, and checking flagged items estimates precision and not the prevalence of errors; the rules detect only impossible values, so the result is a lower-bound count of gross impossibilities and not a measure of registry quality; the rules, code and draft were made by an AI assistant and the check by colleagues of the owner, which limits independence and can be disclosed and partly mitigated but not removed.

## Declarations

**Data and code availability.** Source: ClinicalTrials.gov, National Library of Medicine. The data are as processed by ClinicalTrials.gov at 15 December 2026 (data time stamp) and were downloaded on 16 December 2026. Record content was not modified; values were parsed and classified as described here. Code, the effect-type mapping and aggregate results are not yet released, and the raw snapshot is not yet archived [OWNER TO CONFIRM: repository, archive and DOI]. Lists of flagged records are not released with this paper; the code regenerates them from a snapshot. The registry does not serve past snapshots through this interface, so exact reproduction needs the archived raw files. No trial or sponsor is named.

**Ethics.** The study used public, aggregate registry records with no participant-level data. [OWNER TO CONFIRM: ethics statement]

**Use of AI.** An AI assistant (Claude Sonnet 5.5, Anthropic) helped design the study, wrote the code, ran the analysis, prepared the check sheets and drafted this manuscript. AI reviews of earlier drafts prompted the amendments and the post hoc analyses. No AI gives a verdict in the human check, and no independent person has checked the code. [OWNER TO CONFIRM: authors have reviewed and take responsibility]

**Funding.** [OWNER TO CONFIRM]

**Competing interests.** [OWNER TO CONFIRM.] If submitted to the journal of which the owner is editor: the owner is the journal's editor, has no role in editorial decisions on this manuscript, and an independent editor must handle it.

## References

1. Zarin DA, Tse T, Williams RJ, Califf RM, Ide NC. The ClinicalTrials.gov results database: update and key issues. N Engl J Med. 2011;364:852-860. doi:10.1056/NEJMsa1012065
2. Zarin DA, Fain KM, Dobbins HD, Tse T, Williams RJ. 10-year update on study results submitted to ClinicalTrials.gov. N Engl J Med. 2019;381:1966-1974. doi:10.1056/NEJMsr1907644
3. Tse T, Fain KM, Zarin DA. How to avoid common problems when using ClinicalTrials.gov in research: 10 issues to consider. BMJ. 2018;361:k1452. doi:10.1136/bmj.k1452
4. Hartung DM, Zarin DA, Guise JM, McDonagh M, Paynter R, Helfand M. Reporting discrepancies between the ClinicalTrials.gov results database and peer-reviewed publications. Ann Intern Med. 2014;160:477-483. doi:10.7326/M13-0480
5. Schwartz LM, Woloshin S, Zheng E, Tse T, Zarin DA. ClinicalTrials.gov and Drugs@FDA: a comparison of results reporting for new drug approval trials. Ann Intern Med. 2016;165:421-430. doi:10.7326/M15-2658
6. Tang E, Ravaud P, Riveros C, Perrodeau E, Dechartres A. Comparison of serious adverse events posted at ClinicalTrials.gov and published in corresponding journal articles. BMC Med. 2015;13:189. doi:10.1186/s12916-015-0430-4
7. Chaturvedi N, Mehrotra B, Kumari S, Gupta S, Subramanya HS, Saberwal G. Some data quality issues at ClinicalTrials.gov. Trials. 2019;20:378. doi:10.1186/s13063-019-3408-2
8. Keuchel D, Spicher N. Automatic detection of metadata errors in a registry of clinical studies using Shapes Constraint Language (SHACL) graphs. Stud Health Technol Inform. 2021;281:372-376. doi:10.3233/SHTI210183
9. Georgescu C, Wren JD. Algorithmic identification of discrepancies between published ratios and their reported confidence intervals and P-values. Bioinformatics. 2018;34:1758-1766. doi:10.1093/bioinformatics/btx811
10. Nuijten MB, Hartgerink CHJ, van Assen MALM, Epskamp S, Wicherts JM. The prevalence of statistical reporting errors in psychology (1985-2013). Behav Res Methods. 2016;48:1205-1226. doi:10.3758/s13428-015-0664-2
11. García-Berthou E, Alcaraz C. Incongruence between test statistics and P values in medical papers. BMC Med Res Methodol. 2004;4:13. doi:10.1186/1471-2288-4-13
12. Adda J, Decker C, Ottaviani M. P-hacking in clinical trials and how incentives shape the distribution of results across phases. Proc Natl Acad Sci U S A. 2020;117:13386-13392. doi:10.1073/pnas.1919906117
13. Clopper CJ, Pearson ES. The use of confidence or fiducial limits illustrated in the case of the binomial. Biometrika. 1934;26:404-413. doi:10.1093/biomet/26.4.404
14. von Elm E, Altman DG, Egger M, Pocock SJ, Gøtzsche PC, Vandenbroucke JP. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. Lancet. 2007;370:1453-1457. doi:10.1016/S0140-6736(07)61602-X
15. ClinicalTrials.gov. Results quality control review criteria (PRS help). U.S. National Library of Medicine. https://clinicaltrials.gov/submit-studies/prs-help/results-quality-control-review-criteria. Web page, accessed 16 December 2026.
16. ClinicalTrials.gov. Results data element definitions. U.S. National Library of Medicine. https://clinicaltrials.gov/policy/results-definitions. Web page, accessed 16 December 2026.
