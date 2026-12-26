# Study 89 protocol: how much of the Retraction Watch record is same-day batches, and what do they do to retraction trends?

Status: frozen 2026-12-26 locally (hashes in PROTOCOL.sha256), BEFORE the frozen run (`code/run_frozen.py`). Not externally time-stamped. Never edit this file after hashing; changes go in DEVIATIONS.md or PROTOCOL_POSTHOC.md.

## Pre-freeze disclosure (read this first)
The whole exploratory analysis in KILL_TEST_25dec.md was run on the full data file on 25 and 26 December 2026 before this freeze. Its numbers (for example 39.3% of retraction notices in same-journal same-day batches of at least 20; non-conference 28.1%; cohort ratios 2022/2012 of 12.0 raw and 2.5 to 7.1 after removing batches; latency 0.99 vs 1.88 years) were SEEN. So this freeze fixes definitions, code and decision rules, not blind predictions. The definitions below are those of the exploratory code, with the changes listed in "Changes from the exploratory run". The primary estimate is therefore confirmatory only in the sense that the rule, the bootstrap and the null are fixed; its value was known.

## Question
Retraction Watch (RW) notices are often published in bulk. What share of all retraction notices sits in same-journal same-day batches, how sensitive is that to the definition, and how much of the recent rise in retraction incidence per article disappears when batch notices are removed?

## Data (pinned)
- RW as distributed by Crossref (GitLab file retraction_watch.csv), downloaded 2026-12-25, SHA-256 5c84931f842b092594bd87b3125cc96f8df8bb2be53ce82d02340b53cc62bdd5 (data/rw_snapshots.json). Rows with RetractionNature == "Retraction" only. The raw file is not committed; `code/fetch_rw.py` re-downloads (a fresh file will differ by late cataloguing).
- Stability snapshot (earlier, downloaded 2026-11-29, SHA-256 7893466f...a46a04): the primary share and the latency medians are recomputed on it. No later snapshot exists on the day of the freeze (same-day download); a later-snapshot check is not done.
- Denominators: OpenAlex group_by publication_year counts, `type:article`, years 2000-2025 (data/openalex_by_year.json, fetched keyless 2026-12-25/26); `is_retracted:true` counts, all types, for the denominator check only.
- Licence of the RW data: [OWNER TO CONFIRM]. No Cochrane or study-level data, no secrets, open data only.

## Definitions (fixed)
- Journal key: Journal field, trimmed, lower-cased, whitespace-collapsed. Publisher key likewise. Clean-name sensitivity keys drop parenthetical text and anything after " - " (journal) or after " - ", " (" or ":" (publisher).
- Retraction day: RetractionDate, date part. Journal-day = notices sharing journal key and retraction day.
- Batch (primary): journal-day with >= 20 notices. Grid: journal-day >= 10 and >= 50; publisher-day >= 10, 20, 50; journal +-3-day window (same journal, any notice within 3 days either side) >= 10, 20, 50; clean-name journal-day and publisher-day >= 20; batch defined after dropping retraction dates on day 1 of a month (month-level dates) >= 10, 20, 50.
- Strata (batch always defined on the full file, then subset): all; conference (ArticleType contains "Conference") and non-conference; PubMed-linked (OriginalPaperPubMedID > 0); retraction year >= 2015; non-conference and >= 2015; ArticleType contains "Meta-Analysis" (small, reported for completeness).
- Latency = (retraction date - original paper date) in years; usable if >= 0. No other date cleaning (a few records have implausible years such as 1756 and stay in; they are immaterial to shares).

