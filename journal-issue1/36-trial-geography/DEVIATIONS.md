# Deviations, clarifications and records

PROTOCOL.md is unchanged (SHA-256 matches PROTOCOL.sha256). All entries are dated 16 December 2026 and were made before any location share, DALY share or other outcome was computed, and before any human judgement.

## Records
- **R1. WHO terms (section 4, open points).** The owner states WHO has given permission for this use (16 December 2026). No written wording yet. It has not been seen or saved. Obtain it before publication; it should also settle whether the derived shares may appear in a CC BY article.
- **R2. Snapshot.** ClinicalTrials.gov API 2.0.5, dataTimestamp 2026-12-15T10:00:05, in data/snapshot with manifest.json (URLs, filter, SHA-256). The World Bank country list (income groups) was saved with it. No WHO file has been downloaded at this stage.
- **R3. Not yet done.** Country-name table, income and DALY data handling, all of section 5, and the World Bank licence check.

## Deviations and clarifications
- **D1. Years fetched.** The snapshot covers starts in 2012-2024 in one pull, because the yearly figure (section 5) needs 2016-2020. Those years are not part of P1, P2, the samples or the primary estimand.
- **D2. A listed term is not a MeSH heading.** "Retinal Vascular Occlusion" is not a MeSH 2026 descriptor name. Implemented as Retinal Artery Occlusion plus Retinal Vein Occlusion, with their descendants.
- **D3. How "is, or descends from" was implemented.** The registry gives one flat ancestor list per trial, which does not say which term each ancestor belongs to. Tree numbers from NLM MeSH 2026 (desc2026) were used instead, so each condition term is judged on its own. Registry supplementary concepts (C-numbers) take the tree numbers of the headings in supp2026. C538489 (familial hyperchylomicronaemia syndrome) is in neither file and was treated as non-qualifying (a lipid disorder). A term under both an included and an excluded branch is excluded. In 3 eligible records this gives a different answer from matching names in the registry's ancestor list; they were not edited.
- **D4. Human-check conventions** (added by the AI that built the sheets; the owner should confirm or change them before anyone judges):
  - UNSURE is counted as not YES for precision and as "should have been included" for missed trials.
  - The missed-trial stop rule uses the overall proportion of 60; per-period counts are shown.
  - The instruction sheet adds guidance to the protocol's question: risk factor only or safety measurement only (including cardiovascular safety outcome trials of non-cardiac drugs) is NO; a stated aim of preventing or treating an I00-I99 disease is YES. This includes parts of I00-I99 (for example veins, hypotension) that the MeSH list does not cover, so the check can show the list missing them.
  - Sheets use item numbers, mix the two periods and omit NCT id, sponsor, dates and location fields; the link is in a separate key file. Registry text is verbatim and may name a country.
- **D5. Location fields before the term list.** The snapshot necessarily holds location fields. The cohort script prints the qualifying terms first, then uses locations only as "at least one country: yes or no". No country was listed or counted.

- D4 confirmed by the study owner, 16 December 2026, before any check or outcome: safety trials of non-heart drugs stay counted as not cardiovascular.

## Review of the human-check design (16 December 2026, before any judgement, search result or outcome)
No sample was redrawn and no sheet, seed (20261217), question or stop threshold was changed.

