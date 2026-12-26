# Deviations and additions, study 92 (26 December 2026)

## Status of the plan
PROTOCOL.md is a post-hoc-disclosed plan: the kill-test numbers (KILL_TEST_26dec.md, logs/) were seen before it was written and are listed in PROTOCOL_POSTHOC.md. The frozen run uses the same raw data; it is not a replication on new data and the paper says so. PROTOCOL.md, PROTOCOL_POSTHOC.md, PROTOCOL_POSTHOC_2.md and the files listed in the three .sha256 files were not edited after hashing, with one exception recorded here (item 1 below).

## Frozen run, in order
1. PROTOCOL.md, PROTOCOL_POSTHOC.md and the frozen code were hashed on 26 December 2026. A date typo ("27 December") in PROTOCOL.md, PROTOCOL_POSTHOC.md and NOVELTY.md was found minutes after the first hashing and before any run; the files were corrected to 26 December and hashed again (the hash files in the folder are the second version). No analysis result had been produced at that point.
2. First run: `code/prepare.py` then `code/analyse.py` (logs in `logs_frozen/v1/`, results in `results/frozen_v1/`).
3. Amendment 1 (PROTOCOL_POSTHOC_2.md): a non-deterministic tie-break in frozen code was found by comparing with kill-test links. Frozen files untouched; `code/amend1.py` and `code/run_amended.py` hashed before the amended run. Amended run: `code/run_amended.py`, then `code/analyse.py` as frozen. This is the reported run.
4. `code/labelsheet.py`, `code/figures.py`, `code/manifest.py` run after the analysis.

## Departures from the plan (technical; analysis unchanged)
- **Snapshot gap**: CTIS pulled 25 to 26 December 2026, AACT snapshot 17 December 2026; same-day pulls were planned in PLAN_DRAFT.md and could not be met. Disclosed in PROTOCOL.md section 4 and in the paper.
- **PROTOCOL_POSTHOC_2.md misstates a count**: it says three route-A pairs differed between the kill test and the first run; the listing shown was cut at three. The difference was 7 pairs (kill test against first run; the kill-test link files were not kept, so this count cannot be re-derived from stored files) and 13 route-A pairs added by the amendment (10 in the union). The hashed file was not edited; corrected in the supplement S3.
- **Pull scripts not frozen**: the CTIS pull scripts (`code/killtest_scripts/`) were run in the kill test, before the plan; the frozen run did not re-pull.
- **Smoke test**: `code/prepare.py` and `code/analyse.py` were run once on a 600-trial subset before freezing (PROTOCOL_POSTHOC.md section 2). Two defects were fixed (section 4 there).
- **Human labelling**: planned as a human step; not done. A blinded sheet and instructions are in `human_check/`.
- **Not run** (named in PROTOCOL.md): embedding similarity, country or phase or enrolment features, observational pool.

## Additions after the main results were seen
- `code/figures.py`, `code/resolve_references.py`, `code/make_docx.py`, `code/manifest.py`, `verify_numbers.py`, `tests/test_paper.py`, the manuscript, supplement and record files. The legend position in Figure 1 was moved after viewing it.
- No post hoc analysis beyond the plan was added after the results were seen.

## Wording rules of PROTOCOL.md section 8, applied
(a) Primary precision at prevalence 0.5 is above 0.90 and its bootstrap lower limit above 0.85: the matcher is described as recovering known links well, not as accurate for the unlinked trials. (b) The break-even prevalence lies inside the interval of the implied prevalence: the paper says precision at the implied prevalence is at break-even with no demonstrated margin. (c) Time-split precision at 0.5 is within 0.05 of the cross-fitted figure: no loss of transportability reported. (d) Completeness varies by less than 10 percentage points across the three sensitivity analyses (61.1% to 65.8%): the headline is given as one figure, with the range stated.

## Reporting corrections after fresh review (REVIEW_fresh_26dec.md)
- The time split at the later trials' own recall-0.8 point (planned in PROTOCOL.md section 7, stored as `time_split/test_oracle`) was first omitted from the paper; it is now reported in Table 4 and the Results. No analysis was added; the figures were already in results.json.
- Wording fixed: the phase III false-positive rate is not an industry stratum; the lowest-completeness phase groups include phase III/IV.

## Reporting corrections after fresh review round 2 (REVIEW_fresh_26dec_round2.md)
- Discussion: the claim that the earlier finding on the title as best single field is "repeated" was removed. No single-field comparison was run; the text now says only that the title alone carries most of the performance (0.927, already in results.json).
- Wording only: Figure 1 alt text (largest no-link share in 2026), Methods strata wording (200 trials with a known link), and a general statement about other evaluations softened. No analysis was added and no number changed.
