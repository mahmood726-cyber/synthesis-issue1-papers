# Study 90: publisher-level deposit of clinical-trial numbers in Crossref, compared with PubMed ClinicalTrials.gov links

Analysis plan, written and frozen on 26 December 2026 by an AI assistant for the owner. **This is a post-hoc-disclosed plan, not a pre-registration.**
Nothing has been published or sent. The study is descriptive: no hypothesis is tested and no verdict rule is attached to any estimate, except the two stability criteria and the two control criteria in section 8, which only decide how results are worded.

## 1. What was seen before this plan was frozen
A kill test (`KILL_TEST_25dec.md`, 25 to 26 December 2026) was run on a pilot pull of PubMed records with publication year 2022 (full census) and random samples of 2,000 DOIs for 2018, 2020 and 2024. Every number in that file is pre-freeze and is listed in `PROTOCOL_POSTHOC.md` (hashed separately, written before the frozen run). The frozen run uses a **new pull** (publication year 2025 census plus samples for 2016 to 2024) made after the hash file was written. The year 2025 was not looked at before freezing. Consequently the design, the specification grid, the publisher threshold (n >= 100) and the headline question are informed by the pilot and are not blind. What is new in the frozen run: the year 2025 data, the years 2016, 2017, 2019, 2021, 2023 and 2025, the [edat] window, the registry-DOI definition, the journal-level shares for 2025 and the concordance and reverse controls re-drawn for 2025.
The code was tested on synthetic data only (`tests/test_all.py`).

## 2. Question and primary estimand
Among PubMed records with publication year 2025 that carry a ClinicalTrials.gov secondary-source link (`"clinicaltrials.gov"[si]`), what proportion has a deposited `clinical-trial-number` entry in its Crossref record, by publisher (Crossref member ID)? Publishers with at least 100 eligible records are shown individually with Wilson 95% intervals; the rest are pooled. The overall proportion is secondary and is described as a composition-weighted figure, not as a parameter.

## 3. Precedents and what is new
Neighbouring work (linking registrations to publications, registry numbers in full text, Crossref metadata completeness in general) is in `NOVELTY.md`. The Crossref `clinical-trial-number` field, as a deposited publisher-level property compared against an independent PubMed link, was not found measured. The search was incomplete (see `NOVELTY.md`); OpenAlex and Google Scholar could not be searched.

## 4. Data (open; no keys, no secrets)
- PubMed through NCBI E-utilities: `esearch` by month (`"clinicaltrials.gov"[si] AND <year>/<mm>/01:<year>/<mm>/<last>[dp]`), then `esummary` for DOI, publication types, journal, ISSN.
- Crossref REST API (`/works`, `filter=doi:...`, `select=DOI,clinical-trial-number,publisher,member,type`). The public pool is used; no contact address is sent. DOIs containing a comma are looked up one by one.
- Europe PMC is used only in the novelty search. No Cochrane study-level data. No Retraction Watch data. Raw pulls are stored in `data/` (git-ignored); SHA-256 values and the pull time are in `data/manifest_*.json` and are copied into `results/results.json` metadata. Third-party raw data are not committed; `code/pull.py` re-downloads them.
- Terms: Crossref metadata are described by Crossref as open and free to reuse; NLM/PubMed data are public. The exact licence wording is to be confirmed by the owner before submission ([OWNER TO CONFIRM]).
- PubMed provenance of `[si]` (Step 0 finding, from NLM documentation read on 26 December 2026): DataBank and accession-number elements are "populated if this information appears in the journal article", with some NLM global maintenance, and are not edited or verified. They are not derived from Crossref. Independence from the Crossref field is therefore assumed, not proven; a publisher feed could feed both. The zero-deposit cells of large publishers that nonetheless have PubMed links are the empirical check.

## 5. Population and years
- Primary: publication year 2025 by `[dp]` (the most recent complete year at freeze, pulled 26 December 2026), census of all PubMed records with the link and a DOI.
- Time course: years 2016 to 2024. For each, all PubMed records are listed and a random sample of 2,000 DOIs (seed 20261226 + year) is looked up in Crossref.
- Exclusions fixed in advance, all counted and reported, none imputed: no DOI in PubMed; DOI not found in Crossref. The primary denominator is records found in Crossref.

