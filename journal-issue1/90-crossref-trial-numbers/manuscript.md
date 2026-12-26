# Which publishers deposit clinical-trial numbers in Crossref? A cross-sectional comparison with PubMed ClinicalTrials.gov links, 2016 to 2025

**Article type:** Original research (meta-research).

**Authors:** [OWNER TO CONFIRM: names, affiliations, ORCID]

## Abstract

**Background.** Crossref lets publishers deposit a trial registry number with each article, so that reports of one trial can be linked across publishers and journals. How many publishers do this is not documented. We measured deposit by publisher, using PubMed links to ClinicalTrials.gov as the reference.

**Methods.** Open-metadata cross-sectional study. We took all PubMed records with publication year 2025 that carry a ClinicalTrials.gov secondary-source link and a DOI (21,349) and looked each up in Crossref on 26 December 2026. The outcome was a deposited trial-number entry; publishers were Crossref members, 17 with at least 100 records. Random samples of 2,000 records per year covered 2016 to 2024. Checks were a nine-specification grid, a reverse sample and a comparison of NCT number sets. The plan was hashed before the pull but written after a pilot whose numbers were seen; it is not a pre-registration.

**Results.** Of 21,308 records found in Crossref, 2,635 (12.4%, 95% CI 7.2 to 19.9, journal-clustered) had a deposited trial number. Three of 17 large publishers deposited for at least 70% of records (BMJ 99.0%, American Psychological Association 98.4%, American Society of Clinical Oncology (ASCO) 85.2%); 12 deposited for under 5%, and the nine with none held 4,105 records. BMJ supplied 49.0% of all deposits; BMJ, Springer and ASCO together 85.2%. Springer: 144 of 467 journals deposited. A Crossref-only linker would miss 87.6% of these records. The overall proportion varied by 0.7 percentage points across definitions (not a measure of sampling uncertainty). It was 8.1% in 2016, 14.8% in 2022 and 12.4% in 2025, with large movements within publishers. Among 298 deposited records carrying an NCT number, the Crossref and PubMed sets were identical in 280 (94.0%); of 299 Crossref-sampled ClinicalTrials.gov depositors found in PubMed, 80.3% carried the PubMed link.

**Conclusions.** Deposit of trial numbers in Crossref is concentrated in a few publishers and journals, and most large publishers deposited none. Among PubMed records with a ClinicalTrials.gov link, the Crossref field is present for a minority. The figures are a dated snapshot, do not explain why publishers deposit, and assume the PubMed links are independent of Crossref.

**Keywords:** Crossref; ClinicalTrials.gov; PubMed; Metadata; Trial Registration; Persistent Identifiers; Meta-research

## Background

A report of a randomised trial is more useful if it can be tied to the trial's registry entry. That link lets readers find the protocol, the results posted by the sponsor and other reports of the same trial, and it lets reviewers find all reports for a trial [2,3]. Automated methods for linking registrations to publications have been reviewed recently [4]; many rely on identifier links found in the text or abstract of an article or in the registry entry itself [1,2,6].

Crossref, the main registry of scholarly DOIs, also accepts a trial number and the registry it belongs to as article metadata. In January 2016 Crossref asked all publishers to deposit these fields [9]. Its documentation describes the registry and the number as the required parts of a deposit, entered in the Crossmark custom-metadata section, with the number either extracted from the paper by the publisher or supplied by the author [10]. Deposit therefore appears to be voluntary and handled by each publisher's production system. We did not find a measurement of how many publishers, journals or articles carry the field; a recent analysis of Crossref metadata completeness for the 153 largest publishers does not cover it [5], and a search of the sources named under Methods found no other (Supplement S4 and the search record).

PubMed carries its own link: the trial registry number appears in the DataBank and accession-number elements of a citation, searchable as the secondary source identifier. NLM documentation says these elements are populated if the information appears in the journal article, with some global maintenance by NLM, and that the numbers are not edited or verified [12]. The documentation does not name Crossref as a source. Because both can ultimately be fed by publishers, independence is assumed here, not shown.

We ask, for PubMed records with a ClinicalTrials.gov link, what proportion have a deposited trial number in their Crossref record, by publisher, and how that changed in the past decade.

## Methods

