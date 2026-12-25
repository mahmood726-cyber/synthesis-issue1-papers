# Supplement: departures, definitions, additional tables, reporting checklists and hardcode disclosure

## S1. What was fixed when, departures and additions

**Order of events (24 and 25 December 2026).** (1) Kill test (`kill_test.py`, `kill_test_results.json`, `run.log`): numbers seen. (2) Value counts of parameter types, non-inferiority labels, confidence-interval fields, phase and sponsor class (labels only). (3) Code (`common.py`, `build.py`, `run.py`) and tests written and tested on synthetic data only. (4) PROTOCOL.md written; SHA-256 of PROTOCOL.md, the three code files and the test file recorded in PROTOCOL.sha256. (5) `build.py` then `run.py` run once on the registry snapshot (1584 seconds). The five frozen files were re-checked against PROTOCOL.sha256 after the run and match.

**Departures from the plan: none in the analysis.** Points where the plan text and the files differ:
- The plan says about 9.5% of primary analyses are ratio-scale with a 95% CI; 8,322 of 87,140 is 9.6% when rounded (the kill test wrote 9.5%). The paper uses 9.6%.
- The plan's limits section mentions that posted-results trials are about 60% of registered trials with results. That sentence is garbled and unsupported by anything in this study; the paper does not repeat it. PROTOCOL.md was not edited after hashing.
- The plan fixed the signal grid at step 0.05 for the power calculation without noting that the median power is then resolved only to about 0.02, and that median power can therefore be identical across fits (for example P and the 25-point grid fit, 0.288). Not changed; stated in the paper.
- S7a and S7b were planned with bootstrap intervals; the fit put almost all weight on one component, so the intervals are degenerate. They are shown as not reliable.

**Additions after the main results were seen (post hoc; none changes a frozen result):** `code/posthoc.py` -> `results/posthoc.json` (cold-start bootstrap for S7a and S7b, analyses per trial, fit by number of analyses per trial); `code/figures.py`; `code/resolve_references.py`; `code/make_docx.py`; `code/make_check_sample.py`; `verify_numbers.py`; and, after the independent review of 25 December 2026, `code/addendum.py` -> `results/addendum.json` (independent estimator, exact read-outs, extreme-value and rounding checks, one analysis per outcome, adjusted share; see S6).

## S2. Definitions and data fields

AACT files and fields used: `outcome_analyses` (id, nct_id, outcome_id, param_type, param_value, p_value_modifier, p_value, ci_n_sides, ci_percent, ci_lower_limit, ci_upper_limit, non_inferiority_type), `outcomes` (id, nct_id, outcome_type), `studies` (nct_id, phase), `sponsors` (nct_id, agency_class, lead_or_collaborator). Every analysis row joined to an outcome (0 unmatched). Outcome types in the snapshot's analyses: PRIMARY 87,140, SECONDARY 234,896, OTHER_PRE_SPECIFIED 8,873, POST_HOC 1,276. Non-inferiority labels inside P: SUPERIORITY 3,993, SUPERIORITY_OR_OTHER 2,449, OTHER 1,131, SUPERIORITY_OR_OTHER_LEGACY 412.
Software: Python 3.13.13, numpy 2.4.6, scipy 1.17.1, pandas 2.3.3.

## S3. Additional tables

**Goodness of fit, population P (analyses per bin of absolute z).**

| Absolute z | Observed | Fitted |
|---|---|---|
| 0 to 1 | 2,743 | 2,683 |
| 1 to 1.96 | 1,712 | 1,888 |
| 1.96 to 3 | 1,467 | 1,320 |
| 3 to 5 | 1,226 | 1,265 |
| 5 to 10 | 655 | 645 |
| above 10 | 182 | 184 |

**Consistency of interval-derived z with the reported p (P, analyses with an exact p).** Of 5,219 analyses, 3.1% disagreed in significance class (2.4% outside the 0.04 to 0.06 zone); 6.0% differed by a factor above 3 and 3.1% by a factor above 10; 2.1% of P had an asymmetric interval.

