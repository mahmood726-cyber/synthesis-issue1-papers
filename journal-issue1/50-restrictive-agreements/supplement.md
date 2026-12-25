# Supplement: departures, additional results, search log and reporting checklists

## A. What was fixed when, departures and post hoc additions

- 18 December 2026: Draft 1 of the plan (PROTOCOL.md). No hash; no data tabulated. Left unchanged.
- 24 December 2026: a read-only preliminary check on the 17 December 2026 snapshot (cohort sizes, crude proportions with a linked results reference by arm and sponsor class, a rough within-sponsor estimate, prevalence by posting year). The main run reproduced its cohort counts exactly (36,943 records; 22,457 and 14,486 by arm; 2,565 and 2,161 linked; 4,564 lead sponsors, 727 with both kinds of record; 2,934 minority-arm records). Its rough within-sponsor estimate (-1.9 points, interval -5.3 to 1.3, 500 replicates; its script is not in this folder) is close to the main run's, which used 2,000 replicates and a fixed resampling rule. The match is a consistency check on one author's pipeline on the same data, not an independent validation. Before the plan was written we had therefore seen the cohort sizes, the crude proportions with a linked results reference by arm and sponsor class, a rough within-sponsor estimate and the prevalence by posting year; the choice of a within-sponsor primary estimate followed from seeing that the crude contrast is confounded by sponsor class.
- 24 December 2026, 23:58 UTC (local file time, results/freeze_time_utc.txt): PROTOCOL_POSTHOC_V2.md, code/common.py, code/analyse.py, code/run.py and tests/test_all.py were hashed (PROTOCOL_POSTHOC_V2.sha256), then the main run was made once. The hash has not been deposited with a third party.
- Main run: `python code/run.py --zip PATH`; 13 tests passed before the run (synthetic data only).

Departure from the frozen code. S12 (conditional logistic regression) failed with a software recursion error on the largest sponsors; the failure is recorded in results/results.json. Post hoc (code/posthoc.py), a logistic regression with sponsor indicator variables on the sponsors in which the outcome varied replaced it: odds ratio 0.70 (95% interval 0.60 to 0.81; 340 sponsors, 20,626 records; model-based interval, not cluster-robust). No other frozen analysis changed.

Not done. Draft 1 of the plan (18 December 2026) also named inverse-probability weighting, matching, an E-value, a publication-window analysis, bias correction, a text-rule exposure and a blinded PubMed validation; none was done (DEVIATIONS.md). The manuscript therefore does not claim that every planned analysis was reported.

Post hoc additions after the fresh review of 25 December 2026 (code/posthoc2.py, results/posthoc2.json; no frozen file changed): (1) the difference between the sponsor-stratified estimates for industry and non-industry sponsors, with the same sponsor-cluster bootstrap (seed 50, 2,000 replicates; two-sided p is the doubled smaller tail of the bootstrap distribution): 7.3 points (95% interval 0.1 to 12.5; p = 0.047); (2) the primary estimate with sponsor names normalised (lower case, punctuation removed, and the words inc, incorporated, llc, ltd, limited, corp, corporation, co, company, gmbh, ag, sa, plc, lp, bv, nv, kk, pty, the and and dropped): -1.9 (-5.2 to 1.3), 721 sponsors with both kinds of record among 4,549 sponsors (exact names: 4,564 sponsors), 25,160 records contributing; (3) the sponsor-indicator logistic model with sponsor-cluster-robust standard errors: odds ratio 0.70 (95% interval 0.47 to 1.04; 340 sponsors, 20,626 records). These were added because the review found the primary estimate pools classes of opposite sign, the model-based logistic interval ignores sponsor clustering, and exact-name matching may split one sponsor into several. They are exploratory.

