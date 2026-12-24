# Supplement: protocol departures and STROBE checklist

## S1. Departures from the frozen protocol

| No. | Departure | Effect |
|---|---|---|
| D1 | The sampling script for the human check was started without Python's isolated mode, which stops it importing its own module; code unchanged. | None on the sample or results. |
| D2 | The checker's sheet hides the file's outcomes, shuffles rows and has a column for the previous outcome. | None on results; stricter check. |
| D3 | The protocol expected some procedures with centrally authorised medicines; the download covers nationally authorised medicines only. | Narrower scope. |
| D4 | Record flow, months between assessments and comparison with annual reports were computed after the run. | Post hoc, descriptive. |
| D5 | The earlier study by Ebbers and colleagues was read as the 2013 journal article, not the 2011 item named in the protocol, which could not be opened. | Background only. |
| D6 | After an independent review (18 December 2026) we added post hoc checks: random-intercept model, bootstrap with other seeds and with substance clusters, and random deletion of assessments. | Post hoc, descriptive; no frozen number changed; the abstract and discussion were softened. |
| D7 | After a fresh review (22 December 2026) we added post hoc work: a random-intercept fit with months since the previous assessment and calendar year, a 200-data-set simulation with Wald coverage, a re-read of the 2024 and 2025 annual-report pages, and eight PubMed queries. | Post hoc, descriptive; no frozen number changed. |

## S2. STROBE checklist (cohort studies)

| Item | Topic | Where |
|---|---|---|
| 1 | Title and abstract | Title; structured abstract |
| 2 | Background and rationale | Background |
| 3 | Objectives | Background, last paragraph |
| 4 | Study design | Methods: Protocol and timing; Data |
| 5 | Setting, dates | Methods: Data |
| 6 | Participants | Methods: Data (unit is a pair of assessments; no matching) |
| 7 | Variables | Methods: Data, Analysis |
| 8 | Data sources and measurement | Methods: Data |
| 9 | Bias | Methods: Protocol and timing; Limitations |
| 10 | Study size | All eligible pairs; the protocol required at least 300 |
| 11 | Quantitative variables | Methods: Analysis (gap bands) |
| 12 | Statistical methods | Methods: Analysis. Unresolved outcomes are not imputed; no loss to follow-up in the usual sense |
| 13 | Participant flow | Results: Records and pairs |
| 14 | Descriptive data | Results: Records and pairs (months apart by previous outcome). No data on individuals |
| 15 | Outcome data | Table 1 |
| 16 | Main results | Table 1 (unadjusted and absolute); Table 2 (stratified) |
| 17 | Other analyses | Table 2; comparison with annual reports |
| 18 | Key results | Discussion, first paragraph |
| 19 | Limitations | Limitations |
| 20 | Interpretation | Discussion |
| 21 | Generalisability | Limitations (national-only procedures) |
| 22 | Funding | Declarations (owner to confirm) |

## S3. Entry-stratified risk ratio (post hoc, moved from the main text)

Restricting to the 180 list entries that had pairs of both kinds (600 pairs), variation followed maintenance in 155 of 355 pairs (43.7%) and followed variation in 71 of 245 (29.0%): risk ratio 2.17 (95% interval 1.76 to 2.76). This is the opposite direction to the primary result. It is forced by the selection: an entry with pairs of both kinds has, by construction, at least one variation among its pairs, and the order of its outcomes decides which previous outcome it falls under. Shuffled outcomes gave a mean of 2.44 (2.5th to 97.5th percentile 1.97 to 3.06) and the observed value lay inside. The figure therefore carries no information on whether the previous outcome affects the next.

## S4. PubMed queries (post hoc, 23 December 2026)

Database: PubMed, no date limit. Eight queries; hits in brackets.

