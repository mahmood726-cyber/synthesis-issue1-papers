# Supplement: study 46

## S1. Reporting checklist (STROBE and RECORD, item by item)

| Item | Where | Note |
|---|---|---|
| Title and abstract state design (STROBE 1a, RECORD 1.1 to 1.3) | Title, Abstract | Registry-based cohort; data source named; no linkage |
| Background and objectives (2, 3) | Background | Question stated |
| Study design (4), setting (5) | Methods | Monthly registry copies, January 2017 to April 2024, three absent |
| Participants (6) and RECORD 6.1 to 6.3 | Methods, Results, Table 1 | Selection by dates; no codes or algorithms for diagnoses; no linkage |
| Variables (7), data sources (8) | Methods | Definitions D1 and D2; sponsor class and results date from the 17 December 2026 snapshot |
| Bias (9) | Methods, Discussion | Entry rule, censoring, current sponsor class, upper-bound dating |
| Study size (10) | Results | All eligible trials; no sample size calculation |
| Quantitative variables (11), statistical methods (12) | Methods | Aalen-Johansen, bootstrap, Holm; sensitivity analyses listed |
| Participants flow (13), descriptive data (14) | Results, Table 1 | Counts at each step |
| Outcome data (15), main results (16) | Results, Table 2, Figure 1 | Intervals are sampling error only |
| Other analyses (17) | Results | Thresholds, missing copies, before completion, results posting |
| Key results (18), limitations (19), interpretation (20), generalisability (21) | Discussion | Sixteen limitations listed |
| Funding (22) | Declarations | [OWNER TO CONFIRM] |
| RECORD 22.1 to 22.3 (access to data and code) | Data and code availability | Public source data; archive address [OWNER TO CONFIRM] |

## S2. Files

Plan: PROTOCOL_POSTHOC.md, hash PROTOCOL_POSTHOC.sha256 (plan, code/common.py, code/build.py, code/run.py, code/outcome_text.py, tests/test_all.py). Second post hoc plan (after the first fresh review): PROTOCOL_POSTHOC2.md, hash PROTOCOL_POSTHOC2.sha256 (plan and code/review_extra.py); output results/results_review.json. Earlier unfrozen draft: PROTOCOL.md (not edited). Results: results/results.json, results/flow.json, results/run1_glimpse.json (first run, as noted in the Methods), logs. Check: verify_numbers.py. Trial-level data (data/) are not shipped.
