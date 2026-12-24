# Age and sex tags in PubMed records of randomised trials with one-sided eligibility, by indexing method: a registry-linked cross-sectional study

Authors: [OWNER TO CONFIRM: names, affiliations, ORCID]

## Abstract

**Background.** PubMed's age and sex filters retrieve only records carrying the matching Medical Subject Headings (MeSH) check tag. MEDLINE indexing is done by algorithm, with human curation of some records. We measured how often reports of trials restricted to one sex or age extreme lack the tag implied by registry eligibility.

**Methods.** We studied randomised ClinicalTrials.gov trials open only to one sex, or only to people under 18 or 65 and over, with a linked PubMed record. One report per trial was chosen by a rule that ignored check tags and indexing method. The primary outcome was the proportion of automatically indexed reports lacking an implied tag, judged by a rule fixed before the pilot: unsafe if the lower 95% limit exceeded 10%, safe if the upper limit was below 5%, intermediate otherwise. The co-primary analysis compared automated with manual indexing in 2019 to 2022 (Mantel-Haenszel risk difference).

**Results.** Among 17,111 trials, 10,948 had an eligible report. An implied tag was missing from 106 of 1939 automatically indexed reports (5.5%; 95% CI 4.5 to 6.6; intermediate), 49 of 3326 curated reports (1.5%) and 73 of 5683 manually indexed reports (1.3%). Clustering by journal gave 4.4 to 6.6 (post hoc). The adjusted difference between automated and manual indexing was 4.9 percentage points (2.8 to 7.0). Among automated reports it was 13.4% for male-only and 3.3% for female-only trials. In 2019 to 2022 the crude proportions were 6.5% automated, 5.2% curated and 1.1% manual (post hoc). Post hoc, a keyword search found the group stated in the title or abstract for 33 of the 106 automated reports lacking a tag (31%) and 42 of 73 manual ones (58%).

**Conclusions.** About one automatically indexed trial report in 18 would not be retrieved by the age or sex filter matching its trial's eligibility. Most did not state the group in the title or abstract, so the excess over manual indexing may reflect unstated groups more than tagging mistakes. Sensitive searches should not rely on these filters alone. The comparison is observational; causation is not shown. No person has yet read the flagged reports.

**Keywords:** Medical Subject Headings; Abstracting and Indexing; PubMed; Information Storage and Retrieval; Randomized Controlled Trials as Topic; Registries

## Introduction

