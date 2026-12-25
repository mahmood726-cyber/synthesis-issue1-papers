# Deviations from PROTOCOL.md and interpretations of it

PROTOCOL.md is unchanged (SHA-256 9d836688415ec4df44008c226cd5b1bf90ef3935e318d530cb0a0868d9ee5b16).

**Checkers: do not open this file, `results/`, `local/` or the manuscript before you have finished.**

## A. Publication of the protocol (addition)
PROTOCOL.md says a hash kept with the file has no independent timestamp. The protocol and hash were then published: tag v1.0 of `github.com/mahmood726-cyber/synthesis-registry-usable-outcomes-protocol`, 16 December 2026 19:34:44 UTC, before the code was run. This is a code repository, not a study registry. The time is as given to the analyst; it was not re-read from GitHub during the analysis.

## B. Interpretations of open points, written before the rules were run
1. Route B: the two groups must be usable in the **same** row (class and category). "Each have, in at least one row" could be read as allowing different rows; a comparison needs one.
2. Units analysed: route B is off when `typeUnitsAnalyzed` or `denomUnitsSelected` is present and is not "Participants".
3. Denominator: when a class gives its own denominators they are used; a class giving only other units gives no route B.
4. Denominator at least 1 for binary values, and at least 2 for means, including geometric and log means.
5. "Not both arms 0" is applied to means and least-squares means only, where the protocol places it. Spread of 0 or more is required for geometric and log means.
6. Geometric means: a readable lower limit of 0 or less rules the value out, whatever the dispersion type.
7. A "listed confidence interval" is a measure dispersion type of exactly 80%, 90%, 95%, 97.5% or 99% "Confidence Interval". Standard error includes `STANDARD_ERROR_OF_MEAN`.
8. The units "participants" and "patients" are matched after lower-casing and trimming.
9. Route A: the pooled-title exclusion applies to route A as to route B. A group id with no title in the outcome is not treated as pooled. Confidence levels 50 and 99.9 are included.
10. Comparator identified: true when at least one usable pair has both titles matching two different arm labels, each label unique, with exactly one of the two arms a comparator type.
11. Sensitivity analyses: "one row only" and "no least-squares means" (which drops both least-squares types) restrict route B. "Medians allowed" needs both limits and at least 2 participants. "Exact p-value allowed" means a plain or "=" p-value between 0 and 1, and for a ratio an estimate above 0. "Unknown types allowed" accepts them with a confidence interval or a standard error.
12. Sampling: of the 35 drawn in a stratum, the first 5 are shared, the next 15 go to checker 1 and the last 15 to checker 2. The checker whose verdict counts for a shared trial is set by `random.Random("39-shared-verdict")`. Each sheet's order is a shuffle by `random.Random("39-order-1")` or `("39-order-2")`.
13. A shared trial that the preset checker did not reach is not judged; the other verdict is not substituted.
14. Each sheet must be answered in order without gaps, so that an unfinished sheet stays a random sample. `score.py` refuses gaps.
15. The 2 hours include reading the instructions and the practice. Fewer than 60 trials may therefore be reached.
16. The sheet also shows the time frame, the analysis comments, the unit analysed and the trial number with its link. It does not show the outcome description or the sponsor.
17. Weighted sensitivity is the weighted usable share in A and B divided by the primary estimate; weighted predictive value is the same quantity divided by the population share of A and B.

## C. Reading step (step 2)
49 raw files matched their recorded SHA-256 (compressed and uncompressed). No reading error was found and no code was changed. To check spellings, the parser also tallied the values of listed fields (measure type, dispersion type, units, design model, phase, sponsor class). These tallies were therefore seen before the rules were run; no usability rule had been applied.

