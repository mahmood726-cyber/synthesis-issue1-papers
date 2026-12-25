# Deviations from PROTOCOL.md and interpretations of it

PROTOCOL.md is unchanged (SHA-256 1fed131e342c6adc2a588f4bea4b35c4cf5274bc40531094623613e9d65afb64).

**AMENDMENT_1.md (16 December 2026) changes the sample and analysis of the human check, after raw flag counts were seen and before any verdict. The frozen code is unchanged; the new steps are in `code/sample_a1.py` and `code/analysis_a1.py`.**

**The checker should not open this file, `results/`, `local/` or the manuscript before finishing the human check.**

**AMENDMENT_2.md (16 December 2026, before any verdict): two colleagues of the owner, not the owner alone, each judge half of the items.**

**AMENDMENT_3.md (17 December 2026): a third person judges 30 of the flagged items; rules for joining the sheets (`code/join_sheets.py`), disagreement and agreement (`code/agreement.py`, `code/sample_a3.py`). It was written after the first two checkers had been sent their items and before any verdict had been returned.**

**Post hoc, after the raw results and a review (`code/posthoc.py`): a wider ratio list passed to R3, R5 and R6, a description of the C6 flags, and a recount of the Tier A denominator. In the paper Tier A is described as displayed values incompatible with their labels, and Tier B rates are not given as findings.**

## 1. Time stamp (addition)
The protocol says nothing is registered and the hash has no independent timestamp. After it was written, it was published in the public repository `mahmood726-cyber/synthesis-registry-consistency-protocol` (commit aaae90e, 2026-12-16T11:15:24Z; same SHA-256). The download started at 11:19:10Z and the code was frozen at 11:26:10Z, both the same day. A public repository is not a trial or study registry.

## 2. Parser fix in step 3 (before any rule was run)
Participant counts written with a zero decimal part (for example `7.0` or `53.`) are read as integers. Unreadable values over all fields fell from 2421 to 2044. Both summaries are saved (`results/parse_summary_before_parser_fix.json`, `results/parse_summary.json`). Nothing else in the reading rules was changed: values such as `- 0.34`, `p<0.001` and `NA` stay unreadable.

## 3. Interpretations fixed in code before the rules were run
1. Effect type: substring tests exactly as listed. Ratios named otherwise (for example `GMT ratio`, `Geometric LS Mean Ratio`, `Ratio`) stay "unknown".
2. R3 applies when at least one of estimate, lower and upper limit is present and all present ones are readable. It is not limited to two-sided intervals. "Scale ambiguous" removes an analysis from R6 only, the one rule that needs a null value.
3. R4 is applied to the number after any operator.
4. R5: "logistic method" means the method field contains `logistic`. Exclusion words are searched in the method and all analysis comment fields and must start at a word boundary. Analyses with ln(upper) not above ln(lower) are skipped.
5. R6: exclusion words as for R5, plus spelling variants (`noninferior`, `non inferior`, `one sided`, `1 sided`, `Mann Whitney`, `within group`). `unadjusted p` therefore does not exclude an analysis.
6. R6 sensitivity: strict p < 0.045 and p > 0.055.
7. Counts: the denominator with units "Participants"; the class denominator if the class gives one, else the measure's (baseline: else the module's). Classes with denominators only in other units are skipped.
8. C4, C5: the flow field `numSubjects` is the participant count, also when the module has a second unit.
9. C6 is applied per primary outcome. Pooled-group words are whole words; a match in any primary-outcome group title removes the record from C6. Crossover means `interventionModel` is CROSSOVER.
10. C7: the baseline total is the group titled exactly "Total" (case ignored), if there is one.
11. Controls: units are analyses, adverse-event group and event type, category and group, and flow period and group; C6 and C7 units are not analyses or groups and are not in the pool. The question put for a control is drawn from the rules it was eligible for (`random.Random("20261216-control-question")`). Because the pool is dominated by baseline counts, 14 of the 20 controls are C3 items and only 1 is an analysis. They are therefore a weak check on the reading of analyses.
12. Each sheet item asks whether a named problem is present. Verdict 3 ("rule or reading error") is the expected answer where it is not, including for controls.
13. The sheet omits the sponsor field. Free text copied from the record is not searched for sponsor names.

## 4. After the freeze
- No frozen file changed (`python code/freeze.py --check`). The rules were run once.
- `code/extra_counts.py` was added: the protocol asks for a descriptive count of zero ratios and the run code had omitted it. It also counts analyses without a parameter type and the largest number of flags in one trial.
- `code/build_docx.py`, `code/verify_numbers.py` and `code/check_references.py` were added for the manuscript.
- After the run, the AI assistant printed one sampled item for each of eight rules to look for programming errors. No code, threshold or sample was changed and no verdict was recorded. In one R2 item the estimate appears to use a comma as a decimal mark; the protocol reads commas as thousands separators, so the flag stands for the checker to judge.

## 5. Terms of use, definitions, and what is not done
- Read on 16 December 2026 from the text the official site serves for https://clinicaltrials.gov/about-site/terms-conditions: attribute the source as ClinicalTrials.gov; keep the data current; clearly display the date the data were processed; state any modifications; assert no proprietary rights. "Keep the data current" sits uneasily with a fixed snapshot: the owner should decide how to meet it before release or archiving.
- From https://clinicaltrials.gov/policy/results-definitions, same day: "Not Completed" is calculated automatically by subtracting Completed from Started. C5 is therefore zero by construction.
- The novelty search is PubMed only, as the protocol states.
- The review's post hoc observations on C6 are not analysed here.

## 6. Record of the run
Python 3.13.13. API 2.0.5, data time stamp 2026-12-15T10:00:05, unchanged during the download.

## 7. Edits after the fresh review of 22 December 2026 (23 December 2026; no verdict returned, no rule, threshold or sample changed)
- `results/results.json` was edited by hand: the `adjusted` block (89 items) is labelled superseded by the first-design sample. Numbers unchanged. The frozen `code/analysis.py` was not changed and would not write the label if re-run.
- Manuscript presentation only: C6 and C7 moved to a separate table of screening signals; tables renumbered; R5/R6 detail moved to supplement S3; pre-specification table, two dated web references and a like-for-like sentence added; abstract wording on the 61 and 71 figures changed.
- `code/build_manuscript.py`, `build_supplement.py`, `verify_numbers.py` and `test_a3.py` (none frozen) were edited for the renumbering and new checks. PROTOCOL.md and AMENDMENT_3.md are unchanged (hashes verified).

## 8. Edits after the second fresh review of 23 December 2026 (24 December 2026; no verdict returned, no rule, threshold or sample changed)
- Abstract wording only: tier labels and the word 'analyses' added in templates/manuscript.md. CHECKS item 13 aligned with the manuscript. PROTOCOL.md and AMENDMENT_3.md unchanged.

## 9. Edits after the third fresh review of 24 December 2026 (25 December 2026; no verdict returned, no rule, threshold or sample changed)
- Wording only: "run once" changed to "first run" in the Protocol paragraph and Table 1; the Limitations closing paragraph recast as plain prose. PROTOCOL.md and AMENDMENT_3.md unchanged.

## 10. Edits after the fourth fresh review of 25 December 2026 (25 December 2026; no verdict returned, no rule, threshold or sample changed)
- Wording only, in templates/manuscript.md: Limitations merged into one paragraph; "owner" changed to "authors" there. PROTOCOL.md and AMENDMENT_3.md unchanged.
