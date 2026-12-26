# Same-day clusters of notices in the Retraction Watch database: their share of all retractions and their effect on retraction trends

**Article type:** Original research (meta-research, descriptive analysis).

**Authors:** [OWNER TO CONFIRM: names, affiliations, ORCID]

## Abstract

**Background.** Retractions are often issued in bulk. As far as we found, the share of all retraction notices that come in same-day clusters from one journal, and how much of the recent rise per published article disappears without them, has not been quantified.

**Methods.** Descriptive analysis of the Retraction Watch database as distributed by Crossref (snapshot of 25 December 2026; 69,481 retraction notices). The primary outcome was the share of notices in same-journal same-day clusters of at least 20 notices ("batches"), across a grid of definitions and strata. Secondary outcomes were four-year retraction incidence per 10,000 OpenAlex articles by publication cohort (non-conference notices), with and without batch notices, and time to retraction. Definitions were fixed before the final run, after exploratory numbers were seen.

**Results.** 27,336 notices (39.3%; 95% interval 33.2% to 45.6%, resampling journals with the flags fixed) fell in 365 journal-days of at least 20 notices, from 174 journals and 35 publishers; resampling publishers instead gave 16.6% to 57.6% (post hoc). The share was 83.6% among conference papers and 28.1% otherwise (21.2% to 35.0%); across six non-conference definitions it ranged from 17.3% to 39.7%. Date-redrawing nulls gave 0.0% (uniform) and 5.0% (same weekday). The four-year retraction incidence of the 2022 cohort was 12.0 times that of the 2012 cohort; after removing batch notices the ratio was between 2.5 and 7.1, depending on the definition. The 2020 cohort remained 2.5 to 3.1 times the 2012 cohort. Batch notices were retracted sooner overall (median 0.99 versus 1.88 years), but not consistently across retraction years (9 of 13 negative) or within publisher and publication year.

**Conclusions.** A large minority of notices, and a majority of those dated 2023, come in same-day clusters, so yearly counts partly track clean-up events. The batch share and the residual rise depend strongly on the definition and on conference papers. A smaller rise, 2.5 to 3.1-fold between the 2012 and 2020 cohorts, remains after removing clusters under four definitions, but smaller clusters were not removed. The latency comparison is not a finding. The database is not a census, and a batch does not imply misconduct.

**Keywords:** retraction; Retraction Watch; research integrity; meta-research; bibliometrics; OpenAlex

## Background

The number of retracted publications rose sharply up to 2012, and it was unclear whether this reflected more flawed articles being published or more of them being withdrawn [1] (statement based on the abstract of that paper, which covers retractions indexed in PubMed up to 2012). Retractions are also issued in bulk: a publisher may withdraw the contents of conference proceedings, and a news item reports more than 10,000 retractions in 2023 [2] (cited from its title and bibliographic record; we did not read its full text). If a large share of notices comes from a few events, a yearly count of retractions describes those events more than a steady process, and any rate calculated from it inherits the same dependence.

Recent preprints have examined this dependence for parts of the record; we describe them from their abstracts only, without reading the full texts. One applies a diagnostic of publisher concentration and date clustering to the notices carrying one reason tag [3]; a second shows that the apparent difference in timing dispersion for the same tag is largely compositional [4]; a third replays 39 snapshots to show that the database revises its own past, mostly by late cataloguing of one publisher's retractions [5]; and a fourth finds that retractions in construction research come partly as whole conference volumes [6]. We did not find a study that estimates, for all notices, the share issued in same-journal same-day clusters, nor one that removes such clusters from a cohort-aligned incidence measured against an independent count of published articles (search record in NOVELTY.md; the OpenAlex works search could not be completed, and Google Scholar, Embase and other sources were not searched, so this is not proof of absence).

We therefore asked three questions of the whole Retraction Watch record: (1) what share of notices sits in same-journal same-day clusters of at least 20 notices, and how sensitive is that share to the definition; (2) how much of the rise in four-year retraction incidence per published article, by original-publication cohort, remains after the cluster notices are removed; and (3) whether cluster notices differ in time to retraction.

## Methods

