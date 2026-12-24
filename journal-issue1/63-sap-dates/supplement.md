# Supplement: protocol departures, additional tables and STROBE checklist

## S1. Departures from the protocol and readings of points it did not fix

No frozen file was changed. All entries are dated 17 December 2026.

- Separately posted protocol (found by the second program after the main results were seen). The frozen code counted combined protocol and SAP files as protocols. As the protocol describes the item, the figures are open-label 2025 of 6837 (frozen code: 5553); masked 5883 of 14475 (frozen code: 11984). The article reports the former. The other protocol figures are the same under both.
- The protocol says every SAP-containing document is read. The AI readers read covers, version and amendment histories and further passages where unclear, not every page.
- Rules added at the time of reading, before any code was recorded: a posted document that itself carries a date (cover or inner page) on or before primary completion is coded A, which is wider than the protocol wording of a stated earlier version; a dated protocol version cited by a stand-alone SAP counts for B.
- The earliest stated SAP date was recorded but is not summarised, because the readers differed for combined files. Trials, not documents, were drawn for the human check.
- None of the documents was unreadable. Disagreements between passes outside the 20 drawn trials are listed on a separate optional check sheet, and both passes are reported.
- A combined file is one flagged as both protocol and SAP; an SAP with only a consent form counts as stand-alone. A month-only start or study completion date is taken as the last day of the month.
- Added post hoc after an automated review of the draft: delay among later-dated trials; sponsor group by document form; split of code A, assigned by an AI from the readers' notes; the implied proportion without a documented SAP date; trials with results and no posted SAP.

## S2. Primary outcome by lead sponsor class (registry codes)

| Sponsor class | Open-label, n/N (%) | Masked, n/N (%) |
|---|---|---|
| FED | 61/182 (33.5) | 132/437 (30.2) |
| INDIV | 0/1 (0.0) | 2/10 (20.0) |
| INDUSTRY | 860/2034 (42.3) | 3206/6459 (49.6) |
| NETWORK | 22/119 (18.5) | 15/49 (30.6) |
| NIH | 74/217 (34.1) | 116/264 (43.9) |
| OTHER | 1090/4257 (25.6) | 1997/7222 (27.7) |
| OTHER_GOV | 8/27 (29.6) | 11/33 (33.3) |
| UNKNOWN | - | 0/1 (0.0) |

## S3. Primary outcome by year of primary completion

| Year | Open-label, n/N (%) | Masked, n/N (%) |
|---|---|---|
| 2018 | 277/821 (33.7) | 753/1997 (37.7) |
| 2019 | 287/873 (32.9) | 747/2001 (37.3) |
| 2020 | 281/862 (32.6) | 746/1795 (41.6) |
| 2021 | 227/802 (28.3) | 732/1854 (39.5) |
| 2022 | 263/917 (28.7) | 714/1947 (36.7) |
| 2023 | 295/948 (31.1) | 712/1950 (36.5) |
| 2024 | 299/973 (30.7) | 694/1821 (38.1) |
| 2025 | 186/641 (29.0) | 381/1110 (34.3) |

## S4. Primary outcome by phase (registry codes; NA not applicable, NONE not recorded)

| Phase | Open-label, n/N (%) | Masked, n/N (%) |
|---|---|---|
| EARLY_PHASE1 | 7/30 (23.3) | 35/122 (28.7) |
| NA | 954/3310 (28.8) | 1477/4796 (30.8) |
| NONE | 4/5 (80.0) | 6/38 (15.8) |
| PHASE1 | 176/436 (40.4) | 351/827 (42.4) |
| PHASE1/PHASE2 | 62/266 (23.3) | 150/479 (31.3) |
| PHASE2 | 348/1127 (30.9) | 1479/3545 (41.7) |
| PHASE2/PHASE3 | 30/98 (30.6) | 154/401 (38.4) |
| PHASE3 | 369/945 (39.0) | 1487/2986 (49.8) |
| PHASE4 | 165/620 (26.6) | 340/1281 (26.5) |

## S5. Sensitivity analyses of the primary outcome

