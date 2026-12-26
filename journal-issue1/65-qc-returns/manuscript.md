# First results submissions to ClinicalTrials.gov that did not meet quality control criteria, 2019 to 2025: a registry study

**Article type:** Original research (meta-research).

**Authors:** [OWNER TO CONFIRM: names, affiliations, ORCID]

## Abstract

**Background.** Summary results sent to ClinicalTrials.gov are posted as complete only after they meet the National Library of Medicine's quality control (QC) criteria, which address apparent errors and clarity. We measured how often the first version submitted did not meet them, and whether this changed.

**Methods.** Registry study of every record with a first results submission from 2019 to 2025, including submissions not yet posted. A first submission "did not meet" QC criteria if the registry's first QC-met date was later than the first submission date, or if the unposted first submission was returned, withdrawn or replaced. This is not the same as rejection. The primary comparison was 2019 with 2025, with 95% intervals resampling lead sponsors. A rule fixed before any study-year proportion was computed, but after counts of unposted submissions had been seen, called a rise of 10 points or more, with lower limit above 5, "worsened substantially".

**Results.** There were 45,699 records; 7 had an unknown outcome. The proportion not meeting QC criteria as first submitted was 77.5% (4292 of 5536) in 2019, 75.5% in 2020, 77.0% in 2021, 84.9% in 2022, 85.9% in 2023, 86.1% in 2024 and 87.6% (6517 of 7443) in 2025. The rise from 2019 to 2025 was 10.0 points (95% CI 7.8 to 12.2), "worsened substantially" by the rule, just past its limit; it was 9.3 points after standardising for sponsor class and 9.2 (6.8 to 11.7) in posted records alone. Post hoc, the rise was 8.5 (5.9 to 11.0) within sponsors submitting in both years and 5.4 (3.7 to 7.1) with every sponsor weighted equally. The proportion with no version meeting QC criteria at 180 days was 24.9% in 2019 and 27.1% in 2025 (difference 2.2 points, -1.1 to 6.6), after 42.1% in 2022 and 43.0% in 2023.

**Conclusions.** In 2025 nearly nine in ten first results submissions did not meet QC criteria as submitted, about ten points more than in 2019 (5.4 for the typical sponsor, a post hoc estimate). NLM's published review criteria appear unchanged, but these data cannot show whether submissions, review practice or the submission system changed.

**Keywords:** Registries; Clinical Trials as Topic; Quality Control; ClinicalTrials.gov; Data Accuracy; Information Dissemination

## Background

ClinicalTrials.gov has accepted summary results since 2008 [1], and United States regulations require them for certain trials [2]. Staff of the National Library of Medicine (NLM) review each submission for apparent errors, deficiencies and inconsistencies. A submission with major problems is returned to the sponsor or investigator, who corrects and resubmits it [1,3]. Each further cycle takes work and can delay final posting.

In an earlier sample of four weeks of submissions in 2015, NLM staff found major issues in 240 of 358 initial results submissions [14]. They later reported that, for results first submitted from 1 May 2017 and reviewed by 30 September 2018, 31% (862 of 2780) of industry records and 17% (582 of 3486) of other records passed the first review cycle [3]. Single institutions have described their own time to posting [4] and a gain in first-cycle success after introducing a checklist [5]. Other work on the results database has examined whether results are reported at all and on time [6]. On 17 December 2026, searching PubMed, Europe PMC, OpenAlex, Consensus and the web, we found no study giving the first-submission figure for all sponsors for 2019 to 2025. We read abstracts and search summaries rather than all full texts, so this does not establish that none exists.

We asked how often the first version of a results submission did not meet NLM's QC criteria, by year from 2019 to 2025, and whether the proportion changed between the first and last of those years.

## Methods

### Protocol and timing

The protocol and analysis code, with their SHA-256 hashes, were published on 17 December 2026 at 22:46:59 UTC (commit) in a public repository [13] (tag v1.0, commit e7a18af; pushed 22:47:10 UTC). Records for 2019 to 2025 were downloaded after that, from 22:47:51 UTC, and the frozen code was run unchanged. The study is not registered in a study registry. Reporting follows the STROBE statement [7] (supplement).