**Exact-p subset (S7).** 65.4% of P has an exact reported p. The share significant by the interval is 33.5% in the subset and 64.5% in the rest, because analyses reported with a "less than" modifier are not in the subset. Median power in the subset was 0.170 from the interval and 0.170 from the reported p; the cold-start bootstrap (100 resamples) gave a median-power interval of 0.17 to 0.18 and 0.17 to 0.17.

**Fit by number of analyses per trial (post hoc; cold-start bootstrap, 100 resamples).**

| Analyses per trial | Analyses | Trials | Share with absolute z above 1.96 | Median power (95% CI) |
|---|---|---|---|---|
| 1 | 2,179 | 2,179 | 46.9% | 0.34 (0.31 to 0.38) |
| 2 to 3 | 2,240 | 993 | 48.3% | 0.38 (0.32 to 0.42) |
| 4 or more | 3,566 | 370 | 40.0% | 0.21 (0.15 to 0.31) |

## S4. Reporting checklists (STROBE [9] and RECORD [10]), item by item

| Item | Where / how addressed |
|---|---|
| STROBE 1 Title and abstract | Title names design (exploratory analysis) and data source; structured abstract |
| 2 Background and rationale | Background |
| 3 Objectives | Background, last paragraph; no hypothesis |
| 4 Study design | Methods, Timing; exploratory, post hoc headline |
| 5 Setting | AACT snapshot of 17 December 2026 |
| 6 Participants | Not applicable to people; unit is a posted analysis; selection in Methods and Table 1 |
| 7 Variables | Methods; S2 |
| 8 Data sources and measurement | Methods; S2; parse check by a person not done (human_steps.md) |
| 9 Bias | Limitations (sponsor selection of analyses, model, dependence) |
| 10 Study size | Table 1 (all eligible analyses; no sample-size calculation) |
| 11 Quantitative variables | z-value definition, Methods |
| 12 Statistical methods | Methods; PROTOCOL.md; sensitivity analyses; simulations |
| 13 Participants (flow) | Table 1 |
| 14 Descriptive data | Table 1; Figure 1; S3 |
| 15 Outcome data | Tables 2 and 3 |
| 16 Main results | Headline estimates; Table 2 |
| 17 Other analyses | Sensitivity analyses; subgroups; simulations; S3 |
| 18 Key results | Discussion, first paragraph |
| 19 Limitations | Limitations |
| 20 Interpretation | Discussion; Conclusions |
| 21 Generalisability | Limitations (scope) |
| 22 Funding | Declarations (to be confirmed) |
| RECORD 1.1 to 1.3 Type of data, codes and algorithms | Methods; S2; code in the study folder |
| RECORD 6.1 to 6.3 Population selection and validation | Table 1; parse check not yet done (open) |
| RECORD 12.1 to 12.3 Linkage and data cleaning | No linkage (single database); cleaning rules in Methods and build.py |
| RECORD 19.1 Limitations on data quality | Limitations |
| RECORD 22.1 Access to protocol, code | PROTOCOL.md, PROTOCOL.sha256, code; repository address to be confirmed |

## S5. Static and dynamic content (hardcode disclosure)

| Element | Static (fixed in code or plan) | Dynamic (read from data or computed) |
|---|---|---|
| Signal grid, bins, seeds, bootstrap sizes, simulation scenarios | yes | no |
| Addendum: seed, number of rounding perturbations (20), truncation points (10 and 5), keyword lists | yes (code/addendum.py) | no |
| Population definitions and filters | yes | applied to the snapshot |
| Counts, z-values, estimates, intervals, weights | no | computed from the AACT snapshot |
| Published comparators (13%, 1.7, 49%, 65%, 1.09, 97%) | typed from PubMed abstracts | no |
| Kill-test numbers (0.275, 8,322) | quoted from kill_test_results.json | checked by verify_numbers.py |

## S6. Post hoc addendum after the independent review (25 December 2026)

Code: `code/addendum.py` (not one of the frozen files; run after the main results and after the review) -> `results/addendum.json`. Inputs: `data/analyses.csv` and the AACT `outcome_analyses` file (for outcome identifiers and free-text method fields). Nothing in the frozen run or in `results/results.json` was changed. Every number below is checked against `results/addendum.json` by `verify_numbers.py`.