**Design and status of the plan.** Cross-sectional study of open metadata, reported following STROBE [8] (item list in Supplement S5). A pilot on publication year 2022 and samples for three other years was run first, and its numbers were seen; they are listed in a disclosure file hashed before the main pull. The year 2025 and the other years used here were pulled afterwards, after the analysis plan, the code and the tests had been hashed. The design, the publisher threshold and the stability criteria were informed by the pilot. The study is descriptive: no hypothesis is tested. It is not a pre-registration.

**Data.** PubMed records were found through the NCBI E-utilities with the query for ClinicalTrials.gov as a secondary source [11], by month of publication date. DOI, publication types and journal were taken from the PubMed summary. Crossref records were retrieved by DOI from the public Crossref REST interface with fields for the clinical-trial-number entries, publisher, member and type. Pulls were made on 26 December 2026. A DOI that could not be found was counted and not imputed; records without a DOI were counted and excluded. Raw files are not redistributed; their SHA-256 values and the re-download code are in the repository.

**Population and years.** Primary: all PubMed records with publication year 2025 (a full census). For each of the years 2016 to 2024, all PubMed records were listed and a random sample of 2,000 DOIs was looked up in Crossref.

**Outcome and exposure.** A record was deposited if its Crossref entry had at least one clinical-trial-number element. The publisher was the Crossref member. A large publisher had at least 100 records in 2025; the rest were pooled. Proportions have Wilson 95% intervals, which treat records as independent. Because deposit is decided largely at journal level, the overall proportion also has a post hoc journal-clustered interval (P4): percentile bootstrap, 2,000 resamples of journal units (member and journal title pairs), seed 20261226. Its plan was hashed before it was run (PROTOCOL_POSTHOC_3.md).

**Analyses.** (1) Per-publisher proportions in 2025 and their classes (70% or more, under 5%, between). (2) Time course 2016 to 2025. (3) Journal level for large publishers: journals with a deposit, journals with five or more records and none, journals with five or more records and a deposit rate of 80% or more. Individual journals are named only with 20 or more records. (4) The registry named in the deposit. (5) A specification grid for the 2025 overall proportion: all records with a DOI; records found in Crossref (primary); NCT-pattern numbers only; PubMed type Journal Article; excluding review, meta-analysis, systematic review, erratum, comment, editorial and letter types; Crossref type journal-article; the ClinicalTrials.gov registry DOI; an entry-date window in place of the publication-date window; and grouping by publisher name instead of member. The estimate was called definition-insensitive only if the overall proportion moved by less than 1 percentage point and the Spearman correlation of per-publisher proportions with the primary ones was at least 0.95. (6) Controls: a reverse sample, and a comparison of NCT number sets.

**Controls.** For the reverse direction, four server-side random samples of 100 Crossref journal articles of 2025 with a deposited number were drawn and pooled; duplicates across the four samples were removed (400 draws, 386 distinct records). Each DOI was searched in PubMed and checked for the ClinicalTrials.gov link; the check on the link was restricted to records whose deposited entry names ClinicalTrials.gov. Crossref records were selected by Crossref issue year 2025, whereas the PubMed census used the PubMed publication-date window, so a record can fall in one and not the other. For the comparison of sets, 300 random deposited and 300 random not-deposited records of the census were fetched from PubMed in XML and the NCT numbers in the DataBank element were compared with the NCT-pattern numbers in Crossref; the not-deposited records were also searched for NCT numbers in the abstract. The criterion fixed in advance was identical sets in at least 85% of deposited records carrying an NCT number.

**Post hoc analyses.** After the main results were seen, three analyses and one data check were added: a per-publisher time course for all 17 large publishers and related shares and pilot comparisons (P1 to P3, planned in a hashed file), the journal-clustered interval for the overall proportion (P4, added after an independent review and also planned in a hashed file), and a data check comparing the 2022 sample with the pilot census of the same year. All are marked as post hoc where reported.

**Software.** Python 3.13 with the standard library; figures with matplotlib. Backoff on rate-limit and server errors, failure on malformed or truncated responses, and a check for at least one record in every month. Code, tests (13 pass: 6 frozen, 7 integrity) and a script that recomputes every number in this paper from the saved results are in the repository.

## Results

**Flow.** The 2025 census had 21,354 PubMed records; 21,349 had a DOI and 5 did not. 41 DOIs were not found in Crossref, leaving 21,308 records.