Counts were seen before the protocol was frozen: the totals of posted (39,535) and unposted (6,164) eligible records, and the numbers of each for every year from 2017 to 2026. Because every unposted record with a returned or withdrawn first submission counts as not meeting QC criteria, the unposted counts give a lower bound on the outcome, and that bound rose over the years, partly because recent submissions had had less time to pass. For the study years that bound was at least 8.0% of submissions in 2019 and 18.1% in 2025 (Supplement S4). A few single unposted records from eligible years were also viewed to check field structure. No first-submission proportion had been computed for any eligible year. The decision rule was not changed after these counts were seen.

### Data source and eligibility

We used the public ClinicalTrials.gov API, version 2, data timestamp 2026-12-17T10:00:07. Eligible records, of any study type, had a first results submission date from 1 January 2019 to 31 December 2025. All were included; there was no sampling. Records deleted from the registry cannot be seen. We stored no investigator names or contact details; lead sponsor names were replaced by numbers.

### Outcome

For records with posted results, the API gives the date results were first submitted and the date of the first submission that was consistent with NLM's QC criteria; NLM's definition states that a sponsor may need to submit results one or more times before the criteria are met (ClinicalTrials.gov data element definitions [9]). A posted record did not meet QC criteria as first submitted if the second date was later than the first. For records without posted results, the API lists the dates of each submission cycle. The first submission did not meet the criteria if it had been returned, withdrawn by the sponsor, or followed by a further cycle. A record with a single cycle awaiting review, no history, or a missing or impossible date was unknown and left out of the denominator.

The measure is therefore "did not meet QC criteria as first submitted", not "was rejected". It counts a first version that the sponsor withdrew before review, because posted records do not show whether an earlier version was returned by NLM or withdrawn. A version withdrawn and replaced on the same day by one that passed counts as meeting the criteria.

### Comparison, decision rule and other analyses

The primary comparison was the proportion in 2025 minus that in 2019, in percentage points (the protocol states it as the fall from 2019 to 2025, the same quantity with the sign reversed). Its 95% interval came from 2000 bootstrap replicates resampling lead sponsors, because submissions cluster within sponsors. The rule was: "improved" for a fall of 10 points or more with lower limit above 5; "not improved" for a change under 5 points; "worsened substantially" for a rise of 10 points or more with lower limit above 5; "worsened modestly" for any other rise of 5 points or more; otherwise "modest or uncertain improvement". The labels describe the direction and size of the change in the proportion, not its cause. The 10-point limit is a convention fixed in advance, set below the 14-point difference between industry and other sponsors that NLM staff reported [3].

Secondary analyses, without a decision rule, were: each year; the proportion with no version meeting QC criteria 30, 90, 180 and 330 days after first submission; strata by sponsor (industry or other), study type and the sponsor's number of eligible submissions; and the 2019 to 2025 difference standardised to the 2019 mix of industry and other sponsors. Every record had at least 350 days of follow-up. Sensitivity analyses counted unknown outcomes as all met or all not met, used posted records alone, and left out unposted records whose first submission was withdrawn. The primary outcome is settled at the first review, so longer follow-up does not change it. After seeing the results we added, post hoc, intervals and rule labels for the sensitivity analyses and for the two sponsor groups, a table of record states by year, and the proportion by calendar quarter. At a later review, also post hoc, we added the change within sponsors with a submission in both 2019 and 2025 (each sponsor's own change, weighted by its 2019 submissions), the change with every sponsor weighted equally, the effect of leaving out one sponsor at a time, and a check of whether NLM's published results review criteria changed, using Internet Archive copies of the document [10] and NLM's list of system changes [11].

### Pilot and checks

