# Deviations and additions, study 71 (25 December 2026)

## Status of the plan
PROTOCOL.md was frozen on 17 December 2026 (PROTOCOL.sha256) after a 30-record pilot; the pilot numbers are listed in the protocol under "What was seen before freezing". Before the main run, a kill test on 25 December (KILL_TEST_25dec.md) retrieved 80 random files from the main sample with the frozen code and looked at their flags. Those 80 rows were not saved and are not in results/. The kill-test impressions (Arm A all marked in 40 of 40; Arm B about 27% unretrievable and many Arm B files not flagged retracted in PMC metadata) were seen before the main run and are disclosed in the paper. PROTOCOL.md and every file in PROTOCOL.sha256 were not edited; `sha256sum -c PROTOCOL.sha256` passes after the run.

## Departure from the frozen access rule
- The protocol says "sequential requests". The frozen `code/run.py` would have needed about 13 hours at its pace. `code/run_parallel.py` (not frozen, written 25 December) imports the frozen `run.one` unchanged and calls it from a pool of 6 worker threads, with the frozen 0.1 s pause per request and the stop-on-401/403 rule (it stops at the first refusal). Each file is still read in memory and discarded. No HTTP 401 or 403 was received. This is a departure from "sequential" only; the per-file logic, signal definitions and outputs are the frozen ones.
- An earlier sequential start of `run.py` was stopped after about 500 rows when it was found that it had been started at the same time as the parallel script; the rows from both were de-duplicated by (arm, PMID) before the parallel run resumed. Rows already written were kept (same code, same files).

## Additions not in the protocol (descriptive, post hoc in the sense that they were written after the kill test)
- `code/pubyear.py`: publication year per PMID from PubMed esummary (protocol secondary 5 says "from PubMed metadata"; the script was written after the freeze).
- `code/analyse2.py` -> results/summary2.json: year bins, the primary proportion with root-type notices removed (protocol sensitivity), Arm B split by the PMC `is_retracted` metadata flag, Arm A cross-tabulation of signal against the metadata flag, signal combinations, and an upper 95% Clopper-Pearson limit for the pilot-style sample reading (shown only for the 1% boundary; the Arm A result is a census). The Arm B split is new: it follows from the kill-test observation and is not a hypothesis test.
- `verify_numbers.py`, `tests/test_analyse2.py`, `tests/test_paper.py`, `code/resolve_references.py` (4 references, PubMed esummary, fails closed on title or author mismatch). results/human_check.csv is produced by the frozen `analyse.py`.
- Reading of the three parser disagreements (manuscript Results): one file would be unmarked under the second parser's reading (36 instead of 35 unmarked files); the category does not change.

## Not done
- The human check (results/human_check.csv, owner, about 20 minutes) is prepared, not performed. Nothing in the paper depends on it.
- Counts of "files with each signal" and the other items in secondary 1 to 4 are reported as written.

## Wording changes in the manuscript after the first fresh review (25 December 2026)
- The frozen PROTOCOL.md calls Arm B an "independent check". The manuscript now calls it a second population, not tagged retracted in PubMed, because it cannot check Arm A. PROTOCOL.md was not edited.
- Added in the text: the Retraction Watch source and download date; the 200 Arm A files with a signal but a not-true PMC flag (235 minus 35); the year pattern (2015 to 2019 higher than 2020 to 2025) and removal of the lag explanation; limitations on the eight days between list (17 December) and retrieval (25 December) and on the unverified precision of the generous signal rules; title now gives 19,170 listed and 19,146 analysed. No analysis was re-run and no result changed.
