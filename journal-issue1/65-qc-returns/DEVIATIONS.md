# Deviations: study 65

All entries dated 17 December 2026 (UTC). No frozen file was changed. The frozen code ran unchanged on 2019-01-01 to 2025-12-31
(download started 22:47:51Z, after the push of tag v1.0 at 22:47:10Z). **No technical fix was needed.**

## Departures from the protocol
None.

## Added after the results were seen (post hoc, labelled in the article)
- code/posthoc.py: intervals and rule labels for the sensitivity analyses and the two sponsor groups (frozen functions reused),
  record states by year, proportion by calendar quarter.
- code/figures.py: two figures.
- Second program read an unused registry field (date major QC comments were first posted).
- Discussion uses the pilot's 2017 and 2018 part-year values as context for the choice of end years.

- Added at independent review (post hoc): code/posthoc2.py (within-sponsor change, equal weight per sponsor, leave-one-sponsor-out),
  code/criteria_archive.py (archived copies of NLM's results review criteria), and the start- and end-year comparisons in the text.

## Wording
The article states the comparison as a rise (2025 minus 2019); the protocol states the fall. Same quantity, sign reversed.

## Error found in the frozen protocol text (not changed)
PROTOCOL.md, pilot section: says one posted record with unknown outcome and "7,709 records against 6,266". The saved pilot files show
two unknown outcomes and 7,708 records with a known outcome. The article uses the files. No study-year number is affected.


## Added at fresh review, 18 December 2026
- Manuscript text: abstract now reports the equal-sponsor-weight rise (5.4, 3.7 to 7.1; existing result in results/posthoc2.json). Pilot paragraph: NLM's non-industry figure corrected from 17.1% to 16.7% (582/3,486, Zarin 2019); the frozen PROTOCOL.md pilot table also says 17.1% and was not changed. No frozen file, rule or number from the study years changed.

## Added at fresh review, 23 December 2026
- code/posthoc3.py -> results/posthoc3.json (post hoc): 95% sponsor-bootstrap intervals for each year's proportion within industry and other lead sponsors, for Table 2. Frozen functions used unchanged; point estimates equal those already in results/results.json.
- Manuscript text only: pilot record count reconciled (7710 records, 7708 known); abstract lists 2023 and 2024 and separates post hoc estimates; "(12.4%)" added in the Discussion; conclusion labels 5.4 post hoc; web sources moved to numbered references 9 to 13.
- verify_numbers.py extended (Table 2 intervals, 12.4%, pilot counts, 2023 and 2024 in the abstract). No frozen file, rule or study-year number changed; protocol hashes match.

## Added 26 December 2026 (after results)
- Frozen fetch.py and analyse.py (protocol repository, tag v1.0) rerun unchanged on the 22 December 2026 snapshot (run 26 December): results/rerun_22dec.json. Yearly numerators and denominators identical to the 17 December run; posted records 39,542 against 39,535; bootstrap limits differ slightly (sponsor keys are renumbered on each download).
- code/posthoc_rerun_time.py -> results/posthoc_rerun_time.json (post hoc): days to a QC-met version among first submissions not meeting QC criteria.
- Manuscript: added Dobbins et al. 2017 (reference 14, cited out of numerical order until renumbering), the rerun and the time-to-pass paragraphs. manuscript.docx and the supplement were not rebuilt.