Before freezing, the method was applied to 7710 records first submitted from 1 May 2017 to 31 August 2018, outside the study window; 7708 had a known outcome (3519 industry and 4189 other sponsors) and 2 did not. The proportion meeting QC criteria at first submission was 27.2% (956 of 3519) for industry and 14.3% (598 of 4189) for other sponsors, 2 to 4 points below NLM's 31.0% and 16.7% [3]. NLM used its own review-cycle records with a different cut-off, and the difference in record numbers (7708 against 6266) is unexplained, and the 2 records without a known outcome are not in either figure. The pilot shows that the two measures behave similarly, not that they agree record by record.

A second program was written by a separate AI instance from the protocol text, without sight of the study code, with its own download. It reproduced the flow counts, yearly results and point estimates, and matched the study file on the submission date, QC-met date and primary outcome of all 45,699 records; its bootstrap limits for the primary comparison differed by less than 0.2 points. It also read a registry field the protocol did not use, the date major QC comments were first posted: 10,572 records with posted results had one, and none of them was classed as meeting the criteria at first submission.

### Rerun on a later snapshot (post hoc)

On 26 December 2026 the frozen code was run again, unchanged, on the registry as of 22 December 2026. There were again 45,699 eligible records (39,542 posted), and the number not meeting QC criteria and the denominator were identical in every year. The bootstrap limits for the primary comparison were 7.9 to 12.3 points. We then added, post hoc, the number of days to a QC-met version among first submissions that did not meet the criteria, counting those with no such version as longer than any observed time (every record had at least 350 days of follow-up).

## Results

The download gave 45,699 eligible records: 39,535 with posted results and 6164 without. Among the unposted, the first submission had been returned in 5960 and withdrawn in 203, and 1 was awaiting review. With 6 posted records whose QC-met date preceded the submission date, 7 outcomes were unknown. Industry was the lead sponsor for 39.7% of records with a known outcome in 2019 and 34.2% in 2025.

**Table 1. State of the first results submission, by year of submission.**

| Year | Records | Posted: met as first submitted | Posted: not met | Unposted: returned | Unposted: withdrawn | Unknown |
|---|---|---|---|---|---|---|
| 2019 | 5537 | 1244 | 3847 | 426 | 19 | 1 |
| 2020 | 6355 | 1556 | 4318 | 461 | 18 | 2 |
| 2021 | 6331 | 1454 | 4267 | 591 | 18 | 1 |
| 2022 | 6121 | 922 | 4231 | 929 | 37 | 2 |
| 2023 | 7012 | 988 | 4852 | 1129 | 43 | 0 |
| 2024 | 6900 | 959 | 4797 | 1107 | 36 | 1 |
| 2025 | 7443 | 926 | 5168 | 1317 | 32 | 0 |

### Primary outcome

The proportion of first submissions not meeting QC criteria rose from 77.5% in 2019 to 87.6% in 2025 (Table 2, Figure 1), a rise of 10.0 points (95% CI 7.8 to 12.2). By the frozen rule this is "worsened substantially". The point estimate passes the 10-point limit by 0.03 points. The yearly series was not a steady climb: it was 75.5% to 77.5% in 2019 to 2021 and 84.9% to 87.6% in 2022 to 2025. Post hoc, by calendar quarter it was 73.3% to 79.4% in every quarter of 2019 to 2021 and 83.3% to 88.7% in every quarter of 2022 to 2025 (Supplement S5), so the step falls between the end of 2021 and the start of 2022.

**Table 2. First submissions not meeting QC criteria as submitted.** Intervals are 95% bootstrap intervals resampling lead sponsors; those for the industry and other-sponsor columns were added post hoc.

| Year | n/N | % (95% CI) | Industry, % (95% CI) | Other sponsors, % (95% CI) |
|---|---|---|---|---|
| 2019 | 4292/5536 | 77.5 (75.0 to 80.3) | 66.8 (62.5 to 72.1) | 84.6 (82.5 to 86.7) |
| 2020 | 4797/6353 | 75.5 (73.0 to 78.0) | 66.8 (63.0 to 71.2) | 81.9 (79.7 to 84.1) |
| 2021 | 4876/6330 | 77.0 (74.6 to 79.5) | 67.5 (63.6 to 71.7) | 84.1 (82.1 to 86.1) |
| 2022 | 5197/6119 | 84.9 (82.7 to 87.0) | 75.1 (71.5 to 78.8) | 91.3 (89.9 to 92.7) |
| 2023 | 6024/7012 | 85.9 (83.8 to 87.7) | 76.8 (73.3 to 80.5) | 91.4 (90.0 to 92.9) |
| 2024 | 5940/6899 | 86.1 (83.7 to 88.3) | 76.8 (72.7 to 81.0) | 91.4 (89.8 to 93.1) |
| 2025 | 6517/7443 | 87.6 (85.8 to 89.4) | 78.2 (74.7 to 81.9) | 92.4 (91.2 to 93.7) |

