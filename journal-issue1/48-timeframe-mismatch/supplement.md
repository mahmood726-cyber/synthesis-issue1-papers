# Supplement to: How often does a registered primary-outcome time frame exceed the registered study interval?

## S1. Departures, additions and the parser correction
- The analysis plan of 24 December 2026 and the code were hashed before the full run (results/frozen_hashes.txt). The full run was done once with parser version 1.0: 8,125 of 137,711 flagged (5.90%).
- Reading 90 records afterwards showed that parser 1.0 read comma-separated lists of three-digit numbers ("96,120,144,168 hours") as one number with thousands separators, giving an upper bound of up to 4e24 days for 7 flagged studies. The rule was corrected (parser 1.1: at most two thousands groups, and not after a digit or comma); unit tests were added; the whole analysis was rerun. Corrected: 8,117 flagged (5.89%); 8 studies were flagged only under 1.0 and none only under 1.1. The first run is kept (results/results_frozen_run_v1_0.json, code/archive/common_v1_0.py with hash test). Other results move in the third digit or not at all.
- Added after the full run (post hoc): the sampling and reading scripts, the open-ended-wording count, this correction. The 90 reading items were drawn from the first run's flags (60 flagged then); one is unflagged under 1.1 and is counted as unflagged.
- Differences from Draft 1: bands of the ratio do not overlap; hr and hrs expanded; "years old" read after the number; compound durations summed only without a comma; analysis 7.10 (editing history) not done; the time-frame text of results-posted outcomes equals the design_outcomes text in this snapshot.
- Phase coding: the analysis file was read with the default missing-value rules, so the registry phase value NA (not applicable) was read as missing and pooled with truly empty phases in the stratum "not applicable or not recorded" (Table 3). No other result uses phase.
- Owner sheet: 446 items (296 flagged, 150 unflagged) because the strata of the 300 flagged requested hold fewer than 38 studies in some ratio bands.

## S2. Search for earlier work (24 December 2026)
Tool: the connected PubMed search (words auto-combined with AND; no Embase, Scopus or forward-citation search). Eight queries; titles of the returned records were screened, abstracts opened only for the works named below.

| Query | Hits | Screened |
|---|---|---|
| ClinicalTrials.gov primary outcome time frame exceeds trial duration | 0 | none returned |
| registered outcome time frame primary completion date inconsistency trial registry | 0 | none returned |
| ClinicalTrials.gov registry data quality dates start primary completion accuracy | 0 | none returned |
| time frame outcome measure ClinicalTrials.gov free text analysis | 0 | none returned |
| outcome time frame ClinicalTrials.gov | 298 | first 20 titles: clinical trials and reviews that mention the registry; none compares time frame with study duration |
| ClinicalTrials.gov primary completion date accuracy | 28 | first 20 titles: one relevant adjacent work (Jones 2017, recruitment status); none on time frames |
| registry internal inconsistency trial duration outcome follow-up registered | 1 | not opened |
| discrepancies between registered and published primary outcome time point | 20 | first 10 titles; adjacent work on registry-publication outcome discrepancies (Bargeri 2024 cited); others unrelated; one 2026 BMJ item on outcome switching in cohort studies seen by title only, not cited |
| ClinicalTrials.gov outcome measure time frame specificity | 34 | first 10 PMIDs, not opened |

Result: no study comparing a registered time frame with the registered study interval was found. This is a short non-exhaustive search. A forward-citation search and an Embase search remain to be done. Correction to the search note of 18 December: the BMC Medicine 2015 systematic review of registered and published outcomes (doi 10.1186/s12916-015-0520-3) is by Jones CW and colleagues (PubMed record), not by Dwan. The registry's own definition of the time frame data element could not be retrieved on 24 December 2026 (the page fetched held no definition); the assumption in the paper is therefore the authors' and is listed as a limitation. All references were resolved against PubMed records by code/resolve_references.py (references_resolved.json).

## S3. Parser rules (version 1.1) and categories
Normalisation: lower case, Unicode NFKC, dashes unified, number words one to twelve and twenty-four to digits, wk/wks/mo/mos/yr/yrs/hr/hrs expanded. Expression: number (integer, decimal, fraction, comma thousands) then hour, day, week, month or year. Conversion: hour 1/24 day, week 7, month 30.4375, year 365.25 days. Compound durations with decreasing units and whitespace or "and" are summed. Set aside: durations with age, aged, years old, history of, diagnosed, prior to, before, per day, per week, every, once, twice, "each visit" in the 40 preceding characters; "years old" right after; "mg" within 20 characters. Event-anchor phrases (until death, until progression, end of study, through study completion, overall survival) make a text unparseable only if no duration remains. 57 unit tests cover these rules on synthetic strings.

