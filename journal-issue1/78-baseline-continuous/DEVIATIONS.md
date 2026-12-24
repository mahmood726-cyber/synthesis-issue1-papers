# Deviations and additions, study 78 (updated 22 December 2026)

Stage: the main run was done on 18 December 2026 (frozen protocol and code); an independent referee review was written on 22 December; this file was rewritten the same day. Nothing has been published or sent. Evidence below is file timestamps and the protocol hash list only (the folder is not a git repository; the public-repository timestamp of 18 December 2026 12:22:12 UTC quoted in the manuscript cannot be checked from this folder).

## Protocol and frozen code
- PROTOCOL.md was last written 18 Dec 12:20:09 and PROTOCOL.sha256 at 12:21:12. On 22 Dec `sha256sum -c PROTOCOL.sha256` gave OK for all 10 listed files (PROTOCOL.md, code/common.py, analyse.py, build.py, run.py, calibrate_null.py, tests/test_all.py, pilot/design.json, pilot/pilot_results.json, pilot/null_calibration.json). PROTOCOL.md has not been changed.
- Last write times of the frozen code files are 11:40 to 12:05 on 18 Dec, before the protocol hash. The main measures file (data/measures_main.jsonl) was written at 12:27:29 and results/results.json at 12:36:05, both after the hash.

## Departures from the protocol
- None found. No frozen file differs from its listed hash, and no margin or rule was changed after the main run.
- Not shown by the folder: that the margins and rules were fixed before any pilot p-value was read (this rests on the account in PROTOCOL.md, Design history, and the manuscript); that the main sample was built only once (the timestamps are consistent with it, they do not prove it).

## Additions after the main results (post hoc; none changes a rule or margin)
- code/posthoc.py (12:38) -> results/posthoc.json (12:42): counts of gross measures below 1e-6, 1e-8, 1e-12; the sensitivity of the gross count to an overstated n; arm-size ratio split; p of 0.95 or more; body ratio over the synthetic-null ratio. Labelled post hoc in the manuscript.
- Subgroup splits and mechanism signatures in results/results.json (industry lead sponsor, rounding sensitivity, variable family, baseline N equal to started, concordance across families): reported as descriptive and unadjusted.
- code/make_human_check.py (12:41) and human_check/: a private 30-row reading sheet. It has not been run; no result of it is used.
- code/resolve_references.py (12:42), code/figures.py, code/make_docx.py, code/append_references.py.
- independent/second.js and build_second.py (12:35 to 12:40): the second implementation. Its own results were not saved in this folder on 18 Dec, so the manuscript's statement that it "agreed" had no table behind it (found by the 22 Dec review).

## Additions on 22 December 2026 (after the independent review; they report and do not change results)
- The second program was run on the extracted AACT snapshot of 17 December 2026 and its output stored (results/second_stage1.json, results/second_results.json). Comparison: code/compare_second.py -> results/second_agreement.json; manuscript Table 4 and supplement.md S1. The programs agree on the main sample and negative control and on all six verdicts; they differ on sample size (20,341 against 20,414 main measures; 521 against 561 positive-control measures; cause diagnosed later on 22 Dec, see FINDING below) and on the positive-control gross count (35 against 48). The abstract was reworded accordingly.
- code/counts_extra.py -> results/counts_extra.json: the frozen code/build.py was re-run unchanged on the main split. Result: 23,163 candidate trials, 20,975 measures, 2,479 dropped by the total-row check, 20,958 verified by it. The rebuilt measure file is byte-identical to data/measures_main.jsonl (same SHA-256), so this also reproduces stage 1.
- code/verify_numbers.py: checks abstract, text, Table 2 and Table 4 numbers against the results files (84 checks, 0 mismatches at the time of writing).
- supplement.md (S1 agreement table, S5 STROBE items), CHECKS.md, and the abstract reworded to call the result a screen until the human check is done. The abstract was also shortened to fit 350 words.
- code/posthoc3.py -> results/posthoc3.json (22 Dec, after the main results; post hoc): normality and skewness sensitivity (CV split, Welch p, gamma-sampled null, 100 draws per measure). Reported in the manuscript Results and Limitations; changes no frozen rule. Also on 22 Dec: figure alt text, numbered legends and table captions added; the second table called Table 4 was renumbered Table 5; abstract now defines the excess as (observed minus expected) / measures.
- The analysis stage (code/analyse.py, run.py) was not re-run from raw data on 22 Dec; stage 1 was, and the test suite was.

## What could not be re-run or verified
- The pilot outcome files and the public repository timestamp cannot be checked from this folder.
- The AACT snapshot is not stored in the folder (about 2.6 GB); a re-run needs the zip aact_flat_4565.zip.

## Earlier history (pilot stage, 18 December 2026, before the main run)