**Design and registration.** Descriptive analysis of a public database. A written protocol (PROTOCOL.md, SHA-256 in PROTOCOL.sha256) was frozen locally on 26 December 2026 before the final run of the frozen code; it is not externally time-stamped. An exploratory analysis of the same file on 25 and 26 December (KILL_TEST_25dec.md) preceded the freeze: its headline numbers were seen, so the protocol fixes definitions, code and decision rules rather than blind predictions. Changes after the freeze are in DEVIATIONS.md. No reporting guideline fits a descriptive analysis of a database; STROBE items on sources, variables, bias and limitations were followed where applicable.

**Data.** The Retraction Watch database as distributed by Crossref (file retraction_watch.csv in the public Crossref "retraction-watch-data" repository), downloaded on 25 December 2026 (74,980 rows; Crossref generated it on 24 December). We kept rows with nature "Retraction" (69,481); expressions of concern, corrections and reinstatements were excluded. Retraction dates run to 17 December 2026; 508 notices have retraction dates before 2000 (earliest 24 June 1756) and are kept in all analyses; the primary share without them is 39.6% (post hoc). Crossref states that its metadata may be reused without a licence and asks for citation of the source [7]; the licence of the Retraction Watch data itself is [OWNER TO CONFIRM: licence and required citation of the Retraction Watch database]. The raw file is not redistributed; a re-download script and the SHA-256 of the file are provided, and a fresh download will differ because of late cataloguing [5]. An earlier download (29 November 2026) was used for a stability check. Article counts by publication year came from OpenAlex [8] (group-by counts of works of type "article", fetched on 25 and 26 December 2026), and OpenAlex counts of works flagged as retracted were used only to check the denominator.

**Definitions.** A journal-day is the set of notices with the same lower-cased, trimmed journal name and the same retraction date. A batch is a journal-day with at least 20 notices (primary definition). We also report journal-day thresholds of 10 and 50, publisher-day thresholds of 10, 20 and 50, a window of 3 days either side for the same journal, name-cleaned journal and publisher keys, and the share after dropping notices dated on the first day of a month (possible month-level dates). Strata were conference (database article type contains "Conference") and non-conference, notices with an original PubMed identifier, retraction year 2015 or later, and non-conference with retraction year 2015 or later; batches were always defined on the full file and then subset. Time to retraction is the retraction date minus the original-paper date, in years, for non-negative values. We describe batches as same-day notice clusters; the construct says nothing about why notices were issued together.

**Estimands.** Primary: the share of all 69,481 notices that fall in batches. Secondary 1: the number of non-conference notices with original-publication year Y issued within 2 or 4 years of publication, per 10,000 OpenAlex articles published in Y (cohorts 2010 to 2022; later cohorts are incomplete), for all notices and after removing notices in batches under four definitions (journal-day of at least 10, 20 and 50, and publisher-day of at least 20); the ratios of the 2022 and 2020 cohorts to the 2012 cohort summarise the rise. Secondary 2 (descriptive): median time to retraction in batches versus other notices overall, by retraction year, and matched within publisher and original-publication year.

**Statistics and controls.** Intervals are 95% percentile intervals from a journal-cluster bootstrap with 2,000 replicates (seed 89026); the batch flags are fixed from the full file and journals are resampled, with the OpenAlex denominators treated as fixed. Two null models redraw each notice's date within its retraction year, either uniformly or among days with the same weekday, 50 replicates each; they test whether same-day coincidence alone could produce the clusters, and do not model editorial scheduling. A code check added 19 (and 18) synthetic notices to random single-notice journal-days to confirm that the threshold of 20 flags the former and not the latter. The denominator was checked by dividing Retraction Watch notices by original year by OpenAlex counts of retracted works, 2010 to 2022 (stop rule: ratio outside 0.5 to 2). Pre-set decision rules: if the non-conference share ranges by a factor above 3 across six journal-day and publisher-day definitions, no single headline is given; latency is called sign-stable only if at least 80% of within-year differences share a sign.

**Software.** Python with pandas and numpy; code, tests and the SHA-256 of every input are in the study folder.

## Results

**Data.** 69,481 notices were analysed; 69,480 had a non-negative time to retraction. 20.3% were conference papers and 44.9% had a PubMed identifier. 11.6% of retraction dates fell on the first day of a month, so some dates are month-level. The earlier snapshot (68,706 notices) gave a primary share of 39.6% against 39.3%; 776 records were added and 1 dropped between the two downloads.

