# Deviations and additions, study 93 (26 December 2026)

## Status of the plan
PROTOCOL.md is a post-hoc-disclosed plan: an exploratory first run (KILL_TEST_26dec.md) was seen before it was written (PROTOCOL_POSTHOC.md). It is not a pre-registration. The eleven files in PROTOCOL.sha256 (the plan, six code files, the test file and three data inputs), PROTOCOL_POSTHOC.sha256 (the pre-freeze disclosure, the kill-test file and the plan draft) and PROTOCOL_POSTHOC_2.sha256 (the post hoc plan) were not edited after hashing; `tests/test_paper.py` checks all hashes.

## Frozen run (what was run, in order)
1. `tests/test_all.py` (7 tests, including `code/validate_methods.R`) passed before the run; hashes were checked immediately before the run.
2. `Rscript code/sim.R 2000 200 results/cells 7` started 26 December 2026 and finished about two hours later (start and end times in `logs/frozen_run_start.txt`); 144 cell files; no errors in `logs/sim_frozen.log` beyond R package-version warnings.
3. `python -I code/analyse_sim.py results/cells results/summary.json`.
4. Post hoc, after the frozen results were seen: `python -I code/posthoc.py results/cells results/posthoc.json` (plan in PROTOCOL_POSTHOC_2.md, hashed before the script ran; the script is not under a hash), `code/figures.py`, `code/resolve_references.py`, `code/make_docx.py`, `verify_numbers.py`, `tests/test_paper.py`, the manuscript and supplement.

## Departures from the plan (analysis unchanged)
- **Calibration and data build not re-run inside the frozen run.** `code/build_data.py` was run before freezing against the local AACT archive (not redistributed); its outputs are hashed. `code/calibrate.py` was re-run before freezing and reproduced `results/calibration.json` byte for byte; it was not run again after freezing.
- **Common-event control not met by the frozen point-value rule** (PROTOCOL section 8, control 2): 3 of 28 rows (`iv05_DL` coverage 0.973; mixed model 0.985 and 0.915). Reported as not met; the Monte Carlo-aware reading is post hoc P2. The protocol's stated consequence (the paper says the harness did not reproduce the known behaviour) was applied as "not fully met", with the reading that the misses are within Monte Carlo error, not as "unreliable"; this softer wording is a judgement call by the drafter, not a rule in the plan, and is flagged here for the owner.
- **Cells with k = 20** were run as planned but are not used in any comparison (the mixed model was not run there and the comparison cells are k = 3, 6, 10). They are in `results/summary.json` only.
- **`results/validation.json`** was first written before freezing and is re-written (identical values) every time `tests/test_all.py` runs, because that test calls `code/validate_methods.R`.
- **Plan wording.** PROTOCOL section 9 lists the commands in the order validate, simulate, analyse; in practice validation ran through the test file before the simulation.
- **Novelty scripts moved.** The search scripts and outputs were moved from `code/`, `results/` and `logs/` into `novelty/`; they were not re-run after the move (their stored outputs are the record).
- **Kill-test outputs moved** to `pilot/` (not produced by the frozen code); `pilot/` also holds the first-run analysis code and the earlier formula check.

## Additions after the main results were seen (post hoc)
- P1 (failures as misses), P2 (control read with Monte Carlo error), P3 (closed-form methods only): `PROTOCOL_POSTHOC_2.md`, `code/posthoc.py`, `results/posthoc.json`.
- Figure, tables, references, manuscript, supplement, docx, verify_numbers.py and tests/test_paper.py.
- The prose reading of the control misses and the discussion of why ranking agreement depends on how failures are counted.

## Points where the plan text is wrong or unsupported (plan not edited)
- Section 8 control 2 sets a point-value rule for all seven methods including the 200-replicate mixed model, whose coverage Monte Carlo error (about 0.015) is larger than the 0.02 half-width of the target band. The rule was too strict for that method; it is reported as written.
- Section 7 treats the Kendall threshold of 0.9 as meaningful, but the split-half noise floor within the registry scenario was 0.71 at tau 0, so a value of 0.81 is inside noise.