## Estimands
- PRIMARY: share of retraction notices (all RW "Retraction" rows) in journal-days with >= 20 notices. Reported with a journal-cluster bootstrap 95% percentile interval (2,000 replicates, seed 89026), and across the full grid above. The grid, not the single number, is the main stability display.
- SECONDARY 1: cohort incidence = notices with original-paper year Y (non-conference only), latency in [0, W] years, W = 2 and 4, per 10,000 OpenAlex `type:article` works with publication year Y, for Y = 2010..2022 (4-year window complete to 2026-12-17). Shown for: all; excluding journal-day >= 20, publisher-day >= 20, journal-day >= 10, journal-day >= 50 notices. Ratios of cohort 2022 to 2012 and 2020 to 2012, each with a journal-cluster bootstrap interval (same replicates as the primary).
- SECONDARY 2 (descriptive, no headline): latency, batch (journal-day >= 20) vs other: pooled medians (all; non-conference; PubMed-linked; also journal-day >= 10, 50 and publisher-day >= 20), journal-cluster bootstrap interval for the difference (all; non-conference), event-level medians of journal-day medians (>= 20; 2 to 19; singletons), within-retraction-year differences (non-conference, 2012-2025, years with >= 20 notices in both groups), and a matched comparison within publisher (clean key) x original year (non-conference, strata with >= 5 batch and >= 5 other notices; weighted mean difference with weights min(n_batch, n_other)).
- Decomposition (aggregates): batch notices by publisher (clean key, top 10), conference vs non-conference, largest batch-day share, top-20 batch-days share, counts of journal-days, journals, publishers; batch share and counts by retraction year 2010-2026.

## Controls
- Null 1: each notice's date redrawn uniformly within its own retraction year (up to the last date in the file for that year), 50 replicates. Null 2: redrawn among days of the same year with the same weekday (keeps each journal's weekday pattern), 50 replicates. Share in batches of >= 10, 20, 50 under each null.
- Injection: 19 (and 18) synthetic notices added to a random singleton journal-day, 200 trials each; expected flagged at >= 20: 100% (19) and 0% (18). Checks the code only.
- Positive controls: the largest journal-days are listed from the data (journal key, date, count; results/top_batch_days.csv). Matching them to publisher statements is NOT part of the frozen run (see DEVIATIONS.md at analysis).
- Denominator check: RW retractions by original year / OpenAlex `is_retracted` (all types), 2010-2022. Stop rule: any ratio outside 0.5 to 2 means incidence results are reported as unreliable.

## Pre-set decision rules
1. Limited-finding rule: in the non-conference stratum, evaluate the share under the six definitions journal-day and publisher-day at 10, 20, 50. If max/min > 3, the paper states that the share is definition-dependent and gives no single headline.
2. Latency: "sign-stable" if at least 80% of the within-year differences have the same sign; if not, latency is reported as unstable and no pooled difference is a conclusion.
3. Trend artefact: reported as a range over the five exclusion definitions; no single "true" trend is claimed.
4. Words: batches are "same-day notice clusters". No claim of misconduct, paper mills or fraud. Publisher names appear only as the database's own labels in aggregate tables; whether to name them is [OWNER TO CONFIRM].
5. The stop rule on novelty (a later preprint with the same estimands and data) was checked at freeze: not triggered on the screen in NOVELTY.md (incomplete: OpenAlex works search not done).

## Changes from the exploratory run
Cluster bootstrap 2,000 replicates instead of 400; cohort incidence restricted to non-conference notices for every definition (the kill-test table "all" column used all notices); added window W = 2 and 4 together; added weekday-preserving null; added matched latency comparison and clean-name keys; null replicates 50 instead of 10; day-1 exclusion is computed within the subset of non-day-1 notices.

## Limits fixed in advance
RW is not a census and changes by late cataloguing; "batch" is observational; ArticleType conference flag is RW's; OpenAlex denominators count `type:article` and differ from RW's notion of article; 2023+ cohorts are right-censored and excluded; single data snapshot (plus one earlier); novelty search incomplete.

## Frozen files
Listed in PROTOCOL.sha256 (protocol, code, tests, novelty record, pinned data hashes). Post-hoc analyses, if any, go in PROTOCOL_POSTHOC.md with its own hash.