**Overall and by publisher.** 2,635 of 21,308 records (12.4%; 95% CI 7.2 to 19.9, journal-clustered bootstrap, post hoc P4) had a deposited trial number. The Wilson interval that treats records as independent is 11.9 to 12.8; it is too narrow, because deposit is decided by journal (237 of 2,530 journal units had any deposit; design effect 238) and is shown in the tables only for comparison. Table 1 and Figure 1 show the 17 large publishers, which held 94.1% of the records. 3 of the 17 publishers deposited for most of their records, 12 for under 5%, and 2 between. The nine publishers with no deposit held 4,105 records (19.3%) and the 12 publishers under 5% together held 11,538 records (54.1% of those found in Crossref). Smaller publishers (1,266 records) were at 2.1%. Seven of the eight publishers that had no deposit among at least 100 records in the pilot (named in Supplement S6) again had none; the eighth had fewer than 100 records in 2025.

| Publisher | Found in Crossref | Deposited | % (95% CI) |
|---|---|---|---|
| Springer | 5,306 | 732 | 13.8% (12.9 to 14.7) |
| Elsevier | 4,524 | 19 | 0.4% (0.3 to 0.7) |
| Wiley | 2,082 | 2 | 0.1% (0.0 to 0.3) |
| Wolters Kluwer (Ovid) | 1,508 | 219 | 14.5% (12.8 to 16.4) |
| BMJ | 1,303 | 1,290 | 99.0% (98.3 to 99.4) |
| Oxford University Press | 827 | 1 | 0.1% (0.0 to 0.7) |
| Informa (Taylor and Francis) | 683 | 0 | 0.0% (0.0 to 0.6) |
| SAGE Publications | 671 | 0 | 0.0% (0.0 to 0.6) |
| Frontiers | 635 | 0 | 0.0% (0.0 to 0.6) |
| American Medical Association | 555 | 0 | 0.0% (0.0 to 0.7) |
| JMIR Publications | 544 | 0 | 0.0% (0.0 to 0.7) |
| PLoS | 375 | 0 | 0.0% (0.0 to 1.0) |
| American Society of Clinical Oncology | 263 | 224 | 85.2% (80.4 to 89.0) |
| Massachusetts Medical Society (NEJM) | 237 | 0 | 0.0% (0.0 to 1.6) |
| MDPI AG | 214 | 0 | 0.0% (0.0 to 1.8) |
| American Society of Hematology | 191 | 0 | 0.0% (0.0 to 2.0) |
| American Psychological Association | 124 | 122 | 98.4% (94.3 to 99.6) |
| Other publishers (161 groups, each under 100 records) | 1,266 | 26 | 2.1% (1.4 to 3.0) |
| All publishers | 21,308 | 2,635 | 12.4% (11.9 to 12.8) |

*Table 1. Records with a ClinicalTrials.gov link in PubMed (publication year 2025) by publisher, and the number whose Crossref record has a deposited clinical-trial-number. Publishers are Crossref members; names are shortened from the Crossref member names (full names and member IDs are in results/results.json); "Wolters Kluwer (Ovid)" and "Informa (Taylor and Francis)" add a familiar trade name to the member name. Intervals are Wilson 95% and treat records as independent; because deposit clusters by journal they are lower bounds on the uncertainty. For all publishers the journal-clustered interval is 7.2 to 19.9.*

![Figure 1. Dot plot of the proportion of 2025 records with a deposited trial number in Crossref for each of the 17 large publishers, with 95% intervals. BMJ, the American Psychological Association and the American Society of Clinical Oncology lie at 85% to 99%; Wolters Kluwer and Springer lie near 14%; the other twelve lie at or close to zero.](figures/fig1_publishers.png)

*Figure 1. Proportion of 2025 records with a deposited trial number, by publisher.*

**Concentration.** BMJ supplied 49.0% of all deposits, the two largest depositors 76.7% and the three largest depositors together for 85.2% (BMJ, Springer and the American Society of Clinical Oncology). A linker that read only the Crossref field would miss 18,673 of the 21,308 linked records (87.6%).

**Within publishers.** Table 2 shows that a publisher's proportion hides a journal-level switch. 237 of 2,530 journals in the census had at least one deposit, 144 of them Springer's. In Springer, 144 of its 467 journals deposited at least once, 133 of 222 journals with five or more records deposited nothing, and 8 journals with a rate of 80% or more supplied 52 of its 732 deposits. In Wolters Kluwer, 10 of its 166 journals deposited, and 7 journals with a rate of 80% or more supplied 173 of its 219 deposits. Elsevier had 19 deposits in 3 of 542 journals, Wiley 2 deposits in 1 of 363 journals and Oxford University Press 1 in 1 of 103. BMJ deposited in 44 of 46 journals. Among journals with 20 or more records, BMJ Open had 827 of 830 records deposited and Scientific Reports 75 of 280.