Monte Carlo variation of the bootstrap and permutation results (code/posthoc3.py, results/posthoc3.json; post hoc, 25 December 2026, after the second fresh review; no frozen file changed). Re-running the frozen code from the raw snapshot reproduced every count and every point estimate but not the bootstrap limits or the permutation summary. The sponsor list that the bootstrap resamples, and the order of records within a sponsor that the permutation shuffles, come from the row order of a database query, which is not fixed, so the same seed can draw different sponsors. The frozen files were not edited and the results reported in the main text are those of the frozen run (results/results.json). To measure the variation, code/posthoc3.py sorts the records by sponsor key and registry identifier and repeats the primary estimate, the crude estimate and the permutation check with seeds 50 to 59 (2,000 bootstrap replicates and 1,000 permutations each). Over the ten seeds the lower limit of the primary interval ranged from -5.3 to -4.9 and the upper limit from 1.1 to 1.3; the crude lower limit from -7.1 to -6.8 and the crude upper limit from 0.6 to 1.1; the permutation p from 0.003 to 0.009. All point estimates were identical (-1.9). Intervals quoted to one decimal in the main text can therefore differ by up to about 0.5 points on a re-run; no conclusion changes. The sorted order makes a run with a given seed repeatable in principle, but the repeatability of the sorted run was not itself tested by a second run.

| Seed | Primary estimate | Primary interval | Crude interval | Permutation 95% range | Permutation p |
|---|---|---|---|---|---|
| 50 | -1.9 | -4.9 to 1.2 | -6.9 to 1.1 | -1.3 to 1.3 | 0.004 |
| 51 | -1.9 | -5.2 to 1.1 | -7.0 to 0.7 | -1.2 to 1.3 | 0.008 |
| 52 | -1.9 | -5.1 to 1.2 | -7.1 to 0.6 | -1.3 to 1.3 | 0.005 |
| 53 | -1.9 | -5.3 to 1.3 | -6.9 to 0.8 | -1.4 to 1.3 | 0.004 |
| 54 | -1.9 | -5.1 to 1.3 | -6.8 to 1.0 | -1.3 to 1.3 | 0.005 |
| 55 | -1.9 | -5.1 to 1.2 | -7.1 to 0.8 | -1.3 to 1.3 | 0.009 |
| 56 | -1.9 | -5.3 to 1.2 | -7.0 to 0.8 | -1.3 to 1.3 | 0.003 |
| 57 | -1.9 | -5.0 to 1.3 | -7.1 to 0.8 | -1.3 to 1.3 | 0.007 |
| 58 | -1.9 | -5.2 to 1.3 | -6.8 to 0.9 | -1.4 to 1.3 | 0.004 |
| 59 | -1.9 | -5.2 to 1.2 | -7.0 to 0.8 | -1.4 to 1.3 | 0.004 |

Post hoc additions (none changes a frozen result): the sponsor-indicator model; the prevalence standardised to the 2009 industry share (92.5% industry in 2009); the within-sponsor gap in posting year (restricted minus not, 0.5 years); the negative-control outcome and the primary outcome by sponsor and era split by industry and non-industry; figures; reference resolution; the document builders.

## B. Prevalence by year results were first posted

Wilson interval for the all-records share. "Standardised" = all-records share re-weighted to the 2009 industry share. GT60 or OTHER = restriction type GT60 or OTHER as a share of all records. 2026 is a part year (snapshot of 17 December).