Searchers often narrow a PubMed search by sex or age. The sex filters are searches for the MeSH headings Female or Male, and the age filters are searches for age-group headings; the PubMed help page warns that sex filters can exclude some otherwise relevant results that lack these headings (https://pubmed.ncbi.nlm.nih.gov/help/). These headings, known as check tags, are meant to be applied whenever the group is studied or mentioned (https://wayback.archive-it.org/org-350/20240816211301/https://www.nlm.nih.gov/bsd/indexing/training/CHK_010.html). Age-limited searching in MEDLINE has long been imperfect [1,2], although check tags were the most consistently applied headings when human indexing was studied [3].

The National Library of Medicine has indexed all MEDLINE journals automatically since April 2022, with human review of selected records, including some clinical trials (https://www.nlm.nih.gov/bsd/indexfaq.html). In April 2024 a neural-network indexer replaced the earlier algorithm (https://www.nlm.nih.gov/pubs/techbull/ma24/ma24_mtix.html). A recent review concluded that automated indexing had not reached equivalence with human indexing [4]. A pilot comparison of 20 records found that an early version of the indexer often omitted the Aged tag [5]. Other studies reported that algorithmic indexing missed important concepts [6] and that a species filter wrongly excluded more human trials when records had been indexed automatically [7].

A trial registry offers a reference standard that does not depend on anyone reading the paper for indexing: if a trial admitted only men, its report should be retrievable as a study of males. We found no study comparing check tags with registry eligibility in searches of PubMed and the web on 17 and 18 December 2026, including web searches for preprints on OSF and medRxiv. We did not search Embase or Google Scholar, or the OSF and medRxiv search engines directly, so this does not show that none exists. The National Library of Medicine has described work to automate 40 check tags, using only titles and abstracts (Le and Mork, https://lhncbc.nlm.nih.gov/LHC-publications/pubs/CheckTagsMeSHTermsIndexingResearchProject.html, read 18 December 2026).

We asked how often the PubMed record of a trial report lacks the check tag implied by one-sided registry eligibility, and whether this differs by indexing method.

## Methods

### Design and protocol

This was a cross-sectional study linking ClinicalTrials.gov to PubMed. The protocol and analysis code, with SHA-256 hashes, were pushed to a public repository on 17 December 2026 at 23:36:48 UTC, before the records of the main sample were downloaded (https://github.com/mahmood726-cyber/synthesis-mesh-age-sex-protocol, tag v1.0). The registry search and a pilot in a separate tenth of trials had been run before that. The study was not registered elsewhere. Reporting follows the STROBE statement [8].

### Trials and reports

Using the ClinicalTrials.gov API, version 2, on 17 December 2026 we identified randomised trials with at least one reference of the type that the registry derives from PubMed, and with one-sided eligibility in at least one of four groups: female participants only; male participants only; maximum age under 18 years; or minimum age 65 years or more. A trial could belong to two groups. A group was dropped for a trial if its posted baseline table showed any participant outside it.

A tenth of trials, fixed by a hash of the registry number, was used for piloting and excluded from the analysis. All other trials were included, without sampling. For each, we retrieved the linked PubMed records. A record was eligible if it had MEDLINE status and MeSH headings; named no ClinicalTrials.gov number other than this trial's in its data-bank field, title or abstract; did not have a publication type indicating a review, meta-analysis, letter, comment, editorial, news item, erratum, retraction, guideline or protocol; did not have a title indicating a protocol, design, rationale, post hoc, secondary, pooled, subgroup, substudy, baseline, review, meta-analysis, cost or qualitative report; and was published in or after the month of primary completion. The earliest eligible record was chosen. The rule did not use check tags or indexing method.

### Variables and outcome

Indexing method came from the PubMed record: automated (algorithm only), curated (algorithm with human review) or manual (no method attribute, meaning full human indexing). We assumed that this attribute, which describes MeSH indexing, covers check tags.

The outcome was that the report lacked every heading accepted for at least one of its trial's groups: Female for female-only trials; Male for male-only trials; any of Infant, Newborn; Infant; Child, Preschool; Child; or Adolescent for trials of people under 18; and Aged or Aged, 80 and over for trials of people 65 and over. These are the headings that the corresponding PubMed filters search for, according to the equivalents listed on the PubMed help page (https://pubmed.ncbi.nlm.nih.gov/help/, read 17 December 2026).

### Analysis

The primary estimate was the proportion of automatically indexed reports with the outcome, in all publication years, with a Wilson 95% interval [9]. The decision limits reflect the 95% sensitivity usually asked of a high-sensitivity search filter: a lower limit above 10% meant unsafe, an upper limit below 5% meant safe, and anything else intermediate. These limits were written down before any pilot record was examined.

The co-primary estimate was the difference between automated and manual reports for publication years 2019 to 2022, when both methods were in use, as a Mantel-Haenszel risk difference within strata of publication year and eligibility group [10], with the variance estimator of Sato and colleagues (reviewed in [11]). A difference was claimed only if the 95% interval excluded zero.

The protocol also listed: proportions by indexing method and group; the difference between automated or curated and manual indexing; the difference within strata of journal and year; and the primary proportion among trials with a single linked paper, among trials with a posted baseline table, and by the date on which indexing was completed.

After seeing the main results we added, post hoc and descriptively: the reasons why records were ineligible; the tags carried by reports that lacked an implied one; crude proportions for 2019 to 2022 and by publication year; a description of the reports by indexing method; an interval for the primary estimate from 4000 bootstrap samples of journals, to allow for clustering; the proportion lacking a tag by publication period; the primary analysis with the completion-date rule not applied to trials without a primary completion date; and, for each report lacking a tag, whether a keyword search of its title and abstract found words for the trial's group (women, men, children, older people and related terms); and, for automated reports of male-only trials, the other MeSH headings carried by those with and without the Male tag. The last is a rough proxy for what an indexer that reads only titles and abstracts could tag; it is liberal (words such as school or aged also count), so it probably overstates how often the group was stated. Abstracts were read in memory and not stored.

### Verification

A second program, written by a separate instance of an AI model from the protocol text without sight of the study code and with its own download, reproduced the primary verdict and the 106 automatically indexed reports lacking a tag. It selected a report for 11,322 trials, not 10,948, mainly because the protocol did not say how to treat trials without a primary completion date (supplement S4). Post hoc, applying no date rule to the 480 main-sample trials without a completion date, as the second program did, added 392 trials and left the result unchanged: 106 of 1944 automated reports (5.5%, 95% CI 4.5 to 6.6; intermediate) and a co-primary difference of 4.8 points (2.7 to 6.9). This is a check of the computation, not an independent human replication.

### Planned human check

The protocol sets out a check of 40 reports lacking a tag (20 automated, 20 manual, drawn at random): whether each reports results from trial participants, and whether the paper shows that they belong to the registry group. It has not yet been done. Until it is, a missing tag here means that the filter would not retrieve the report, not that an indexer erred; the keyword proxy below is not a substitute.

## Results

### Trials and reports

The registry search identified 18,973 trials, of which 1862 fell in the pilot tenth, leaving 17,111 (Figure 1). Posted baseline tables led to 81 eligibility groups being dropped, which removed 77 trials. A further 6086 trials had no eligible report, leaving 10,948 reports. Post hoc, the commonest first reasons for ineligibility among the records of the excluded trials were another or no registry number in the record (2239 record-trial pairs), no MEDLINE status (1816) and an excluded publication type (1627).

![Flow diagram: 18,973 trials; 1862 pilot trials set aside; 17,111 in the main sample; 77 excluded by baseline data; 6086 without an eligible report; 10,948 reports, of which 1939 automated, 3326 curated and 5683 manual.](figures/figure1.png)

**Figure 1. Selection of trials and reports.**

Manually indexed reports were published from 2005 to 2026. All but one of the automatically indexed reports dated from 2019 or later (Table 1).

**Table 1. Selected reports by indexing method (post hoc description).**

| Characteristic | Automated | Curated | Manual |
|---|---|---|---|
| Reports | 1939 | 3326 | 5683 |
| Journals | 651 | 846 | 882 |
| Female-only trials | 897 | 1487 | 2493 |
| Male-only trials | 238 | 463 | 987 |
| Trials of people under 18 | 645 | 1070 | 1905 |
| Trials of people 65 and over | 190 | 354 | 395 |
| Trials with a posted baseline table | 433 | 680 | 1566 |
| Trials with a single linked paper | 1312 | 2297 | 3548 |
| Reports published 2019 to 2022 | 1127 | 520 | 1426 |

### Primary and co-primary outcomes

An implied tag was missing from 106 of 1939 automatically indexed reports (5.5%, 95% CI 4.5 to 6.6). The lower limit did not exceed 10% and the upper limit was not below 5%, so the result was intermediate. Allowing for clustering by journal gave a similar interval (4.4 to 6.6; post hoc). Across all 10,948 reports the proportion was 2.1% (228 reports).

For 2019 to 2022, automatically indexed reports lacked an implied tag more often than manually indexed reports, by 4.9 percentage points (95% CI 2.8 to 7.0; 18 strata). The crude proportions in those years were 6.5% (73 of 1127) for automated, 5.2% (27 of 520) for curated and 1.1% (16 of 1426) for manual reports (post hoc).

### Secondary analyses

The proportion was higher for automated than for curated or manual indexing in all four eligibility groups, most markedly for male-only trials (Table 2, Figure 2).

**Table 2. Reports lacking the implied tag, by eligibility group and indexing method: number/total (%, 95% CI).**

| Group | Automated | Curated | Manual |
|---|---|---|---|
| Female only | 30/897 (3.3, 2.4 to 4.7) | 13/1487 (0.9, 0.5 to 1.5) | 23/2493 (0.9, 0.6 to 1.4) |
| Male only | 32/238 (13.4, 9.7 to 18.4) | 13/463 (2.8, 1.6 to 4.7) | 24/987 (2.4, 1.6 to 3.6) |
| Under 18 only | 28/645 (4.3, 3.0 to 6.2) | 13/1070 (1.2, 0.7 to 2.1) | 21/1905 (1.1, 0.7 to 1.7) |
| 65 and over only | 17/190 (8.9, 5.7 to 13.9) | 10/354 (2.8, 1.5 to 5.1) | 5/395 (1.3, 0.5 to 2.9) |

![Dot plot with 95% intervals. Automated indexing lies to the right of curated and manual indexing in all four groups; the largest value is for male-only trials, about 13%.](figures/figure2.png)

**Figure 2. Reports lacking the implied tag, by eligibility group and indexing method.**

The contrasts with manual indexing kept the same direction in both sensitivity analyses, although the within-journal-year difference (7.1 points, 0.7 to 13.4; 33 strata) is imprecise, its interval running from almost no difference to a large one. Also, the proportion among automated reports was similar for trials with a single linked paper (Table 3). It was lower among reports whose indexing was completed from April 2024, but there were only three such reports with the outcome.

**Table 3. Protocol-listed secondary analyses.**

| Analysis | Result (95% CI) |
|---|---|
| Automated or curated minus manual, 2019 to 2022 | 4.0 points (2.5 to 5.6) |
| Automated minus manual within journal and year (33 strata) | 7.1 points (0.7 to 13.4) |
| Automated, trials with a single linked paper | 72/1312, 5.5% (4.4 to 6.9) |
| Automated, trials with a posted baseline table | 18/433, 4.2% (2.6 to 6.5) |
| Automated, indexing completed before April 2022 | 35/500, 7.0% (5.1 to 9.6) |
| Automated, indexing completed April 2022 to March 2024 | 68/1255, 5.4% (4.3 to 6.8) |
| Automated, indexing completed from April 2024 | 3/184, 1.6% (0.6 to 4.7) |

### What the records carried instead

Post hoc, 72 of the 106 automated reports lacking an implied tag carried no age or sex tag of any kind, compared with 27 of 49 curated and 23 of 73 manual reports. All of the automated reports lacking a tag were tagged Humans. In 3 of the 32 automatically indexed male-only reports without Male, the record carried Female. Post hoc, 1 of these 32 records carried a heading for the prostate or andrology (for example prostatic neoplasms, erectile dysfunction), against 55 of the 206 automated male-only reports that did carry Male (27%); the list of headings is in supplement S2. The commonest other headings in the 32 were study-design terms and a mix of topics such as exercise, sleep, obesity and inguinal hernia.

### Whether the group was stated, and time

Post hoc, a keyword search found words for the trial's group in the title or abstract of 33 of the 106 automated reports lacking an implied tag (31%), 13 of 49 curated (27%) and 42 of 73 manual reports (58%). Related to all reports of the same method, reports that lacked the tag although the group was stated were 33 of 1939 automated reports (1.7%, 95% CI 1.2 to 2.4), 13 of 3326 curated (0.4%, 0.2 to 0.7) and 42 of 5683 manual (0.7%, 0.5 to 1.0).

Manual indexing was almost entirely of older reports and automated indexing of later ones, but the manual proportion was stable: 1.3% (56 of 4250) for reports published 2005 to 2018 and 1.1% (16 of 1426) for 2019 to 2022. Among reports published 2023 to 2026, 4.1% (33 of 811) of automated and 0.7% (18 of 2478) of curated reports lacked an implied tag; only 7 manual reports fell in these years (post hoc).

## Discussion

About 5.5% of automatically indexed trial reports lacked a check tag implied by their trial's eligibility, against 1.3% of manually indexed reports. In 2019 to 2022 alone the crude figures were 6.5% automated, 5.2% curated and 1.1% manual, so curated reports resembled automated ones in the same years. A searcher who applied the corresponding PubMed filter would not see them. By the rule we set in advance the result was intermediate: the loss was not shown to be below 5%, and was well short of the 10% we had set as unsafe for the sample as a whole. The loss was uneven. For automatically indexed reports of male-only trials it was about one in eight, and the lower limit of that estimate was close to 10%. The decision rule did not apply to subgroups.

The omission of age tags is in line with the early pilot comparison [5]. Most affected automated records had no age or sex tag at all, which suggests omission more than confusion between groups. We had thought the male-only excess might reflect topics such as prostate disease, for which Male could be treated as implicit, but the flagged records rarely carried such headings (1 of 32), so that explanation is not supported by these data; what else distinguishes them is unknown, and any account of why male-only reports are missed remains speculation. Fewer than a third of them named the group in title or abstract by our rough keyword search, which, with journal name, publication year and indexing year, are the inputs that the National Library of Medicine lists for the automated indexer (MTIX technical bulletin, accessed 23 December 2026; the page does not list the full text). Counting only reports that did name the group, the gap between automated and manual indexing was about one percentage point rather than four, though the proxy is crude and the comparison mixes years. For a searcher the loss is the same either way, since the filter misses the report; for judging the indexer, many of the omissions may be reasonable. Curated records as a whole resembled manual ones, but in 2019 to 2022 their crude proportion was close to that of automated records; curated records are a selected subset and we cannot say what curation did.

The findings do not say how the current indexer performs. Records completed from April 2024 showed a lower proportion, but they were few, and many recent trial reports are curated, so the automated remainder is a selected group.

For searchers, the practical point is that an age or sex filter trades sensitivity for precision, as the PubMed help page states. Where missing a trial matters, text words for the group can be added to the headings or the filter can be left off [1,2]. We did not test any alternative search.

### Limitations

First, no person has checked the flagged reports, and the keyword proxy for whether the group was stated is crude: it looks at title and abstract only, uses a liberal word list, and cannot tell whether the full text states the group. Some may not report results from the trial's participants (for example studies of carers or laboratory samples), and some papers may not state the group; in the latter case the indexer had nothing to tag, although the filter still misses the report. Second, the report was chosen by an automatic rule, and trials without a PubMed record linked through a registry number were not covered. Linkage depends on authors and journals. Third, registry eligibility and PubMed indexing were read as they stood on one day; either may have changed since publication. Fourth, indexing method was not randomly assigned. Manual records are older, curated records were selected for review (so the automated reports are those that no curator chose to review), and stratification by year, group or journal does not remove differences between the papers. Methods are also tied to the version of the indexer and to journals. The stable manual proportion across periods and the lower curated proportion in recent years do not settle this. Fifth, we studied only one registry, only MEDLINE records, the two one-sided sex groups and two age extremes, so the results do not describe mixed-sex or adult trials. Sixth, we tested single headings, not the longer search filters that combine headings with text words. Seventh, the post hoc analyses are descriptive.

## Conclusions

Reports of trials restricted to one sex or to an age extreme were more likely to lack the matching check tag when indexed automatically than when indexed by people, but most such reports did not state the group in the title or abstract. Searches that must be sensitive should not rely on PubMed's age or sex filters alone.

## Declarations

**Ethics.** The study used public registry and bibliographic records and no individual participant data. [OWNER TO CONFIRM: ethics statement]

**Funding.** [OWNER TO CONFIRM: funding]

**Competing interests.** [OWNER TO CONFIRM: competing interests. If an author edits the journal, this must be declared and an independent editor must handle the article.]

**Author contributions.** [OWNER TO CONFIRM: contributions]

**Data and code availability.** The protocol, code, registry frame and pilot results are public at https://github.com/mahmood726-cyber/synthesis-mesh-age-sex-protocol. The main results, one row per selected report, and the code for the post hoc analyses (17 and 18 December) and figures are prepared for deposit there. [OWNER TO CONFIRM: deposit of results] PubMed records and registry baseline tables can be downloaded again with the code; article titles and abstracts are not redistributed, and records may have changed since 17 December 2026.

**Use of AI.** AI models (Claude, Anthropic) wrote the code, ran the analyses, wrote the second implementation, searched for prior work and drafted the manuscript. [OWNER TO CONFIRM: authors take responsibility for the content]

### Web sources

Dates are the days on which each page was read; the Internet Archive copy is also identified by its snapshot date. PubMed help page (https://pubmed.ncbi.nlm.nih.gov/help/): accessed 17 December 2026. NLM check-tag indexing training page, Internet Archive snapshot of 16 August 2024 (https://wayback.archive-it.org/org-350/20240816211301/https://www.nlm.nih.gov/bsd/indexing/training/CHK_010.html): accessed 17 December 2026. NLM indexing FAQ (https://www.nlm.nih.gov/bsd/indexfaq.html): accessed 17 December 2026. Le and Mork, check tags research project (https://lhncbc.nlm.nih.gov/LHC-publications/pubs/CheckTagsMeSHTermsIndexingResearchProject.html): accessed 18 December 2026. NLM Technical Bulletin on MTIX (https://www.nlm.nih.gov/pubs/techbull/ma24/ma24_mtix.html): accessed 23 December 2026. The claim in the project protocol that about one third of records are curated was not confirmed and is not used.

## References

1. Kastner M, Wilczynski NL, Walker-Dilks C, McKibbon KA, Haynes B. Age-specific search strategies for Medline. J Med Internet Res. 2006;8(4):e25. PMID: 17213044. doi:10.2196/jmir.8.4.e25
2. Kysh L, Baker Z, Bogucka R, Brennan EA, Hinrichs RJ, Willis C. Developing and validating infant hedges for PubMed and Ovid MEDLINE: a Medical Library Association Pediatric Librarians Caucus initiative. J Med Libr Assoc. 2025;113(4):281-289. PMID: 41229662. doi:10.5195/jmla.2025.2034
3. Funk ME, Reid CA. Indexing consistency in MEDLINE. Bull Med Libr Assoc. 1983;71(2):176-83. PMID: 6344946.
4. Giustini D, Amar-Zifkin A, Chen E, Kung JY. Automated indexing in MEDLINE and the Medical Text Indexer (MTI), 2000-2025: a scoping review. J Med Libr Assoc. 2026;114(3):191-207. PMID: 42453322. doi:10.5195/jmla.2026.2406
5. Chen E, Bullard J, Giustini D. Automated indexing using NLM's Medical Text Indexer (MTI) compared to human indexing in Medline: a pilot study. J Med Libr Assoc. 2023;111(3):684-694. PMID: 37483360. doi:10.5195/jmla.2023.1588
6. Amar-Zifkin A, Ekmekjian T, Paquet V, Landry T. Algorithmic indexing in MEDLINE frequently overlooks important concepts and may compromise literature search results. J Med Libr Assoc. 2025;113(1):39-48. PMID: 39975491. doi:10.5195/jmla.2025.1936
7. Askin N, Ostapyk T, Epp C. Filtering failure: the impact of automated indexing in Medline on retrieval of human studies for knowledge synthesis. J Med Libr Assoc. 2025;113(1):58-64. PMID: 39975499. doi:10.5195/jmla.2025.1972
8. von Elm E, Altman DG, Egger M, Pocock SJ, Gøtzsche PC, Vandenbroucke JP. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. PLoS Med. 2007;4(10):e296. PMID: 17941714. doi:10.1371/journal.pmed.0040296
9. Wilson EB. Probable Inference, the Law of Succession, and Statistical Inference. Journal of the American Statistical Association. 1927;22(158):209-212. doi:10.1080/01621459.1927.10502953
10. Greenland S, Robins JM. Estimation of a common effect parameter from sparse follow-up data. Biometrics. 1985;41(1):55-68. PMID: 4005387.
11. Qiu X, Qian Y, Yi J, Wang J, Du Y, Yi Y, et al. Clarifying the role of the Mantel-Haenszel risk difference estimator in randomized clinical trials. Biometrics. 2025;81(4). PMID: 41171215. doi:10.1093/biomtc/ujaf142
