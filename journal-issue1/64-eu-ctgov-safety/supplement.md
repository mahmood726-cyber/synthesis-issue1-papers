# Supplement: protocol departures, searches and STROBE checklist

## S1. Departures from the protocol

No frozen file was changed. All entries are dated 17 December 2026.

- The frozen code also recognised total columns by title ("Total", "Overall", "All subjects", "All participants", "All patients"), although the protocol says the group rules use no names. This affected 5 comparable trials on both registers, at least one column being a study phase, and excluded one trial where the title matched on one register only.
- The frozen code kept a group with no one at risk but with recorded deaths, which excluded two trials that the second program kept.
- Three items listed in the protocol (size of difference, which register is larger, share of structure differences) are not written by the frozen analysis and were computed by a separate reporting script.
- The bound that counts every structure or denominator exclusion as differing is post hoc.
- Added post hoc after an automated review of the draft: death differences by size and direction; comparison with the second program; the trials excluded for a placeholder notice; the table of trial characteristics; an optional second part of the human check (opening the 12 placeholder pages).
- Added post hoc at a second automated review: summed totals in the excluded trials that had tables on both registers, the verdict with the 19 group-structure exclusions added, and the anonymised table of differing trials (Table 3). The script is separate from the frozen code and changes no frozen result.
- The protocol describes the human check as up to 30 differing and 10 agreeing trials; only 5 differed, so the sheet has 15 trials. It has not been completed.

## S2. Human check: known direction of bias

Declared before the results existed. The check samples differing trials far more heavily than agreeing ones, so correcting only what it finds would tend to lower the estimate. The frozen result remains primary; any change after the check must be a rule applied to all trials, with both values reported.

## S3. Search for earlier studies (17 December 2026)

PubMed: "EudraCT ClinicalTrials.gov results discrepancies"; "serious adverse events discrepancies ClinicalTrials.gov publications results database"; "EU Clinical Trials Register results reporting compliance"; "consistency of trial results across multiple registries EU-CTR"; "EudraCT registry entries compared published results adverse events concordance"; "EU Clinical Trials Register" AND "ClinicalTrials.gov" AND (discordance OR inconsistency OR agreement); "results posted both ClinicalTrials.gov EudraCT comparison adverse events deaths trials"; "Trends and variation in data quality on the EU Clinical Trials Register". One web search: studies comparing serious adverse events posted on the two registers. Titles and abstracts were read; full texts were not. A second PubMed search, on the same day, added a comparison of completion status between the two registers (reference 6).

## S4. STROBE checklist (cross-sectional studies)

| Item | Topic | Where addressed |
|---|---|---|
| 1 | Title and abstract | Title; Abstract |
| 2 | Background and rationale | Background |
| 3 | Objectives | Background, last paragraph |
| 4 | Study design | Methods: Protocol and timing; Sample |
| 5 | Setting, dates | Methods: Data sources |
| 6 | Participants, eligibility | Methods: Sample; Comparability |
| 7 | Variables | Methods: Outcomes |
| 8 | Data sources and measurement | Methods: Data sources; Verification |
| 9 | Bias | Methods: Comparability, Verification; Limitations |
| 10 | Study size | Methods: Sample; Outcomes |
| 11 | Quantitative variables | Methods: Outcomes |
| 12 | Statistical methods | Methods: Outcomes |
| 13 | Participant numbers and flow | Results: Sample; Figure 1 |
| 14 | Descriptive data | Results: Sample; Table 1 |
| 15 | Outcome data | Results: Primary and secondary outcomes |
| 16 | Main results with precision | Abstract; Table 2 |
| 17 | Other analyses | Results: Excluded trials; Checks and post hoc analyses; Table 3 |
| 18 | Key results | Discussion, first paragraph |
| 19 | Limitations | Limitations |
| 20 | Interpretation | Discussion |
| 21 | Generalisability | Discussion; Limitations |
| 22 | Funding | Declarations (owner to confirm) |

## S5. Reference resolution

On 23 December 2026 all 11 references were re-resolved programmatically with docs_code/resolve_references.py (ten from PubMed records by PMID, one by DOI from Crossref). Each resolved title contained its expected word and each first author matched. The re-resolved list was identical to the earlier one (references_resolved.json), with no change to any title, journal, year, volume, pages, PMID or DOI. This checks that the identifiers resolve to the cited items; it does not check what each paper says.
