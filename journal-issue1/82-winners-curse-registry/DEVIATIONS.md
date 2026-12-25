# Deviations and additions, study 82 (24 to 25 December 2026)

## Status of the plan
PROTOCOL.md is a post-hoc-disclosed plan: the kill-test numbers (KILL_TEST_24dec.md) were seen before it was written. It is not a pre-registration and the paper says so. PROTOCOL.md and PROTOCOL.sha256 were not edited after hashing (SHA-256 of PROTOCOL.md, code/common.py, code/build.py, code/run.py, tests/test_all.py).

## Frozen run
`build.py` then `run.py` were run once on the 17 December 2026 AACT snapshot after the hash file was written. No technical fix was needed and no frozen file changed; the five frozen files match PROTOCOL.sha256 after the run (tests/test_paper.py checks this). 12 tests in tests/test_all.py and 6 in tests/test_paper.py pass.

## Departures from the plan: none in the analysis

## Points where the plan text is wrong or unsupported (plan not edited)
- Section 10 says about 9.5% of primary analyses are ratio-scale with a 95% CI. 8,322 of 87,140 is 9.55%, which rounds to 9.6%; the kill test wrote 9.5%. The paper uses 9.6%.
- Section 10 also says posted-results trials are "about 60% of registered trials with results". That sentence is garbled and not backed by anything in this study. The paper does not use it.
- The plan did not note that the signal grid for the power calculation has step 0.05, so median power is resolved to about 0.02 and can be identical across different fits (P and the 25-point grid both give 0.288). Disclosed in the paper's limitations.
- The plan expected bootstrap intervals for S7a and S7b. The fit put 99.1% of the weight on one component, the intervals are degenerate (also with a cold-start bootstrap), and they are shown as "not reliable".
- The plan's reading rule for the known-truth simulations ("calibrated if the absolute bias of median power is at most 0.03") was applied as written: calibrated in the null, fitted and Laplace worlds, not in the two-point world.

## Additions after the main results were seen (post hoc)
- code/posthoc.py -> results/posthoc.json: cold-start bootstrap for S7a and S7b; analyses per trial; fit by number of analyses per trial (to explain why one-per-trial fits are higher).
- code/figures.py, code/resolve_references.py, code/make_docx.py, code/make_check_sample.py, verify_numbers.py, tests/test_paper.py.
- Wording and table edits to manuscript.md during drafting. Abstract trimmed from 420 to 343 words before the checks passed.

## Kill-test numbers versus the final run
S4 (kill-test replica) gave 8,322 analyses from 3,712 trials and median power 0.27 against 0.275 in the kill test (binned EM against point-wise EM; tolerance 0.01 met).

## Post hoc additions after the fresh independent review (25 December 2026)
- code/addendum.py -> results/addendum.json: second (unbinned, exact read-out) estimator and comparison with the frozen estimator; exact median-power read-out for all 21 populations of Tables 2 and 3; fit conditional on absolute z of at most 10 and at most 5; rounding perturbation (20 draws, seed 20261225) and degenerate-interval counts; one analysis per outcome and a description of trials with four or more analyses; keyword share of adjusted or stratified analyses; D1 filter arithmetic. Uses outcome_analyses fields not extracted in stage 1 (outcome_id and free-text method fields) read from the same AACT snapshot. Not part of PROTOCOL.sha256; no frozen file or result changed (hash check passes).
- verify_numbers.py extended to trace every new number; tests/test_addendum.py added.
- Manuscript changes: abstract rewritten to give model ranges and to drop the comparison with the published figures (345 words); text on the counting effect changed from "consistent with low power" to "cause not tested"; S7a/S7b power-below-80% marked not reliable; clarifying sentences (Table 4, D1 filter, cold bootstrap tolerance, 80%-design illustration); new Methods subsection "Post hoc additions after independent review"; Supplement S6.
- The frozen 0.05 signal grid is unchanged; the exact read-out differs from it by at most 0.011 in median power for any population (largest 0.0102) (Supplement S6).

## Response to the second fresh review (REVIEW_fresh_24dec_second.md; 25 December 2026)
Only F items were worked; H and X items are untouched. Wording changes only; no analysis, number or frozen file changed (hash check passes).
- F1 (m1, n5): the median-power range 0.27 to 0.38 is now described as over the counting and filtering variants and the mixture fits of the main population, with the exact-p subset (S7) and risk or rate ratios (S9c) stated to lie outside it; the sign-error range is stated as "across Table 2" (all rows), and the Results text says the two ranges use different sets.
- F2 (m2): abstract and Conclusions say "under this model", estimated, and give the phase 3 value (0.52) with the 80%-design caveat; the Discussion adds that phase 3 trials are often designed for at least 80% power.
- F3 (m3, n2): Results sentence on the two-point-world sign-error miss (0.010 against 0.020); Table 4 caption gives the full two-point and Laplace specification (from code/run.py).
- F4 (m4): internal file names and "kill test" vocabulary removed from the article (now "exploratory run"); the dated novelty-search wording changed to a reference to the search record; "independent review" changed to "review of the draft". Table 1 and Table 2 row labels renamed, and verify_numbers.py updated to match. Supplement.md still describes the order of events in process terms.
- F5 (m5): Figure 2 legend states the reference lines come from different populations, scales and definitions and that no formal comparison is made (the image itself is unchanged; legend text only).
- F6: n1 ("on the registry data"), n3 ("presumably"), n4 (exaggeration defined as a conditional expectation at the boundary), n6 (the Cochrane figure is now described as 23,551 trial-level estimates, not trials).
- Abstract: to stay within the limit after F1 and F2, the 74.5% power-below-80% sentence, the four-or-more-analyses sentence and the bootstrap interval for exaggeration were dropped from the abstract (all remain in Results). Abstract is 350 words (limit 350).
- verify_numbers.py: strings updated; 173 checks, 0 mismatches. Tests: 24 pass. docx rebuilt with code/make_docx.py. No JATS builder exists in this folder; not built.

## Response to the third fresh review (25 December 2026)
- F1: duplicated word "presumably presumably" removed.
- F2, F3: duplicated sentence (sign-error probability in the two-point world) and duplicated Table 4 caption sentence removed (checked for duplicates before editing).
- F4: abstract Conclusions sentence "Nothing is said about individual trials." dropped (Limitations still state that no claim is made about individual trials); abstract now 344 words.
- F6: search record added as Supplement S10 (copied from NOVELTY.md); Methods now says the record is in Supplement S10.
- verify_numbers.py: 0 mismatches; tests 24 pass; docx rebuilt with code/make_docx.py.
