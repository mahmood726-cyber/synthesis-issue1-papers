# Supplement, study 92

## S1. Run record
- Frozen set (hash file `PROTOCOL.sha256`): `PROTOCOL.md`, `code/common.py`, `code/prepare.py`, `code/analyse.py`, `code/labelsheet.py`, `tests/test_all.py`. Pre-freeze disclosure (`PROTOCOL_POSTHOC.sha256`): `PROTOCOL_POSTHOC.md`. Amendment 1 (`PROTOCOL_POSTHOC_2.sha256`): `PROTOCOL_POSTHOC_2.md`, `code/amend1.py`, `code/run_amended.py`, `tests/test_amend1.py`. All three hash files are verified by `tests/test_paper.py`.
- Inputs: the CTIS public list and trial records pulled on 25 and 26 December 2026 (13,112 trials, all retrieved) and the AACT flat files of the ClinicalTrials.gov snapshot of 17 December 2026 (`studies.txt`, `sponsors.txt`, `id_information.txt`; the first two are byte-identical to the files in the dated AACT download, the third was extracted from the same dated archive and compared by hash). SHA-256 values of every input are in `results/data_manifest.json`.
- Commands (study folder): `python -I code/run_amended.py data <aact_dir> data results`; `python -I code/analyse.py data results 2026-12-17`; `python -I code/labelsheet.py data results/results.json human_check human_check_PRIVATE`; `python code/figures.py results/results.json figures`; `python code/manifest.py ...`. The first (superseded) run used `code/prepare.py` directly. Start and end times (UTC) are in `logs_frozen/`.
- The label-sheet key folder was never opened by the drafter.

## S2. Full specification grid (primary gold definition, 10-fold cross-fitting)
Precision at the highest threshold with recall of at least 0.8, at twin prevalence 0.5 and 0.2; break-even prevalence for precision 0.90; AUC of positives against removal negatives (a positive counts as missed if its best candidate is wrong); top-1 accuracy among trials with a known twin; literal precision at recall 0.8 (every trial has a twin, no removal).

| Feature set | Fold seed | Precision at 0.5 | Precision at 0.2 | Break-even prevalence | AUC | Top-1 accuracy | Literal precision |
|---|---|---|---|---|---|---|---|
| Title only | 0 | 0.927 | 0.785 | 0.401 | 0.932 | 0.968 | 0.987 |
| Title only | 1 | 0.927 | 0.784 | 0.401 | 0.932 | 0.968 | 0.987 |
| Title only | 2 | 0.927 | 0.785 | 0.400 | 0.932 | 0.968 | 0.987 |
| Title word overlap (Jaccard) only | 0 | 0.832 | 0.570 | 0.663 | 0.866 | 0.939 | 0.983 |
| Title word overlap (Jaccard) only | 1 | 0.832 | 0.570 | 0.663 | 0.866 | 0.939 | 0.983 |
| Title word overlap (Jaccard) only | 2 | 0.832 | 0.569 | 0.664 | 0.866 | 0.939 | 0.983 |
| Five title similarities | 0 | 0.943 | 0.833 | 0.324 | 0.935 | 0.965 | 0.987 |
| Five title similarities | 1 | 0.944 | 0.835 | 0.320 | 0.935 | 0.965 | 0.987 |
| Five title similarities | 2 | 0.944 | 0.836 | 0.318 | 0.935 | 0.965 | 0.987 |
| Titles and sponsor | 0 | 0.940 | 0.823 | 0.340 | 0.936 | 0.968 | 0.988 |
| Titles and sponsor | 1 | 0.941 | 0.824 | 0.337 | 0.936 | 0.968 | 0.988 |
| Titles and sponsor | 2 | 0.940 | 0.823 | 0.340 | 0.936 | 0.968 | 0.987 |
| Titles, sponsor and start year (primary) | 0 | 0.943 | 0.829 | 0.329 | 0.942 | 0.972 | 0.988 |
| Titles, sponsor and start year (primary) | 1 | 0.942 | 0.827 | 0.332 | 0.942 | 0.972 | 0.988 |
| Titles, sponsor and start year (primary) | 2 | 0.942 | 0.827 | 0.332 | 0.942 | 0.971 | 0.988 |
| Titles, sponsor and start year (2-year window) | 0 | 0.942 | 0.825 | 0.335 | 0.941 | 0.971 | 0.988 |
| Titles, sponsor and start year (2-year window) | 1 | 0.942 | 0.826 | 0.333 | 0.941 | 0.971 | 0.988 |
| Titles, sponsor and start year (2-year window) | 2 | 0.942 | 0.828 | 0.331 | 0.941 | 0.971 | 0.988 |

**Other gold definitions** (fold seed 0): each route alone as the only known link; trials with a link by another route only are outside the evaluation, and their twins remain in the pool as possible negatives, which lowers precision.

