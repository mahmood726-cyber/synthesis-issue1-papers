# Protocol: label changes at the next EU periodic safety assessment after a no-change outcome (study 72)

Version 1.0, 17 December 2026. AI-written; owner approval, external timestamp and the human check are pending. The main analysis has not been run.

## Question
After a European Union periodic safety update report single assessment (PSUSA) ends in "maintenance" (no change to the marketing authorisation), how often does the next PSUSA for the same list entry end in "variation", compared with after a "variation"?

## What was already seen (not blind)
- The overall outcome counts in the EMA file were displayed when the idea was checked: 2,079 maintenance and 685 variation (about 25% variation). The margin below was chosen with that knowledge.
- The pilot listed the outcome values and checked 8 EMA pages, using only entries with one assessment (outside the main sample). No outcome was tabulated by previous outcome, entry or sequence in entries with two or more assessments.

## Prior work (searched 17 December 2026)
No study of this conditional question was found in PubMed, Consensus (first 3 results only), web search, OSF registrations (title and description filters), SHARE or Zenodo. Embase, Scopus, Google Scholar and the HMA-EMA study catalogue were not searched. Related: Ebbers et al. 2011 (Utrecht repository; one assessment period, biopharmaceuticals, changes to product characteristics); Koleva et al. 2020 (doi:10.3897/pharmacia.67.e57134; analgesic PSUSAs 2015-2019); Le et al. 2025 (doi:10.1007/s40264-025-01536-7; PRAC evaluations of antidiabetic drugs); Gordillo-Maranon et al. 2024 (doi:10.3389/fmed.2024.1299190; a tool to set report frequency). Full texts of the first two have not been read; read them before writing.

## Data
EMA website JSON file of PSUSA records, snapshot of 17 December 2026 (2,778 records; SHA-256 in `data/manifest.json`). Reuse: the EMA legal notice allows reproduction for any purpose with EMA acknowledged; third-party material is excluded. Source: European Medicines Agency.

Fields used: `procedure_number` (per EMA, a unique ID for the entry plus the data lock point, YYYYMM), `regulatory_outcome`, `active_substances_in_scope_of_procedure` (sensitivity only), `psusa_url` (checks). EMA publishes no data dictionary for the file. `first_published_date` is not used: most records carry a 2023 date, apparently from a website change.

## Eligibility
- Unit: a pair of consecutive records, by data lock point, with the same entry number.
- Records whose procedure number cannot be read as PSUSA, entry number and data lock point 2012-2026 are excluded (22 records).
- Records with the same entry and data lock point are merged; if their outcomes differ the record is unresolved.
- A record with an outcome other than maintenance or variation (including blank) is unresolved. Pairs never skip over an unresolved record.
- Counted without tabulating outcomes: 2,756 readable records, 1,169 entries, **1,556 eligible pairs from 733 entries** (requirement: at least 300).

## Estimand
Primary: risk ratio = P(next is variation | previous maintenance) / P(next is variation | previous variation), all eligible pairs. Both probabilities, their counts and the difference are reported with it. 95% percentile interval from 10,000 bootstrap resamples of entries (seed 72). This is a descriptive association, not an effect of the earlier outcome.

## Decision rule
Margin 0.60.
- Upper limit below 0.60: "much lower after no change".
- Lower limit above 0.60: "not much lower after no change".
- Otherwise: inconclusive.

Why 0.60: lengthening a report interval from 3 to 5 years, two common settings, removes 40% of assessments. A yield per assessment at least 40% lower after no change is a difference of the same size. This is a judgement, not an established standard; the interval is reported so that readers can apply another. The rule does not say that any interval should change, and whatever the ratio, the absolute probability after maintenance is reported as the share of next assessments that still changed the authorisation.

## Secondary (descriptive; no decision)
1. Mantel-Haenszel risk ratio stratified by months between data lock points (under 24, 24-47, 48 or more); and by year of the later data lock point.
2. The primary figures within each of those gap bands.
3. Sensitivity: gap of 12 months or more (earlier outcome more likely known when the next report was written); identical scope text in both records; first pair per entry only; earlier data lock point 2016 or later.
4. P(variation) after two consecutive maintenance outcomes.

## Human check (about 1 hour; not yet done)
After the run, `code/human_check.py` draws 40 pairs (20 by each later outcome). A person opens the EMA pages and records the outcome shown, whether product information wording changed (for variations), and whether another assessment lies between the two. If 2 or more of 40 outcomes or sequences are wrong, the cause is found, the correction is reported as post hoc, and both results are shown.

## Order of work
Timestamp this protocol and code (`PROTOCOL.sha256`) externally; `python -I code/analyse.py run` once; `python -I code/verify.py` (second implementation of the primary counts); human check; report whatever the result. Any change after the run is labelled post hoc. Tests: `python -m pytest tests`.

## Limits
- "Variation" is a change to the terms of the authorisation. It is usually, but not necessarily, a change of label wording, and says nothing about its clinical importance.
- A maintenance outcome can still follow useful review. Changes made through signals, referrals or company variations are not seen.
- PSUSA covers substances on the EU reference date list with nationally authorised products (some also with central ones), not assessments of single centrally authorised products.
- Report intervals are set partly according to perceived risk, so previous outcome, interval and substance are confounded. Stratification does not remove this.
- The file may omit assessments, so a "next" record may not be the next one. Yearly record numbers should be compared with EMA annual report totals before writing.
- Entry numbers can change when a list entry is split or merged; such histories are lost.
- Entries assessed more often contribute more pairs.
