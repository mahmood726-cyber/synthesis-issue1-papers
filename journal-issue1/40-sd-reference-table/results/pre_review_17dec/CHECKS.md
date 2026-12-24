# 40 SD reference table: status

Status: **DRAFT**. The release check has not been done. The tables are provisional and must not be used or released as a planning resource. No independent review or panel. Not published, pushed or sent.

Run from this folder:
- `PYTEST_DISABLE_PLUGIN_AUTOLOAD=1 python -B -m pytest -q -p no:cacheprovider code` (12 tests)
- `python -B code/extract.py` (12 to 16 minutes), then `python -B code/summarise.py`
- `python -B code/build_paper_tables.py`, `python -B code/verify_numbers.py`, `python -B code/check_references.py`, `python -B code/build_docx.py`
- `python -B code/release_sheet.py` (refuses to overwrite an existing sheet)

## Checks
| Check | Result |
|---|---|
| PROTOCOL.md against PROTOCOL.sha256 | matches |
| AMENDMENT_2.md and AMENDMENT_3.md against their .sha256 files | match |
| Development check 1 (seed 1, AI assistant), first rules | 88 of 100 accepted; 4 of those later found wrong (crossover), so at most 84 (results/dev_check.csv) |
| Development check 2 (seed 3, AI assistant), Amendment 1 rules | 87 of 100 (results/dev_check2.csv) |
| Development check 3 (seed 5, AI assistant), Amendment 2 rules, before any further change | **95 of 100** (results/dev_check3.csv); secondary faults: follow-up 2, populations 4 |
| Holdout (seed 6, AI assistant), Amendment 3 rules, no rule changed afterwards | **99 of 100** (Wilson 95% 94.6 to 99.8; results/holdout.csv). AI-read, not independent |
| The one holdout fault, searched for in all rows | 1 row (NCT00549770, maSBP taken as DBP); left in, rules frozen |
| Frozen rules (code/rules.py, code/extract.py) | results/frozen_rules_amendment_3.sha256 |
| Release check (seed 7, owner) | NOT DONE (human_check/release_check.xlsx: 100 rows, 97 distinct trial and outcome pairs, none read before, none answered) |
| verify_numbers.py | 0 mismatches (see results/verify_numbers.json) |
| References | 9 of 9 DOIs resolved at Crossref and matched (references unchanged since) |
| Bit-identical re-run of the extraction from the raw pages | not repeated for the Amendment 3 rules (results/rerun_check.txt is for Amendment 2) |

Earlier rules and outputs: results/v0/, results/v1/, results/v2/ (Amendment 2 rules, the unused seed-4 sheet, the manuscript before Amendment 3).
Rows read while rules were tried: results/read_while_revising.csv and read_while_revising3.csv, left out of the later samples. Rows read while Amendment 1 was tried were not logged.

## Open, in order
1. Before the first answer on the release sheet: publish AMENDMENT_3.md and its hash with a time stamp (owner or coordinating session), then replace the [OWNER TO CONFIRM] sentence in manuscript.md (Methods, Protocol) and rebuild the docx. The rules are frozen; changing them after seeing release rows would void the check.
2. Owner: release check, at most 3.5 hours (instructions on the first sheet). At least 95 of 100 rows must be right.
3. After it: report the result whichever way it goes. If fewer than 95, say the table is not reliable enough, remove the range table and Tables S1 to S3 as a resource, and rewrite title, abstract and discussion.
4. Release code, sample files and tables; archive the raw pages.
5. Fuller literature search (PubMed rate limit cut some queries; only one web search; no Embase or Google Scholar).
6. Independent review and both panel reviews (gate A4, E).
7. JATS build and checkers (gate C10).

## Limits a referee may raise (LIMITATIONS_TRIAGE classes)
- Accuracy of the final rules not measured by a person: H (the release check).
- Crossover or overlapping groups within 1.1 times the baseline number are not detected, and partial baseline tables can cause correct rows to be removed: disclosed.
- Release rule does not test population, follow-up or setting: stated; the release sheet now asks them as secondary items.
- Missed outcomes (sensitivity) unmeasured: H.
- Development checks and holdout not independent: H.
- Registry population and posting errors; trials without posted results absent: X.

## Owner facts to confirm
Authors, affiliations, ORCID and corresponding author; author contributions; funding; competing interests; independent handling editor; ethics statement; repository, archive and DOI; AI model versions and author responsibility statement.
