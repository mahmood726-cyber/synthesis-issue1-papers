# Deviations and additions, study 89 (26 December 2026)

## Status of the plan
PROTOCOL.md was frozen on 26 December 2026 (PROTOCOL.sha256, 10 files) BEFORE the frozen run (`code/run_frozen.py`). The whole exploratory analysis (KILL_TEST_25dec.md, exploratory/) had been run on the same data file on 25-26 December, so its numbers were seen (disclosed in PROTOCOL.md and the manuscript). PROTOCOL.md and every file in PROTOCOL.sha256 were not edited after hashing; `sha256sum -c PROTOCOL.sha256` passes after the run (also tested in tests/test_paper.py).

## Departures from the plan in PLAN_DRAFT.md
- Step 0 item 1 (novelty): done in part. Europe PMC, PubMed, OSF, Crossref searched; OpenAlex works search NOT completed (keyless budget exhausted, HTTP 429, resets 11:46 UTC on 26 December; no key was created because that requires the owner's e-mail address); Google Scholar, Embase, Scopus, medRxiv/bioRxiv keyword search, blogs not searched. Owner to repeat with an OpenAlex key.
- Step 0 item 2 (licence): not resolved in writing. A Crossref blog post (10.13003/692016) says Crossref metadata may be reused without a licence and asks for citation; the Retraction Watch licence remains [OWNER TO CONFIRM].
- Step 0 item 3 (snapshot): pinned (hash, download date). Crossref commit id not recorded. The stability check used an EARLIER snapshot (29 November), not a later one; no later one exists on the day.
- Step 0 item 4 (authorship/disclosure): left to the owner; manuscript has [OWNER TO CONFIRM] markers.
- Plan: "positive controls ... confirmed against the publisher's public statement, with sources cited". NOT done beyond the Hindawi 2023 event, which the manuscript ties to a Nature news item (PMID 38087103) known from its title only (full text not read). Other large batch days are not matched to statements.
- Plan: bootstrap >= 2000 replicates: done (2,000). Plan: "stronger null that preserves each journal's weekday pattern": done (same-weekday redraw). Plan: robustness with ISSN/DOI-prefix consolidation: replaced by name-cleaning keys only (no ISSN field used).
- Plan: latency "matched on publisher and publication year": done (publisher clean key x original year, >= 5 per group).
- The post-freeze weekday null produced 5.0% at threshold 20, not near zero as the uniform null; this is reported, and the manuscript text says same-day coincidence explains "a small part", not none.

## Corrections to pre-freeze documents (frozen files not edited)
- NOVELTY.md (frozen) and KILL_TEST_25dec.md (frozen) attribute PMID 23861902 to "Fanelli 2013". `code/resolve_references.py` (fail-closed) shows it is Steen, Casadevall and Fang 2013, "Why has the number of scientific retractions increased?" PLoS One. The manuscript cites it correctly as Steen et al.
- Both frozen files also cite "Georgescu and Wren 2018 (PMID 29309530)" for a search lesson. The paper behind that PMID is about ratio/confidence-interval discrepancies, and the stated lesson could not be verified from it. It is not cited in the manuscript.
- PROTOCOL.md says "Pre-set decision rules ... six journal-day and publisher-day definitions" for the non-conference range: implemented exactly (journal-day and publisher-day at 10, 20, 50).

## Files added after the freeze (not in PROTOCOL.sha256)
`code/build_manuscript.py`, `code/resolve_references.py`, `verify_numbers.py`, `tests/test_paper.py`, `manuscript.md`, `references_resolved.json`, `results/*` (outputs), DEVIATIONS.md, CHECKS.md, PUBLISH_LIST.md, PROTOCOL_POSTHOC.md, PROTOCOL_POSTHOC_2.md and PROTOCOL_POSTHOC_2.sha256, PROTOCOL_POSTHOC.sha256, `code/posthoc_26dec.py`, `results/posthoc_26dec.json`, REVIEW_fresh_26dec.md, REVIEW_fresh_26dec_second.md, `.gitignore`, `data/README_DATA.md`, REVIEW_fresh_26dec_third.md, REVIEW_fresh_26dec_fourth.md (and any later REVIEW_* file), EXPLORATORY_NOVELTY.sha256. exploratory/ and novelty/ hold the pre-freeze scripts and raw search outputs; they were moved from code/ on 26 December before the freeze. They are NOT in PROTOCOL.sha256, so "content unchanged" cannot be confirmed from the hashes; they were hashed afterwards in EXPLORATORY_NOVELTY.sha256 (21 files, 26 December, after the frozen run), which fixes their content from that point only.

## Not done
- JATS build, docx build, figures (none), owner facts, public repository, handling-editor panel.
- Re-run of the Europe PMC and OSF searches after any later version of the preprints.

## Changes after the fresh review of 26 December 2026 (REVIEW_fresh_26dec.md)
Frozen files were not edited (`sha256sum -c PROTOCOL.sha256` passes; tests/test_paper.py). New post-hoc analyses are in PROTOCOL_POSTHOC_2.md (hashed).
- F1: Table 3 now has the share at threshold 10 and the largest journal-day by year; the text states that 2019's 0.0% is a threshold effect (largest journal-day 19). The Discussion contrasts 2023 with 2019 at threshold 10.
- F2: the claim that clean-up events "do not explain" the 2020-cohort rise was removed; the text says the rise remains under four removal definitions and that smaller clusters (25.9% of notices in journal-days of 2 to 19) and the other key rules were not used for removal. Same qualifier in Conclusions and Abstract.
- F3: Methods said "five definitions"; there are four (journal-day >= 10, 20, 50; publisher-day >= 20). PROTOCOL.md rule 3 (frozen, not edited) also says "five": that wording is a protocol slip, the implemented and reported count is four (Table 4 and 5).
- F4: Table 3 lists every year 2010 to 2026 (2026 marked partial).
- F5: 508 notices dated before 2000 (earliest 24 June 1756) are now reported; primary share without them 39.6% (post hoc).
- F6, F7: the manuscript now says the news item was cited from its title and record without reading its full text, and that preprints are described from abstracts. The Hindawi link to the news item is no longer asserted. Not done: reading those texts.
- F8: abstract and Limitation 6 now say the interval resamples journals with fixed flags; a post-hoc publisher-level bootstrap is reported (16.6% to 57.6%). Cohort-ratio intervals were not resampled by publisher.
- F9: tests/test_paper.py::test_weekday_null_on_real_data_sample (skipped when the raw file is absent).

## Changes after the second fresh review of 26 December 2026 (REVIEW_fresh_26dec_second.md)
Frozen files were not edited; no new analysis was added.
- F1: the cohort-incidence sentence and Limitation 5 now say that each article's four-year window runs from its own publication date, so the window is complete for 2022 articles published up to 17 December 2022 and truncated by at most two weeks for the rest; the effect is small and not quantified. (The earlier wording said the window closed on the last date in the file.)
- F2: Table 3 "largest journal-day" now uses a thousands separator (1,271).
- F3: the list of files added after the freeze above now includes the second post-hoc protocol and hash, code/posthoc_26dec.py, results/posthoc_26dec.json and the review files.
- F4: CHECKS.md gate item 4 and status updated.
- Still open (H and X items in the review): owner facts, licence and naming permissions, OpenAlex works search, reading [2] to [6], Crossref commit id, OSF time-stamp, JATS and docx builds (no docx exists for this study yet, so none was updated).


## Changes after the third fresh review of 26 December 2026 (REVIEW_fresh_26dec_third.md)
Frozen files were not edited; no new analysis was added (only a median and interquartile range of the 13 stored within-year differences, and the stored pre-2000 share from PROTOCOL_POSTHOC_2.md's results, are now quoted).
- F1: references 3 to 6 (Research Square, OSF, Preprints.org) and 8 (arXiv) are labelled "[preprint, not peer reviewed]" in the reference list (code/resolve_references.py and references_resolved.json; Crossref lists refs 3 to 5 and 6 as type posted-content/preprint); ref 7 is labelled "[blog post]". CHECKS.md item 8 now says five preprints, not three.
- F2: PUBLISH_LIST.md rewritten: lists every file, including PROTOCOL_POSTHOC_2.md, the three extra .sha256 files, results/posthoc_26dec.json and the review files; the false statement that exploratory/ is hashed in PROTOCOL.sha256 is corrected (see the added-files paragraph above and EXPLORATORY_NOVELTY.sha256).
- F3: the first Background sentence was reworded to what the abstract of [1] supports (a sharp rise in retracted publications up to 2012; unclear whether flawed articles or withdrawal rates drove it); "several-fold over two decades" and the list of explanations were removed. The abstract of [1] was read.
- F4: Time to retraction now reports the median (-0.33 years) and interquartile range (-0.88 to 0.08) of the 13 within-year differences and says the maximum (11.23 years) is retraction year 2013 with 20 batch notices against 1,124 others.
- F5: CHECKS.md status and gate item 4, and "Not done" above, record the three reviews.

### Consistency sweep (third round)
- Review status: all three reviews recorded in CHECKS.md (status, item 4). Review status is stated by file in CHECKS.md and is not repeated here (see the REVIEW_* files).
- Counts: verify_numbers.py 477 checks (was 463); references 8 (2 journal articles, 5 preprints, 1 blog post); PROTOCOL.sha256 10 files; limitations 11 in the paper; gate item numbers in CHECKS.md follow QUALITY_GATE.md (items 14 to 16 added, marked not done).
- DEVIATIONS (second review, F5 of the first review) said the pre-2000 share without those notices was reported; the manuscript did not state it. It now does (39.6%, post hoc, from results/posthoc_26dec.json), and verify_numbers.py checks it.
- Reference claims checked against abstracts (PubMed for [1]; Crossref abstracts for [3] to [6]; Crossref blog text for [7]): [3] (publisher concentration and date clustering for one reason tag) and [5] (39 snapshots, late cataloguing, mostly one publisher) and [6] (conference papers, whole volumes) match; [4] was reworded to say that the apparent difference in timing dispersion, not timing differences, is compositional; [7] states that Crossref metadata can be reused without a licence and asks for citation, as written; [2] has no abstract and remains cited from title and record.
- Figures quoted in the text but not previously checked by phrase (conference and PubMed shares, first-of-month share, null-model values, injection test, two-year pattern, non-conference interval, pre-2000 share, share in clusters of 2 to 19) were added to verify_numbers.py.
- Not applicable: no supplement or study-specific human_steps/OWNER file exists for study 89 (the owner items are listed in CHECKS.md item 11 and in the manuscript markers).

## Changes after the fourth fresh review of 26 December 2026 (REVIEW_fresh_26dec_fourth.md)
- F1: the Primary estimand paragraph now reports the name-cleaned key results (journal key 39.3%, publisher key 43.9% against 43.6% uncleaned; non-conference 28.1% and 33.0% against 28.1% and 32.5%), defines the two cleaning rules as coded in code/rwlib.py, and reports the "Meta-Analysis" article-type stratum (892 notices, 46.7% at journal-day of at least 20) that PROTOCOL.md lists "for completeness"; it was previously omitted without record. No new analysis: all values are in results/summary.json (frozen run). code/build_manuscript.py was changed and manuscript.md rebuilt. verify_numbers.py has 7 more checks (484 in total).
- F2: review status in CHECKS.md and above is now stated statically (reviews listed by file; further reviews tracked in the REVIEW_* files). REVIEW_fresh_26dec_fourth.md added to PUBLISH_LIST.md and to tests/test_paper.py.
- Consistency sweep: no docx or JATS exists for study 89, so none was rebuilt. PROTOCOL*.md and .sha256 files were not edited.