**Primary estimand.** 27,336 of 69,481 notices (39.3%; 95% interval 33.2% to 45.6%) were in 365 batches, from 174 journals and 35 publishers. Dropping notices dated on the first of a month and defining batches within the rest gave 41.6%. Table 1 shows the grid. The share was 83.6% among conference papers and 28.1% among the 55,379 non-conference notices (21.2% to 35.0%); 22.7% among PubMed-linked notices; 34.3% for retraction year 2015 or later. The lowest value in the grid of definitions and main strata was 14.3% (PubMed-linked, journal-day of at least 50). The pre-set rule for a definition-dependent finding was not triggered: across the six non-conference definitions the share ranged from 17.3% to 39.7%, a factor of 2.3 (limit 3). The range is nevertheless wide, and the share is a function of the definition. Name-cleaned keys (journal: parenthetical text and anything after " - " dropped; publisher: only the part before " - ", " (" or a colon kept) gave 39.3% for the journal key and 43.9% for the publisher key, against 43.6% for the uncleaned publisher key (the journal-key value equals the uncleaned 39.3%); the share was 28.1% and 33.0% among non-conference notices (uncleaned 28.1% and 32.5%). The 892 notices whose article type contains "Meta-Analysis" (a small stratum listed in the protocol for completeness) had a batch share of 46.7% at journal-day of at least 20; we do not interpret it.

*Table 1. Share of retraction notices in same-day clusters, by definition and stratum (batch defined on the full file).*

| Definition | All | Non-conference | Conference | PubMed-linked | Non-conference, retraction year 2015 or later |
|---|---|---|---|---|---|
| journal-day >= 10 | 46.0% | 35.4% | 87.6% | 29.2% | 39.3% |
| journal-day >= 20 | 39.3% | 28.1% | 83.6% | 22.7% | 31.2% |
| journal-day >= 50 | 29.3% | 17.3% | 76.5% | 14.3% | 19.5% |
| publisher-day >= 10 | 49.8% | 39.7% | 89.7% | 32.7% | 43.9% |
| publisher-day >= 20 | 43.6% | 32.5% | 87.0% | 26.3% | 36.3% |
| publisher-day >= 50 | 37.3% | 26.3% | 80.8% | 21.6% | 29.7% |
| journal+-3d >= 10 | 49.2% | 39.4% | 87.7% | 32.4% | 43.9% |
| journal+-3d >= 20 | 42.3% | 31.7% | 83.6% | 25.0% | 35.4% |
| journal+-3d >= 50 | 31.1% | 19.5% | 76.7% | 15.5% | 22.0% |

**Composition.** The batches are not a few events: the largest single journal-day holds 1.8% of all notices and the 20 largest 12.7%. 11,787 of the 27,336 batch notices (43.1%) are conference papers. By the publisher label in the database, two publishers account for 65.1% of batch notices (Table 2). A large 2023 clean-up of one publisher is visible: 9,673 notices labelled Hindawi are dated 2023 (we did not check against the full text of the news item [2] whether it describes this event), of which 7,927 (81.9%) lie in batches. The batch share by retraction year was 64.8% in 2023 and, in 2010 and 2011, about 81.1%, mainly conference proceedings (Table 3, which lists every year from 2010). The 0.0% in 2019 is a threshold effect, not an absence of clusters: the largest journal-day of that year held 19 notices, and at a threshold of 10 the 2019 share was 7.4% (16 journal-days; post hoc).

*Table 2. Batch notices (journal-day of at least 20) by publisher label in the database; top five. Publisher labels are those of the database and imply nothing about misconduct. [OWNER TO CONFIRM: whether publishers may be named.]*

| Publisher label | Batch notices | Share of all notices | Share of batch notices |
|---|---|---|---|
| ieee | 8,927 | 12.8% | 32.7% |
| hindawi | 8,861 | 12.8% | 32.4% |
| ios press | 1,695 | 2.4% | 6.2% |
| springer | 1,272 | 1.8% | 4.7% |
| elsevier | 1,228 | 1.8% | 4.5% |

*Table 3. Notices by retraction year, all and after removing batch notices (journal-day of at least 20), for every year from 2010. The last two columns are post-hoc (PROTOCOL_POSTHOC_2.md): the share at the lower threshold of 10, and the size of the largest journal-day in the year.*