![Line chart by year, 2019 to 2025, of the percentage of first results submissions not meeting quality control criteria. All sponsors: about 76 to 78 percent in 2019 to 2021, then 85 to 88 percent. Industry sponsors are about 14 to 18 points below other sponsors in every year.](figures/figure1.png)

**Figure 1. First submissions not meeting QC criteria as submitted, by year and lead sponsor group.**

The rise appeared in every stratum. From 2019 to 2025 it was 66.8% to 78.2% for industry and 84.6% to 92.4% for other sponsors; 77.3% to 87.0% for interventional and 81.0% to 93.3% for other studies; and 90.8% to 94.6% for sponsors with one eligible submission, 84.1% to 91.5% for those with 2 to 19, and 73.2% to 84.4% for those with 20 or more. The rise was 11.4 points for industry and 7.9 for other lead sponsors. Standardised to the 2019 mix of industry and other sponsors, the rise was 9.3 points.

Which sponsors submitted also mattered (post hoc). Among the 555 sponsors with a submission in both 2019 and 2025 (4000 and 4703 records), the rise within sponsors was 8.5 points (95% CI 5.9 to 11.0). Weighting every sponsor equally, whatever its number of submissions, the proportion went from 86.8% to 92.2%, a rise of 5.4 points (95% CI 3.7 to 7.1). This answers a different question, about the typical sponsor rather than the typical submission. Leaving out one sponsor at a time moved the primary rise only between 9.7 and 10.4 points, but for 48 of the 3379 sponsors it fell below the 10-point limit. The end years also matter: the rise to 2025 was 12.1 points from 2020 and 10.5 from 2021, and the rise from 2019 to 2024 was 8.6 points.

### Sensitivity analyses

**Table 3. Change from 2019 to 2025 under other choices (labels and intervals added post hoc).**

| Analysis | Rise in points (95% CI) | Label under the rule |
|---|---|---|
| Primary | 10.0 (7.8 to 12.2) | worsened substantially |
| Unknown outcomes counted as met | 10.0 (7.8 to 12.2) | worsened substantially |
| Unknown outcomes counted as not met | 10.0 (7.7 to 12.2) | worsened substantially |
| Unposted withdrawn records left out | 10.1 (7.8 to 12.2) | worsened substantially |
| Posted records only | 9.2 (6.8 to 11.7) | worsened modestly |

The direction and approximate size held, but the word "substantially" did not survive restriction to posted records. That restriction drops submissions that have not yet passed, a larger share in later years.

### Delay

The proportion with no version meeting QC criteria by 180 days after first submission was 24.9% in 2019, 17.7% in 2020, 23.2% in 2021, 42.1% in 2022, 43.0% in 2023, 34.8% in 2024 and 27.1% in 2025 (Figure 2). The difference between 2025 and 2019 was 2.2 points (95% CI -1.1 to 6.6). At 30 days the proportions were 65.8% and 71.4%, and at 330 days 17.3% and 20.8%.

![Line chart by year of the percentage of submissions with no version meeting quality control criteria 30, 90, 180 and 330 days after first submission. All four fall in 2020, rise sharply in 2022, and fall again by 2025 towards the 2019 level.](figures/figure2.png)

**Figure 2. Submissions with no version yet meeting QC criteria, by days since first submission.**

### Time to a passing version (post hoc, 22 December snapshot)