### Things found while building, all before the observed pilot p values were read (see PROTOCOL.md, Design history)
- AACT `number_analyzed` is degenerate in this snapshot (same few values by group position, 83% of MEAN rows differ from the group count). Replaced by group baseline n plus a total-mean consistency screen.
- A first expected-count run showed rounding-dominated measures inflate the null probability of p < 1e-4 (5.7e-4 per measure instead of 1e-4); the exclusion "(unit1 + unit2) / SE > 0.5" was added.
- build.py: an empty split (no trials) raised an error in the fixture test; guarded. Logic unchanged.

### Additions after the pilot outcome was read (none changes a rule or margin)
- build.py now sorts measures into a fixed order (two builds were not byte-identical because DuckDB group order varies; the synthetic-null seeds depend on row index). Same 5,130 pilot measures (compared as sets). The pilot, design and calibration runs were repeated after the change: observed main, positive and negative results unchanged; synthetic null 273 v 250.3 (was 272).
- code/calibrate_null.py -> pilot/null_calibration.json: six synthetic-null redraws on the pilot split (pooled body ratio 1.030, tail 0 v 3.03; the run before the sort had given 1.001 and 3 v 3.03).
- tests/test_all.py (22 tests). One test first failed because it used a rounding ratio of 2.4, far outside the study's operating range (<= 0.5); it now uses 0.5 and a 5% tolerance, and the plug-in of the observed SE in the rounding term is stated as a limit.

## FINDING (22 Dec 2026): defect in the first program's group-title rule; frozen code NOT changed
Diagnosis (results/second_diagnosis.json; scripts in code/diag_second/; method: both stage-1 programs re-run with a drop reason logged for every discordant measure): of the main-plus-positive-control measures, 20,635 are common, 340 are kept only by the first program and 227 only by the second.
- **Defect (first program).** PROTOCOL.md says a baseline group title "naming a sex, age group, race, cohort or stratum" excludes the study. The first program's word list (common.POP_GROUP_TITLE) covers sex, age words such as adults, children, elderly, race words, "cohort <digit>", stratum and subgroup, but not age bands ("Age 18 to 59 Years", "> 60 Years", "6 to < 36 Months of Age") or a bare "cohort" ("Birth Cohort"). Such arms are defined by the variable being compared and are not randomised comparisons. The second program's list was broader (and arguably too broad: it also contains "stage", "over", "under"). Effect: 155 measures (110 main, 45 positive control) kept by the first program only; they contain 1 main and 12 positive-control gross measures. This is the whole reason for the positive-control gross count of 48 against 35. Because the frozen code and the frozen results are what they are, nothing was changed; the manuscript states both numbers.
- **Effect on the headline if rerun (post hoc, frozen analysis code unchanged, trials failing the second program's rule removed):** main 20,304 measures, 70 gross against 2.05 (3.3 per 1,000, 2.4 to 4.5), moderate ratio 0.93 (0.86 to 0.99); positive control 516 measures, 36 gross against 0.05. All six verdicts unchanged. The headline does not change.
- **Definitional differences, defensible either way (not defects):** cluster and crossover regular expressions (85 measures only the first kept, 162 only the second); stratification wording (second program also read arm descriptions, different word lists; 78 and 63); tolerance of the total-row mean check (19); which of two duplicate measures is kept (5). These are text rules written from the same protocol sentence; the main gross counts agree (71 and 71) because the one gross measure that only the first kept and the one that only the second kept cancel.
- Which of the 13 first-only positive-control gross measures were not in group-title trials: 1 (stratification wording).

## Post hoc analyses added on 22 Dec 2026 (after the main results were known; labelled post hoc in the manuscript; no frozen rule or margin changed)
- code/posthoc2.py -> results/posthoc2.json: (a) rounding-stratified synthetic-null calibration with rounding of standard deviations (1,000 draws per measure); the gross excess among rounding-sensitive measures (55 observed) remains against 1.01 simulated expected; (b) cluster-robust (trial and lead sponsor name) and permutation tests of the industry against non-industry gross-rate difference (3.8 per 1,000; p 0.0002 and 0.001 clustered; 0.0004 and 0.0015 by permutation).
- results/references_reresolve_22dec.json: all 15 references re-resolved with code/resolve_references.py (PubMed) and each DOI looked up at Crossref; all identical to references_resolved.json, Crossref returned a title for all 15.
- Manuscript wording softened: body-ratio deficit (descriptive; estimand tests excess only), "replication" of the companion study (not independent), the control paragraph (the negative control gives no evidence on the tail).

## Post hoc edits of 22 Dec 2026 (round 4; referee 2 F items; no frozen rule, code or margin changed)
- code/diag_second/7_gross_overlap.py -> results/gross_overlap.json: overlap of gross measures of the two programs (70 of 71 shared). Computed by re-running the second program's stage 1 with trial identifiers (diag script 1) and the frozen first-program rows; aggregate output only.
- Abstract and Discussion now state the rounding-insensitive half (1.4 per 1,000, 0.8 to 2.4, includes the margin of 1); the industry-sponsor sentence was removed from the abstract; the pilot "replication in disjoint studies" is now called a split-sample check on the same snapshot and code; the positive-control counts (48, 36, 35) are reconciled in a note under Table 5.