## 6. Definitions
- Deposited (primary): the Crossref record has at least one `clinical-trial-number` entry.
- Deposited, NCT-pattern: any entry whose number matches `NCT` plus eight digits.
- Deposited, ClinicalTrials.gov registry DOI: any entry whose `registry` is `10.18810/clinical-trials-gov`.
- Publisher: Crossref member ID (name from the record). Journal: the PubMed journal abbreviation within the member.
- Large publisher: at least 100 eligible records in the primary year.

## 7. Analyses (all reported; none chosen after seeing results)
Primary: per-publisher proportion, Wilson 95% CI, for 2025; pooled "other" row; number of publishers; counts in classes (>= 70%, < 5%, in between, exactly zero) and the share of records in each class.
Secondary:
1. Time course 2016 to 2025: overall and for the four publishers with the most records in 2025.
2. Journal level, large publishers, 2025: number of journals with at least one deposit; journals with at least 5 records and zero deposits; journals with at least 5 records and deposit rate >= 80%; share of the publisher's deposits from those journals; share from its five journals with most deposits. Individual journals are shown only with n >= 20.
3. Registry among deposits (2025): counts by registry DOI, number with a ClinicalTrials.gov registry DOI, number with an NCT-pattern number.
4. Consequence: the share of PubMed-linked records that a Crossref-only linker would miss (1 minus the overall proportion); concentration of deposits (largest one, two, three depositors share).
5. Concordance and reverse controls (section 8).
Specification grid for the 2025 overall proportion and for the per-publisher ranks: S1 all with a DOI; S2 found in Crossref (primary); S3 NCT-pattern; S4 PubMed publication type includes "Journal Article"; S5 excluding Review, Meta-Analysis, Systematic Review, Published Erratum, Comment, Editorial, Letter; S6 Crossref type `journal-article`; S7 ClinicalTrials.gov registry DOI; S8 the [edat] window instead of [dp] (new PubMed pull, DOIs not already looked up are added); S9 grouping by publisher name instead of member ID.
No significance tests. The Wilson interval treats records as independent; clustering by journal is not modelled (stated as a limitation).

## 8. Criteria that decide wording only
- Stability: the overall 2025 proportion moves by less than 1 percentage point across S1 to S8, and Spearman's rho between each specification's per-publisher proportions and the primary ones is at least 0.95 across the large publishers. If either fails, the paper says so and does not call the estimate definition-insensitive.
- Positive control (join and parse): among a random 300 deposited records, with at least one NCT-pattern number, the Crossref NCT set equals the PubMed ClinicalTrials.gov DataBank set in at least 85%. If not, the deposits are described as not reliably matching PubMed.
- Reverse control: among Crossref journal-articles of 2025 with a deposited ClinicalTrials.gov number found in PubMed (server-side random sample, 4 x 100, de-duplicated), the share carrying the PubMed link is reported; no threshold, the unlinked share is described as unexplained.
- Negative control: the eight publishers with 0 deposits among at least 100 records in the pilot are reported separately for 2025. No threshold.

## 9. Software and failure handling
Python 3.13, standard library for pulls and analysis; matplotlib only for figures. Backoff on 429/5xx; HTML error pages and truncated payloads raise and are retried, then fail closed. Every month must return at least one record and fewer than 9,999. `esummary` must return every requested PMID. Crossref responses must have status `ok`. Seeds: 20261226 plus year; concordance sample seed 20261226. The Crossref `sample` parameter is server-side random and cannot be seeded; the sampled DOIs are saved and hashed.

## 10. Reporting and ethics
Aggregate metadata only; no individual authors. Publishers are named with counts and intervals and described as metadata completeness, not as non-compliance. A right of reply is to be offered to the largest zero-deposit publishers before submission ([OWNER TO CONFIRM]: this is a human step not yet done). The owner's roles (journal editor; Cochrane) are declared in the manuscript; no Cochrane study-level data used. Reporting guideline: STROBE-style description for a cross-sectional metadata study; a RECORD-like item list is in the supplement.

## 11. Known threats
Crossref deposits can be added later (snapshot dated by pull time); deposit date of the field is not observable; PubMed links may share a publisher feed with Crossref; ClinicalTrials.gov dominates (other registries are a stratum); few records per small publisher; composition shifts drive year-to-year changes; DOI-join misses; records in PubMed without DOI are lost; the unit of the Wilson interval ignores clustering by journal; samples for 2016 to 2024 give wide intervals at publisher level.
