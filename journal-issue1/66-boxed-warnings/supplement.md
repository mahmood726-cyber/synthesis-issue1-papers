# Supplement

## S1. STROBE and RECORD items

| Item | Topic | Where |
|---|---|---|
| STROBE 1, RECORD 1.1 to 1.3 | Title and abstract: design, data sources, no database linkage beyond national identifiers | Title; Abstract; Methods, Data |
| STROBE 2 | Background and rationale | Introduction |
| STROBE 3 | Objectives | Introduction, last paragraph |
| STROBE 4 | Study design | Abstract; Methods |
| STROBE 5 | Setting and dates | Methods, Protocol and order of work; Data |
| STROBE 6, RECORD 6.1 to 6.3 | Eligibility; the codes and algorithms used to select groups and labels; linkage | Methods, Groups and eligibility; S3 |
| STROBE 7, RECORD 7.1 | Variables; the codes used to define the box | Methods, Confirmation on the label file |
| STROBE 8 | Data sources and measurement | Methods, Data; Confirmation |
| STROBE 9 | Bias | Methods (timing rule, original manufacturers only); Limitations |
| STROBE 10 | Study size | Results, Groups: all eligible groups in the main sample, no sampling |
| STROBE 11 | Quantitative variables | Methods, Outcome; Results |
| STROBE 12, RECORD 12.1 to 12.3 | Statistical methods; sensitivity analyses; data cleaning and linkage | Methods; S2 |
| STROBE 13, RECORD 13.1 | Numbers at each stage | Results, Table 1 |
| STROBE 14 | Descriptive data | Results, Groups |
| STROBE 15 | Outcome data | Results, Primary outcome |
| STROBE 16 | Main results with precision | Results, Table 2 |
| STROBE 17 | Other analyses | Results, Classification; Secondary analyses |
| STROBE 18 | Key results | Discussion, first paragraph |
| STROBE 19, RECORD 19.1 | Limitations, including data quality | Discussion, Limitations |
| STROBE 20 | Interpretation | Discussion |
| STROBE 21 | Generalisability | Limitations: one snapshot, one country |
| STROBE 22, RECORD 22.1 | Funding; access to the data and code | Declarations [OWNER TO CONFIRM] |

## S2. Departures from the protocol and interpretations

The frozen code was run unchanged. The following were not specified or were done differently, and are recorded here with their date (18 December 2026).

| No. | What | Why and effect |
|---|---|---|
| D1 | The sheet for the human check was rebuilt with a blinded code (`human_sheet_blinded.py`): the same 40 rows, shuffled with a second seed, without the automated call and without drug names. The frozen sheet code prints the call in a column. | Protocol section 9 says the checker must not be shown the automated call. The key is private. No effect on the results. |
| D2 | Repackager labels and the groups with a discontinued brand were described with the openFDA state only, not confirmed on the label files. | Confirming thousands of further labels was outside the time of this run. They are marked unconfirmed wherever given. |
| D3 | One group whose reference "box" is not a safety warning was removed from numerator and denominator as a correction, and reported next to the frozen result. | Protocol section 9: a wrong automated call is corrected in the final table and the rate stated. The frozen result is reported first. |
| D4 | Discordant groups were classified by one AI reader, by code, from the reference box text and the generic label text. | The protocol calls for adjudication by reading the labels. A person has not checked the classification; the prepared sheet covers presence of the box only. |
| D5 | Three groups had a box-coded section on a generic label by openFDA, none on the reference, and the label file did not confirm the box. They are listed in Table 1 on their own line and appear as "concordant" in the result file. | The protocol did not say how to report them; 16 confirmed and 3 not confirmed make the 19 candidates. |
| D6 | The protocol did not restrict labels to prescription products. Reference labels in 5 groups of the second direction were over-the-counter labels. The first direction is unaffected: all 304 reference labels and all 1,820 distinct generic labels (1,832 group-label pairs) in the 236 eligible groups are prescription labels. | Recorded as a limitation of the group definition. |
| D7 | Post hoc analyses (`code/posthoc.py`, `results/posthoc.json`), added after the main result and the classification were known: product type of all labels in the eligible groups (all prescription, which confirms D6 from the data), the count of groups in which the warning content was absent (reason A3), the label-level proportion without the largest group, and discordance by group size. | Requested by the panel review of 18 December 2026. None changes the frozen primary result or the decision rule; each is labelled post hoc in the paper. |

## S3. Classification codes

First direction (reference label has a box on DailyMed, generic label has none):
- A0: the reference section is not a safety warning; the group is not an eligible group.
- A1: the warning, or its core statement, is present in the warnings or warnings-and-precautions text of the generic label, or the generic label still cites a "Boxed Warning", but it is not boxed.
- A2: the box text stands at the head of the generic label, before the description, in an unclassified (uncoded) section, so that it may look boxed on screen but is not coded as a boxed warning.
- A3: neither the box nor its content is in the generic label.

Second direction (generic label has a box-coded section, reference label has none):
- B0: the section holds no safety warning (pharmacy bulk package, dispensing instruction, topical-use note, tamper-evident note).
- B1: a real boxed warning on prescription generic labels; every reference label of the group is an over-the-counter label.
- B2: a real boxed warning on prescription generic labels; the prescription reference label has no box section.

## S4. Planned use of the human check

A person answers two questions for each of 40 rows: does label 1 have a real boxed warning, and does label 2 have it. For each row the answers will be compared with the automated state, and the agreement and error rate reported with a Wilson interval. If any call in the first direction proves wrong, it is corrected in the final table and the corrected rate is reported next to the frozen one. "Unsure" and "missing" answers are counted and not forced into agreement.

## S5. File checksums

SHA-256 of the files that produced the results (first 16 hexadecimal characters).

| File | SHA-256 (first 16) |
|---|---|
| `PROTOCOL.md` | 58ad3e9158bcc2da |
| `code/boxlib.py` | c95c1d1eb20561ea |
| `code/confirm.py` | 2ccc281b088836fd |
| `code/splxml.py` | fe1574311e7fa73a |
| `code/load.py` | 32fdf0b6b05eb38b |
| `code/run.py` | 01956ab4171a8d28 |
| `code/second_impl.py` | 4983626a9511d321 |
| `code/secondary.py` | 27835410441d6a6c |
| `code/posthoc.py` | 4a4d0fbbded9b0c0 |
| `code/adjudication_record.py` | 1d45aaeeda94f37a |
| `results/main.json` | f0d90bc4910a1778 |
| `results/second_main.json` | a3c25fedf7757774 |
| `results/secondary.json` | 8e8538c18fee9522 |
| `results/posthoc.json` | 71fad37af59d70ae |
| `adjudication/adjudication.json` | b489bdedacd14d77 |