| Year | Records | Restricted | All (%) (95% interval) | Industry lead (%) | Non-industry lead (%) | GT60 or OTHER (%) | Standardised (%) |
|---|---|---|---|---|---|---|---|
| 2008 | 35 | 23 | 65.7 (49.2 to 79.2) | 83.3 | 27.3 | 48.6 | 79.1 |
| 2009 | 973 | 875 | 89.9 (87.9 to 91.7) | 96.0 | 15.1 | 84.7 | 89.9 |
| 2010 | 1,346 | 1,151 | 85.5 (83.5 to 87.3) | 94.2 | 24.1 | 77.3 | 88.9 |
| 2011 | 1,727 | 1,382 | 80.0 (78.1 to 81.8) | 92.2 | 21.5 | 70.8 | 86.9 |
| 2012 | 2,049 | 1,449 | 70.7 (68.7 to 72.6) | 88.6 | 21.1 | 61.5 | 83.6 |
| 2013 | 2,232 | 1,462 | 65.5 (63.5 to 67.4) | 87.9 | 22.6 | 54.3 | 83.0 |
| 2014 | 3,305 | 2,122 | 64.2 (62.6 to 65.8) | 86.9 | 22.1 | 54.3 | 82.0 |
| 2015 | 2,689 | 1,675 | 62.3 (60.4 to 64.1) | 86.3 | 24.2 | 52.6 | 81.6 |
| 2016 | 3,004 | 1,757 | 58.5 (56.7 to 60.2) | 85.6 | 16.1 | 49.8 | 80.4 |
| 2017 | 4,034 | 2,109 | 52.3 (50.7 to 53.8) | 85.8 | 17.3 | 43.5 | 80.7 |
| 2018 | 3,302 | 1,908 | 57.8 (56.1 to 59.5) | 85.7 | 12.2 | 48.8 | 80.2 |
| 2019 | 4,351 | 2,423 | 55.7 (54.2 to 57.2) | 82.6 | 13.7 | 46.0 | 77.4 |
| 2020 | 3,985 | 2,099 | 52.7 (51.1 to 54.2) | 78.3 | 12.2 | 40.8 | 73.3 |
| 2021 | 3,911 | 2,022 | 51.7 (50.1 to 53.3) | 76.6 | 11.6 | 38.8 | 71.7 |
| 2022 | 2,683 | 1,425 | 53.1 (51.2 to 55.0) | 79.3 | 13.6 | 39.1 | 74.3 |
| 2023 | 3,375 | 1,724 | 51.1 (49.4 to 52.8) | 78.3 | 12.1 | 36.6 | 73.3 |
| 2024 | 4,272 | 2,110 | 49.4 (47.9 to 50.9) | 77.3 | 11.3 | 36.0 | 72.3 |
| 2025 | 4,518 | 2,070 | 45.8 (44.4 to 47.3) | 77.9 | 9.5 | 31.4 | 72.7 |
| 2026 | 3,472 | 1,566 | 45.1 (43.5 to 46.8) | 76.5 | 11.4 | 30.9 | 71.6 |

Logistic trend in the odds of the flag per year of posting, sponsor-cluster-robust: all records 0.92 (0.91 to 0.93); industry 0.92 (0.91 to 0.94); non-industry sponsors 0.93 (0.91 to 0.95).

## C. Additional results

- Permutation check (restriction label shuffled within sponsor, 1,000 shuffles): mean of the shuffled estimates -0.0 points; 95% range -1.4 to 1.3; two-sided permutation p = 0.005.
- Among the 727 sponsors with both kinds of record: negative difference in 180, zero in 389, positive in 158.
- Records with a linked reference of any of the other types: RESULT or DERIVED in 48.4% of restricted and 45.4% of unrestricted records; BACKGROUND in 8.6% and 20.1%; RESULT with a PubMed identifier in 2,432 and 2,096 records.
- Restriction type in all-years records: GT60 3,018; LTE60 3,594; OTHER 22,080; no type (flag false) 23,911; no type (flag true) 2,660.

## D. STROBE checklist (cross-sectional study)

| Item | Recommendation | Where |
|---|---|---|
| 1 | Design in title or abstract; informative abstract | Title, Abstract |
| 2 | Scientific background and rationale | Background |
| 3 | Objectives | Background (last paragraph) |
| 4 | Key elements of design | Methods, first subsection |
| 5 | Setting, dates | Methods (snapshot of 17 December 2026) |
| 6 | Eligibility criteria, sources, selection | Methods, Data and cohort; Table 1 |
| 7 | Variables defined | Methods, Exposure and outcome |
| 8 | Data sources and measurement | Methods; limitations 2 and 3 |
| 9 | Efforts to address bias | Within-sponsor design; negative control; Limitations |
| 10 | Study size | Table 1 (all eligible records; no sample size calculation) |
| 11 | Quantitative variables | Methods (enrollment as log2, year) |
| 12 | Statistical methods, subgroups, missing data, sensitivity | Methods, Analysis; Table 3; S1 |
| 13 | Numbers at each stage | Results, Cohort; Table 1 |
| 14 | Descriptive data | Tables 1, 2, 4 |
| 15 | Outcome data | Table 2 |
| 16 | Main results with precision | Results, Primary estimate; Table 3 |
| 17 | Other analyses | Sensitivity, Controls; S2, S3 |
| 18 | Key results | Discussion, Principal findings |
| 19 | Limitations | Discussion, Limitations |
| 20 | Interpretation | Discussion, Interpretation |
| 21 | Generalisability | Limitations 4 and 6 (records with posted results only) |
| 22 | Funding | Declarations (to be supplied) |