Primary-outcome rows in eligible studies: 438,713. Parseable 303,019; digits but no duration expression 106,121; no digit 23,371; only set-aside durations 4,662; event-anchored 1,198; discharge or procedure phrase 342. Studies with a time frame but no parseable outcome: 45,524.

## S4. Provisional reading, detail
Sample: 60 flagged (first run) and 30 unflagged parseable studies, seed 48, random order, flag status not shown. Judgement rule: Yes when the time frame, read as a person would, needs data collection later than the interval after the start; No when it does not; Unclear when the wording is open-ended or event-driven ("up to", "through study completion, an average of"). Result: flagged (corrected parser) Yes 44, No 0, Unclear 15; unflagged Yes 0, No 31. The reader was the drafting AI, so the reading is not independent; judgements are in results/ai_reading_labels.json by item number, and the key to records is private. The marker list for open-ended wording was written after the reading: among 59 flagged records, 38 had no marker and all were judged Yes; 15 Unclear records all had a marker, and 6 Yes records also had one.

## S5. Reporting checklist (STROBE, with RECORD topics); item numbers to be confirmed by the owner against the published checklists
| Item | Where |
|---|---|
| STROBE 1 title and abstract, design stated | Title, Abstract |
| 2-3 background, objectives | Introduction |
| 4 study design | Methods, status of the analysis plan |
| 5 setting, dates | Methods, Data (snapshot of 17 December 2026) |
| 6 participants, eligibility | Methods, Population; Figure 1 |
| 7 variables | Interval, parser and flag |
| 8 data sources, measurement | Data; S3 |
| 9 bias | Limitations; controls; plan status |
| 10 study size | Results, Cohort (all eligible records, no sampling) |
| 11 quantitative variables | Interval and tolerance |
| 12 statistical methods; sensitivity | Methods; Table 2 |
| 13-14 flow, descriptive data | Figure 1; Results, Cohort |
| 15-16 outcome data, main results | Results, Primary estimand |
| 17 other analyses | Tables 2 to 4; Figure 2 |
| 18-21 key results, limitations, interpretation, generalisability | Discussion; Limitations |
| 22 funding | Declarations (owner to confirm) |
| RECORD: type of database and time period | Data |
| RECORD: record selection and codes or algorithms | Population; S3 |
| RECORD: validation of the algorithm | Provisional reading; human validation not done |
| RECORD: data cleaning | Population; S1 |
| RECORD: flow of records | Figure 1 |
| RECORD: limitations from data quality | Limitations |
| RECORD: access to code and protocol | Declarations |

## S6. Static and dynamic values
| Item | Kind | Source |
|---|---|---|
| Tolerance 31 days; 30.4375 and 365.25; phrase lists; windows of 40 and 20 characters | static | analysis plan |
| Seed 48; 200 shuffles; 20,000 synthetic; 60 and 30 reading sample; marker list | static | plan; marker list post hoc |
| All counts, rates, intervals | dynamic | results/results.json, results/posthoc.json from the snapshot |

## S7. Unit-first and unparseable text
Reading the unit-first form ("week 12") raised the denominator from 137,711 to 161,685 studies and gave 5.27% flagged; any event phrase making a text unparseable reduced the denominator to 134,549 (5.56%).

## S8. Synthetic software controls
These two controls test only that the code runs as written; they carry no evidence of validity. The positive control wrote, for 20,000 random studies, a time frame longer than the interval by more than 400 days: 20,000 were flagged. The negative control wrote a time frame equal to the interval in days: 19,907 of 19,907 were not flagged.

## S9. Age and eligibility phrases read as durations (post hoc sensitivity analysis)
Added after an AI review of 25 December 2026. Parser 1.1 (primary, unchanged) reads "2 years of age", "older than 65 years" and "65 years and older" as durations, because its set-aside rule looks only for age words before the number. A post hoc parser 1.2 (code/posthoc_age.py; code/common.py is not changed) sets aside durations followed by "of age", "and older", "or older", "and above" or "+", or preceded by "older than", "younger than" or "over the age of". Phrases such as "over 18 years" can be real durations and are counted, not set aside. The script first recounts the primary result under 1.1 and stops if it differs from the stored flags. Results: parser 1.2 flagged 8,092 of 137,595 studies (5.88%, 95% interval 5.76 to 6.01); 25 studies flagged under 1.1 were not flagged under 1.2 and 116 left the denominator. Among 8,117 studies flagged under 1.1, the duration that caused the flag was age-like in 27 and followed "over" or similar wording in 7. Fourteen test cases cover the age phrases (tests/test_age_phrases.py). The marker list is a judgement and other false-flag classes may exist.