| Publisher | Journals | With at least one deposit | With 5+ records and none | With 5+ records and 80%+ | Deposits from those 80%+ journals | Share of deposits in its top five journals |
|---|---|---|---|---|---|---|
| Springer | 467 | 144 | 133 | 8 | 52 of 732 | 29.0% |
| Elsevier | 542 | 3 | 201 | 0 | 0 of 19 | 100.0% |
| Wiley | 363 | 1 | 123 | 0 | 0 of 2 | 100.0% |
| Wolters Kluwer (Ovid) | 166 | 10 | 55 | 7 | 173 of 219 | 82.6% |
| BMJ | 46 | 44 | 0 | 26 | 1,250 of 1,290 | 76.8% |
| Oxford University Press | 103 | 1 | 49 | 0 | 0 of 1 | 100.0% |
| American Society of Clinical Oncology | 6 | 5 | 0 | 1 | 176 of 224 | 100.0% |
| American Psychological Association | 19 | 19 | 0 | 8 | 96 of 122 | 63.1% |

*Table 2. Journal-level deposit in 2025 for the publishers with at least one deposit among the 17 large publishers. Journals are PubMed journal abbreviations within the publisher. The last column is the share of the publisher's deposits that came from its five largest depositing journals; it is 100.0% by arithmetic when a publisher had five or fewer depositing journals (Elsevier 3, Wiley 1, Oxford University Press 1; American Society of Clinical Oncology 5 of 6) and does not indicate unusual concentration.*

**Registry.** 2,632 of the 2,635 deposited records (99.9%) had an entry whose registry is ClinicalTrials.gov, and 2,624 of 2,635 had an NCT-pattern number. 907 (34.4%) had more than one entry. Other registries appeared as additional entries: 16 for ISRCTN, 5 for UMIN, one each for ANZCTR and DRKS (counted by the suffix of the registry DOI in the Crossref record).

**Stability.** The overall proportion ranged from 12.3% to 13.0% across the specifications (Table 3), a spread of 0.7 percentage points, which reflects the definition of the outcome and not sampling uncertainty; the rank order of the large publishers was preserved, with a Spearman correlation of at least 0.997 against the primary specification. The entry-date window gave the highest figure. Grouping by publisher name gave the same set of 17 large publishers.

| Specification | Records | Deposited | % (95% CI) | Spearman rho of publisher proportions vs S2 |
|---|---|---|---|---|
| S1 all records with a DOI | 21,349 | 2,635 | 12.3% (11.9 to 12.8) | 1.000 |
| S2 found in Crossref (primary) | 21,308 | 2,635 | 12.4% (11.9 to 12.8) | 1.000 |
| S3 NCT-pattern numbers only | 21,308 | 2,624 | 12.3% (11.9 to 12.8) | 1.000 |
| S4 PubMed type Journal Article | 21,282 | 2,626 | 12.3% (11.9 to 12.8) | 1.000 |
| S5 excluding review, meta-analysis, systematic review, erratum, comment, editorial and letter types | 20,915 | 2,610 | 12.5% (12.0 to 12.9) | 1.000 |
| S6 Crossref type journal-article | 21,174 | 2,635 | 12.4% (12.0 to 12.9) | 1.000 |
| S7 ClinicalTrials.gov registry DOI | 21,308 | 2,632 | 12.4% (11.9 to 12.8) | 1.000 |
| S8 entry-date window instead of publication-date window | 19,160 | 2,498 | 13.0% (12.6 to 13.5) | 0.997 |

*Table 3. Overall 2025 proportion under the specification grid. Intervals are Wilson and treat records as independent; the journal-clustered interval for the primary specification is 7.2 to 19.9. The ninth specification (S9, grouping by publisher name instead of Crossref member) has no proportion of its own and is reported in the text: it gave the same set of 17 large publishers.*