| Analysis | Open-label, n/N (%) | Masked, n/N (%) |
|---|---|---|
| Month-only completion date as first day | 2126/6837 (31.1) | 5498/14475 (38.0) |
| Month-only completion dates excluded | 2037/6501 (31.3) | 5309/13769 (38.6) |
| Documents dated after upload excluded | 2114/6836 (30.9) | 5474/14470 (37.8) |
| 2025 completions excluded | 1929/6196 (31.1) | 5098/13365 (38.1) |

## S6. Primary outcome by sponsor group and document form, open-label (post hoc)

| Sponsor group | Stand-alone only, n/N (%) | Any combined file, n/N (%) |
|---|---|---|
| Industry | 774/1549 (50.0) | 86/485 (17.7) |
| Registry class other | 323/682 (47.4) | 767/3575 (21.5) |
| All remaining classes | 57/111 (51.4) | 108/435 (24.8) |

## S7. Instructions given to each of the two AI readers (Claude Sonnet 5.5), 17 December 2026

Each reader was given the list of 150 sampled trials with primary completion dates and registry document dates, and for each
document the PDF, its extracted text and the script's candidate lines (lines with a version keyword and a date).
Neither saw the other's codes. The second reader worked through the list from the end.

"Every SAP-containing document must be read: use the candidate lines, then the text itself wherever unclear or the lines
are thin (check the cover page, version history and amendment history of every document). Where the text is short or
garbled, render pages and look at them."

One code per trial, all its SAP documents together:

- A = a file states that an earlier version of the SAP (or of the statistical section, in a combined protocol and SAP file)
  was dated on or before the primary completion date.
- B = not A, but a file states that an earlier protocol version was so dated, without showing what it said about analysis.
- C = neither.
- U = unreadable or not retrieved.

Notes given: "Earlier version" means a version earlier than the posted one. Signature dates, visit dates, references, template
versions and ethics letters are not SAP versions. A posted document that itself carries a date on or before primary completion
states that the SAP was so dated: code it A and note "cover date precedes completion". For combined files, A needs evidence
that the statistical section existed in that earlier version; an earlier combined or protocol version with no statement about
analysis is B. A month-only date is taken as the last day of the month.

Also recorded: cover date matches the registry date (yes, no, unknown); earliest stated SAP version date; whether the file states
that the SAP was fixed before database lock, unblinding or access to outcome data (a general intention counts); the evidence
(version label, date, page; no names); and whether the reader was unsure.


## S8. STROBE checklist (cross-sectional studies)

| Item | Topic | Where |
|---|---|---|
| 1 | Title and abstract | Title; Abstract |
| 2 | Background and rationale | Background |
| 3 | Objectives | Background, third paragraph |
| 4 | Study design | Methods, Protocol and timing; title |
| 5 | Setting, dates of data collection | Methods, Data source and eligibility |
| 6 | Eligibility and selection | Methods, Data source and eligibility; Figure 1 |
| 7 | Variables | Methods, Variables and outcome |
| 8 | Data sources and measurement | Methods, Data source; Reading of documents |
| 9 | Bias | Methods, Reading of documents and Verification; Limitations |
| 10 | Study size | All eligible trials; sample of 150 for reading |
| 11 | Quantitative variables | Methods, Variables and outcome; Secondary analyses |
| 12 | Statistical methods; missing data; sensitivity analyses | Methods, Statistical methods (eligibility excludes undated documents); S5 |
| 13 | Participants | Results; Figure 1 |
| 14 | Descriptive data and missing data | Table 1; S2 to S4. No further participant characteristics were collected |
| 15 | Outcome data | Results, Primary outcome |
| 16 | Main results | Table 1; Table 2 (unadjusted; no adjusted estimates) |
| 17 | Other analyses | Results, Secondary outcomes; S2 to S5 |
| 18 | Key results | Discussion, first paragraph |
| 19 | Limitations | Discussion, Limitations |
| 20 | Interpretation | Discussion |
| 21 | Generalisability | Discussion, Limitations (only trials posting results and an SAP) |
| 22 | Funding | Declarations |