**Independent estimator.** Direct maximum likelihood of the same zero-mean normal mixture (same 13 standard deviations) on the unbinned absolute z-values, by L-BFGS on softmax weights, with exact read-outs: median power by root-finding on the mixture distribution of the absolute signal, exaggeration from closed-form posterior folded-normal means, sign-error probability by numerical integration. It shares the model with the frozen code and so checks the code, not the model. The unbinned log-likelihood at its solution and at the frozen weights is -15,079.9 and -15,080.2 in P (the optimiser stopped at its precision limit for P; the weights are weakly identified and only the read-outs are compared). In 20 simulated data sets from the fitted world, the mean median power was 0.292 (independent) and 0.292 (frozen); in the two-point world both gave 0.271 against a true 0.80, so the independent code reproduces the failure.

**Exact read-out for every population in Tables 2 and 3 (no signal grid).** Columns: median power from the frozen 0.05 grid, exact median power, exact exaggeration of a just-significant estimate, exact sign-error probability. Median power from the frozen grid is resolved only to about 0.02.

| Population | Median power, frozen grid | Median power, exact | Exaggeration, exact | Type S, exact |
|---|---|---|---|---|
| P_primary | 0.288 | 0.295 | 1.266 | 1.27% |
| S1_one_per_trial_first | 0.378 | 0.371 | 1.200 | 0.87% |
| S2_one_per_trial_random | 0.360 | 0.358 | 1.209 | 0.97% |
| S3_trial_weighted | 0.341 | 0.351 | 1.215 | 1.01% |
| S4_kill_test_replica_incl_NI | 0.271 | 0.276 | 1.283 | 1.38% |
| S5_strict_superiority_label | 0.271 | 0.267 | 1.292 | 1.51% |
| S6_drop_p_inconsistent | 0.288 | 0.284 | 1.281 | 1.39% |
| S7a_exact_p_subset_CI_z | 0.170 | 0.175 | 1.406 | 1.69% |
| S7b_exact_p_subset_p_z | 0.170 | 0.173 | 1.407 | 1.73% |
| S8_symmetric_CI_only | 0.288 | 0.287 | 1.270 | 1.32% |
| S9a_hazard_ratio | 0.305 | 0.311 | 1.236 | 1.20% |
| S9b_odds_ratio | 0.305 | 0.313 | 1.258 | 0.95% |
| S9c_risk_or_rate_ratio | 0.196 | 0.195 | 1.421 | 1.86% |
| G1_industry_lead | 0.398 | 0.405 | 1.199 | 0.92% |
| G2_non_industry_lead | 0.158 | 0.158 | 1.429 | 2.24% |
| G3_phase3 | 0.516 | 0.524 | 1.132 | 0.64% |
| G4_phase2 | 0.147 | 0.150 | 1.517 | 1.86% |
| G5_phase4 | 0.360 | 0.354 | 1.196 | 0.70% |
| G6_phase_na_early_missing | 0.210 | 0.217 | 1.358 | 1.54% |
| X1_secondary_outcomes_ratio | 0.196 | 0.206 | 1.358 | 1.62% |
| D1_difference_scale_primary | 0.305 | 0.307 | 1.390 | 1.47% |

**Extreme values and rounding.** Fit conditional on absolute z of at most 5 in P: median power 0.25, exaggeration 1.27. Of the analyses in P, 0 had a worst-case rounding corner that was undefined. Parameter types indicating a log scale: 65; "1 minus" types: 14.

**Adjusted or stratified analyses.** 2.7% of P by parameter type; 27.4% by keyword in parameter type, method, method description or estimate description. The method field names a model-based method (regression, Cox, mixed model, GEE, logistic or ANCOVA) for 56.2% of analyses, and 12.9% of the method fields are empty. Keyword matching is a lower bound; analysis titles and subgroup labels are not in the extract.