**Time course.** The overall share was 8.1% in 2016, 14.8% in 2022 and 12.4% in 2025 (Table 4, Figure 2). The path was not monotonic and was driven by a few publishers: Springer rose from 1.4% in 2016 to 21.8% in 2022 and fell to 13.8% in 2025; Wolters Kluwer (Ovid) was at 0.6% in 2019, 17.0% in 2020 and 24.6% in 2021; Elsevier 12.9% in 2016 and 0.4% in 2025. BMJ was at 51.0% in 2016 and above 90% from 2020. The American Society of Clinical Oncology rose from 0 of 15 in 2021 to 30 of 34 in 2023 and 85.2% in 2025. Informa (Taylor and Francis) had between 1 and 16 deposits in each year from 2018 to 2024 and 0 of 683 in 2025 (Supplement S1 gives all 17 publishers by year).

| Year | PubMed records | Found in Crossref | All publishers, % (95% CI) | Springer | Elsevier | Wiley | Wolters Kluwer (Ovid) |
|---|---|---|---|---|---|---|---|
| 2016 (sample) | 9,469 | 1,994 | 8.1% (7.0 to 9.4) | 6/414 (1.4%) | 73/568 (12.9%) | 0/137 (0.0%) | 0/135 (0.0%) |
| 2017 (sample) | 10,278 | 1,998 | 8.4% (7.2 to 9.7) | 37/440 (8.4%) | 15/538 (2.8%) | 0/152 (0.0%) | 0/152 (0.0%) |
| 2018 (sample) | 12,023 | 1,993 | 9.5% (8.3 to 10.9) | 47/421 (11.2%) | 8/569 (1.4%) | 1/172 (0.6%) | 0/115 (0.0%) |
| 2019 (sample) | 13,389 | 1,996 | 12.4% (11.0 to 13.9) | 64/446 (14.3%) | 6/469 (1.3%) | 2/179 (1.1%) | 1/155 (0.6%) |
| 2020 (sample) | 15,807 | 1,999 | 13.8% (12.4 to 15.4) | 71/473 (15.0%) | 10/465 (2.2%) | 3/155 (1.9%) | 24/141 (17.0%) |
| 2021 (sample) | 18,860 | 1,993 | 14.1% (12.6 to 15.7) | 92/449 (20.5%) | 5/445 (1.1%) | 0/169 (0.0%) | 41/167 (24.6%) |
| 2022 (sample) | 18,817 | 1,995 | 14.8% (13.3 to 16.4) | 112/513 (21.8%) | 1/387 (0.3%) | 1/163 (0.6%) | 33/136 (24.3%) |
| 2023 (sample) | 18,651 | 1,999 | 13.2% (11.7 to 14.7) | 88/458 (19.2%) | 7/433 (1.6%) | 3/152 (2.0%) | 20/166 (12.0%) |
| 2024 (sample) | 20,290 | 1,997 | 13.0% (11.6 to 14.5) | 85/466 (18.2%) | 7/446 (1.6%) | 1/162 (0.6%) | 22/169 (13.0%) |
| 2025 | 21,354 | 21,308 | 12.4% (11.9 to 12.8) | 732/5,306 (13.8%) | 19/4,524 (0.4%) | 2/2,082 (0.1%) | 219/1,508 (14.5%) |

*Table 4. Overall proportion with a deposited trial number and the four publishers with the most records in 2025, by publication year. Years 2016 to 2024 are random samples of 2,000 DOIs; cells are numbers deposited over numbers found in Crossref.*

![Figure 2. Line plot of the proportion with a deposited trial number by publication year 2016 to 2025 for all publishers (with 95% intervals) and for Springer, Elsevier, Wiley and Wolters Kluwer. The overall line rises from 8% to about 15% by 2022 and falls to 12% by 2025; Springer and Wolters Kluwer rise and fall; Elsevier starts near 13% and falls to near zero; Wiley stays near zero.](figures/fig2_time.png)

*Figure 2. Proportion with a deposited trial number by publication year.*

**Controls.** Of 386 random Crossref journal articles of 2025 with a deposited number, 349 were found in PubMed. Among the ClinicalTrials.gov depositors found, 240 of 299 (80.3%; 95% CI 75.4 to 84.4) carried the PubMed link; the other 59 were not explained; some may reflect the mismatch between the Crossref year of issue and the PubMed publication-date window. For the comparison of sets, the Crossref and PubMed sets of NCT numbers were identical in 280 of 298 (94.0%) deposited records, met the criterion fixed in advance, and overlapped in 293 of 298. 227 of 300 records without a deposited number (75.7%) mentioned an NCT number in the abstract, so the number is often in the record but not in the Crossref field. This figure is partly circular: the population was selected by a PubMed link that NLM takes from article text.