| Retraction year | All notices | Excluding batch notices | Batch share (>= 20) | Share at threshold 10 | Largest journal-day |
|---|---|---|---|---|---|
| 2010 | 5,011 | 949 | 81.1% | 87.1% | 441 |
| 2011 | 4,936 | 922 | 81.3% | 83.1% | 1,271 |
| 2012 | 1,160 | 1,001 | 13.7% | 15.7% | 86 |
| 2013 | 1,450 | 1,160 | 20.0% | 23.4% | 270 |
| 2014 | 1,115 | 997 | 10.6% | 10.6% | 60 |
| 2015 | 1,546 | 1,447 | 6.4% | 9.6% | 52 |
| 2016 | 1,684 | 1,620 | 3.8% | 10.2% | 43 |
| 2017 | 1,712 | 1,553 | 9.3% | 10.9% | 104 |
| 2018 | 2,534 | 2,039 | 19.5% | 23.8% | 374 |
| 2019 | 2,907 | 2,907 | 0.0% | 7.4% | 19 |
| 2020 | 3,209 | 2,950 | 8.1% | 14.3% | 123 |
| 2021 | 3,957 | 3,385 | 14.5% | 27.3% | 122 |
| 2022 | 5,594 | 3,808 | 31.9% | 40.1% | 323 |
| 2023 | 13,377 | 4,710 | 64.8% | 72.5% | 319 |
| 2024 | 6,523 | 4,062 | 37.7% | 47.2% | 466 |
| 2025 | 6,046 | 3,100 | 48.7% | 54.2% | 660 |
| 2026 (partial, to 17 December 2026) | 3,466 | 2,949 | 14.9% | 24.9% | 113 |

**Controls.** Redrawing dates uniformly within journal-years gave a share of 0.0% in batches of at least 20 (and 0.0% at 10). Redrawing among days with the same weekday gave 5.0% (range 4.7% to 5.3%) at 20 and 14.1% at 10, against observed 39.3% and 46.0%. So same-day coincidence at the observed journal volumes, including a journal's weekday habit, explains a small part of the clusters, but neither null models editorial scheduling. Adding 19 synthetic notices to single-notice journal-days flagged 100.0% and adding 18 flagged 0.0%. The ratio of Retraction Watch notices by original year to OpenAlex counts of retracted works was 0.69 to 1.55 for 2010 to 2022, inside the 0.5 to 2 limit. Matching the largest batch days to public statements by the publishers was not done.

**Cohort incidence.** Table 4 shows four-year retraction incidence per 10,000 articles for non-conference notices. The 2022 cohort has 12.0 times the incidence of the 2012 cohort (interval 8.0 to 16.7). Removing batch notices reduces this to between 2.5 (publisher-day of at least 20) and 7.1 (journal-day of at least 50), with 4.2 for the primary definition (Table 5). The rise from the 2012 to the 2020 cohort is smaller and much less definition-dependent: 3.5 with all notices and 2.5 to 3.1 after removal. Two-year windows gave the same pattern (ratio 2022 to 2012 of 14.5 with all notices; 2.2 to 8.1 after removal). Each article's four-year window runs from its own publication date, so the window is complete for 2022 articles published up to 17 December 2022 and truncated by at most two weeks for the rest (the last date in the file is 17 December 2026); the effect is small and not quantified.

*Table 4. Four-year retraction incidence per 10,000 OpenAlex articles, by original-publication cohort, non-conference notices; columns give the notices removed.*

| Cohort | None removed | Journal-day >= 20 | Publisher-day >= 20 | Journal-day >= 10 | Journal-day >= 50 |
|---|---|---|---|---|---|
| 2012 | 1.77 | 1.70 | 1.71 | 1.65 | 1.71 |
| 2016 | 3.06 | 3.06 | 3.06 | 2.80 | 3.06 |
| 2020 | 6.27 | 4.68 | 4.60 | 4.21 | 5.31 |
| 2022 | 21.17 | 7.08 | 4.23 | 4.98 | 12.12 |

*Table 5. Ratio of cohort incidence to the 2012 cohort (four-year window), with journal-cluster bootstrap 95% interval.*

