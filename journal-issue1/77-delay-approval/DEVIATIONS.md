# Deviations from the frozen protocol (study 77)

Protocol frozen 2026-12-18T09:38:42Z, tag v1.0, commit 3ea00b3. PROTOCOL.md and the five files in PROTOCOL.sha256 are unchanged (sha256sum -c: all OK, 23 Dec 2026).
The frozen analysis was run once, unchanged. The six departures below are the full list; they are also in supplement S1.

| No. | Departure | Effect on the main result |
|---|---|---|
| D1 | Strata, sponsor top-10 split, ambiguous-dropped and flag-not-required sensitivities computed by a separate script after the main run (frozen link.py unchanged); analysis by record year labelled post hoc | None |
| D2 | The checker's sheet is derived from the frozen sheet by a script that removes pipeline labels and shuffles rows (seed 7701) | None |
| D3 | Scoring rules for the human check fixed in code before any answer existed | None (check not done) |
| D4 | Defect in frozen make_check_sheet.py (stray quotation mark in empty cells) left unchanged | None |
| D5 | Checker asked about a new use or first approval; pipeline counts any efficacy supplement | Possible disagreement on linked rows |
| D6 | Second implementation, record-year analysis and (added 23 Dec 2026) the cross-tabulation of ambiguous trials between implementations (Table 2), all post hoc | None on the main result |

Not deviations, but changes made on 23 Dec 2026 after a fresh review (no frozen file touched): manuscript wording and figure alt text; exact quotation of 42 CFR 11.44 from a fetched eCFR page (results/ecfr_42cfr11.44_20261220.txt); verify_numbers.py gained an --offline mode (see CHECKS.md).