**Post hoc data check.** The 2022 sample gave 14.8% against 14.9% in the pilot census of the same year, and the deposit status of all 1,994 records found in both pulls was unchanged. Publisher cells in sampled years are less certain than their intervals suggest. For Elsevier, 1 of 387 in the 2022 sample against 74 of 3,744 in the pre-freeze pilot census; 40 of those 74 deposits came from one journal; clustering of deposits in a few journals makes the Wilson interval too narrow.

## Discussion

**Principal findings.** In 2025, about one in eight PubMed records with a ClinicalTrials.gov link had a trial number deposited in Crossref. The average hides a split: BMJ, the American Psychological Association and the American Society of Clinical Oncology deposit for most of their records, two large publishers deposit for about one record in seven, and the remaining twelve large publishers deposit for fewer than one in twenty, nine of them for none. Almost half of all deposits came from one publisher. At journal level, even in a publisher that deposits, most journals do not.

**Relation to earlier work.** Studies of linking registrations to publications have relied on identifiers in the abstract, the full text or the registry entry [1,2,4,6]. The number is often present in the abstract of records that carry no deposit (75.7% in our sample), so a linker that reads text can recover what a linker that reads Crossref cannot; this is partly circular, since the population was chosen by a link that is itself derived from text. Our result puts a number on the Crossref-field route: on this population a Crossref-only linker would miss 87.6% of records. A 2014 commentary [7] and the 2016 request to publishers to deposit [9] described the aim of linking all reports of a trial regardless of publisher; we found no earlier measurement of uptake, on a search that was incomplete (OpenAlex, Semantic Scholar and Google Scholar could not be searched; see the search record in the repository).

**Time course.** The overall proportion changed little after 2019 but individual publishers moved a lot: Springer and Wolters Kluwer rose sharply and then fell, Elsevier was higher in 2016 than later, and the American Society of Clinical Oncology rose between 2020 and 2023. These sample-year cells are small and clustered, so the pattern is indicative; the Elsevier example in the data check shows how a few journals can drive a publisher's figure. We did not look for causes. A change could reflect a publisher starting or stopping a feed, a change in which journals publish trial reports, a change in which journals are indexed with a ClinicalTrials.gov link in PubMed, or later addition of the field to older records, and we cannot tell these apart because the date of first deposit is not observable.

**Interpretation.** A zero is a statement about metadata, not about compliance or quality. Deposit is voluntary and publisher-specific [9,10]; a publisher may hold the number in its own records and not send it to Crossref. The same article does carry a PubMed link, so the number is known to someone; it is the Crossref route that is empty. Readers should not read Table 1 as a ranking of publishers.

**What would change this.** A user of Crossref data who wants trial-to-report links should combine the Crossref field with PubMed links and text. A publisher that deposits would make all of its journals' trial reports linkable in one step, as BMJ does; the journal-level pattern in Springer and Wolters Kluwer is compatible with deposit being switched on journal by journal, which we did not test.

### Limitations

- Snapshot: Crossref deposits can be added or removed later; all pulls for the analysis were made on 26 December 2026 (the pilot of 25 December is compared only in the data check and the re-pull comparison). 41 of 21,349 DOIs were not found in Crossref, and in a re-pull of the 2022 sample 3 of 2,000 DOIs were found in only one of the two pulls, so a small share of "not found" is a lookup effect.
- The reference set is PubMed records with a ClinicalTrials.gov link. It excludes trial reports that carry only another registry's number or no link, and PubMed records without a DOI. It is not all trials or all trial reports, and the 87.6% applies to this population only.
- Independence of the PubMed link from the Crossref field is assumed. NLM documentation describes the link as taken from the article and does not name Crossref as a source, but both may be fed by the same publisher workflow; the zero cells of large publishers that have PubMed links show that the two are not wholly the same.
- Publisher is the Crossref member name. Members are not corporate groups (for example, Springer Nature imprints may sit under more than one member), and a transfer of a journal between members is not tracked.
- The deposit date is not observable. A "snapshot" figure for a year mixes deposits made at publication and later.
- Wilson intervals treat records as independent, but deposit clusters by journal. The overall proportion is therefore given with a journal-clustered interval (7.2 to 19.9, about 14 times wider than the Wilson interval, which is 11.9 to 12.8); intervals for publishers with few journals are too narrow, and cells in sampled years (2,000 per year) are small. The 2016 to 2024 figures are indicative only.
- The design, thresholds and criteria were informed by a pilot whose numbers were seen; the 2025 data were not seen before the plan was frozen. The study is descriptive and the plan is not a pre-registration.
- We read only the abstracts, and keyword hits in full text, of neighbouring studies. The novelty search did not cover OpenAlex, Semantic Scholar, Google Scholar, Embase or Scopus.
- The Crossref member API shows no coverage flag for this field, so we could not compare our figures with a publisher-reported figure.

