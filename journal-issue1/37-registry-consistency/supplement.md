# Supplement

## S1. Departures from the protocol and interpretations

The protocol file itself is unchanged.

- Added: the protocol was published in a public repository before the download (commit aaae90e).
- Amendment 1 (commit 97c93c3), after raw flag counts were seen and before any human verdict: one flag checked in every flagged Tier A trial; up to 8 trials per Tier B rule; no precision model, Beta interval or Wilson interval; no combined Tier B adjusted share; reliability judged on the confirmed share of flagged Tier A trials.
- Reason for Amendment 1: the sample as first specified drew flags and not trials, all 10 of its R4 items came from one record, and its interval could exclude its own point estimate. No verdict had been entered on it.
- Amendment 2 (commit fc800c9), before any verdict: two colleagues of the owner, instead of the owner alone, each judge half of the items (items 1 to 57 and items 58 to 113).
- Amendment 3, written after the first two checkers had been sent their items and before any verdict had been returned: a third person judges 30 of the 93 flagged items (21 Tier A, 9 Tier B; 16 and 14 from the two halves); rules for joining the sheets, for disagreement and for reporting agreement.
- Wording: the protocol calls Tier A values that cannot all be true. The paper calls them displayed values incompatible with their labels, because a value may be mislabelled. The rules and the checkers' standard are unchanged.
- Reporting: rule-firing rates of Tier B are no longer given as findings, and C6 and C7 are described as screening signals. The protocol lists the Tier B share as a secondary outcome.
- Parser fix before any rule was run: counts with a zero decimal part are read as integers (unreadable values 2,421 before, 2,044 after).
- Effect types were classed by the listed substrings only; other names of ratios stay unknown.
- R3 applies when every present value among estimate and limits is readable. R4 reads the number after any operator.
- Counts use denominators in participants. C6 is applied per primary outcome.
- Controls were drawn from analyses and group-level counts; 14 of 20 are baseline counts and 1 is an analysis.
- Added after the freeze: a script for the zero-ratio count that the protocol asks for. No rule or threshold changed.
- Added after review, post hoc: a wider ratio list, a description of the C6 flags and a recount of the Tier A denominator (S9). No frozen rule, threshold or exclusion changed.
- After the run, AI assistants examined some flagged records and flag patterns; no rule, threshold or exclusion was changed.
- C5 cannot raise a flag, because the registry calculates Not Completed from Started and Completed.

## S2. Reading values and rules, as fixed in the protocol

The following is copied from PROTOCOL.md, sections 3 and 4.

<!-- protocol start -->
### 3. Reading values
Posted numbers are text.
- Accept an optional sign, digits, thousands commas, a decimal point and scientific notation. For p-values also a leading `<`, `<=`, `=`, `>`, `>=`. Anything else is "unreadable": counted per field, never guessed.
- **Tolerance δ for a reported number: one unit of its last reported decimal place** (0.75 gives 0.01; 1.2 gives 0.1; 12 gives 1). This allows rounding or truncation. A value x stands for the range [x − δ, x + δ].
- Participant counts are integers and have no tolerance.

**Effect type**, from the free-text `analyses.paramType`, case ignored:
- **Excluded from type-dependent rules:** contains `log`, `ln `, `reduction`, `efficacy`, `1 -`, or names both a ratio and a difference.
- **Ratio:** contains `hazard ratio`, `odds ratio`, `risk ratio`, `relative risk`, `rate ratio`, `geometric mean ratio`, `ratio of geometric`, `GMR`, or is `HR`, `OR`, `RR`.
- **Difference:** contains `difference` and not `ratio`.
- **Unknown:** everything else.
- A "ratio" whose estimate and both limits all exceed 10 may be a percentage; it is "scale ambiguous" and leaves the rules that need a null value.

The full mapping of observed `paramType` strings to these classes is saved before any rule is run.

### 4. Rules
Tier A: the displayed values cannot all be true. Tier B: they are implausible or conflict, but a legitimate reason is possible. A rule applies only where every value it needs is readable.

