# PLAN_DRAFT (NOT frozen, NOT registered): batch-decomposed retraction epidemiology

Status: draft after kill test KILL_TEST_25dec.md (GO-weak). Every number in the kill test is pre-freeze and exploratory; this plan must not be read as pre-specified for those numbers. Freeze only after Step 0 below, with a date-stamped, hash-pinned data snapshot.

## Step 0 (before any freeze)
1. Repeat novelty search with an OpenAlex key (owner to obtain; none created here), Google Scholar, OSF/MetaArXiv, medRxiv, Crossref and Retraction Watch blogs. Re-read PPR1302049, PPR1306534, PPR1355647 for later versions; if any reports the all-retraction same-journal-day batch share plus batch-removed cohort incidence, stop or reframe.
2. Resolve the Retraction Watch/Crossref licence and citation requirement in writing.
3. Pin the snapshot: download date, Crossref commit id, SHA-256. Rerun the stability check on a second later snapshot (late cataloguing).
4. Owner check on authorship and disclosure rules (journal-board overlap) before submission.

## Question and estimands
- Primary (named): share of retraction notices that fall in same-journal same-day batches of >=20 notices.
- Secondary 1: cohort-aligned 4-year (and 2-year) retraction incidence per 10,000 articles by original-year cohort 2010-2022, with and without batch notices; report the ratio of the 2022 to 2012 cohort and 2020 to 2012 cohort.
- Secondary 2: median latency, batch vs non-batch, as a descriptive stratified comparison only (not a headline; see kill test section 5).

## Data
Retraction Watch via Crossref GitLab (Nature == "Retraction" only); OpenAlex group_by counts of `type:article` by publication_year; no study-level OpenAlex pulls needed. No Cochrane study-level data. No registry or secret data.

## Definitions to fix at freeze
- Journal key: lower-cased, whitespace-normalised Journal string (check ISSN/DOI-prefix consolidation as a robustness step: name variants such as "Tumor Biology (Tumour Biology) - official journal ..." exist).
- Batch: >=20 same-journal same-day; sensitivity grid: >=10, >=50; publisher-day; journal +-3-day window; exclusion of day-1 dates.
- Primary population: all retractions; mandatory strata: conference vs non-conference, PubMed-linked, retraction year >=2015. Non-conference numerator for any OpenAlex-denominated incidence.
- Cohorts: original year 2010-2022 (4-year window complete to 2026-12-17); later cohorts excluded.

## Analysis
- Journal-level cluster bootstrap (>=2000 reps) for the primary share and the incidence ratios; report the full definition grid as the main stability display, not a single number.
- Null: uniform-within-journal-year date shuffle plus a stronger null that preserves each journal's weekday pattern; synthetic injection recovery.
- Positive controls pre-listed by journal/date from the data (not memory) and confirmed against the publisher's public statement, with sources cited.
- Latency: within-retraction-year, matched on publisher and publication year (as PPR1306534 does for its tag), with event-level (batch-day) unit; report heterogeneity across years; no pooled headline unless sign-stable.
- Decomposition table: batch notices by publisher and by article type (conference vs journal), aggregates only.

## Pre-set decision rules
- Stop if any later preprint reports the same estimands with the same data.
- Report as a null/limited finding if the primary share under publisher-day, >=10 and >=50 definitions spans a range wider than a factor of 3 in the non-conference stratum without a clear explanation.
- Do not describe batches as misconduct, paper mills or fraud; report as "same-day notice clusters".

## Outputs and ethics
- Aggregates only; no naming of individual papers or unretracted papers. Named publishers only for events already publicly documented by the publisher.
- Deliver: manuscript draft, code, snapshot hash, batch-flag table (journal-day keys and counts only) as a reusable resource if licence permits.
- E156 body only after results are frozen; leave the workbook YOUR REWRITE sections untouched.

## Risks
Topic occupied by fast 2026 preprints; RW late-cataloguing; definition dependence of the trend artefact (2.5x to 7.1x residual); latency not sign-stable; OpenAlex `is_retracted` includes notices; OpenAlex budget requires a key.