## E. RECORD items (routinely collected data)

| Item | Status |
|---|---|
| R1.1 Type of data | Registry records (AACT flat files), Methods |
| R6.1 Codes and algorithms for selection | Methods and code/common.py; the flag and reference types are taken as exported |
| R6.2 Validation of the flag and the reference types | **Not done**; provenance unverified (Limitations 2 and 3) |
| R6.3 Linkage between databases | None beyond joining tables on the study identifier |
| R7.1 Codes for exposures, outcomes, confounders | Methods; code/run.py |
| R12.1 Extent of access to the database | Full public snapshot |
| R12.2 Data cleaning | Cohort steps in Table 1; no records otherwise dropped, two of the adjusted-model records lacked enrollment |
| R13.1 Selection flow | Table 1 |
| R19.1 Data-quality limitations | Limitations 2, 3, 7 |
| R22.1 Data and code availability | Declarations |

## F. Search log (PubMed, 24 December 2026)

Queries were run through a PubMed search tool and through the NCBI E-utilities. Titles were screened; abstracts were read only for the works named below. Not searched: Embase, Google Scholar, preprint servers, forward citations. The 2009 conference analysis of agreement restrictions by Williams, Tse and Zarin, known from earlier notes, was not found in PubMed and is not cited.

| Query | Hits | Result |
|---|---|---|
| ClinicalTrials.gov sponsor restrictions publication principal investigator agreements results | 0 | none |
| restrictive agreements trial publication sponsor disclosure registry (2016 onward) | 1 | PMID 30115112, a feasibility-trial protocol; not relevant |
| industry sponsor publication rights contract trials investigators restrictions | 0 | none |
| sponsor-imposed publication restrictions ClinicalTrials.gov | 1 | Stretton 2016 (cited) |
| publication restrictions industry-sponsored trials ClinicalTrials.gov results publication (2012 onward) | 6 | Stretton 2016 and five off-topic records |
| publication agreements principal investigators sponsor trials ClinicalTrials.gov (2017 onward) | 26 | first 8 screened by title: trial reports, none relevant; the other 18 were not screened |
| Williams Tse Zarin sponsor restrictions disclosure results ClinicalTrials.gov | 0 | none |
| title search: sponsor restriction publish trial results, or publication restrictions, or publication rights | 8 | Kasenda 2016, Stretton 2016, Gotzsche 2006 (cited); five off-topic |
| title search: publication of trial results registered ClinicalTrials.gov results database | 1 | a breast-cancer publication-proportion study; not cited |
| Ross JS author search, trial publication after registration | 9 | Ross 2009 (cited); others off-topic |
| reference look-ups | - | Mantel 1959, Lipsitch 2010, STROBE, RECORD, Tse 2018, Zarin 2011, Mello 2005 resolved by identifier |

Every cited reference was resolved by its PubMed identifier with code/resolve_references.py (title word and first author checked; references_resolved.json). The 18 December notes gave Schulman as first author of the 2005 article on clinical-trial agreements at academic centres; PubMed gives Mello MM, which is what is cited.

## G. Hardcode disclosure

| Item | Static or dynamic |
|---|---|
| Cut-off 31 December 2021, eras, 2,000 bootstrap replicates, 1,000 permutations, seed 50 (seeds 50 to 59 in the re-run check), top-ten and five-per-arm thresholds | static, author choice, fixed in the plan |
| All counts and estimates | dynamic, from the snapshot by code/run.py, code/posthoc.py, code/posthoc2.py and code/posthoc3.py |
| AACT location | dynamic (command line or AACT_ZIP) |
| Quoted literature numbers (70.5%, 80.7%, 92.5%, 388) | static, from the abstracts of references 1 and 2 |
