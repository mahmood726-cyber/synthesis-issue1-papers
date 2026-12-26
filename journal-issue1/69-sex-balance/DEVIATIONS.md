# Deviations and additions, study 69 (25 December 2026)

## Status of the plan
PROTOCOL.md was written and hashed on 17 December 2026 before any result in the primary sample. It was not edited afterwards. All verified with PROTOCOL.sha256 (hashes are of LF-normalised bytes, as code/run.py checks them; code/common.py is stored with CRLF, so a raw `sha256sum -c` reports it as FAILED although the normalised bytes match; tests/test_paper.py checks the normalised form).

## Frozen run
`python code/run.py --run` was run once on 25 December 2026 against the live ClinicalTrials.gov API (version 2.0.5, data timestamp 22 December 2026). No frozen file changed and no technical fix was needed. 21 tests in tests/test_all.py pass before and after.

## Departures from the plan: none in the analysis

## Numbers seen before the frozen run
KILL_TEST_25dec.md (a read-only check by a rougher, separate implementation on the 17 December 2026 AACT snapshot, no text exclusions) gave O/E 1.64 (1.43 to 1.87) on 21,827 trials. It was seen before the run, after the plan was frozen. It did not change the plan, code or rule, and is disclosed in the paper (Supplement S2). The frozen run gave 1.51 (1.30 to 1.74).

## Points where the plan text is incomplete or out of date (plan not edited)
- The Prior work paragraph does not list PMID 42995542 (Klang 2026, e-published 6 November 2026), the closest earlier work. It is cited in the paper as reference 5 and the novelty claim is narrowed to registry-wide, sex-only, exact-null.
- The plan cites "Barnett 2023" for the F1000Research paper; PubMed records it as F1000Res 2022;11:783 (version 2 doi ends .2). The paper cites it as resolved by PubMed.
- The plan's "E = 130" for the power table; the run had E = 126.7 (power table at 130 used as the nearest).
- The plan says counts come from the live API; the preview used the AACT snapshot, so the two differ (disclosed).

## Additions after the main results were seen (post hoc)
- verify_numbers.py, tests/test_paper.py, code/resolve_references.py, references_resolved.json, kill_test_results.json, supplement.md, manuscript.md. No new analysis was run; every number in the paper is in results/results.json, pilot/*.json or kill_test_results.json.
- The paper interprets the tail pattern across thresholds (descriptive) and flags the sponsor contrast as not pre-specified.
- Reference 5 in the first draft is reference 7 in the current numbering (four references were added, see below).

## Second post hoc round (25 December 2026, after a first fresh AI review)
PROTOCOL_POSTHOC.md was written and hashed (PROTOCOL_POSTHOC.sha256) before code/posthoc_local.py, code/posthoc_audit.py and code/posthoc_multi.py produced any result. PROTOCOL.md, PROTOCOL.sha256 and all frozen files are unchanged (checked after the run by tests/test_paper.py and tests/test_posthoc.py).

Numbers seen before that plan was hashed: the review's own band count (479 against about 571 for p from 0.01 to below 0.05) and the ratio after removing the 16 most extreme trials (1.38), both derived from the frozen results; disclosed in the paper (Methods, Timing).

Added or changed after the post hoc plan was hashed (none changes the primary result):
- code/posthoc_multi.py: an addendum to plan item P2 (what the flag would be if the last usable Sex/Gender measure were used). The plan named the question but not this script.
- The second parser's eligibility rule (first measure that passes every check) was fixed when the script was written; the plan did not state it. It differs from the frozen rule in three trials; this is reported.
- Fixed during writing, before any result was used: a first draft of code/posthoc_lib.py mapped sorted p-values back to the wrong table positions; the band totals did not match the frozen results.json, which is exactly what the plan's check against the frozen totals is for. The corrected code reproduces the frozen totals (O 191, E 126.70 at p below 0.01; O 670, E 697.98 at p below 0.05), and tests/test_posthoc.py compares it with the frozen code and scipy on seven tables.
- The first version of code/prior_work_search.py used broad queries that returned unrelated trial reports and crashed on a non-ASCII title; it was replaced by four field-limited queries before any search record was written. The stored record (results/prior_work_search.json) is of the final four. The plan's novelty statement in PROTOCOL.md says PubMed, Europe PMC and web on 17 December 2026; the first manuscript said PubMed only for that date. The manuscript now follows the plan's record.
- Four references were added (Carlisle 2017, Bolland 2019, CONSORT 2010 explanation, Senn 1994), all resolved by code/resolve_references.py; references were renumbered by order of first citation.
- Manuscript text changed: abstract, Background, Methods (post hoc analyses), Table 1 note, new Table 3, new Results subsections, Discussion (Shape, What the data cannot say, Direction of bias), Limitations 3, 7, 8, 10, and Supplement S1, S5, S6. Grammar fix in Supplement S2.
- Everything in these sections is descriptive and post hoc. No analysis in the primary sample was re-run, and the pre-specified verdict (inconclusive) is unchanged.
