# Deviations and additions, study 48 (24 and 25 December 2026)

## Nature of the plan
Draft 1 (PROTOCOL.md, 18 December) was never frozen or hashed and is left unedited. The plan actually used is PROTOCOL_POSTHOC.md, hashed (PROTOCOL_POSTHOC.sha256) before the full run, and written after the preliminary kill test (KILL_TEST_24dec.md) had shown an approximate rate. The study is exploratory; the plan says so. No public timestamp exists.

## Run history
1. extract.py run (counts only), then plan written, then hashes in results/frozen_hashes.txt (plan, Draft 1, kill-test note, common.py, analyse.py, extract.py, tests).
2. analyse.py run once with parser 1.0: 8,125 flagged of 137,711 (results/results_frozen_run_v1_0.json).
3. Seeded reading sample drawn from run 1 flags; 90 records read by the drafting AI.

## D1. Technical fix to the parser (after the full run and after reading)
Parser 1.0 read lists of three-digit numbers ("96,120,144,168 hours", "60,180 days") as one number with thousands separators. Upper bounds up to 4e24 days appeared for 7 flagged studies; 8 flags in all were spurious. Fix (parser 1.1): thousands-separated numbers allow at most two groups and may not follow a digit or comma. Tests added (test_comma_lists_are_not_thousands). analyse.py and extract.py unchanged. Whole analysis rerun: 8,117 flagged of 137,711 (5.89%). Hashes after the fix: results/frozen_hashes_v1_1.txt. The 1.0 file is archived (code/archive/common_v1_0.py) and a test checks its hash. The fix was motivated by reading flagged records, so it is not independent of results; it is an implementation error and removes only spurious flags.

## Additions after the main results were seen (all post hoc)
- code/sample_reading.py, code/posthoc.py, results/ai_reading_labels.json, results/posthoc.json: provisional reading and open-ended-wording count. The marker list was written from the reading.
- code/figures.py, build_manuscript.py, build_supplement.py, make_docx.py, resolve_references.py, verify_numbers.py, tests/test_package.py.
- Owner sheet (human_check/, private): 446 items because some strata held fewer than 38 studies.

## Points where plan and implementation differ
- Draft 1 band "over 3" and "over 12" overlap; implemented non-overlapping bands.
- Sensitivity 7.6 (results-posted time frames): identical to design_outcomes text for every study with results in this snapshot; reported as uninformative.
- Sensitivity 7.5 uses calculated_values.actual_duration, which runs to the completion date, not primary completion.
- 7.10 (editing history) not done.
- Human validation (Draft 1 section 6) not done; replaced by a labelled AI-provisional reading.
- The positive control is synthetic and tests the code only; the permutation reference is a natural reference, not a significance test.

## Corrections to earlier notes
- SEARCH.md (18 December) attributes the BMC Med 2015 registered-versus-published outcomes review to Dwan; the PubMed record names Jones CW as first author. SEARCH.md was not edited; the manuscript cites the PubMed record.

## Round 2 additions (25 December 2026, after the AI review; all post hoc)
- code/posthoc_age.py, tests/test_age_phrases.py, results/posthoc_age.json: age-phrase sensitivity (post hoc parser 1.2). code/common.py (parser 1.1, primary) and the other frozen files are unchanged; hashes still match.
- verify_numbers.py strengthened (no longer accepts a number merely because it equals some stored value); QUALITY_GATE.md added.
- Table 3 gained phase rows and display labels; the synthetic controls moved from Results to Supplement S8; references renumbered in order of first appearance; Table 1 wording corrected ("used unchanged" was inaccurate: the Draft 1 departures are listed in S1).
- Phase coding artefact: the analysis read the registry phase value NA as missing (pandas default), so the stratum labelled "not applicable or not recorded" mixes the two. Disclosed, not re-run, because analyse.py is frozen.

## Round 3 additions (25 December 2026, after the second AI review; all post hoc)
Wording and bookkeeping only: "independent review" changed to "AI review"; masking sentence in Results rewritten with the four rates; one speculative clause cut from the Discussion; Table 4 footnote added; stale counts and dates corrected in CHECKS.md, QUALITY_GATE.md and DEVIATIONS.md. verify_numbers.py gained one check for the footnote. No result, parser or protocol file changed.

## Round 4 additions (25 December 2026, after the third AI review; all post hoc)
Wording only: internal file names replaced by neutral descriptions and a repository placeholder; "independent review" in the age-phrase paragraph changed to "AI review" (a Round 3 miss); Discussion claims on registry self-consistency, date staleness (reference 5 now limited to recruitment status) and late registration reworded; Table 3 legend owner placeholder removed (retrieval of AACT definitions moved to H3). No result, parser or protocol file changed.
