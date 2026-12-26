# PLAN_DRAFT (not frozen): Publisher-level Crossref deposit of clinical-trial numbers vs PubMed registry links

Status: DRAFT 26 Dec 2026. Not registered, not frozen. All numbers in KILL_TEST_25dec.md were seen before this plan (pre-freeze); the frozen protocol must say so and re-pull data after freezing.

## Question and primary estimand
Of PubMed records published in a fixed window that carry a ClinicalTrials.gov secondary-source link, what proportion have a deposited `clinical-trial-number` in the Crossref record, by publisher (Crossref member ID)? Primary: per-publisher proportion for publication year 2024 (most recent complete year at freeze time; to be confirmed), Wilson 95% CI, publishers with n>=100 shown individually, others pooled as "other (k publishers)". Overall proportion is secondary, not the headline.

## Secondary
1. Time course: same proportion for 2016-2025 by year, large publishers.
2. Journal-level switch: share of deposits coming from journals with >=80% deposit, per publisher; journals with zero deposits.
3. Registry stratum: ClinicalTrials.gov vs other registries (ISRCTN, ChiCTR etc.) in the deposited set.
4. Consequence: among Crossref-deposited records, the reverse link rate to PubMed [si]; and what share of the PubMed-linked set a Crossref-only linker would miss (equals 1 - overall proportion).
5. Concordance of the deposited number with the PubMed DataBank number (exact set match).

## Design
- Data: NCBI E-utilities (esearch by month, esummary/efetch), Crossref REST (filter=doi:..., select fields), pulled once after freeze, pull date recorded; raw JSON archived.
- Population: PubMed `"clinicaltrials.gov"[si]` records in window, with DOI. Exclusions pre-specified: no DOI; DOI absent from Crossref (reported as count, not imputed).
- Definition of deposit: any `clinical-trial-number` entry on the Crossref record; sensitivity: NCT-pattern only; ClinicalTrials.gov registry DOI only.
- Specification grid (all reported, none chosen post hoc): denominator all-with-DOI / found-in-Crossref; pubtype Journal Article only; excluding review, meta-analysis, erratum, comment, editorial, letter types; Crossref type journal-article; grouping by member ID vs publisher name; [dp] vs [edat] window. Stability criterion: overall proportion moves by <1 percentage point across the grid and the rank order of the large publishers is unchanged.
- Positive control (as in kill test): reverse-direction sample from Crossref `has-clinical-trial-number:true` (sample=100 calls, pooled, dedup) and efetch concordance on random deposited and non-deposited samples. Negative control: publishers with zero deposits in the pilot.
- Software: Python 3.13 scripts committed with the protocol; seed fixed; request backoff on 429/5xx; fail closed on malformed responses (HTML error pages) and verify >0 rows per month.

## Step 0 before freeze (blocking)
1. Repeat novelty search with OpenAlex under an owner-held free key, Google Scholar, OSF, medRxiv; read in full 43234281, 40585158, 39891272, 35362331.
2. Establish PubMed [si] provenance from NLM documentation (publisher XML vs extraction) and state the independence assumption.
3. Read the Crossref 2016 trial-linking blog/doc and the Crossref schema documentation for the field, to describe how the field is meant to be deposited.
4. Check licence/terms for Crossref and NLM metadata reuse (both stated open; confirm wording).
5. Decide the 2024 vs 2025 window against pull date.

## Reporting and ethics
- Aggregate metadata only; no individual authors. Publishers named with counts and intervals as metadata completeness, not as non-compliance; offer right of reply to the largest zero-deposit publishers before submission.
- Journal-level tables aggregated or shown only for journals with n>=20, to avoid singling out small journals.
- Declare the owner's Cochrane role (see memory: declare as an interest) where relevant; no Cochrane study-level data used.

## Known threats to validity
Crossref deposits can be added later (snapshot); PubMed [si] may depend on publisher feeds; publishers with few records have wide intervals; ClinicalTrials.gov dominance; DOI-join misses (about 0.1% in pilot); composition shifts drive year-to-year changes (e.g. Springer 10.8% to 22.5% to 17.0% in pilot samples).

## Deliverable
One short methods paper (E156-style summary plus full tables), with a reusable script that reports deposit coverage by publisher for any year.
