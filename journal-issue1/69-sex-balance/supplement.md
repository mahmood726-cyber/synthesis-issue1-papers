# Supplement, study 69 (sex balance between arms)

## S1. Frozen files, tests and deviations
PROTOCOL.sha256 lists SHA-256 for PROTOCOL.md, code/common.py, code/analyse.py, code/run.py, code/pilot.py, code/power.py and tests/test_all.py. The hashes were computed on files with line endings normalised to LF (the code checks them this way); code/common.py is stored with CRLF line endings and matches only after normalisation. No frozen file was changed. The 21 tests in tests/test_all.py pass. The frozen run was made once (results/run_main.log, results/results.json). The only addition to the frozen plan is the citation of one further paper (reference 7 in the current numbering), which was found after the plan was written; PROTOCOL.md was not edited (DEVIATIONS.md). The post hoc analyses are specified in PROTOCOL_POSTHOC.md, whose SHA-256 is in PROTOCOL_POSTHOC.sha256; it was hashed before code/posthoc_local.py, code/posthoc_audit.py and code/posthoc_multi.py were run. Departures from that post hoc plan are in DEVIATIONS.md.

## S2. Preview before the frozen run
On the same day, before the frozen run, a read-only check on the 17 December 2026 AACT snapshot used a separate, rougher implementation without the text-based exclusions. It found 21,827 trials analysable, O = 220, E = 134.5, O/E 1.64 (95% CI 1.43 to 1.87), with 26 trials having p below 0.000001; O/E 1.44 after removing those (kill_test_results.json). These numbers are not results of the study. They are disclosed because they were seen before the frozen run. The frozen run, with the text exclusions and the live registry, gave a lower ratio (Table 2 of the paper).

## S3. Power table fixed before the run (E = 130; pilot/power.json)
Chance of each verdict for an assumed true ratio.

| True O/E | Excess | Consistent with chance | Inconclusive |
|---|---|---|---|
| 1.0 | 0.000 | 0.558 | 0.442 |
| 1.26 | 0.000 | 0.005 | 0.995 |
| 1.75 | 0.601 | 0.000 | 0.399 |
| 2.0 | 0.990 | 0.000 | 0.010 |
| 3.0 | 1.000 | 0.000 | 0.000 |

A true ratio near 1.5, the observed point estimate, lies between the 1.26 and 1.75 rows and would give an inconclusive verdict with substantial probability; the study was not designed to resolve a ratio of that size.

## S4. Reporting checklist (STROBE and RECORD, adapted)
Title and design stated (Title, Abstract). Setting, data source and timestamp (Methods, Data). Eligibility and exclusions with counts (Methods, Table 1). Variables and definitions (Methods, Estimand). Bias (Limitations 3, 4, 7). Study size (all eligible trials; no sampling). Statistical methods (Methods). Descriptive data and main results (Results, Tables 1 and 2). Limitations (Limitations). Funding and data availability (Declarations, owner facts open). RECORD items: code and algorithms for classifying text exclusions are in code/common.py; data cleaning limited to the stated exclusions; linkage not used. Post hoc analyses are labelled as such in Methods and Results and listed in Limitation 10; the post hoc plan is PROTOCOL_POSTHOC.md.

## S5. Parsing check (post hoc) and what was not done
The registry was queried again with the same query; its data timestamp was still 22 December 2026 on 25 December 2026. All 40,872 trials were parsed by a second program (code/posthoc_audit.py). The second parser applies the plan's eligibility wording to every Sex or Gender measure and takes the first measure that passes all checks; the frozen code takes the first measure that has a Female/Male table and then applies the checks. The two rules differ in three trials. The download routine, the query and the text exclusion expressions are shared with the frozen run, so those parts are not independently checked. Agreement: 20,690 of 20,690 frozen rows were found by the second parser with identical tables; 0 frozen rows were missing; 3 trials were found only by the second parser; 0 tables differed. Lists of any disagreeing trials were written to the local data folder only and are not shipped.
Not done: comparison of any parsed count with a registry web page or a source publication; any listing of flagged trials.

## S6. Prior-work search record (25 December 2026)
Four queries were run in PubMed (esearch), Europe PMC (journal articles) and Europe PMC preprints (source PPR, which includes medRxiv); the full strings are in results/prior_work_search.json (code/prior_work_search.py). Hit counts (PubMed, Europe PMC, Europe PMC preprints):

| Query | PubMed | Europe PMC | Preprints |
|---|---|---|---|
| baseline p-values and integrity | 25 | 18 | 1 |
| registry baseline imbalance | 131 | 128 | 6 |
| sex or gender balance between arms | 9 | 14 | 2 |
| Carlisle non-random sampling | 22 | 7 | 0 |

The first 10 Europe PMC results and first 10 preprint results of each query, and up to 40 PubMed results of two of them, were read by title. The earlier work found is cited as references 1 to 7. No registry-wide, sex-only count was found. Hit counts depend on the search engine's matching and relevance, and the second and third queries returned mostly unrelated trial reports; the search is not systematic and does not show that nothing else exists. Embase and Google Scholar were not searched.
