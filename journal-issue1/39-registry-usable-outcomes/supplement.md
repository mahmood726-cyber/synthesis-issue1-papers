# Supplement

## S1. STROBE items

| Item | Topic | Where |
|---|---|---|
| 1 | Title and abstract: design and balanced summary | Title; Abstract |
| 2 | Background and rationale | Introduction |
| 3 | Objectives | Introduction, last paragraph |
| 4 | Study design | Abstract; Methods, Protocol |
| 5 | Setting and dates | Methods, Data |
| 6 | Eligibility and selection | Methods, Data |
| 7 | Variables | Methods, Definition of usable |
| 8 | Data sources and measurement | Methods, Data; Strata, sample and human check |
| 9 | Bias | Methods (random strata sample, stratum hidden); Limitations |
| 10 | Study size | Methods, Strata, sample and human check: fixed by the 2-hour limit per checker |
| 11 | Quantitative variables and groupings | Methods, Analysis; Tables 1 to 3 |
| 12 | Statistical methods, missing data, sensitivity analyses | Methods, Analysis; supplement S2 |
| 13 | Participants (here records): numbers at each stage | Results; Figure 1 |
| 14 | Descriptive data | Tables 1 and 2 |
| 15 | Outcome data | Results (primary awaiting human check) |
| 16 | Main results with precision | Awaiting the human check |
| 17 | Other analyses | Results, Tables 1 to 3 |
| 18 | Key results | Discussion |
| 19 | Limitations | Discussion, Limitations |
| 20 | Interpretation | Discussion |
| 21 | Generalisability | Limitations |
| 22 | Funding | Declarations [OWNER TO CONFIRM] |

## S2. Deviations and interpretations

### A. Publication of the protocol (addition)
PROTOCOL.md says a hash kept with the file has no independent timestamp. The protocol and hash were then published: tag v1.0 of `github.com/mahmood726-cyber/synthesis-registry-usable-outcomes-protocol`, 16 December 2026 19:34:44 UTC, before the code was run. This is a code repository, not a study registry. The time is as given to the analyst; it was not re-read from GitHub during the analysis.

### B. Interpretations of open points, written before the rules were run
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

### C. Reading step (step 2)
49 raw files matched their recorded SHA-256 (compressed and uncompressed). No reading error was found and no code was changed. To check spellings, the parser also tallied the values of listed fields (measure type, dispersion type, units, design model, phase, sponsor class). These tallies were therefore seen before the rules were run; no usability rule had been applied.

### D. Found after the rules were run (no code of the analysis changed)
1. **The 2015 reference figure.** PROTOCOL.md section 8 calls the sum of the 2015 figures 82%. It is 2,329 of 2,823 = 82.50%. The pre-set threshold of 82% is kept as written (`score.py` is frozen). The paper states 82.5%, and if the reading would differ between 82% and 82.5% it says so. Found while drafting, after the code shares had been seen and before any human verdict.
2. `build_manuscript.py`, `build_docx.py`, `check_references.py` and `verify_numbers.py` were written after the run and are not in the frozen list.
3. Microsoft Excel is not installed where the sheets were made, so they were checked with a Python reader only, not opened in Excel.
4. **Expected precision (23 December 2026, post hoc).** PROTOCOL.md section 6 expects a half-width of about 4 to 8 percentage points. Recomputed from the protocol's own formula with the stratum shares (21.4%, 52.3%, 26.3%) and 35 judged per stratum, the largest possible half-width (q = 0.5 in every stratum) is 10.3 points, and the smallest (every stratum all usable or all not usable, q = 1/37 or 36/37) is 3.3. The protocol's expectation was therefore too narrow for the middle of the range. The formula and the threshold are unchanged; the manuscript states 10.3 and 3.3 and the protocol's 4 to 8. Computed by `build_manuscript.py` and recounted in `verify_numbers.py`.

### E. Added after the sample was drawn and before any verdict (17 December 2026)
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

## S3. SHA-256 of files before the rules were run

frozen 2026-12-16T19:43:23Z before any rule was run on the snapshot

- PROTOCOL.md: 9d836688415ec4df44008c226cd5b1bf90ef3935e318d530cb0a0868d9ee5b16
- DEVIATIONS.md: f1a7bbc9dd00bcb8f12ddfaba12f7278c6e323803d39b4f0b9a8737b098193e9
- code/common.py: cd73fb316eb6f2ffd02b1f30243a9ff31b0476b6a38411fe4c6a329a78ac8b70
- code/rules.py: ecd14cd9d66bcd86aa5acf89eed9b9917cc55351c75f05ae8470319aaaf7d3ae
- code/test_rules.py: 045719fb84dbe6e621a9912f12125f5d2ffa06850a8408d1a89a35b219020673
- code/test_pipeline.py: 172ef224dcf2d4add3cada8b0675abd8311391673d46f256d29424fdb029dee4
- code/parse_only.py: 37851b22bcec5a3274d749acb80ccae871ae8749cc6faf0357b1526d37fa392d
- code/run_rules.py: 26ebb90aee8bd6b9041e52623d220f0192425b3ac0a0ca96f0be0919a8a546dd
- code/sample.py: 7b800419c98d7b6d757f9c6d2fe8dae358c44418c346779f566db32852931559
- code/make_sheets.py: e6527e4ca60bfc73d6535b2ce034b80910c73896f6bda1237a59deb87425e93d
- code/score.py: 62b75b1acae803feac4dc7abaa3412b665721039286fe58f06e17dded3181645
- code/freeze.py: 4044f3e30e41c3db2019ca2413fa3085a355019e8d5219d9d0f36c2e8d2f7def
- results/parse_summary.json: 87205a79a762002e5bb4d91441726f7d77d84e333516bec0bed07244d04352a8

DEVIATIONS.md has had sections D and E added since its hash was taken. The hash is that of the text before section D, which is unchanged. The code hashes have no external timestamp.