### Posted analyses of primary outcomes
| ID | Tier | Flag when | Applies to |
|---|---|---|---|
| R1 Limits reversed | A | lower − δ > upper + δ | both limits present, two-sided |
| R2 Estimate outside interval | A | estimate + δ < lower − δ, or estimate − δ > upper + δ | two-sided, estimate and both limits |
| R3 Negative ratio | A | estimate, lower or upper is below 0 by more than its δ | ratio type |
| R4 Impossible p-value | A | p below 0, or above 1 by more than δ | any readable p |
| R5 Log-scale asymmetry | B | the gap between the ranges of ln(estimate) and of the midpoint (ln lower + ln upper)/2 exceeds 10% of (ln upper − ln lower)/2 | two-sided; estimate and limits above 0 after subtracting δ; hazard ratio; or odds ratio with a logistic method; or geometric mean ratio |
| R6 p-value and interval on opposite sides | B | (a) p is at most 0.01 and the null lies inside [lower + δ, upper − δ]; or (b) p is at least 0.20 and the null lies outside [lower − δ, upper + δ] | see below |

- R5 also excludes analyses whose method or comments mention exact, bootstrap, profile, score, Miettinen, Farrington, Newcombe, Bayes, credible or Firth.
- R6 needs: ratio (null 1) or difference (null 0); two-sided 95% interval; exactly two groups; `nonInferiorityType` superiority or superiority-or-other (legacy included) and `testedNonInferiority` not true. It excludes analyses whose method or comments mention one-sided, 1-sided, non-inferiority, equivalence, adjusted p, Bonferroni, Holm, Hochberg, interaction, trend, within-group, Wilcoxon, Mann-Whitney, van Elteren or sign test.
- For R6, `<x` means p is at most x and `>x` means p is at least x. A bound that does not settle the threshold is not eligible.

### Counts
| ID | Tier | Flag when | Applies to |
|---|---|---|---|
| C1 Affected exceeds at risk | A | deaths, serious or other: number affected > number at risk in a group | adverse-event groups |
| C2 Outcome count exceeds analysed | A | a category count > the group's denominator (class denominator if given, else measure denominator) | primary outcomes, `COUNT_OF_PARTICIPANTS`, units Participants |
| C3 Baseline count exceeds denominator | A | same test | baseline measures, `COUNT_OF_PARTICIPANTS`, units Participants |
| C4 Completed exceeds started | A | COMPLETED > STARTED for the same group and period | participant flow, participant units |
| C5 Flow does not add up | B | COMPLETED + NOT COMPLETED ≠ STARTED for the same group and period | all three present |
| C6 Analysed exceeds started | B | summed primary-outcome participants > summed STARTED in the first period | see below |
| C7 Baseline exceeds started | B | baseline total > summed STARTED in the first period | see below |

- C6 and C7 need participant units. They exclude crossover designs and records whose group titles in the compared module contain total, all, overall, combined or pooled. For C7 use the group titled "Total" alone as the baseline total; if there is none, sum the groups. That "Total" group does not trigger the exclusion.
- Not tested, because differences are usually legitimate: actual enrolment against started; safety denominators against flow; reasons for withdrawal against not completed; percentages.
- Zero ratios are counted descriptively and not flagged.
<!-- protocol end -->

## S3. Term lists as implemented

- Effect type excluded, substring of the lower-cased text: `log`, `ln`, `reduction`, `efficacy`, `1 -` (the `ln` term is followed by a space); or a ratio together with `difference`.
- Ratio: `hazard ratio`, `odds ratio`, `risk ratio`, `relative risk`, `rate ratio`, `geometric mean ratio`, `ratio of geometric`, `gmr`, or the whole text is `hr`, `or` or `rr`. Difference: `difference` without `ratio`.
- Fields searched for exclusion words: `statisticalMethod`, `statisticalComment`, `pValueComment`, `estimateComment`, `nonInferiorityComment`, `ciLowerLimitComment`, `ciUpperLimitComment`.
- R5 exclusion words, matched at the start of a word: `exact`, `bootstrap`, `profile`, `score`, `miettinen`, `farrington`, `newcombe`, `bayes`, `credible`, `firth`.
- R6 exclusion patterns, matched at the start of a word (`[- ]?` allows a hyphen, a space or neither): `one[- ]?sided`, `1[- ]?sided`, `non[- ]?inferior`, `equivalence`, `adjusted p`, `bonferroni`, `holm`, `hochberg`, `interaction`, `trend`, `within[- ]group`, `wilcoxon`, `mann[- ]whitney`, `van[- ]elteren`, `sign test`.
- R5 conditions: hazard ratios, odds ratios from logistic methods and geometric mean ratios, with estimate and limits above zero after subtracting the tolerance. R5 flags a gap between the range of ln(estimate) and the range of the midpoint of the logged limits that is more than 10% of the half-width of the logged interval. Analyses whose method or comments indicate exact, profile, bootstrap, score-based, Bayesian or Firth methods are excluded.
- R6 conditions: a ratio or difference with a two-sided 95% interval, two groups and a superiority hypothesis. R6 flags p of at most 0.01 with the null value inside the interval, or p of at least 0.20 with the null value outside it. Analyses whose method or comments indicate one-sided, non-inferiority, equivalence, multiplicity-adjusted, interaction, trend, within-group or rank-based testing are excluded.
- R6 hypothesis types: `SUPERIORITY`, `SUPERIORITY_OR_OTHER`, `SUPERIORITY_OR_OTHER_LEGACY`.
- Pooled-group words for C6 and C7, whole words: `total`, `all`, `overall`, `combined`, `pooled`.