1. periodic safety update single assessment PSUSA outcome [0]
2. PSUSA[Title/Abstract] AND (maintenance OR variation) [0]
3. periodic safety update reports AND (consecutive OR successive OR subsequent) AND outcome [36; first 30 screened, all unrelated; 6 not screened]
4. PSUR[Title/Abstract] AND (regulatory outcome OR product information OR label change) AND European [5]
5. periodic safety update report AND (frequency OR interval OR submission) AND (EURD OR "reference dates") [1]
6. PRAC AND (PSUR OR PSUSA) AND (nationally authorised OR national) [0]
7. "periodic safety update report"[Title/Abstract] OR "periodic safety update reports"[Title/Abstract] OR PSURs[Title/Abstract] OR PSUSAs[Title/Abstract] [58]
8. PSUSA [1]

Screening by title: 89 unique records (queries 4 and 5 are contained in 7; 3 and 7 share none). The nearest items were the four cited in the paper as [2] to [5] (PMIDs 23549148, 38390565, 22706615, 40024970), a study of assessors' comments on the quality of reports (PMID 26175055), and a one-product review of reports (PMID 28918379). None examined whether one assessment's outcome predicts the next. Not searched: Embase, Scopus, Google Scholar, the regulators' catalogue of studies. Details: posthoc/literature_search_23dec.json.

## S5. Sources, hashes and archived copies

| Reference | Content hash (SHA-256) | Nearest Internet Archive snapshot found on 23 December 2026 (timestamp) |
|---|---|---|
| [1] PSUR overview page | not recorded | web.archive.org/web/20261221062031/ (21 December 2026, after our access) |
| [7] single-assessment JSON file | bf31cb59d90582c1f1e10ec4485cb49a46a3c05ead54d7622ab240d36aca664d | web.archive.org/web/20261021224954/ (21 October 2026, before our download; content may differ) |
| [9] annual report 2019 (PDF) | 04a0fb72c4fa9e54fe5b3c9c60cc8f2e5517dc9b1d144d5ad0d228a49f2f9272 | web.archive.org/web/20261104053556/ |
| [10] annual report 2024, human medicines | de03934a58004a78e2311730cd81cae7376942817e6b4ff88465e816cb0c5aac | web.archive.org/web/20261210073728/ |
| [11] annual report 2025, human medicines | b364e2335f728e0a7f4e1e2f246520cb8b242c0928c0be01da1bd76d9e35e446 | web.archive.org/web/20261210073728/ |

Each snapshot address is the reference URL appended after the timestamp. Snapshots were found by a read-only availability query; none was created by us. Where a snapshot date differs from our access date, the hash is the identity check, and the page was last re-read on 23 December 2026 with identical hashes for [10] and [11] (posthoc/recheck_annual_23dec.json: 30 transcribed values compared, 0 differences). Archived copies of our own downloads are to be placed in the data deposit [OWNER TO CONFIRM].

## S6. Limitations by class

F = fixed in the paper; H = needs a person (step prepared); X = fundamental (cannot be removed by this study).

| Limitation | Class |
|---|---|
| Association explained by differences between entries | F (post hoc shuffle, random-intercept model with and without covariates) |
| Margin chosen after totals seen | F (disclosed; no link to interval policy claimed) |
| Finalisation year estimated | F (range over lags) |
| Annual-report figures not re-checked | F (re-checked 23 December 2026) |
| Literature search thin | F for PubMed (S4); H for Embase, Scopus, Google Scholar, regulators' catalogue |
| "Next" record may not be the next assessment (file about 89 to 94% complete); web-page outcomes may differ from the file | H (check of 40 sampled pairs, not yet done); X for missing or renumbered assessments that cannot be identified |
| No independent person has reviewed the paper; single AI wrote protocol, code and paper | H |
| Owner facts: authors, ethics, funding, competing interests, deposit | H |
| Shuffle test has low power with short runs | X |
| Bootstrap treats entries as independent; substances related through class | X |
| Substance, interval and previous outcome confounded | X |
| "Variation" is not clinical importance; signals and referrals unseen | X |
| Entries split, merged or renumbered lose history | X |
| National-only scope | X |
| Interval coverage of the random-intercept profile intervals not evaluated | X (simulation Wald coverage 83 to 88%) |