| Notices removed | 2022 cohort / 2012 cohort | 2020 cohort / 2012 cohort |
|---|---|---|
| none removed | 12.0 (8.0 to 16.7) | 3.5 (2.6 to 4.7) |
| journal-day >= 20 | 4.2 (3.3 to 5.1) | 2.7 (2.3 to 3.3) |
| publisher-day >= 20 | 2.5 (2.0 to 3.0) | 2.7 (2.2 to 3.2) |
| journal-day >= 10 | 3.0 (2.4 to 3.6) | 2.5 (2.2 to 3.0) |
| journal-day >= 50 | 7.1 (5.3 to 9.3) | 3.1 (2.5 to 3.9) |

**Time to retraction.** Overall, batch notices were retracted sooner than other notices (median 0.99 versus 1.88 years; bootstrap difference -0.88 years, interval -1.51 to -0.55). Among non-conference notices the medians were 1.52 and 2.00 years (difference -0.47, interval -0.71 to -0.27). This does not hold up. Within retraction years with at least 20 non-conference notices in both groups, the difference was negative in 9 of 13 years with a median of -0.33 years (interquartile range -0.88 to 0.08) and a range of -1.55 to 11.23 years; the maximum is for retraction year 2013, which has only 20 batch notices against 1,124 others, so the 80% sign-stability rule was not met. Matched within publisher and original-publication year (87 strata with at least 5 notices in each group), the batch notices were not faster: the weighted mean difference was 0.28 years and the median stratum difference 0.51, with 27 of 87 strata negative. At the level of journal-days, the median of the medians was 1.24 years for batch days (365), 2.70 for days with 2 to 19 notices (4,550) and 1.61 for single-notice days (24,139), which is not monotone in batch size. We therefore report no finding on latency.

## Discussion

**Principal findings.** About 39.3% of Retraction Watch retraction notices sit in same-journal same-day clusters of at least 20; the figure is 28.1% when conference papers are excluded, and between 17.3% and 39.7% across six non-conference definitions. The clusters come from many journals (174), but two publishers contribute 65.1% of the notices in them, and conference proceedings contribute 43.1%. The yearly count of retractions is correspondingly lumpy: the batch share was 64.8% in 2023 (72.5% at a threshold of 10) against 7.4% in 2019 at a threshold of 10 (post hoc; 0.0% at 20 because no 2019 journal-day reached 20). Clusters of 2 to 19 same-day notices from one journal hold a further 25.9% of all notices.

**Trend.** Measured against published articles, the incidence of retraction within four years of publication was 12.0 times higher for the 2022 cohort than the 2012 cohort, but a large part of that is batch-driven; the residual factor, 2.5 to 7.1, depends on how batches are defined and we do not offer one value. The more modest rise to the 2020 cohort (2.5 to 3.1 times the 2012 cohort) remains under the four removal definitions we used (journal-day of at least 10, 20 and 50 and publisher-day of at least 20). We cannot say that clean-up events do not explain it: clusters of 2 to 19 same-day notices, the journal-and-neighbouring-days rule and cleaned-name keys were not used for removal, and a threshold effect like that of 2019 cannot be excluded. Whether it reflects more problem papers, more detection or more cataloguing cannot be separated here.

**Relation to earlier work.** The compositional pattern seen for one reason tag [3,4] and for construction research [6] is here estimated for the whole record, with an explicit definition grid. The warning that the database revises its own past [5] applies to our snapshot; our two snapshots, about four weeks apart, differ by 776 added records and the primary share differs by 0.3 percentage points.