- **D6. Who does the checks.** Section 6 says one person, about 2.5 hours. Now split so that each part takes about 2 hours or less: Part 1 (precision, A items) and Part 2 (missed trials, B items) by a clinician, the same one or two different ones, one whole task each; record who.
- **D7. Literature search.** Section 6 says a second reader. Now: Part 3 (Google Scholar) and Part 4 (five known papers and their citing papers) may each be done by a helper with no research experience; Part 5 (Embase) by anyone with institutional access. Helpers answer four factual questions with UNSURE allowed and flag close papers; the study owner reads every flagged paper and decides the section 7 literature stop. A search by beginners can miss papers. If Embase is not searched, record that as a deviation and change the manuscript.
- **D8. Instruction files.** Replaced by human_checks/PART1 to PART5 (old ones kept in human_checks/superseded/). Added for the clinician: a case the rules do not cover is UNSURE. Thresholds and counting rules are not shown to the people judging.
- **D9. Re-check after a revision.** If a stop rule leads to a revised cohort rule, the revised cohort is checked on newly drawn samples with seed 20261218, never on rows already judged.
- **L1. What the checks can and cannot show** (calculated from the binomial distribution, no data used).
  - Precision (50 per period; passes only with at least 43 YES in each and a gap of 5 items or fewer). Chance of passing if true precision in both periods is 95%: 0.99; 92%: 0.90; 90%: 0.76; 87%: 0.46; 85%: 0.27; 80%: 0.04. With true 95% and 85% the chance of passing is still 0.46, so a 10-point difference between periods is often not detected. A result of 43/50 has a 95% Wilson interval of 74-93%. A pass is a screen against gross failure, not proof that precision is at least 85% or equal between periods.
  - Missed trials (60; rule triggers at 13 or more). Chance of triggering if the true proportion is 15%: 0.11; 20%: 0.42; 25%: 0.77; 30%: 0.94. 12/60 has an interval of 12-32%.
  - The missed-trial proportion applies only to the excluded trials returned by the query "cardiovascular" (163 in P1, 168 in P2). It is not the share of all cardiovascular trials missed: trials the query does not return are never looked at. The 30 per period cannot show that omissions are equal in the two periods.
  - One rater per item, so no measure of agreement. The rater can tell which sheet holds included and which excluded trials.
  - The literature search cannot show that no earlier study exists.
  - The paper should state these limits.

## Entries of 23 December 2026 (made before any location share, DALY share or other outcome was computed)
No outcome has been computed. PROTOCOL.md is unchanged (SHA-256 matches).

- **D10. Enrolment-weighted sensitivity analysis (post hoc).** Not in PROTOCOL.md. Added because placements are not patients (referee point F7). Each trial's actual or estimated enrolment is split over its countries in the country set; a trial with missing enrolment gets weight 0 and is counted. Implemented in `code/outcomes.py` (mode "enrolment") and tested on synthetic fixtures only. It is labelled post hoc in the manuscript.
- **D11. Unclassified countries.** The protocol says a country without an income group takes its latest earlier group. The saved World Bank list holds only the current classification, and no non-aggregate country in it lacks an income group (checked on the saved file), so the rule cannot be applied and is not needed. If the WHO file holds a country not in the list, it is left out and listed.
- **D12. Outcome run gate.** `code/outcomes.py` refuses to run without `--checks-done` and a WHO file. This implements PROTOCOL.md section 6 (the checks gate the analysis); it is not a change to it.
- **D13. Bootstrap diagnostics.** The pipeline also reports dropped bootstrap replicates, the number of sponsors and the largest sponsor share of placements, to show interval instability. Descriptive; no decision rule is attached.
- **R4. Correction to L1.** L1 above gives 0.99 as the chance of passing the precision rule when true precision is 95% in both periods. Exact recomputation gives 0.9848, so 0.98. All other L1 figures reproduced (0.90, 0.76, 0.46, 0.27, 0.04, 0.46 for 95%/85%; 0.11, 0.42, 0.77, 0.94; intervals 73.8-93.0% and 11.8-31.8%). The manuscript uses the recomputed figures, and `code/verify_numbers.py` recomputes them.
- **R5. Third stratum.** `data/cohort/flow.json` holds a stratum named "figure_only" (starts 2016-2020, D1). It is explained in the manuscript and is not used for the primary estimand, the checks or the samples.
- **R6. Second-review text edits (24 Dec 2026).** No change to PROTOCOL.md. Methods literature-check wording now follows D7; Limitations lose their F/H/X labels (kept in CHECKS.md); Appendix B added with the PubMed queries. No numbers changed.
- **R7. Third-review text edits (25 Dec 2026).** No change to PROTOCOL.md (SHA-256 matches). Internal file names and process narration removed from the article; correction notice added to reference 1 (PMID 29944725); `code/resolve_refs.py` extended with an erratum/retraction check. No numbers changed.
