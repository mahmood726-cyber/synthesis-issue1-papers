# Do posted serious adverse event and death counts agree between the EU Clinical Trials Register and ClinicalTrials.gov? A cross-sectional study

**Article type:** Original research (meta-research).

**Authors:** [OWNER TO CONFIRM: names, affiliations, ORCID]

## Abstract

**Background.** Many trials post results both on the EU Clinical Trials Register and on ClinicalTrials.gov. If the two safety tables differ, reviewers obtain different numbers depending on where they look.

**Methods.** Cross-sectional study of a hash-ordered random sample of trials with posted results on ClinicalTrials.gov and a linked EU trial number. Trials were comparable if both registers posted a safety table for a final analysis, completion dates were within 31 days, and group numbers and denominators matched. The primary outcome was a difference in the total number of participants with a serious adverse event. A frozen rule called differences "common" if the lower 95% confidence limit exceeded 10% and "rare" if the upper limit was below 5%.

**Results.** We fetched 578 trials to obtain 300 comparable ones. Serious adverse event totals differed in 5 of 300 (1.7%; 95% CI 0.7 to 3.8), "rare" by the frozen rule, but this covers only the comparable trials: 278 of 578 (48%) were not comparable, including trials excluded for different group structure. The five differences were 1, 1, 2, 2 and 48 participants. All-cause death totals differed in 9 of 207 trials with comparable death counts (4.3%; 95% CI 2.3 to 8.1), or 9 of 104 with any death (post hoc); in all 9 the ClinicalTrials.gov total was larger, by 1 to 125 deaths (median 13). The verdict depends on which trials count as comparable. Post hoc, among 19 otherwise matched trials excluded for different group numbers or denominators, summed serious adverse event totals differed in 12; adding these 19 trials gives 17 of 319 (5.3%; 95% CI 3.4 to 8.4), "intermediate or uncertain".

**Conclusions.** Where the two registers present the same groups and denominators, their serious adverse event totals rarely differed (1.7%), but that "rare" verdict does not hold once trials with different group structure are added (post hoc); death totals differed more often, sometimes greatly. None of this shows which number is correct. The results are provisional because no person has yet checked the trials.

**Keywords:** Registries; Clinical Trials as Topic; Drug-Related Side Effects and Adverse Reactions; Data Accuracy; Research Design

## Background

ClinicalTrials.gov holds summary results, including adverse events, for many registered trials [1,2], although posting is often late or missing [3]. The EU Clinical Trials Register also requires summary results for trials on it; a study of trials due to report by 2016 found that about half had done so [4], and gaps and inconsistencies in the register's data have been documented [5]. The two registers also disagree on basic fields: completion status differed in 16.2% of 10,492 trials registered on both [6].

Comparisons of ClinicalTrials.gov with journal articles have found frequent discrepancies in serious adverse events: in 38 of 110 trials in one sample [7] and 44 of 139 in another [8], with related findings on reporting of adverse events elsewhere [9]. A trial that posts to both registers offers a different comparison: the same sponsor reports the same trial twice. Differences would then matter to anyone who extracts safety data from one register only. We searched PubMed and the web on 17 December 2026 and found no study comparing posted serious adverse event or death counts between these two registers; we read titles and abstracts, so this does not establish that none exists.

We asked how often the posted numbers of participants with a serious adverse event, and of deaths, differ when trial, completion date, analysis stage and group denominators match. We did not ask which register is right.

## Methods

### Protocol and timing

