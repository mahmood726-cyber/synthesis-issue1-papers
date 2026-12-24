# Supplement: age and sex tags in PubMed records of trials with one-sided eligibility

## S1. Departures from the protocol

The frozen code was run unchanged on 17 December 2026 (records download 23:37 UTC, analysis complete 23:44 UTC). No technical fix was needed and there are no departures from the protocol. The analyses described as post hoc in the article were added after the main results had been seen. They are descriptive, and no decision rule was applied to them.

## S2. Post hoc analyses

1. First reason for ineligibility of the records of trials without a selected report (the first rule of the report rule that excludes the record). Counts are record-trial pairs: not returned by PubMed, 0; no MEDLINE status, 1816; no MeSH headings, 0; another or no registry number, 2239; excluded publication type, 1627; excluded title, 555; completion date missing, 615; published before the month of primary completion, 780.
2. For reports lacking an implied tag: whether the record carried no age or sex tag at all, the opposite sex tag, an adult age tag or no Humans tag.
3. Crude proportions among reports published 2019 to 2022 and by publication year, and a description of the reports by indexing method.
4. Percentile bootstrap interval for the primary proportion, resampling journals (4000 replicates, seed 20261217).
5. Added 18 December 2026 after an independent panel review (code/posthoc_18dec.py, results/posthoc_18dec.json): (a) the proportion lacking an implied tag by publication period and method; (b) the primary and co-primary analyses with the completion-date rule not applied to trials without a primary completion date; (c) for reports lacking an implied tag, a keyword search of title and abstract for words naming the trial's group. The word lists were written before the search was run, are liberal (for example school, aged) and are in the script; abstracts were fetched into memory and not stored. This is a proxy for what a title-and-abstract indexer could tag, not a reading of the paper.
6. Added 23 December 2026 after a fresh review (code/posthoc_23dec.py, results/posthoc_23dec.json; committed inputs only, no download): for automated reports of male-only trials, the MeSH headings other than check tags among the 32 reports lacking Male and the 206 carrying it, and the number of each group carrying any of 11 prostate or andrology headings (Androgen Antagonists; Erectile Dysfunction; Hypogonadism; Infertility, Male; Prostate; Prostate-Specific Antigen; Prostatic Hyperplasia; Prostatic Neoplasms; Testicular Neoplasms; Testosterone; Urogenital Neoplasms). The list was chosen after seeing the main results and is not exhaustive. Result: 1 of 32 and 55 of 206. Commonest headings among the 32: Double-Blind Method 5; Prospective Studies 4; Treatment Outcome 4; Exercise Therapy 3; Healthy Volunteers 3; Obesity 3; Sleep 3. Commonest among the 206: Prostatic Neoplasms 31; Cross-Over Studies 30; Double-Blind Method 26; Treatment Outcome 26; HIV Infections 23. This is descriptive and does not explain why the 32 lacked the tag.

## S3. Reporting checklist (STROBE, cross-sectional studies)

| Item | Where |
|---|---|
| 1a Design in title | Title: cross-sectional study |
| 1b Structured abstract | Abstract |
| 2 Background and rationale | Introduction |
| 3 Objectives | Introduction, last paragraph |
| 4 Study design | Methods, Design and protocol |
| 5 Setting, dates | Methods: registry and PubMed read on 17 December 2026 |
| 6 Participants, eligibility, sources | Methods, Trials and reports |
| 7 Variables | Methods, Variables and outcome |
| 8 Data sources and measurement | Methods, Variables and outcome; indexing method read from the PubMed record |
| 9 Bias | Methods (report rule that ignores tags); Limitations |
| 10 Study size | Whole eligible population, no sampling (Results) |
| 11 Quantitative variables | Eligibility groups defined by registry age and sex fields (Methods) |
| 12a Statistical methods | Methods, Analysis |
| 12b Subgroups and interactions | By eligibility group (Table 2) |
| 12c Missing data | Trials without an eligible report counted in Figure 1 |
| 12d Loss to follow-up | Not applicable |
| 12e Sensitivity analyses | Table 3 |
| 13 Participants at each stage | Figure 1 |
| 14 Descriptive data | Table 1 |
| 15 Outcome data | Table 2 |
| 16 Main results | Results; Tables 2 and 3 |
| 17 Other analyses | Post hoc analyses (Results, S2) |
| 18 Key results | Discussion, first paragraph |
| 19 Limitations | Discussion, Limitations |
| 20 Interpretation | Discussion |
| 21 Generalisability | Limitations (one registry, MEDLINE only) |
| 22 Funding | Declarations |

## S4. Second implementation: detail

A second program was written by a separate instance of an AI model from the protocol text, without sight of the study code, with its own download. It reproduced the primary verdict and the number of automatically indexed reports lacking a tag (106), but not every count: it selected a report for 11,322 trials, not 10,948 (automated 106 of 1952; co-primary difference 4.5 points, 95% CI 2.3 to 6.7). Of its 483 additional trials, 390 had no primary completion date in the registry, which the protocol does not say how to handle (the study code excluded them, the second program did not apply the date rule); most others reflect a different reading of the publication date. On the 10,839 trials chosen by both programs the outcome agreed for 10,835. This is a check of the computation, not an independent human replication. Code and results: verify2/.
