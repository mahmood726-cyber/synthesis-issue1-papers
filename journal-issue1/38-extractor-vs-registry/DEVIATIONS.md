# Deviations from the plans, paper 38 (real deviations only; 23 December 2026)

Plans: PROTOCOL.md (hash PROTOCOL.sha256), AMENDMENT_1.md, AMENDMENT_2.md, retest/PLAN.md, retest/AMENDMENT_1.md. None of these files was edited after hashing (checked 23 Dec).

## Made before any extraction (first evaluation)
1. Amendment 1: entry-date window extended back to 1 January 2022 (the planned window gave 26 reference values, below the stop rule of 100); exclusion widened to every identifier found in the software folder; records from 16 July 2026 reported as a subset.
2. Amendment 2: for mean and risk differences each of the three printed numbers must have a decimal (bare whole numbers matched by rounding).

## During or after the first evaluation
3. The comparator on unaltered text was added after the first results were seen. Post hoc; labelled in Methods, Results and Table 7.
4. The planned human check (PROTOCOL.md section 7) has not been done. Sheet prepared, no verdicts.
5. The protocol planned Wilson intervals with a bootstrap over abstracts as sensitivity; the table rows now use the bootstrap intervals (post hoc, 23 Dec 2026), in response to the fresh review.

## Retest
6. Planned one commit for the revision; two were made (0c40869, d91b22d). Both after the plan was hashed.
7. Downloading of the 2015-2021 test records had begun (130 of 553 files) before the second commit was written, so a partial download preceded the final revision; file times cannot show that no test abstract was opened.
8. Retest amendment 1 (made before scoring): the comparator is reported on unaltered text as well as on cleaned text.
9. Scorer fault recorded before the run (dash read as a minus sign): the untraceable counts are reported with and without the correction.
10. The retest measured more than the plan's single primary outcome as post hoc analyses: measure type with every copy required, duplicate outputs, values added and dropped, recall by measure type, and the 185-trial sensitivity analysis (Tables 5-6).

## Added on 23 December 2026 (post hoc, in response to REVIEW_fresh_22dec.md)
11. Counts of eligible registry analyses without a reference value (3,062 of 3,917; 4,793 of 5,823, the latter only in post_review.json), the cluster-based intervals of Table 1 and Table A1, the four-method overlap table (Table 5), distinct-value counts by script, three references and the STARD table. All are in results/post_review.json, computed by code/post_review_analyses.py.
12. Abstract shortened and rewritten; caption format changed to bold labels for the journal converter; tables renumbered (the cleaned-text table is now Table 2).

## Added on 24 December 2026 (text edits only, in response to REVIEW_fresh_23dec_second.md; no analysis changed)
13. Risk-difference wording changed to "never ... (0 of 33 recovered)"; Table A1 now gives counts, percentages and intervals; abstract Methods wording simplified and one sentence added that no person has checked any reference value; retest excluded-denominator sentence added (4,793 of 5,823, from results/post_review.json); timing sentence now says file times (local) and commit times (UTC) have no recorded offset and no minute-level ordering is claimed; triage paragraph (class H / class X) removed from the manuscript; file name data/novelty_pubmed.txt removed from the prose; references renumbered into order of first citation (old 4,5,6,7 became 6,7,4,5); authorship sentence in Methods now points to Declarations. Script: code/apply_f_fixes_24dec.py (idempotent); pre-edit copy manuscript_pre_24dec.md.