## S4. Unreadable values, by field

| Field | Values present | Unreadable |
|---|---|---|
| adverseEvents.deathsNumAffected | 91,197 | 0 |
| adverseEvents.deathsNumAtRisk | 91,197 | 0 |
| adverseEvents.otherNumAffected | 143,083 | 0 |
| adverseEvents.otherNumAtRisk | 142,395 | 0 |
| adverseEvents.seriousNumAffected | 143,083 | 0 |
| adverseEvents.seriousNumAtRisk | 142,427 | 0 |
| analysis.ciLowerLimit | 41,291 | 8 |
| analysis.ciPctValue | 44,902 | 0 |
| analysis.ciUpperLimit | 41,325 | 5 |
| analysis.pValue | 50,198 | 7 |
| analysis.paramValue | 46,113 | 2 |
| baseline.categoryValue | 1,605,670 | 1,164 |
| baseline.classDenom | 131,325 | 0 |
| baseline.denom | 174,446 | 67 |
| baseline.measureDenom | 3,162 | 125 |
| flow.numSubjects | 612,074 | 318 |
| outcome.categoryValue | 284,633 | 216 |
| outcome.classDenom | 88,580 | 0 |
| outcome.denom | 302,392 | 132 |

## S5. Unadjusted share of trials with a Tier A flag, by year results first posted

| Year results first posted | Trials eligible | Trials flagged | % |
|---|---|---|---|
| 2013-2016 | 9,497 | 6 | 0.06 |
| 2017-2019 | 10,410 | 9 | 0.09 |
| 2020 on | 23,772 | 41 | 0.17 |
| to 2012 | 5,090 | 5 | 0.10 |

## S6. Unadjusted share of trials with a Tier A flag, by lead sponsor class

| Lead sponsor class | Trials eligible | Trials flagged | % |
|---|---|---|---|
| FED | 1,341 | 1 | 0.07 |
| INDIV | 60 | 1 | 1.67 |
| INDUSTRY | 22,646 | 31 | 0.14 |
| NETWORK | 433 | 0 | 0.00 |
| NIH | 1,085 | 0 | 0.00 |
| OTHER | 23,036 | 28 | 0.12 |
| OTHER_GOV | 152 | 0 | 0.00 |
| UNKNOWN | 16 | 0 | 0.00 |

## S7. Unadjusted share of trials with a Tier A flag, by phase

| Phase | Trials eligible | Trials flagged | % |
|---|---|---|---|
| EARLY_PHASE1 | 242 | 1 | 0.41 |
| NA | 15,306 | 23 | 0.15 |
| PHASE1 | 2,976 | 3 | 0.10 |
| PHASE1/PHASE2 | 1,558 | 1 | 0.06 |
| PHASE2 | 10,884 | 8 | 0.07 |
| PHASE2/PHASE3 | 1,089 | 4 | 0.37 |
| PHASE3 | 10,917 | 10 | 0.09 |
| PHASE4 | 5,748 | 11 | 0.19 |
| not given | 49 | 0 | 0.00 |

## S8. Flags under tolerance and threshold variants

Flags are rule firings and not confirmed errors. Tier B counts have no meaning as a prevalence.

| Rule | Main | Half unit | No tolerance | R6 at 0.045/0.055 |
|---|---|---|---|---|
| R1 | 0 | 0 | 0 | 0 |
| R2 | 2 | 2 | 2 | 2 |
| R3 | 47 | 48 | 48 | 47 |
| R4 | 116 | 116 | 116 | 116 |
| R5 | 45 | 46 | 109 | 45 |
| R6 | 66 | 68 | 68 | 131 |
| C1 | 5 | 5 | 5 | 5 |
| C2 | 0 | 0 | 0 | 0 |
| C3 | 37 | 37 | 37 | 37 |
| C4 | 0 | 0 | 0 | 0 |
| C5 | 0 | 0 | 0 | 0 |
| C6 | 4,273 | 4,273 | 4,273 | 4,273 |
| C7 | 864 | 864 | 864 | 864 |

