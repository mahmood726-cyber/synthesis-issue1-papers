# Supplementary material

## S1. Reading rules (frozen before the main run)
- Input is the notice body only; tables, figures and reference lists are skipped.
- Pair forms: quoted "old should read / has been corrected to / now reads new"; "should read new instead of old"; "new was incorrectly given as old"; blocks such as "previously stated: A ... the corrected sentence appears below: B".
- The two wordings must be at least half identical. A changed number is a one-to-one replacement with at most three changed words and at least one context word.
- Rejected: equal values, swapped values, years, dates, numbers with a leading zero, registry and DOI numbers, and table, figure, page and reference numbers.
- "In the abstract" means that the nearest earlier sentence naming a place names the abstract (not a graphical, video or conference abstract).
- Location in an abstract: the same numeric value within six tokens of at least two context words (one if the pair has only one), of which at least one is not a stop word. The context words are those around the number in the old wording, for both values.
- If a notice yields several locatable pairs, the first in notice order is used.

## S2. Pilot (excluded from the main run)
Set A: 300 records from the frame limited to 2015 to 2024, used to build the program. Set B: 2,000 records from all 98,235 correction-titled open-access records, used to test a wider frame and for further development. Set C: 500 records from the main frame outside sets A and B, a held-out test of the frozen number-pair rules. Set C held 394 corrections and 25 notices of the eligible type, of which the AI that wrote the program judged 22 real result changes placed in the abstract. The 3 errors were a strain number, a mutation name and a gene name. The program was not changed after set C. The three sets together list 2,800 records (300 + 500 + 2,000), but only 891 of them (300 in set A, 500 in set C and 91 in set B) lie in the main frame of 5,253; the other 1,909 were outside it. The 891 are the records removed in Table 1 (5,253 less 891 is 4,362). The field excluded_development_or_validation in results/primary.json holds 2,800, the size of the full exclusion list, not the number removed from the frame.

## S3. Departures from the protocol
D1 (17 December 2026). The first main run saved its results, then stopped while writing the check sheet (text-encoding error for the character "≥"). The unchanged files were rerun with Python's UTF-8 option; results were identical. File hashes are unchanged.

D2 (17 December 2026). Protocol section 5 required a second, independently written program to re-derive k and n. It reread the 204 articles found by the first program, so n was not re-derived, and it did not reproduce k: it classed 165 of them as old or new, 138 as old.

D3 (17 December 2026). The protocol said the novelty search would be repeated, including Google Scholar and Embase, before the paper. Neither has been searched.

Amendment 1 (17 December 2026, before any row of the check sheet was answered). An added scoring of the human check: a checked row is old only if the checker sees the value that the checker says was replaced; rejected rows (notice states neither direction, or abstract shows both or neither value) stay in the denominators, are not counted as old and are reported separately; figures are repeated without identifiers. The frozen scoring is also reported.

Post hoc analyses (added after the results were seen): result without the journal contributing most articles; result for notices dated before 2022; bound counting both-or-neither cases as not showing the old value; and, after an AI review, size of change, "[corrected]" marks, notices saying the article was corrected, and an AI reading of a random 50 articles.

The protocol planned about 220 eligible articles (range 150 to 320); 204 were obtained, above the 150 needed for a decision.

## S4. STROBE items
| Item | Topic | Where addressed or why not |
|---|---|---|
| 1 | Title and abstract | Title; structured abstract. The design is described in the Methods of the abstract. |
| 2 | Background | Introduction |
| 3 | Objectives | End of Introduction |
| 4 | Study design | Methods: Protocol |
| 5 | Setting | Methods: Records (source, years, access date) |
| 6 | Participants | Methods: Records (eligibility; unit is the corrected article) |
| 7 | Variables | Methods: Records, Reading rules, Analysis |
| 8 | Data sources and measurement | Methods: Records, Reading rules; supplement S1 |
| 9 | Bias | Methods: Records (symmetric location rule), Checks; Limitations |
| 10 | Study size | All eligible records in the frame; minimum of 150 for a decision; S3 |
| 11 | Quantitative variables | Methods: Analysis (number types, years) |
| 12 | Statistical methods | Methods: Analysis; missing abstracts and unlocated values are counted in Table 1 |
| 13 | Participants, flow | Figure 1; Table 1 |
| 14 | Descriptive data | Results: journals, years, time since notice; Tables 3 and 4 |
| 15 | Outcome data | Results: Primary outcome |
| 16 | Main results | Results, with 95% intervals; no adjustment (descriptive study) |
| 17 | Other analyses | Results; S3 |
| 18 | Key results | Discussion |
| 19 | Limitations | Discussion: Limitations |
| 20 | Interpretation | Discussion |
| 21 | Generalisability | Discussion: Limitations |
| 22 | Funding | Declarations [OWNER TO CONFIRM] |
