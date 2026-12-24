# Supplement: control-arm withdrawal in open-label and masked drug trials

## S1. Pilot

The pilot took 947 candidate records chosen by a hash of the registry identifier; they are excluded from the main sample. Among 401 pilot trials with drug-only arms and eligible masking, 265 had usable flow (220 matched by exact titles, 45 by similarity), 69 had arms that were not matched, 47 more than one period, 14 a placebo comparator, 5 unreadable counts and 1 units other than participants; 231 of 265 gave a reason for every non-completer. An AI reading of 60 similarity matches found no wrong pairing. Mean withdrawal pooled over arms was 3.0%. No arm or masking contrast was computed.

## S2. Exclusions after download

| Reason | Open-label | Participant-masked |
|---|---|---|
| Arms not matched to two flow groups | 300 | 232 |
| More than one period | 247 | 200 |
| Counts unreadable | 25 | 14 |
| Units other than participants | 8 | 4 |
| Unexplained non-completers (incomplete) | 210 | 164 |

## S3. All planned secondary analyses and post hoc analyses

| Analysis | Difference, points | 95% interval | Open / masked |
|---|---|---|---|
| Primary | 0.29 | -0.23 to 0.83 | 1245 / 796 |
| Unadjusted | 0.30 | -0.19 to 0.78 | 1245 / 796 |
| Preset category only | 0.23 | -0.28 to 0.75 | 1245 / 796 |
| Exact title match only | 0.23 | -0.32 to 0.80 | 990 / 682 |
| First period of all trials | 0.37 | -0.11 to 0.88 | 1370 / 877 |
| All periods | 0.42 | -0.05 to 0.92 | 1352 / 871 |
| Weighted by size | 0.21 | -0.05 to 0.47 | 1245 / 796 |
| At least 50 per arm | 0.15 | -0.13 to 0.43 | 755 / 538 |
| Same comparator drug | 0.44 | -0.99 to 1.98 | 151 / 129 |
| Same lead sponsor | 0.58 | -0.13 to 1.30 | 795 / 533 |
| Phase 3 | 0.65 | 0.00 to 1.39 | 594 / 447 |
| Oncology | 2.55 | 0.95 to 4.52 | 436 / 57 |
| Not oncology | 0.03 | -0.49 to 0.54 | 809 / 739 |
| Missing reasons, upper bound | 6.86 | 5.44 to 8.62 | 1455 / 960 |
| Missing reasons, lower bound | -6.24 | -7.92 to -4.84 | 1455 / 960 |
| Negative control: death | -0.16 | -0.43 to 0.07 | 1245 / 796 |
| Post hoc: listed reasons only, all parsed | 0.25 | -0.19 to 0.70 | 1455 / 960 |
| Post hoc: proportional sharing, all parsed | 0.27 | -0.17 to 0.73 | 1455 / 960 |
| Post hoc: comparator-plus-placebo trials added | 0.33 | -0.14 to 0.83 | 1247 / 865 |
| Post hoc: death, oncology | -1.94 | -4.09 to -0.26 | 436 / 57 |
| Post hoc: withdrawal plus death, oncology | 0.61 | -1.02 to 2.29 | 436 / 57 |
| Post hoc: same sponsor, oncology | 2.17 | 0.70 to 4.01 | 178 / 35 |

Further post hoc checks (code/posthoc2.py, results/posthoc2.json): the primary estimate weighted by the inverse probability of a trial having complete reasons was 0.27; the open-control share of unexplained non-completers that were withdrawals needed to move the point estimate to 1 point was 21% when no unexplained non-completers elsewhere were withdrawals. Point estimates only; no intervals were computed for these checks.

## S4. Departures from the protocol

No frozen file was changed and no technical fix was needed to run it. The frozen eligibility rule did not match the protocol text for comparators labelled with a placebo and another drug joined by punctuation; the primary analysis follows the frozen list, and the correction is reported post hoc. All additions after the results were seen are labelled post hoc in the article. A comment in the frozen analysis program mentions an allocation of unexplained non-completers in listed proportion; the program does not compute it and the protocol does not ask for it. It was added as a post hoc analysis.

## S5. STROBE items (adapted for trial records)

| Item | Where |
|---|---|
| 1 Title and abstract | Title; Abstract |
| 2-3 Background and objectives | Introduction |
| 4-8 Design, setting, participants (trials), variables, data source | Methods: Design, Trials, Outcome |
| 9 Bias | Methods: Analysis (negative control); Limitations |
| 10 Study size | All eligible records in the snapshot; no size calculation |
| 11-12 Quantitative variables, statistical methods, missing data | Methods: Analysis, Post hoc |
| 13-15 Numbers, descriptive data, outcome data | Results: Trials; Table 1; S2 |
| 16-17 Main and other analyses | Results; Figure 1; S3 |
| 18-20 Key results, limitations, interpretation | Discussion |
| 21 Generalisability | Limitations |
| 22 Funding | Declarations (owner to confirm) |

## S6. Second implementation

| Quantity | Frozen program | Second program |
|---|---|---|
| Parsed trials | 2,415 | 2,247 |
| Complete trials (open / masked) | 1245 / 796 | 1145 / 739 |
| Primary estimate (95% interval) | 0.29 (-0.23 to 0.83) | 0.25 (-0.27 to 0.85) |
| Death control | -0.16 (-0.43 to 0.07) | -0.23 (-0.57 to 0.03) |
| Oncology | 2.55 (0.95 to 4.52) | 3.35 (1.38 to 5.39) |
| Same comparator drug | 0.44 (-0.99 to 1.98) | -0.63 (-3.93 to 1.39) |
| Missing-reason bounds | -6.24 to 6.86 | -6.31 to 6.92 |

The frozen rule did not count some wordings that the second program counted, such as a subject's decision, a patient's request, or a withdrawal described as not due to an adverse event.