## S9. Post hoc analyses (added after review, before any verdict had been returned)

| Measure | Count |
|---|---|
| Analyses classed unknown with the word ratio in the effect type | 5,418 |
| R3 on the wider list: eligible analyses | 5,418 |
| R3 on the wider list: flags | 24 |
| R3 on the wider list: trials not flagged by R3 before | 10 |
| R5 on the wider list: eligible analyses | 3,212 |
| R5 on the wider list: flags | 35 |
| R5 on the wider list: trials not flagged by R5 before | 6 |
| R6 on the wider list: eligible analyses | 424 |
| R6 on the wider list: flags | 3 |
| R6 on the wider list: trials not flagged by R6 before | 2 |
| Trials with a Tier A flag, with the wider list | 71 |
| Analyses excluded only because a longer word contains ratio | 12 |
| Analyses left unknown that contain ratio only inside a longer word | 18 |
| C6 flags | 4,273 |
| C6 flags with analysed total at least twice the number started | 2,151 |
| C6 flags with more outcome groups than first-period flow groups | 1,763 |
| C6 flags in records with more than one flow period | 2,226 |
| Trials eligible for a Tier A rule that raised a flag | 48,766 |

For the wider list, names containing geometric, GMT, GMC, gMean or GLSM were treated as geometric mean ratios, names containing hazard or odds as hazard or odds ratios, and all others as ratios to which R5 does not apply.

## S10. Human-check sample

| Rule | Trials flagged | Items to check |
|---|---|---|
| R1 | 0 | 0 |
| R2 | 2 | 2 |
| R3 | 24 | 24 |
| R4 | 16 | 16 |
| R5 | 33 | 8 |
| R6 | 52 | 8 |
| C1 | 2 | 2 |
| C2 | 0 | 0 |
| C3 | 17 | 17 |
| C4 | 0 | 0 |
| C5 | 0 | 0 |
| C6 | 1,831 | 8 |
| C7 | 864 | 8 |

## S11. STROBE items (cross-sectional checklist)

| Item | Status | Where or why |
|---|---|---|
| 1a Design in title or abstract | Partly | Abstract names one snapshot of registry records; the title does not use the word cross-sectional |
| 1b Informative, balanced abstract | Met | Abstract |
| 2 Background and rationale | Met | Introduction |
| 3 Objectives | Met | Introduction, last paragraph |
| 4 Study design | Met | Methods: Protocol and amendments |
| 5 Setting and dates | Met | Methods: Data |
| 6a Eligibility and selection | Met | Methods: Data; all eligible records |
| 6b Matching | Not applicable | No matched design |
| 7 Variables | Met | Methods: Reading values, Rules; S2, S3 |
| 8 Data sources and measurement | Met | Methods: Data, Reading values |
| 9 Bias | Met | Methods: Human check; Limitations |
| 10 Study size | Met | All records in the snapshot; human sample sizes in Methods: Human check |
| 11 Quantitative variables | Met | Methods: Reading values; S2 |
| 12a Statistical methods | Met | Methods: Analysis |
| 12b Subgroups and interactions | Met | Methods: Analysis; descriptive, no tests |
| 12c Missing data | Met | Methods: Reading values (unreadable values not guessed); S4 |
| 12d Sampling strategy | Met | Methods: Human check |
| 12e Sensitivity analyses | Met | Methods: Analysis |
| 13a Numbers at each stage | Met | Results: Coverage; Table 2 |
| 13b Reasons for non-participation | Not applicable | No record was excluded; rule eligibility is in Table 2 |
| 13c Flow diagram | Not met | No diagram; the numbers are in text and Table 2 |
| 14a Characteristics of units | Partly | Year, sponsor class and phase in S5 to S7 |
| 14b Missing data per variable | Met | S4 |
| 14c Follow-up time | Not applicable | Cross-sectional |
| 15 Outcome data | Met | Results: Flags; Table 2 |
| 16a Main estimates and precision | Not met | No verdicts in this version; flags only |
| 16b Category boundaries | Met | Table 2 and S2 |
| 16c Absolute risk | Not applicable | No relative risks estimated |
| 17 Other analyses | Met | Table 4; S8, S9 |
| 18 Key results | Partly | Discussion |
| 19 Limitations | Met | Limitations |
| 20 Interpretation | Met | Discussion |
| 21 Generalisability | Met | Discussion and Limitations: randomised trials, current records, rules tested |
| 22 Funding | Not met | Declarations: owner to confirm |