**Limitations.** (1) The database is not a census of retractions; coverage differs by publisher and period, and late cataloguing changes counts. Only two snapshots were compared, one of them earlier, and no later snapshot was available. (2) "Batch" is a definition based on notice dates; the nulls do not model editorial scheduling, and a cluster does not imply misconduct or a common cause. Month-level dates inflate day-1 clusters; the share without them was 41.6%, so this does not drive the result. (3) The conference flag is the database's article type. (4) OpenAlex counts of articles are an imperfect denominator and differ from the database's notion of article; the denominator check was within the preset limit but is coarse, and OpenAlex marks notices as well as papers as retracted [5]. (5) Cohorts after 2022 are incomplete and were excluded; the four-year window for the 2022 cohort is truncated by at most two weeks for articles published after 17 December 2022. (6) The primary estimate was known from the exploratory run before the freeze, so the protocol does not give blind confirmation; the journal-cluster interval is conditional on fixed batch flags and ignores dependence between journals of the same publisher; two publisher labels hold 65.1% of batch notices, and a post-hoc bootstrap resampling publishers gave a much wider interval (16.6% to 57.6% for all notices, 10.4% to 47.8% for non-conference notices), which is the safer description of the uncertainty. The cohort-incidence intervals were not resampled by publisher and are likely too narrow. (7) The novelty search is incomplete (OpenAlex works search not done; Google Scholar and other sources not searched), so the absence of a prior study is not established. (8) Publisher names in Table 2 are the database's labels; matching the largest batch days to public statements was not done. (9) Latency is descriptive only and unstable. (10) The news item [2] was not read in full, and the preprints [3] to [6] were read as abstracts only, so statements about them are limited to what the abstracts say. (11) The removal definitions leave smaller same-day clusters in the data, and removal at a threshold changes the residual trend in a definition-dependent way, as the 2022 cohort shows.

## Conclusions

In the Retraction Watch database as downloaded on 25 December 2026, roughly two fifths of retraction notices belong to same-day clusters of at least 20 from one journal; the share depends strongly on definition and on conference papers. Yearly counts of retractions, and incidence per article for recent publication cohorts, should be reported with and without such clusters. A rise of 2.5 to 3.1 times in four-year retraction incidence between the 2012 and 2020 publication cohorts remains after removing same-day clusters under four definitions; smaller clusters were not removed, so this does not show that clusters play no part in it. No stable difference in time to retraction between clusters and other notices was found.

## Declarations

**Competing interests.** The corresponding author is an editor of the journal to which this paper is submitted; handling by an independent editor is required: [OWNER TO CONFIRM: name of independent handling editor and exact wording].

**Funding.** [OWNER TO CONFIRM]

**Ethics.** Public database of retraction notices; no human participants. [OWNER TO CONFIRM: ethics statement wording]

**Use of AI.** [OWNER TO CONFIRM: wording on AI assistance in code and drafting]

**Author contributions.** [OWNER TO CONFIRM]

**Data and code availability.** Code, plan, hashes, derived result files and the OpenAlex year counts are in the study folder; the Retraction Watch file is not redistributed and is re-downloaded with the supplied script (file hash and date given). [OWNER TO CONFIRM: public repository address and archive DOI; Retraction Watch licence]

## References

1. Steen RG, Casadevall A, Fang FC. Why has the number of scientific retractions increased?. PLoS One. 2013;8(7):e68397. PMID: 23861902. doi:10.1371/journal.pone.0068397
2. Van Noorden R. More than 10,000 research papers were retracted in 2023 - a new record. Nature. 2023;624(7992):479-481. PMID: 38087103. doi:10.1038/d41586-023-03974-8
3. Sokolov A. Diagnosing event dependence in computer-generated-content retraction metadata, 2010–2025. Springer Science and Business Media LLC (2026). doi:10.21203/rs.3.rs-10458624/v1 [preprint, not peer reviewed]
4. Mandalunes J. What does Retraction Watch's "computer-generated content" reason capture? A metadata analysis of 9,161 retractions. Springer Science and Business Media LLC (2026). doi:10.21203/rs.3.rs-10546212/v1 [preprint, not peer reviewed]
5. Singh TP. Asking Retraction Watch Twice: Retraction Data Revise Their Own Past. Center for Open Science (2026). doi:10.31222/osf.io/9wgpy_v2 [preprint, not peer reviewed]
6. Borkowski AS. Analysis of Retractions in BIM and Construction Research: Two Mechanisms of Failure. MDPI AG (2026). doi:10.20944/preprints202610.1226.v1 [preprint, not peer reviewed]
7. Rittman M. Retraction Watch retractions now in the Crossref API. Crossref (2025). doi:10.13003/692016 [blog post]
8. Priem J, Piwowar H, Orr R. OpenAlex: A fully-open index of scholarly works, authors, venues, institutions, and concepts. arXiv (2022). doi:10.48550/arXiv.2205.01833 [preprint, not peer reviewed]
