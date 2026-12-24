# Protocol: do the statistics and counts posted on ClinicalTrials.gov agree with each other?

Merged study S1+S2 of SHORTLIST4.md. Fixed 16 December 2026, before any inconsistency count or rate was computed. Hash in PROTOCOL.sha256. The folder is not under version control and nothing is registered, so the hash has no independent timestamp.

## 0. What was known when this was written
- PubMed novelty check (NOVELTY.md). NLM quality-control review already targets some within-record inconsistencies, so low rates are expected for some rules.
- From the API: version 2.0.5 and data time stamp 2026-12-15T10:00:05; the field list and allowed values (metadata and enums endpoints); and the cohort count, 48,769. That count request also returned one NCT number and no results data.
- No results field of any trial was requested. No rule has been run.

## 1. Questions
1. In what share of randomised trials with posted results does the record contain values that cannot all be true?
2. How often does each kind of contradiction or implausibility occur?
3. How often is a rule's flag confirmed by a person?

This is a study of records, not of trial validity or conduct. A contradiction may be a typing, rounding or layout error.

## 2. Cohort
ClinicalTrials.gov API v2, one snapshot.

- Query: `filter.advanced=AREA[StudyType]INTERVENTIONAL AND AREA[DesignAllocation]RANDOMIZED`, `aggFilters=results:with`, `pageSize=1000`, full records, all pages.
- A census: no sampling of trials. No exclusion by date, phase, sponsor or condition.
- Save each page as gzip with its SHA-256. Record `dataTimestamp` before and after. If it changes during download, start again.
- The downloaded NCT numbers must be unique and match `totalCount`.
- Current record versions only. Version history is not used.

## 3. Reading values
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

## 4. Rules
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

## 5. Outcomes
**Primary:** the share of trials with at least one **confirmed** Tier A contradiction (R1-R4, C1-C4), among trials with at least one eligible Tier A check, adjusted for rule precision (section 8).

Always reported beside it:
- the raw share of trials with any Tier A flag;
- the same pair separately for analysis rules (R) and count rules (C), each with its own eligible denominator.

**Secondary:**
- per rule: flags, eligible units (analyses, groups, categories or trials), and trials affected;
- per rule: precision, with flags checked and confirmed;
- the share of trials with any Tier B flag, raw and adjusted;
- coverage: how many primary outcomes have any posted analysis, and how many analyses each rule could use; unreadable values and effect-type classes.

**Descriptive only, no tests:** primary outcome and raw share by year results were first posted (to 2012, 2013-2016, 2017-2019, 2020 on), lead sponsor class, and phase. No sponsor or trial is named.

## 6. Order of work
1. Write the code and test each rule on hand-written records: one that should flag, one that should not, and one at the tolerance edge.
2. Download the snapshot.
3. Run parsing only: counts of unreadable values and the list of `paramType` strings with their class. No rule is run. Parser fixes are allowed here and logged.
4. Save the SHA-256 of the code and of the mapping.
5. Run the rules once.
6. Human check, then analysis.

After step 4, only a demonstrable programming error may be fixed. Report it as a deviation with results before and after. Thresholds and exclusions do not change.

## 7. Human check (about 3 to 5 hours)
- **Sample:** for each Tier A rule, up to 10 flags; for each Tier B rule, up to 8; all flags if fewer. Plus 20 eligible, unflagged items as a check on reading the record. At most 140 items at about 2 minutes each.
- **Seed 20261216.** Within each rule, sort flags by NCT number, outcome index, analysis or measure index and group; draw with `random.Random(f"20261216-{rule}").sample`. Controls use label `control`, 20 drawn from all eligible unflagged analyses and groups. Record the Python version.
- **Order** of items shuffled with seed 20261217, controls mixed in.
- **Sheet:** the values, labels, units, method and comment texts, and a link to the record. No sponsor name. The checker is not fully blind, because the link shows the record.
- **Who:** one person, the owner. No second rater, so agreement is not measured; state this.
- **Verdicts:**
  1. Confirmed: the live record shows values that cannot all be true (Tier A), or that conflict with no explanation in the record (Tier B).
  2. Explained: the record itself gives a reason.
  3. Rule or reading error.
  4. Cannot decide.
- If the live record has changed since the snapshot, judge the saved record and note it.
- An AI may prepare the sheet but gives no verdict.

## 8. Analysis
- Precision of a rule = confirmed / checked. "Cannot decide" counts as not confirmed.
- For each flag, v = its verdict (1 or 0) if checked, otherwise the rule's precision p. A trial's probability of having a confirmed contradiction is 1 − Π(1 − v) over its flags. The adjusted share is the sum of these divided by eligible trials. This assumes flags within a trial are independent; say so.
- Interval: 2,000 draws, seed 20261218. For each rule with unchecked flags, draw p from Beta(confirmed + 0.5, not confirmed + 0.5); report the 2.5th and 97.5th percentiles. It covers uncertainty from the human sample only.
- Raw census counts carry no sampling interval. Precision per rule is shown with a Wilson 95% interval.
- **If pooled Tier A precision is below 0.5** (weighted by flag numbers), the paper reports that automatic checking is not reliable enough and gives no adjusted rate as a finding. A single rule below 0.5 is labelled unreliable and stays in the tables.
- The rules miss errors that are arithmetically consistent. The result is a lower bound on errors of the kinds tested, not an error rate for the registry.

**Sensitivity analyses, all reported:** δ of half a unit; no tolerance; R6 with thresholds p < 0.045 and p > 0.055 around 0.05; "cannot decide" counted as confirmed; phase 3 trials only.

## 9. Reporting and limits
- Report low or zero rates as they are.
- No NCT number or sponsor is named in the paper. Flag lists stay local; releasing them is the owner's decision.
- Public, aggregate registry data; no participant-level or personal data. Attribute ClinicalTrials.gov and give the access date and data time stamp. Check the terms of use before release.
- Limits to state: posted analyses are optional for many outcomes; free-text effect types lose some analyses; registry quality control has already removed some errors; one checker; PubMed-only novelty search; the hash has no independent timestamp.
- Disclose AI assistance in design and code.