Among first submissions that did not meet the criteria, the median time to a QC-met version was 88 days in 2019, 55 in 2020, 77 in 2021, 174 in 2022, 181 in 2023, 129 in 2024 and 77 in 2025. The share with a QC-met version within 90 days was 50.9% in 2019, 37.2% in 2022 and 55.3% in 2025.

## Discussion

In every year from 2019 to 2025 most first results submissions did not meet NLM's QC criteria as submitted, and the proportion was higher from 2022 onwards. In 2025 about one first submission in eight (12.4%) met the criteria.

Two points limit what the headline comparison means. First, the size of the change sits at the limit of our rule, and the label depends on counting unposted records, on which sponsors submitted and on each sponsor being counted by its number of submissions. The protocol's choice to include unposted records avoids looking only at submissions that eventually succeeded, but "about ten points" describes the result better than "substantially". Second, the choice of end years matters. A post hoc look at the pilot window before the study period (May 2017 to August 2018) shows that the figure was 79.2% for 2017 and 80.5% for 2018, both part years. The years 2019 to 2021 may therefore have been a low period, and a comparison starting in 2017 would show a smaller rise.

First-submission failure and delay did not move together. The proportion still without a passing version at 180 days rose sharply in 2022 and 2023 and then fell back towards its 2019 value, while first-submission failure stayed high. Delay combines NLM review time with the sponsor's time to respond, and the two cannot be separated in these data.

We cannot say why the proportion rose. The step in early 2022 did not coincide with a change we could find in the written rules. Every complete archived copy of NLM's results review criteria that we opened, the first captured in May 2019 and the last in March 2023, was dated 27 June 2018, and the archive's index shows the same file content up to March 2024. NLM's list of system changes shows no change to results review or results validation in 2021 or 2022; the new submission system opened in test form in 2022 added results sections only from December 2024. Unannounced changes in how reviewers apply the criteria would not appear in either source, and we did not trace the history of NLM's separate list of major comments. A change in what sponsors submit, in who submits, in NLM's criteria or review practice, or in the submission system would each produce it. Of these, sponsor mix accounted for only part of the rise. A higher figure does not show that results became less accurate: QC review does not check whether results are correct [8], and stricter review would raise the figure for unchanged submissions.

For sponsors and institutions, the practical message is that a first results submission should be planned as the start of a review exchange. A checklist raised first-cycle success at one institution [5], but that was an uncontrolled before-and-after comparison. NLM holds the reasons for return and could report them by year, which would separate changes in submissions from changes in review.

### Limitations

Posted records keep only two dates, so the number of cycles, the reasons for return and withdrawals before posting are unknown. The measure includes sponsor withdrawals and is not a rejection rate. The data are a snapshot taken on one day; records can be edited or deleted. Dates are whole days, and a same-day correction is not seen. Review practice may have changed although the published criteria document did not. Since January 2020 NLM has publicly shown results for some applicable trials with its comments before review is complete (NLM Technical Bulletin [12]); no record with posted results in the API lacked a QC-met date, so we infer that any such record still under review is among those without posted results, where its first submission is classified by its cycle dates. The 2019 to 2025 comparison is between two chosen years. The registry was open before the protocol was made public, so the public timestamp cannot show that no data had been examined. The 10-point and 5-point limits are conventions. The pilot agreed only approximately with NLM's published figures, and no record was checked against NLM's internal review history. The second program was written by an instance of the same kind of AI model as the first, from the same protocol, so both could share a misreading of the registry's fields; it is a check of computation, not a human replication. The search for earlier studies relied mainly on abstracts and search summaries.

## Declarations

**Ethics.** The study used public registry records about studies, not data on individual participants. [OWNER TO CONFIRM: whether an ethics statement or exemption is required]

**Funding.** [OWNER TO CONFIRM: funding, or none]

**Competing interests.** [OWNER TO CONFIRM: the owner of this study is the editor of the intended journal. The manuscript must be handled by an independent editor, and the owner must take no part in editorial decisions on it. State any other interests.]

**Data availability.** The registry records are public (accessed 17 December 2026). The frozen protocol and code are in the repository cited as [13]. [OWNER TO CONFIRM: public deposit of the record-level file, results, second program and added code]