**Trials with four or more analyses.** 370 trials, 3,566 analyses, 1,205 outcomes (median 2 per trial); 27.6% of these trials have one outcome only. 57.5% of their analyses are on odds ratios and 24.6% on hazard ratios; 68.9% lead sponsor industry and 20.6% phase 3.

## S10. Search record (novelty screen, 24 and 25 December 2026)

Tools: PubMed through the search tool (counts are the tool's `total_count`) and the Europe PMC REST search (title and abstract fields; it also indexes preprints).
Not searched: Embase, Google Scholar, OSF, and the full text of any paper. The bioRxiv/medRxiv tool offers date and category browsing only, so no keyword search of preprint servers was possible
beyond what Europe PMC indexes. A short screen cannot prove absence.

| # | Source | Query (abridged) | Hits | Read |
|---|---|---|---|---|
| 1 | PubMed | winner's curse AND (ClinicalTrials.gov OR registry) AND randomized trials AND (z-value OR shrinkage OR exaggeration) | 1 | PMID 40455046 (INTEGRATE phase 2/3 trial); not a registry-wide study |
| 2 | PubMed | ClinicalTrials.gov results database primary outcome significance distribution effect estimates power | 1 | PMID 20464744 (a 2010 Cochrane review on shared decision making; unrelated) |
| 3 | PubMed | significance filter winner's curse need to shrink van Zwet Cator | 0 | none |
| 4 | PubMed | trials registered posted results effect estimates significance primary outcomes meta-research ClinicalTrials.gov cross-sectional | 0 | none |
| 5 | Europe PMC | (winner's curse OR type M error OR exaggeration) AND (ClinicalTrials.gov OR trial registry OR results database) AND randomi* (title/abstract) | 0 | none |
| 6 | Europe PMC | signal-to-noise AND (randomized controlled trials OR clinical trials) AND (shrinkage OR power OR exaggeration) | 24 | first 12 read by title: van Zwet 2024 (38111969), a Sherry preprint (the 2024 oncology paper), the rest unrelated |
| 7 | Europe PMC | "van Zwet" AND (z-value OR z-values OR shrinkage) | 0 | none |
| 8 | Europe PMC | ClinicalTrials.gov AND (z-value OR z-curve OR mixture) AND effect | 112 | first 12 read by title: all single trials; no method paper |
| 9 | Europe PMC | ClinicalTrials.gov AND (achieved/median/statistical power) AND primary | 207 | first 12 read by title: single trials and protocols; none a registry-wide power distribution |
| 10 | Europe PMC | winner's curse AND randomized/clinical trials AND (empirical OR meta-epidemiolog*) | 0 | none |
| 11 | Europe PMC | shrinkage AND ClinicalTrials.gov AND treatment effect* | 0 | none |
| 12 | Europe PMC | replication/reproducibility probability AND ClinicalTrials.gov | 0 | none |
| 13 | Europe PMC | exaggeration AND statistically significant AND trials AND (registry OR registered) | 0 | none |
| 14 | PubMed (earlier, kill test) | six queries, see KILL_TEST_24dec.md | 0 to 406 | one query (406 hits) not screened |

Hits beyond the first 12 in queries 6, 8 and 9 were not read. Queries 5, 7 and 10 to 13 may be too narrow because of the AND structure.

## Reading
- Method precedents found: van Zwet, Schwab and Senn 2021 (PMID 34425632), van Zwet, Tian and Tibshirani 2024 (38111969), Sherry et al. 2024 (39348660) and 2025 (40628175).
- Related but different: Barnett and Wren 2019 (31753893) examined the distribution of published confidence intervals from Medline abstracts for ratio estimates and found an excess just below the significance threshold; it is about journal text, not the signal-to-noise distribution, power or exaggeration.
- Conceptual background: Gelman and Carlin 2014 (26186114) Type S and M errors; Ioannidis 2008 (18633328) inflation of discovered effects; Zarin et al. 2011 (21366476) description of the results database.
- Found no paper applying the zero-mean mixture (signal-to-noise) approach to the posted-results population of ClinicalTrials.gov. On this screen that is the only novelty; the method is not new.