The protocol, code and their SHA-256 hashes were made public on 17 December 2026 (https://github.com/mahmood726-cyber/synthesis-eu-ctgov-safety-protocol, tag v1.0, commit 3504416, pushed at 22:16:31 UTC). The first main-sample record was fetched after this. Before it, we had examined a pilot of 150 trials, excluded from the main sample, to develop the page parser; no serious adverse event or death count had been compared between registers. About 60 further pages had been viewed earlier to see field formats; those trials were not recorded and some may be in the main sample. The study is not registered in a study registry. Reporting follows the STROBE statement [10] (supplement).

### Data sources

The source of the registry data is ClinicalTrials.gov (API version 2; data timestamp 2026-12-17T10:00:07) and the EU Clinical Trials Register (public results pages). All records were accessed on 17 December 2026. The only processing was extraction of the fields described below and summing of counts across groups. Requests were made one at a time, at least 4 seconds apart to the EU register and 1.5 seconds apart to ClinicalTrials.gov. Contact details were discarded before storage.

### Sample

The frame was all ClinicalTrials.gov studies with posted results and exactly one well-formed EudraCT number among their identifiers (9219 studies). Records sharing a EudraCT number were removed, leaving 9125. Trials were ordered by a hash of their ClinicalTrials.gov number with a fixed seed. The first 150 formed the pilot. From position 151 onward, trials were fetched in order until 300 comparable trials were reached, with a limit of 1200.

### Comparability

Trials were excluded, in this order, if: there was no EU results page; the EU page had no tabular safety data; ClinicalTrials.gov had none; the EU page said posted values were placeholders; the EU page named a different ClinicalTrials.gov number; the EU analysis was not final or the trial was not completed or terminated; the two completion dates differed by more than 31 days or one was missing; the number of reporting groups differed after removing empty groups and one total column; or the set of group denominators differed. A column was treated as a total if its denominator equalled the sum of the others or, failing that, if its title began with words such as "Total" or "All subjects". A column was empty if it had no one at risk, no serious adverse events and no recorded deaths. Use of titles departed from the protocol, which said these rules would use no group names. The rules do not use the numbers of events or deaths.

### Outcomes

The primary outcome was that the number of participants with at least one serious adverse event, summed over groups, differed between registers by one or more. The sum is a posted total and can count a participant twice in crossover or multi-period designs, on both registers alike. The decision thresholds were judgements fixed in advance: above 10% more than one extraction in ten would differ between sources, and 5% is a conventional tolerance. Both are judgements, not established standards; a reader who needs zero tolerance for extraction error may not call 1.7% "rare". Intervals are Wilson 95% intervals [11], which treat trials as independent although trials of one sponsor may be alike (see Limitations). An EU page was flagged as holding placeholders if it contained "not an accurate representation" or "system limitation".

Secondary, descriptive outcomes were: differences in all-cause death totals where every group posted deaths on both registers with matching denominators; either difference in that subset; differences in the set of group-level pairs of denominator and serious adverse event count; the primary proportion by whether the two time-frame descriptions were identical after removing case and punctuation; the size and direction of differences; and the exclusion flow. A sample size of 300 gives an interval half-width of at most 5.7 percentage points.

### Verification

A second parser, written separately within the project, checked for every comparable trial that the EU group counts and denominators used were also found by it. It did not check deaths, column removal or ClinicalTrials.gov.

A second program was also written by a separate AI instance from the protocol text and the stored records, without sight of the study code. It took the results-page and placeholder indicators and the trial information fields as the study code had extracted them, so those steps were not independently checked.

A person has not yet checked any trial. The protocol's human check draws up to 30 differing and 10 agreeing trials (here 5 and 10), and the checker adds the counts on both live pages without seeing the program's numbers. Disagreements would be examined and program errors fixed by general rules; more than 3 program or matching errors among the differing trials would mean the proportion is not reported.

The checker recognises a total column by its heading and its denominator together, whereas the study code used the heading alone in 5 comparable trials. A disagreement in a trial where the two rules differ will be reported separately and not counted as a program error.

Because every differing trial but only a few agreeing trials are checked, correcting what is found would tend to lower the estimate. We declared before the results existed that the frozen result would stay primary and that any weighted correction would be reported as post hoc.

## Results

### Sample

We fetched 578 trials, all on 17 December 2026 (Figure 1). Of these, 122 had no EU results page, 95 had no tabular EU safety data and 12 carried a placeholder notice. One further page named another ClinicalTrials.gov number, 9 were not final on both, 20 had completion dates that differed or were missing, 17 had different numbers of groups and 2 different denominators. The 300 comparable trials had completion dates from 2008 to 2025 (median 2019); 264 were completed and 36 terminated. They had a median of 2.5 groups (maximum 34; 43 had one group) and a median of 217.5 participants, summed over group denominators (Table 1).

**Table 1. Trials by comparability, as recorded on ClinicalTrials.gov.**

| Characteristic | Comparable | No usable table | Table but not comparable |
|---|---|---|---|
| Trials | 300 | 229 | 49 |
| Median completion year | 2019 | 2018 | 2018.5 |
| Terminated | 36 | 48 | 6 |
| Median reporting groups | 2.5 | 3 | 3 |
| Median participants (summed over groups) | 217.5 | 140.5 | 295 |

Completion year and group figures are missing for a few trials without usable tables.

![Flow diagram. Sampling frame of 9219 trials, 9125 after removing shared EudraCT numbers, 150 pilot trials set aside. 578 fetched; 122 had no EU results page, 95 no tabular EU safety data, 12 a placeholder notice, 1 named another NCT number, 9 were not final on both, 20 had differing or missing completion dates, 17 different numbers of groups and 2 different denominators. 300 were comparable; serious adverse event totals differed in 5 and agreed in 295.](figures/figure1.png)

**Figure 1. Selection of comparable trials and the primary result.**

### Primary outcome

Serious adverse event totals differed in 5 of 300 trials (1.7%; 95% CI 0.7 to 3.8). The upper limit is below 5%, so by the frozen rule differences are "rare". The second parser agreed with the first on the group counts and denominators of all comparable trials. Up to 7 differing trials of 300 would still have met the rule for "rare"; 8 or more would not.

### Secondary outcomes

**Table 2. Differences between the registers.**

| Measure | Trials differing, n/N (%) | 95% CI |
|---|---|---|
| Serious adverse event total (primary) | 5/300 (1.7) | 0.7 to 3.8 |
| Group-level denominator and event pairs | 5/300 (1.7) | 0.7 to 3.8 |
| All-cause death total | 9/207 (4.3) | 2.3 to 8.1 |
| Serious adverse event or death total | 14/207 (6.8) | 4.1 to 11.0 |
| Primary outcome, identical time-frame text | 2/172 (1.2) | 0.3 to 4.1 |
| Primary outcome, different time-frame text | 3/128 (2.3) | 0.8 to 6.7 |

Among the 5 differing trials the absolute difference was 1 to 48 participants (median 2), or 0.6% to 27.4% of the larger total (median 8.0%). The EU register had the larger total in 3 and ClinicalTrials.gov in 2. This says nothing about which is correct.

Death totals were not comparable in 93 of the 300 trials: ClinicalTrials.gov had not posted them in 72 and the death denominators differed in 21. In 103 of the 207 comparable trials both registers posted zero deaths; post hoc, the difference was 9 of 104 (8.7%; 95% CI 4.6 to 15.6) among trials with any death. In all 9 differing trials the ClinicalTrials.gov total was larger, by 1 to 125 deaths (median 13); together they had 145 deaths on the EU register and 435 on ClinicalTrials.gov. The registers may apply different definitions or observation periods; we could not establish the reason and do not say which total is right.

**Table 3. Every comparable trial that differed, without identifiers, ordered by size of difference within each outcome. Values follow the frozen rules; in the last row title-based removal dropped a study phase, and the whole tables give 37 and 210 deaths.**

| Outcome | Groups | Participants | EU register total | ClinicalTrials.gov total | Time-frame text identical |
|---|---|---|---|---|---|
| Serious adverse events | 3 | 29 | 4 | 3 | yes |
| Serious adverse events | 4 | 1132 | 166 | 165 | no |
| Serious adverse events | 5 | 99 | 25 | 27 | no |
| Serious adverse events | 2 | 482 | 23 | 25 | yes |
| Serious adverse events | 3 | 588 | 175 | 127 | no |
| Deaths | 5 | 1644 | 4 | 5 | no |
| Deaths | 2 | 1600 | 13 | 16 | no |
| Deaths | 7 | 40 | 7 | 15 | no |
| Deaths | 2 | 11016 | 63 | 72 | no |
| Deaths | 13 | 71 | 7 | 20 | no |
| Deaths | 6 | 41 | 1 | 28 | no |
| Deaths | 3 | 45 | 0 | 38 | yes |
| Deaths | 1 | 127 | 45 | 111 | yes |
| Deaths | 2 | 192 | 5 | 130 | no |

Table 3 gives group numbers and participant totals so that readers can judge the size of each difference. These are aggregate counts already public on both registers; the table omits registry numbers, dates, sponsors and drugs, and no trial is accused of error, since we cannot say which total is right. A determined reader could still match a row to a trial, which is why the table is limited to these columns.

### Excluded trials with tables on both registers

Of the 319 trials that passed every rule up to completion dates, 19 (6.0%; 95% CI 3.8 to 9.1) differed in the number of groups or in denominators and were excluded. Post hoc, we summed their columns anyway: serious adverse event totals differed in 12 of the 19, and in 11 of those 12 the summed participants differed too. Such sums may count different sets of columns or periods, so they are not like-for-like comparisons, but they are what a reader would get by adding the posted columns. Adding these 19 trials to the 300 gives 17 of 319 (5.3%; 95% CI 3.4 to 8.4), which the rule would call "intermediate or uncertain". The second program's reading gives 16 of 316 (5.1%; 95% CI 3.1 to 8.1), with the same verdict. Totals also differed in 3 of 9 trials not final on both registers, 4 of 20 with differing or missing completion dates and 1 of 12 with a placeholder notice, where a difference may be expected.

### Checks and post hoc analyses

The second program also selected 300 comparable trials and found 5 differing on the primary outcome and 9 of 207 on deaths, but its set was not identical: 297 trials were shared. Among these no trial changed between differing and not differing on serious adverse events, but the totals themselves differed between programs in 3 (deaths in 2 of them), because of how columns were removed.

The study code removed columns titled as totals or "all participants" or "all subjects", although the protocol said the group rules use no names, and it kept groups with no one at risk but with recorded deaths. The second program recognised total columns by their denominators only and dropped such groups. Neither rule was right everywhere. Title-based removal affected 5 comparable trials, on both registers; in the largest case it removed the main study phase, so the study compared serious adverse event totals of 45 and 45 where the whole tables give 222 and 222, and death totals of 5 and 130 instead of 37 and 210. The second program in turn kept columns that were real totals, counting people twice, and its denominator rule can also match a real column: in one trial the study code removed a run-in period column of 1006 participants that had no serious adverse events. The same title rule excluded one trial because the title matched on one register only. The second program's counts for time-frame text (2/167 and 3/133) and for differing structure (16/316) were close to those above.

Also post hoc, 10 of the 12 trials excluded for a placeholder notice met all other rules, and none differed on serious adverse events; including them gives 5 of 310 (1.6%).

Also post hoc, the second program repeated its analysis with two other ways of recognising total columns (denominator and event count together, or title alone); each again found 5 of 300 differing.

## Discussion

The result is narrower than "the two registers agree". Of 578 fetched trials, 278 were not comparable, mostly because the EU register had no results page or no tabular safety data; for a reviewer this is probably the larger practical difference between the sources. Among the 300 trials that posted a safety table with matching groups and denominators to both registers, serious adverse event totals almost always agreed (5 of 300, 1.7%). Among otherwise matched trials whose group structure differed, the summed totals often differed, so the frozen verdict applies only after structure has been matched; a reviewer cannot assume it before comparing the two tables.

Differences among the comparable trials were far less frequent than those reported between ClinicalTrials.gov and journal articles [7,8], although the populations and definitions differ and the comparisons are not direct. A likely reason is that many sponsors prepare one set of results and submit it to both registers. If so, agreement shows consistent posting, not accurate measurement.

For evidence synthesis, a second extraction from the other register is unlikely to change a serious adverse event total where groups and denominators already match. Where they do not match, both tables are worth reading. The same should not be assumed for deaths, where the differences were sometimes large. The other register may also fill gaps where one has no table; we did not test that.

### Limitations

No person has checked any trial, and the automated reading was written and checked by AI systems, which can share mistakes; the two parsers and the second program read the same stored sections. The verdict is fragile: three more differing trials would remove "rare", and so would adding the trials excluded for group structure. The planned human check looks at all trials with differing serious adverse event totals but only 10 of 295 agreeing ones, does not examine deaths, so it can find false differences far more readily than missed ones and cannot by itself confirm the verdict. It reads live pages, which may have changed since the access date.

The study code departed from the protocol in using column titles to recognise totals, and in keeping groups with deaths but no one at risk; the second program, which did neither, found the same number of differing trials. The placeholder rule was applied by a text search that no person has checked. Only trials with tables of matching structure were compared, so the estimate does not describe excluded trials; the post hoc sums show that their totals disagreed more often. Differences in the number of participants analysed appear only in the exclusion flow. Different reporting windows cannot be fully ruled out; identical time-frame text does not prove identical windows. Death totals may cover longer periods than adverse events, which is why they were secondary. The frame requires a EudraCT number on the ClinicalTrials.gov record and does not cover trials in the Clinical Trials Information System. Records change, and each was read once. The sample is a random sample of the frame, not of all trials. Sponsors were not stored with the records, so we cannot report how many distinct sponsors the 300 comparable trials or the 5 differing trials involve, nor a sensitivity analysis by sponsor; trials of one sponsor that post one results set to both registers may be alike, and the Wilson intervals, which treat trials as independent, may then be too narrow (class H: a count of distinct sponsors can be obtained with a further fetch). The search for earlier studies relied on titles and abstracts.

Remaining threats are of two kinds. A person can close some: the check of the trials, a full-text reading to confirm that no earlier comparison exists, and a count of distinct sponsors. No further work in this study can remove the others: the design limit of the check, possible copying of one results set to both registers, differing reporting windows and record changes, the single access date, the limits of the frame, the restriction to comparable trials, and mistakes shared by the AI-written programs.

## Declarations

**Ethics.** The study used public, aggregate registry records, not data on individual participants. [OWNER TO CONFIRM: whether an ethics statement or exemption is required]

**Funding.** [OWNER TO CONFIRM: funding, or none]

**Competing interests.** [OWNER TO CONFIRM: the owner of this study is the editor of the intended journal. The manuscript must be handled by an independent editor, and the owner must take no part in editorial decisions on it. State any other interests.]

**Data availability.** ClinicalTrials.gov records and EU Clinical Trials Register pages are public (sources named above, accessed 17 December 2026). The frozen protocol, code and sampling frame are at https://github.com/mahmood726-cyber/synthesis-eu-ctgov-safety-protocol. [OWNER TO CONFIRM: public deposit of the trial-level results, second program, reporting code and human-check sheet]

**Use of artificial intelligence.** An AI assistant (Claude, Anthropic) wrote the protocol and code, ran the analysis, wrote the second program and drafted this manuscript. [OWNER TO CONFIRM: the named authors have checked the work and take responsibility for it]

**Author contributions.** [OWNER TO CONFIRM]

## References

1. Zarin DA, Tse T, Williams RJ, Califf RM, Ide NC. The ClinicalTrials.gov results database--update and key issues. N Engl J Med. 2011;364(9):852-60. PMID: 21366476. doi:10.1056/NEJMsa1012065
2. Tse T, Fain KM, Zarin DA. How to avoid common problems when using ClinicalTrials.gov in research: 10 issues to consider. BMJ. 2018;361:k1452. PMID: 29802130. doi:10.1136/bmj.k1452
3. DeVito NJ, Bacon S, Goldacre B. Compliance with legal requirement to report clinical trial results on ClinicalTrials.gov: a cohort study. Lancet. 2020;395(10221):361-369. PMID: 31958402. doi:10.1016/S0140-6736(19)33220-9
4. Goldacre B, DeVito NJ, Heneghan C, Irving F, Bacon S, Fleminger J, et al. Compliance with requirement to report results on the EU Clinical Trials Register: cohort study and web resource. BMJ. 2018;362:k3218. PMID: 30209058. doi:10.1136/bmj.k3218
5. DeVito NJ, Goldacre B. Trends and variation in data quality and availability on the European Union Clinical Trials Register: A cross-sectional study. Clin Trials. 2022;19(2):172-183. PMID: 35144496. doi:10.1177/17407745211073483
6. Fleminger J, Goldacre B. Prevalence of clinical trial status discrepancies: A cross-sectional study of 10,492 trials registered on both ClinicalTrials.gov and the European Union Clinical Trials Register. PLoS One. 2018;13(3):e0193088. PMID: 29513684. doi:10.1371/journal.pone.0193088
7. Hartung DM, Zarin DA, Guise JM, McDonagh M, Paynter R, Helfand M. Reporting discrepancies between the ClinicalTrials.gov results database and peer-reviewed publications. Ann Intern Med. 2014;160(7):477-83. PMID: 24687070. doi:10.7326/M13-0480
8. Tang E, Ravaud P, Riveros C, Perrodeau E, Dechartres A. Comparison of serious adverse events posted at ClinicalTrials.gov and published in corresponding journal articles. BMC Med. 2015;13:189. PMID: 26269118. doi:10.1186/s12916-015-0430-4
9. Pranić S, Marušić A. Changes to registration elements and results in a cohort of Clinicaltrials.gov trials were not reflected in published articles. J Clin Epidemiol. 2016;70:26-37. PMID: 26226103. doi:10.1016/j.jclinepi.2015.07.007
10. von Elm E, Altman DG, Egger M, Pocock SJ, Gøtzsche PC, Vandenbroucke JP. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. PLoS Med. 2007;4(10):e296. PMID: 17941714. doi:10.1371/journal.pmed.0040296
11. Wilson EB. Probable Inference, the Law of Succession, and Statistical Inference. Journal of the American Statistical Association. 1927;22(158):209-212. doi:10.1080/01621459.1927.10502953