**Use of artificial intelligence.** An AI assistant (Claude, Anthropic) wrote the protocol and code, ran the analysis, wrote the second program, searched for earlier studies, drafted this manuscript and reviewed the draft, including a second review in a separate session. [OWNER TO CONFIRM: the named authors have checked the work and take responsibility for it]

**Author contributions.** [OWNER TO CONFIRM]

## References

1. Zarin DA, Tse T, Williams RJ, Califf RM, Ide NC. The ClinicalTrials.gov results database--update and key issues. N Engl J Med. 2011;364(9):852-60. PMID: 21366476. doi:10.1056/NEJMsa1012065
2. Zarin DA, Tse T, Williams RJ, Carr S. Trial Reporting in ClinicalTrials.gov - The Final Rule. N Engl J Med. 2016;375(20):1998-2004. PMID: 27635471. doi:10.1056/NEJMsr1611785
3. Zarin DA, Fain KM, Dobbins HD, Tse T, Williams RJ. 10-Year Update on Study Results Submitted to ClinicalTrials.gov. N Engl J Med. 2019;381(20):1966-1974. PMID: 31722160. doi:10.1056/NEJMsr1907644
4. Keyes A, Mayo-Wilson E, Atri N, Lalji A, Nuamah PS, Tetteh O, et al. Time From Submission of Johns Hopkins University Trial Results to Posting on ClinicalTrials.gov. JAMA Intern Med. 2020;180(2):317-319. PMID: 31657841. doi:10.1001/jamainternmed.2019.4710
5. Tetteh O, Nuamah P, Keyes A. Addressing the quality of submissions to ClinicalTrials.gov for registration and results posting: The use of a checklist. Clin Trials. 2020;17(6):717-722. PMID: 32755266. doi:10.1177/1740774520942746
6. DeVito NJ, Bacon S, Goldacre B. Compliance with legal requirement to report clinical trial results on ClinicalTrials.gov: a cohort study. Lancet. 2020;395(10221):361-369. PMID: 31958402. doi:10.1016/S0140-6736(19)33220-9
7. von Elm E, Altman DG, Egger M, Pocock SJ, Gøtzsche PC, Vandenbroucke JP. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. PLoS Med. 2007;4(10):e296. PMID: 17941714. doi:10.1371/journal.pmed.0040296
8. Tse T, Fain KM, Zarin DA. How to avoid common problems when using ClinicalTrials.gov in research: 10 issues to consider. BMJ. 2018;361:k1452. PMID: 29802130. doi:10.1136/bmj.k1452
9. ClinicalTrials.gov data element definitions (API version 2 metadata endpoint). https://clinicaltrials.gov/api/v2/studies/metadata. Accessed 17 December 2026. Web page; no DOI or PMID.
10. National Library of Medicine. Results detailed review items (PDF), via Internet Archive captures from 9 May 2019 to 8 March 2024. https://prsinfo.clinicaltrials.gov/ResultsDetailedReviewItems.pdf. Accessed 17 December 2026. No DOI or PMID.
11. ClinicalTrials.gov Protocol Registration and Results System, What's New. https://register.clinicaltrials.gov/prs/html/whats-new.html. Accessed 17 December 2026. Web page; no DOI or PMID.
12. NLM Technical Bulletin, ClinicalTrials.gov quality control item. https://nlm.nih.gov/pubs/techbull/jf20/jf20_clinicaltrials_qc.html. [OWNER TO CONFIRM: exact item title and access date]. Web page; no DOI or PMID.
13. Protocol and analysis code for this study (tag v1.0, commit e7a18af). https://github.com/mahmood726-cyber/synthesis-qc-returns-protocol. Published 17 December 2026. Not DOI-resolvable.
14. Dobbins HD, Cox C, Tse T, Williams RJ, Zarin DA. Characterizing major issues in ClinicalTrials.gov results submissions. Conference abstract, Peer Review Congress, 2017. https://peerreviewcongress.org/abstract/characterizing-major-issues-in-clinicaltrials-gov-results-submissions/