## Declarations

**Ethics.** Aggregate metadata only; no individuals studied. [OWNER TO CONFIRM: ethics statement wording.]

**Competing interests.** [OWNER TO CONFIRM] The owner is the editor of the journal to which this paper may be submitted and works for Cochrane; both must be declared. A handling editor independent of the owner must be named, and the owner must have no role in decisions on this paper.

**Funding.** [OWNER TO CONFIRM]

**Use of AI.** The analysis plan, code, tests, text and figures were produced by an AI assistant (Claude, Anthropic) under the owner's direction. All numbers are recomputed from saved results by a script. The owner is responsible for the content. [OWNER TO CONFIRM: wording.]

**Right of reply.** Publishers named with zero or very low deposit have not yet been offered a right of reply. [OWNER TO CONFIRM: done before submission.]

**Data and code availability.** Data: NCBI E-utilities and the Crossref REST API (both public); retrieval code and SHA-256 values of the pulls are in the repository; the raw pulls are not redistributed. Code: [OWNER TO CONFIRM: public repository address and archive DOI]. Licence terms of Crossref and NLM metadata: [OWNER TO CONFIRM: wording].

**Author contributions.** [OWNER TO CONFIRM]

## References
1. Holt AM, Troy AM, Smalheiser NR. Distribution of trial registry numbers within full-text of PubMed Central articles: implications for linking trials to publications and indexing trial publication types. Trials. 2025;26(1):34. PMID: 39891272. doi:10.1186/s13063-025-08741-w
2. Salholz-Hillel M, Strech D, Carlisle BG. Results publications are inadequately linked to trial registrations: An automated pipeline and evaluation of German university medical centers. Clin Trials. 2022;19(3):337-346. PMID: 35362331. doi:10.1177/17407745221087456
3. Liu S, Bourgeois FT, Dunn AG. Identifying unreported links between ClinicalTrials.gov trial registrations and their published results. Res Synth Methods. 2022;13(3):342-352. PMID: 34970844. doi:10.1002/jrsm.1545
4. Kober MS, Vasu R, von Gernler M, Janiaud P, Hemkens LG, Ineichen BV. Automated methods for linkage between clinical trial registrations and corresponding publications: a scoping review. J Clin Epidemiol. 2026;:112624. PMID: 43234281. doi:10.1016/j.jclinepi.2026.112624
5. de Jonge H, Kramer B. Manuscript submission systems and metadata completeness in Crossref: Patterns and associations. PLoS One. 2026;21(3):e0345417. PMID: 41871134. doi:10.1371/journal.pone.0345417
6. Holt AW, Smalheiser NR. Enhancing the scope of the Trials to Publications tool by identifying ClinicalTrial.gov registry mentions in full-text. Trials. 2026;27(1). PMID: 42035165. doi:10.1186/s13063-026-09747-8
7. Altman DG, Furberg CD, Grimshaw JM, Shanahan DR. Linked publications from a single trial: a thread of evidence. Trials. 2014;15:369. PMID: 25248292. doi:10.1186/1745-6215-15-369
8. von Elm E, Altman DG, Egger M, Pocock SJ, Gøtzsche PC, Vandenbroucke JP. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. PLoS Med. 2007;4(10):e296. PMID: 17941714. doi:10.1371/journal.pmed.0040296
9. Crossref. Linking clinical trials = enriched metadata and increased transparency. Crossref blog, 2016. doi:10.64000/ahjmk-mre44
10. Crossref. Linked clinical trials (Crossmark documentation). https://www.crossref.org/documentation/crossmark/linked-clinical-trials/. Accessed 26 December 2026.
11. National Library of Medicine. PubMed User Guide. https://pubmed.ncbi.nlm.nih.gov/help/. Accessed 26 December 2026.
12. National Library of Medicine. MEDLINE/PubMed XML element descriptions (archived copy of 20 February 2024). https://wayback.archive-it.org/org-350/20240220194809/https://www.nlm.nih.gov/bsd/licensee/elements_descriptions.html. Accessed 26 December 2026.
