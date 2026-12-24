# Supplement: protocol departures, searches and STROBE checklist

## S1. Departures from the protocol and findings after the results were seen

The frozen files (PROTOCOL.sha256) were verified unchanged on 23 December 2026 (all entries OK) before this was written. No frozen file, rule, code or result was changed. Two items arose after the results were seen:

- D1. The frozen visibility rule does not search footnotes in the back matter. A second parser that does (and reads every footnote outside reference lists) disagreed with the frozen parser on 26 files, all with a "Change history" footnote stating that the article has been retracted. Taking the second parser's value on all 27 disagreements changes U from 88.5% to 88.4% and changes the reason contrast (C3) from equivalent within margin to inconclusive; the publisher (C1) and time (C2) verdicts do not change. The as-run results are the pre-specified result; the alternative is a sensitivity analysis. The sentence-level classification of all 27 files is in results/disagreements_classified.md and the recomputation in docs_code/flip_effects.py and results/flip_effects.json.
- D2. Secondary quantities not written by the frozen analysis (U among records not themselves retraction notices; U by Retraction Watch match; Arm A minus Arm B difference; plain-text marker share) were computed by a separate script, docs_code/extra_results.py (results/extra.json). The protocol listed a sensitivity analysis for records that are themselves retraction notices without specifying the output; this is it.

- D4. Post hoc sensitivity analyses added after a fresh review (23 December 2026), computed by code/posthoc_batch_sensitivity.py from results/flags.csv and data/strata.csv (results/posthoc.json): U among Retraction Watch-matched records as run and with the 26 footnote cases counted; Hindawi files by year of first retraction; and the publisher contrast after excluding Hindawi files retracted in 2023. The records carry a retraction year but no batch identifier, so a single mass-retraction batch is not identifiable and the year is used instead. None of these is in the protocol; none changes a pre-specified result. The upper limit of the reason contrast with the 26 footnote cases counted is 10.08 against a margin of 10.

Other facts for the reader:
- The run was read in two passes (6,744 records on 18 December 2026; the remaining 12,900 on 22 and 23 December) because the program was restarted; the program is resumable and skips finished records.
- 35 Arm A records and 2 Arm B records returned a network error and were not retried.
- The protocol estimated 5 to 6 hours for the run; it took longer (about 100 records per 4.5 minutes measured early on).
- The freeze on 18 December 2026 was not externally time-stamped, and the protocol and code have not been publicly deposited (owner step).

## S2. Human check

A list of 50 files (25 with no visible statement, 10 with one and 15 where the word "retract" occurs in the searched text but no statement was found; seed 75; identifiers only) is in human_check/human_check.csv, with instructions in human_check/INSTRUCTIONS.md. For each, a person records whether the PMC web page shows the retraction and whether the title, abstract or body states it. It has not been done, no answer was read for this paper, and it will not change any result; agreement counts will be reported when it is done. The person should not read the manuscript first.

## S3. Search for earlier studies (18 December 2026)

PubMed (four query strings combining retraction, full text, PMC, JATS or XML, text mining and language models; one hit, on dental retractions, none on file content); OSF (titles containing "retract": the first 50 of 117 projects and the first 50 of 67 registrations); web search. The exact query strings were not saved. Europe PMC returned HTTP 503 and was not searched; Embase, Scopus and Google Scholar were not searched. Titles and abstracts were read. Nearest items: PMC guidelines on marking retracted articles; a software issue reporting a parser that ignored the PMC retraction link; a dataset of citation contexts from the PMC open-access XML of retracted papers (Illinois Data Bank IDB-8255619) whose retraction status comes from PubMed metadata; five OSF projects on retraction status in records, registries and model behaviour; PMID 38880438 (retraction flags missing across resources). None counted statements inside PMC files. This does not prove that none exists.

## S4. STROBE checklist (cross-sectional studies)

| Item | Topic | Where addressed |
|---|---|---|
| 1 | Title and abstract | Title; Abstract |
| 2 | Background and rationale | Background |
| 3 | Objectives | Background, last paragraph |
| 4 | Study design | Methods: Design, reporting and timing |
| 5 | Setting, dates | Methods: Population; Source of the text |
| 6 | Participants, eligibility | Methods: Population |
| 7 | Variables | Methods: Definitions; Strata |
| 8 | Data sources and measurement | Methods: Source of the text; Definitions; Strata |
| 9 | Bias | Methods: Pilot reuse; Limitations |
| 10 | Study size | Methods: Population; Results: Retrieval (census, no sample-size calculation; precision requirement stated) |
| 11 | Quantitative variables | Methods: Strata; Analysis |
| 12 | Statistical methods | Methods: Analysis |
| 13 | Participant numbers and flow | Results: Retrieval; Arm B |
| 14 | Descriptive data | Results: Secondary results; Table 2 |
| 15 | Outcome data | Results: Primary result |
| 16 | Main results with precision | Abstract; Table 1 |
| 17 | Other analyses | Results: Secondary results; Plain-text marker; Agreement of the two parsers |
| 18 | Key results | Discussion, first paragraph |
| 19 | Limitations | Limitations |
| 20 | Interpretation | Discussion |
| 21 | Generalisability | Discussion; Limitations |
| 22 | Funding | Declarations (owner to confirm) |