## D. Found after the rules were run (no code of the analysis changed)
1. **The 2015 reference figure.** PROTOCOL.md section 8 calls the sum of the 2015 figures 82%. It is 2,329 of 2,823 = 82.50%. The pre-set threshold of 82% is kept as written (`score.py` is frozen). The paper states 82.5%, and if the reading would differ between 82% and 82.5% it says so. Found while drafting, after the code shares had been seen and before any human verdict.
2. `build_manuscript.py`, `build_docx.py`, `check_references.py` and `verify_numbers.py` were written after the run and are not in the frozen list.
3. Microsoft Excel is not installed where the sheets were made, so they were checked with a Python reader only, not opened in Excel.
4. **Expected precision (23 December 2026, post hoc).** PROTOCOL.md section 6 expects a half-width of about 4 to 8 percentage points. Recomputed from the protocol's own formula with the stratum shares (21.4%, 52.3%, 26.3%) and 35 judged per stratum, the largest possible half-width (q = 0.5 in every stratum) is 10.3 points, and the smallest (every stratum all usable or all not usable, q = 1/37 or 36/37) is 3.3. The protocol's expectation was therefore too narrow for the middle of the range. The formula and the threshold are unchanged; the manuscript states 10.3 and 3.3 and the protocol's 4 to 8. Computed by `build_manuscript.py` and recounted in `verify_numbers.py`.

## E. Added after the sample was drawn and before any verdict (17 December 2026)
No sheet, sample or frozen code file was changed. The points below follow an independent AI review of 17 December 2026. The reviewer, and the AI assistant that wrote this wording, had seen the code's strata and the sampled records when the wording was written; neither gives a verdict.

Changes to the checkers' instructions (`human_check/INSTRUCTIONS.md` and `.docx`):
1. **Same row.** The instructions now say what B1 and the code require: both groups have values in the same row. The earlier wording, "each have, in at least one row", could be read otherwise. The number analysed is the row's own if given, otherwise the overall one (B3).
2. **Both spreads zero.** For means and least-squares means, a row in which both groups have a standard deviation or standard error of 0 does not count. This is in PROTOCOL.md section 4 and in the code, and was missing from the instructions.
3. **Pooled columns.** A column whose title contains Total, Overall, Combined or Pooled, or begins with "All", is not a group (PROTOCOL.md section 4, B9). This was missing from the instructions. The rule goes by the title, so it can also exclude a column a reader might accept as an arm (for example a pooled placebo arm).
4. **Percentages in "Number" outcomes.** The checkers may use the unit of measure or the outcome title to see that a number is a percentage or proportion of participants. PROTOCOL.md section 3 asks for such a percentage without saying where it must be stated. This is wider than the code, which reads only the unit and only in set wordings (section 4). It can therefore make checkers disagree with the code on trials the code put in stratum N.
5. **Analysis types.** A type counts only if it names a difference or a ratio (PROTOCOL.md section 3, "states a type"). "LS mean", "Cox proportional hazard", "slope" or "vaccine efficacy" alone do not, and the checkers do not infer the type from the method, comments or numbers.

Other points:
6. **Publication time.** Section A says the time was not re-read from GitHub. It has now been re-read: tag v1.0 points to commit 90d95323811c95ee5d4a3f320f4de0adc63fb623, dated 2026-12-16T19:34:44Z. The code hashes and the time they were recorded have no external timestamp.
7. **The 82% reading.** The pre-set wording is kept. The paper adds that the 2015 figure and ours measure different things, so neither closeness nor distance between them can be read as similarity or difference in the registry.
8. **Added after the run, post hoc:** `code/posthoc_checks.py` counts (a) the strata that would change if "ratio" were matched only as a whole word, since the frozen rule also matches it inside words such as "concentration", and (b) the reporting status of first primary outcomes. The frozen rule is unchanged.
9. `build_jats.py` was added, and `build_manuscript.py` and `verify_numbers.py` were extended for the text that follows the human check, before any verdict.

## F. Layout and bookkeeping only (25 December 2026, layout)
After the third fresh review: the Limitations section was split into headed paragraphs with no change of content, and `verify_numbers.py` now prints its abstract word-counting rule. No rule, threshold, sample, sheet or frozen file was changed. No verdict has been seen.
