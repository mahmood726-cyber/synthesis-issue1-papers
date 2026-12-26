# Deviations and additions, study 90 (26 December 2026)

## Status of the plan
PROTOCOL.md is a post-hoc-disclosed plan: the pilot numbers (KILL_TEST_25dec.md, listed in PROTOCOL_POSTHOC.md) were seen before it was written. It is not a pre-registration and the paper says so. PROTOCOL.md, PROTOCOL_POSTHOC.md, PROTOCOL_POSTHOC_2.md, PROTOCOL_POSTHOC_3.md and the five frozen code and test files (nine files in four hash files) were not edited after hashing; `tests/test_paper.py` checks all hashes.

## Frozen run (what was run, in order)
1. `code/pull.py <year> data` for 2025 (census), then `--window edat` for 2025; `code/pull.py <year> data --sample 2000` for 2016 to 2024; `code/controls.py data 2025`; `code/analyse.py data 2025 results/results.json 2016 ... 2025`. All after the hash files were written. Pulled 26 December 2026 (file times in `results/data_manifest.json`).
2. 6 tests in `tests/test_all.py` passed before freezing and after the run.

## Departures from the plan (technical; analysis unchanged)
- **Manifest crash.** The last line of frozen `code/pull.py` has a typo (`open(..., indent=1)`), so every run ended with a TypeError after all data files had been written. The data files are complete. Because the frozen file was not edited, manifests were produced by `code/manifest.py` (post-freeze): SHA-256 and last-modified time (UTC) of every pulled file, in `results/data_manifest.json`. The plan said the pull manifest would be written by pull.py. Consequence of the crash: the shell chain for 2025 stopped, so the `--window edat` pull and `controls.py` were started by hand with the same commands.
- **2019 retry.** The first pull for 2019 failed the frozen fail-closed assertion (esummary returned 13,289 of 13,389 PMIDs; a transient server response). It was re-run unchanged and returned all 13,389.
- **Parallel pulls.** Two to three pull processes ran at once (2025 census, the loop over sample years, and a second loop for 2016 and 2017 to save time). Files are per year, so there was no collision; the first loop re-ran 2016 and 2017 as no-ops on complete files.
- **Pilot data moved.** Pilot files for 2022 had been left in `data/`. They were moved to `data/pilot_2022/` before the 2022 sample pull so that the 2022 sample is a fresh random sample, not a subset of the pilot census.
- **Duplicate DOI.** In the 2020 sample one DOI is shared by two PubMed records, so 2,001 records were joined for 2,000 DOIs (the plan's "census/sample" counts are by DOI; Table 4 counts records).
- **Wilson interval lower limits** of exactly zero were displayed as 0.0 (floating-point -0.0 clamped in the verifier and tables).
- The plan said the Crossref `sample` samples would be saved and hashed: `data/reverse_2025.json` is covered by `results/data_manifest.json`.

## Additions after the main results were seen (post hoc)
- `PROTOCOL_POSTHOC_2.md` (plan hashed before running; P1 to P3): `code/posthoc.py` -> `results/posthoc.json` (per-publisher time course for all 17 large publishers; shares; pilot comparison). The script itself is not under a hash.
- `PROTOCOL_POSTHOC_3.md` (plan hashed before running; P4): `code/posthoc3.py` -> `results/posthoc3.json` (journal-clustered bootstrap for the overall proportion, added after the first fresh review). The script itself is not under a hash.
- `code/integrity_check.py` -> `results/integrity_check.json` (data check, not a hypothesis): compares the 2022 sample pull with the pilot census pull. It was added after the Elsevier 2022 sample cell (1 of 387) was seen to differ from the pilot census (74 of 3,744). It is described in the paper as a post hoc data check.
- `code/figures.py`, `code/resolve_references.py`, `code/make_docx.py`, `code/fulltext_check.py`, `code/novelty_step0*.py`, `verify_numbers.py`, `tests/test_paper.py`, the manuscript and supplement.
- Wording and table edits to manuscript.md during drafting. The abstract was trimmed from 363 to 347 words before the checks passed.

## Points where the plan text is wrong or unsupported (plan not edited)
- Section 8 sets a Spearman threshold of 0.95 across "large publishers"; the grid S9 (grouping by name) is not a numeric specification and has no rho. It is reported as same set of 17 publishers.
- Section 9 says every month must return fewer than 9,999 records; the busiest month (January 2025) had 3,726, so this was never binding. No other statement in the plan was found wrong.

## Files moved or restored during the build
- Pilot outputs moved to `pilot/`, pilot scripts to `code/pilot/`; pilot `pull.py` and `analyse.py` had been overwritten by the frozen versions and were restored from the text displayed in the working session (reproduced as displayed; `pilot/analysis_out.txt` is unchanged). Local paths in two pilot scripts were replaced by a command-line argument.
- Pilot data JSON files moved to `data/pilot_2022/` (git-ignored).

## Pilot numbers versus the frozen run
2022: pilot census 2,796 of 18,775 (14.9%); frozen sample 295 of 1,995 (14.8%); deposit status of all 1,994 records found in both pulls identical. Elsevier 2022: pilot 74 of 3,744, sample 1 of 387 (journal clustering; see paper). 2024: pilot sample 12.8%, frozen sample 13.0%. Pilot large-publisher figures for 2022 and the frozen 2025 figures differ in the directions shown in the paper (Springer 22.5% to 13.8%; Informa 9.0% in the 2022 pilot census against 0 of 683 in 2025; Elsevier 2.0% to 0.4%).

## Hash coverage of the third post hoc analysis
`PROTOCOL_POSTHOC_3.md` (the plan for the journal-clustered bootstrap, P4) is hashed and was hashed before `code/posthoc3.py` ran. The script `code/posthoc3.py` and its output `results/posthoc3.json` are not themselves under a hash; only the plan is. The abstract was edited after the clustered interval was added; its current word count is given in CHECKS.md item 1; the reported pilot-versus-2025 comparison of zero-deposit publishers is itemised in Supplement S6.
