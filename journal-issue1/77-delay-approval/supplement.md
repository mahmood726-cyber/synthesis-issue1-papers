# Supplement: departures from the protocol, STROBE checklist and additional tables

## S1. Departures from the protocol (frozen 18 December 2026, 09:38:42 UTC, commit 3ea00b3)

| No. | Departure | Reason | Effect |
|---|---|---|---|
| D1 | Strata, sponsor top-10 split, ambiguous-dropped and flag-not-required sensitivities (protocol section 7) were computed by a supplementary script in the data package after the main run, using the frozen link.py unchanged | The frozen analyze.py computes the bounds, comparators, paired table and strict version only | None on the main result. Analysis by record year is labelled post hoc. |
| D2 | The sheet given to the checker is made from the frozen sheet by a script in the data package, which removes the pipeline category, stratum and pool size and shuffles rows (seed 7701) | The frozen sheet carries the pipeline's in-window label (protocol section 6 forbids showing it) | The key linking row to stratum and category is kept apart from the sheet |
| D3 | Scoring rules for the check (what counts as a correct link, how the weights and C are formed) were fixed in code (the scoring script in the data package) before any answer existed | The protocol names the quantities but not the exact formulas | None yet: the check has not been done |
| D4 | A defect in the frozen make_check_sheet.py (empty answer cells are written as a single quotation mark) was left as it was | The columns concerned are not given to the checker | None |
| D5 | The checker is asked whether a new use or first approval occurred; the pipeline counts any efficacy supplement of a matched application | Drugs@FDA has no indication, so the pipeline cannot tell the use | Disagreement on a linked row can reflect this difference, not only a wrong link |
| D6 | A second implementation by an AI session, the lower bound by record year and the cross-tabulation of ambiguous trials between the two implementations (Table 2 of the article), both post hoc, were added | Not in the protocol; to show sensitivity to open rules and drift over time | None on the main result |

## S2. STROBE checklist (cohort studies)

| Item | Reported where |
|---|---|
| 1 Title and abstract | Title; Abstract |
| 2 Background and rationale | Background |
| 3 Objectives | Background, last paragraph |
| 4 Study design | Methods, Design |
| 5 Setting | Methods, Data (registry and regulatory files, dates) |
| 6 Participants | Methods, Eligibility and linkage; Results, Cohort. No follow-up in the usual sense: the outcome window is two years from the record |
| 7 Variables | Methods, Outcome and comparators |
| 8 Data sources and measurement | Methods, Data; Eligibility and linkage. Linkage error is addressed by the human check (not yet done) and the second implementation |
| 9 Bias | Methods: what was seen before, the human check and the second implementation; Limitations. Main biases: linkage error, unlinked trials, researcher choices |
| 10 Study size | All records returned for the window; no sample size calculation |
| 11 Quantitative variables | Dates; month-only dates set to the 15th |
| 12 Statistical methods | Methods, Outcome and comparators; S1 for departures. 12(b): strata and sensitivity analyses in Results. 12(c): records without a date, a flag or a usable product are excluded and counted (Results, Cohort); unlinked trials are reported as categories, never imputed. 12(d): not applicable. 12(e): sensitivity analyses |
| 13 Participants, flow | Results, Cohort; Figure 1 |
| 14 Descriptive data | Results, Cohort; Table 1 |
| 15 Outcome data | Results, Primary estimand |
| 16 Main results | Results, Primary estimand to Linked trials; unadjusted, no covariates |
| 17 Other analyses | Results, Strata and sponsors; Sensitivity analyses; Independent implementation |
| 18 Key results | Abstract; Discussion |
| 19 Limitations | Discussion, Limitations |
| 20 Interpretation | Discussion |
| 21 Generalisability | Limitations, Scope |
| 22 Funding | Declarations |

## S3. Sensitivity analyses and strata

| Analysis | Eligible n | Lower bound % (95% CI) | Upper bound % |
|---|---|---|---|
| Main | 1,323 | 17.5 (15.5 to 19.6) | 91.0 |
| Original approvals only | 1,323 | 9.8 (8.3 to 11.6) | 83.4 |
| Ambiguous trials dropped | 1,150 | 20.1 (17.9 to 22.5) | 89.7 |
| Regulated-drug flag not required | 2,384 | 14.6 (13.2 to 16.0) | 92.8 |
| Independent implementation | 1,220 | 12.9 (11.1 to 14.9) | 93.3 |

Linked trials: already-approved ingredient, 164 trials, 131 with an approval in the window (79.9%), 30 original (18.3%); first approval pending, 186 trials, 100 (53.8%), 100 original (53.8%).

Sponsors with most eligible trials (by count, ties by name): Novartis Pharmaceuticals; AbbVie; Janssen Research & Development, LLC; Gilead Sciences; Bristol-Myers Squibb; Novo Nordisk A/S; UCB Biopharma SRL; Regeneron Pharmaceuticals; Hoffmann-La Roche; Allergan. These are organisation names as recorded in the registry.

## S4. Second implementation: choices made where the protocol defers to the code

The second implementation's own choices are listed in a file in the data package. They include its lists of placebo-like words, vaccine and biologic patterns, salt and form words and corporate groups; treating a product also given in any non-experimental arm as not the studied product; and treating year-only dates as missing. 2,918 of 3,253 records fell in the same category in both implementations; 1,216 trials were eligible in both.

## S5. Human check: planned scoring

Sheet: the three pools sampled (20, 20 and 10 rows) held 350 linked trials, 209 unlinked trials with a shared name word and 591 without. The pools and the six-letter name-word screen come from the check-sheet script (make_check_sheet.py, stratum rules in its header) and are saved in the result file check_pools.json. The two unlinked pools hold only trials with no name match or no sponsor match; ambiguous trials were not sampled. Link correct means the checker's yes or no equals the pipeline's label (in window or not). The miss rate is the weighted share of yes answers among unlinked rows. Calibrated estimate C = (in-window approvals + (trials with no name or sponsor match) x miss rate) / eligible trials; ambiguous trials are given a rate of zero in C and the miss rate in a second version. Verdict "linkage insufficient; bounds only" if link precision is below 80% or the miss rate above 25%. Blank answers are dropped and counted.