| Gold definition | Feature set | Trials | Precision at 0.5 | Precision at 0.2 | Break-even prevalence |
|---|---|---|---|---|---|
| Route A (ClinicalTrials.gov cites CTIS number) | Title only | 5,024 | 0.934 | 0.799 | 0.375 |
| Route A (ClinicalTrials.gov cites CTIS number) | Titles, sponsor and start year | 5,024 | 0.943 | 0.829 | 0.329 |
| Route B (CTIS lists NCT) | Title only | 4,991 | 0.920 | 0.773 | 0.425 |
| Route B (CTIS lists NCT) | Titles, sponsor and start year | 4,991 | 0.937 | 0.819 | 0.350 |
| Route C (EudraCT transition) | Title only | 1,964 | 0.929 | 0.784 | 0.396 |
| Route C (EudraCT transition) | Titles, sponsor and start year | 1,964 | 0.944 | 0.827 | 0.330 |

## S3. Amendment 1 and the first run
The first frozen run used the hashed code unchanged. In it, when a ClinicalTrials.gov record cited a 3-part CTIS-style number and the public list held several trials with that prefix (for example `-00` and `-01`), one trial was chosen by Python set iteration order, which changes between runs. The defect was found by comparing the first run's links with those of the kill test, which differed in 7 route-A pairs (the kill-test link files were not kept, so this count was read at the time and cannot be re-derived from the stored files; the differences between the first and amended runs, 13 and 10, can) (`PROTOCOL_POSTHOC_2.md` says three pairs; that was the length of the listing shown, not the number of differences; the hashed file was not edited). The amendment attaches such a citation to every listed trial with the prefix. The first run's results are in `results/frozen_v1/` and were seen before the amendment was written. The matcher results moved by at most 0.006 in any quantity shown below.

| Quantity | First run | Amended run (reported) |
|---|---|---|
| Known-link pairs (union) | 8,404 | 8,414 |
| CTIS trials with a known link | 8,345 | 8,355 |
| Completeness (share of 13,112) | 63.6% | 63.7% |
| Precision at prevalence 0.5 | 0.941 | 0.943 |
| Precision at prevalence 0.2 | 0.827 | 0.829 |
| Break-even prevalence | 0.334 | 0.329 |
| Implied prevalence among unlinked trials | 0.342 | 0.341 |
| Unlinked trials above the threshold | 1,427 | 1,419 |

## S4. Novelty search record
See `NOVELTY.md`: PubMed (26 queries), Europe PMC (12 queries) and two web searches, 2015 onward; abstracts of seven neighbouring studies were read and are cited. Not searched: Embase, Scopus, Web of Science, Google Scholar, preprint full text, the ctrdata documentation, EMA and HMA reports, ICTRP documentation, conference abstracts, non-English literature, OpenAlex. No measurement of CTIS to ClinicalTrials.gov link completeness and no CTIS-era matcher benchmark was found; this is not proof of novelty.

## S5. Reporting items (STROBE, with RECORD items)
| Item | Where |
|---|---|
| Study design, setting, dates (STROBE 1 to 5) | Methods, Data; S1 |
| Participants and data sources (STROBE 6; RECORD 6.1 to 6.3) | Methods, Data and Known links |
| Variables and definitions (STROBE 7; RECORD 7.1) | Methods, Known links; `PROTOCOL.md` section 6 |
| Bias (STROBE 9) | Methods (removal negatives, time split); Limitations |
| Study size (STROBE 10) | Results, Data (census of the public list) |
| Quantitative variables and grouping (STROBE 11) | Methods, Link completeness |
| Statistical methods (STROBE 12; RECORD 12.1 to 12.3) | Methods, Prevalence-aware evaluation and Further analyses |
| Missing data and linkage quality (RECORD 12.2, 12.3) | Results, Data; Limitations 2 and 3 |
| Descriptive and main results (STROBE 14 to 16) | Results, Tables 1 to 5 |
| Other analyses (STROBE 17) | Results, Sensitivity, Time split, Strata |
| Key results, limitations, interpretation (STROBE 18 to 20) | Discussion, Limitations |
| Funding (STROBE 22), availability of data and code (RECORD 22.1) | Declarations |

## S6. Human label sheet (not filled)
`human_check/label_sheet.csv` has 110 blinded pairs: 40 trials without a known link scoring above the threshold, 30 below it from the 1,000 best-scoring trials under the threshold, 20 from all lower-ranked trials, and 20 known links; order shuffled; no score, stratum or gold flag on the sheet. Rules for two independent raters are in `human_check/INSTRUCTIONS.md`. The key is held in a separate git-ignored folder. Nothing on the sheet has been rated by a human; the paper therefore makes no claim of human-validated precision.

## S7. Pre-freeze (kill test) figures against the frozen run
The kill-test figures were produced by the drafter (an AI assistant) on the same raw data with a different design (repeated 70/30 splits; recall counted only for trials whose twin was in the candidate block) and are not an independent check.

| Quantity | Kill test | Frozen run (amended) |
|---|---|---|
| Known-link pairs (union) | 8,405 | 8,414 |
| CTIS trials with a known link | 8,346 | 8,355 |
| Literal precision at recall 0.8, titles, sponsor, year | 0.988 | see S2 |
| Precision at recall 0.8, prevalence 0.5 | 0.94 | 0.943 |
| Precision at recall 0.8, prevalence 0.2 | 0.83 | 0.829 |
| AI-judged real twins among 50 candidates above the threshold | 48 | not repeated |
