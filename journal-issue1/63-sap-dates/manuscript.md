# Can the posted analysis plan of an open-label randomised trial be shown to predate primary completion? A cross-sectional study of ClinicalTrials.gov

**Article type:** Original research (meta-research).

**Authors:** [OWNER TO CONFIRM: names, affiliations, ORCID]

## Abstract

**Background.** A statistical analysis plan (SAP) limits data-driven analysis only if demonstrably fixed early enough. Open-label trials, where treatment is not concealed, have no unblinding to mark that point. We measured how often posted SAP documents on ClinicalTrials.gov are dated after primary completion (final data collection for the main outcome).

**Methods.** Cross-sectional study of 6837 open-label randomised trials with posted results, a dated SAP and actual primary completion in 2018 to 2025. The primary outcome was the proportion whose earliest posted SAP-containing document was dated after primary completion. A rule fixed in advance called dates "often not verifiable" above 50%, "usually verifiable" below 25% and "intermediate" otherwise. Masked trials were compared descriptively. Two AI passes read a random sample of 150 later-dated open-label trials for earlier dates.

**Results.** The earliest posted SAP date was after primary completion in 2115 of 6837 open-label trials (30.9%; "intermediate"; median 161 days after) and 5479 of 14475 masked trials (37.9%). Among open-label trials the figure was 49.3% where every SAP document was stand-alone and 21.4% where any was combined with the protocol. In the sample, both passes found an SAP date by primary completion inside the files in 45 of 150 trials (30.0%; 95% CI 23.2 to 37.8): a stated earlier version in 36 and only a date on the posted pages in 9 (post hoc split). They found an earlier protocol version only in 29 and neither in 72, and disagreed on 4. Post hoc, applying this to all later-dated trials leaves about 21.7% (19.3 to 23.7) of open-label trials without an SAP date by primary completion; these readings are unchecked by a person.

**Conclusions.** For almost one open-label trial in three with posted results and an SAP, the registry dates of the currently posted SAP documents do not show that a plan preceded primary completion; counting dates found inside later-dated files, provisionally just over one in five. Neither shows that plans were written after seeing data. Recording when the first SAP was finalised would let readers settle this directly.

**Keywords:** Clinical Trial Protocols as Topic; Statistical Analysis Plan; Registries; Randomized Controlled Trials as Topic; Open-label trials; Research Design

## Background

Changing an analysis after seeing outcome data can bias the results of a randomised trial. The ICH E9 guideline expects the analysis plan to be finalised before the blind is broken, with a record of when this was done [1], and guidance on SAP content asks for version numbers, dates and a record of revisions [2]. Some groups hold that changes remain acceptable until data lock or unblinding if they are documented [3]. Under the United States Final Rule, the protocol and SAP are submitted to ClinicalTrials.gov with results for the trials it covers [4].

Published work shows that analyses are often not fully specified or are changed without explanation [5,6]. In 100 trials published in 2018, a prespecified analysis for the primary outcome was publicly available for 12, and only two of those documents were dated before recruitment began [7]. In trials from six general medical journals most had a plan available, but many of the documents were dated after the trial had started [8]. In a random subsample of 76 trials from five general medical journals, analysis plans were available for 35, and for only 5 of these was a version dated before enrolment included [9]. Access to analysis plans for COVID-19 trials was limited [10], and posting of protocols and SAPs on ClinicalTrials.gov is incomplete, particularly outside the United States [11].

A posted plan lets a reader compare what was planned with what was reported. The comparison means less if the plan cannot be placed in time. Open-label trials have no unblinding, and accumulating outcomes may be visible to investigators from the first participant. We asked, of open-label randomised trials with posted results and a posted SAP, how often every posted SAP-containing document is dated after the actual primary completion date. On 17 December 2026 we searched PubMed, Europe PMC, OpenAlex, Consensus and the web for studies comparing posted SAP dates with registry completion dates and found none; we read titles and abstracts, not all full texts, so this does not establish that none exists.

A date after primary completion does not mean that a plan was written after outcome data were seen. Finalising an SAP between the last visit and database lock is ordinary practice, and database lock is not recorded in the registry.

## Methods

### Protocol and timing

The protocol, the analysis code and their SHA-256 hashes were committed on 17 December 2026 at 21:20:46 UTC and pushed to a public repository at 21:20:59 UTC (https://github.com/mahmood726-cyber/synthesis-sap-dates-protocol, tag v1.0, commit 0b93977). The records used for the results were downloaded after that, from 21:21:51 UTC. Before publication of the protocol we had requested counts of eligible trials and examined a pilot of 60 trials whose primary completion dates lay outside the study window; the pilot did not tabulate document dates against completion dates. The study is not registered in a study registry. Reporting follows the STROBE statement [12] (supplement).

### Data source and eligibility

We used the ClinicalTrials.gov API, version 2.0.5, data timestamp 2026-12-17T10:00:07. Eligible trials had randomised allocation, posted results, at least one posted document flagged by the registry as containing an SAP, all such documents dated, and an actual primary completion date from 2018-01-01 to 2025-12-31. Open-label trials were those registered with masking "none". The comparison group had single, double, triple or quadruple masking. All eligible trials were included.

### Variables and outcome

The registry's document date is declared by the sponsor and is defined (ClinicalTrials.gov results data element definitions, https://clinicaltrials.gov/policy/results-definitions, read 17 December 2026) as the date on which the uploaded document was most recently updated and, if needed, approved by an ethics board. It therefore dates the latest version, not the first. A combined protocol and SAP file has a single date, which may reflect an amendment unrelated to the analysis. The primary outcome was that the earliest date among a trial's posted SAP-containing documents was later than the actual primary completion date. A completion date given only as a month was taken as the last day of that month.

The decision rule applied to the open-label proportion itself: above 50%, "often not verifiable"; below 25%, "usually verifiable"; otherwise "intermediate". The limits are conventions fixed in advance; no external standard exists. Because the whole eligible population was analysed, registry proportions are reported without confidence intervals.

### Secondary and sensitivity analyses

The protocol fixed these descriptive analyses: the same measure in masked trials; by whether SAP documents were stand-alone or combined with the protocol; thresholds of more than 30, 90 and 365 days after primary completion, and after study completion; every SAP document dated after study start; a separately posted protocol dated on or before primary completion; a current SAP document uploaded on or before primary completion; and by sponsor class, completion year and phase. Sensitivity analyses took month-only completion dates as the first day of the month or excluded them, excluded documents dated after their upload, and excluded 2025 completions.

### Reading of documents

We drew a simple random sample of 150 open-label trials with a later date (seed 20261217) and retrieved their SAP-containing documents. Each trial was coded A if a file stated that an earlier version of the SAP, or of the statistical section of a combined file, was dated on or before primary completion; B if not A but an earlier protocol version was so dated, without showing what it said about analysis; C if neither; and U if unreadable. A posted file whose own cover or page date preceded completion, although the registry date did not, was coded A. Readers also recorded whether the cover date matched the registry date and whether the file stated that the plan was fixed before database lock or access to outcome data; such a statement was not verified. The earliest stated SAP date was also recorded but is not summarised, because the readers differed in what they entered for combined files.

Two passes were made by separate instances of an AI model (Claude Sonnet 5.5, Anthropic), neither seeing the other's codes. Both received the same files, extracted text and script-selected candidate lines, so they can share omissions. They read covers, version and amendment histories and further passages where unclear, viewing page images where text was missing; they did not read every document from end to end. The instructions are in the supplement. No AI adjudication was done: we report each pass and the trials on which they agreed. A person has yet to check 20 of the trials (drawn with seed 20261218; both passes had coded 6 of them A, 5 B and 9 C) and, for 10 of them, the registry's record history. The check sheet shows the AI codes and notes, so this check will not be blind to them. The protocol also sends the trials on which the passes disagreed to a person. All results from the reading are provisional until then.

### Statistical methods

Results are counts and proportions. Sample proportions have Wilson 95% intervals [13]; agreement between passes is given as a count and Cohen's kappa. No hypothesis tests or adjusted estimates were made.

After an automated review of a draft we added, post hoc: the delay among trials with a later date; the primary outcome by sponsor group within document form; a split of code A into stated earlier versions and dates appearing only on the posted pages, made by an AI from the readers' notes; the proportion of all open-label trials with a later registry date and no SAP date by primary completion in the files (the registry proportion multiplied by one minus the sample proportion with code A, and again counting only stated earlier versions); and a count of trials with results but no posted SAP.

### Verification

A second program was written by a separate AI instance from the protocol text, without sight of the study code, using its own download. It reproduced the eligible and flagged trial sets and the primary counts exactly. It differed on one secondary item: the study code counted combined files as separately posted protocols. We report that item as the protocol describes it: 2025 of 6837 open-label trials, where the study code gave 5553 (deviation 1, supplement). This is a check of the computation, not an independent human replication.

## Results

The queries returned 6838 open-label and 14476 masked trials. One trial in each group was excluded because the primary completion date was not recorded as actual, leaving 6837 and 14475 (Figure 1). Post hoc, of 6969 open-label randomised trials with posted results and primary completion dates in the window, 6838 had a document flagged as containing an SAP and 131 did not.

![Flow diagram. Open-label: 6838 records, 6837 analysed, 2115 with the earliest SAP date after primary completion and 4722 on or before. Masked: 14476 records, 14475 analysed, 5479 after and 8996 on or before.](figures/figure1.png)

**Figure 1. Flow of registry records and the primary classification.**

### Primary outcome

In 2115 of 6837 open-label trials (30.9%) every posted SAP-containing document was dated after primary completion. By the frozen rule the answer is "intermediate". The verdict did not change in any sensitivity analysis (range 30.9% to 31.3%). Post hoc, the median delay among these 2115 trials was 161 days (interquartile range 47 to 355), and 361 were within 30 days.

### Secondary outcomes

**Table 1. Dates of posted SAP-containing documents relative to trial dates.**

| Measure | Open-label, n/N (%) | Masked, n/N (%) |
|---|---|---|
| After primary completion (primary outcome) | 2115/6837 (30.9) | 5479/14475 (37.9) |
| More than 30 days after | 1754/6837 (25.7) | 4289/14475 (29.6) |
| More than 90 days after | 1330/6837 (19.5) | 2785/14475 (19.2) |
| More than 365 days after | 478/6837 (7.0) | 809/14475 (5.6) |
| After study completion | 1518/6832 (22.2) | 4111/14475 (28.4) |
| After study start (every SAP document) | 5565/6837 (81.4) | 12164/14475 (84.0) |
| After primary completion: stand-alone SAP documents only | 1154/2342 (49.3) | 3819/6708 (56.9) |
| After primary completion: any combined protocol and SAP | 961/4495 (21.4) | 1660/7767 (21.4) |
| Stand-alone SAP date alone, where a stand-alone SAP exists | 1158/2349 (49.3) | 3832/6727 (57.0) |
| Separately posted protocol dated on or before primary completion | 2025/6837 (29.6) | 5883/14475 (40.6) |
| Neither an SAP nor a protocol dated on or before primary completion | 1173/6837 (17.2) | 2328/14475 (16.1) |
| A current SAP document uploaded on or before primary completion | 141/6837 (2.1) | 208/14475 (1.4) |

Note to Table 1: the two stand-alone rows differ in who is counted. The first counts the trials in which every posted SAP document was stand-alone (2342); the date used is the earliest SAP document, as for the primary outcome. The second counts every trial with at least one stand-alone SAP document (2349, which adds 7 trials that also had a combined file) and uses the earliest stand-alone document only. The two figures are both 49.3% by coincidence of rounding, not because one row repeats the other.

The proportion fell steadily as a longer delay was required (Figure 2). It was more than twice as high when the plan was a stand-alone document as when a combined file was present. Among the 2115 open-label trials with a later date, 942 (44.5%) had a separately posted protocol dated on or before primary completion, which may or may not have specified the analysis. Almost all current SAP files were uploaded after primary completion, as expected when documents are submitted with results, so upload dates could rarely support the declared date.

![Line chart of the percentage of open-label trials whose earliest SAP date is more than a given number of days after primary completion, from 365 days before to 730 days after. The line for stand-alone documents lies above the line for all trials, which lies above the line for combined files; the three converge about one year after completion.](figures/figure2.png)

**Figure 2. Open-label trials by how long after primary completion the earliest posted SAP date fell. Negative values are days before completion.**

Among open-label trials the primary proportion was 42.3% (860/2034) for industry lead sponsors, 34.1% (74/217) for the National Institutes of Health, 33.5% (61/182) for other United States federal agencies and 25.6% (1090/4257) for the registry's "other" class. It ranged from 28.3% to 33.7% across completion years 2018 to 2025 (supplement). Post hoc, the difference between industry and "other" sponsors was largely one of document form: with stand-alone documents only, 50.0% (774/1549) for industry and 47.4% (323/682) for "other"; with any combined file, 17.7% (86/485) and 21.5% (767/3575). Industry more often posted stand-alone documents.

### Reading of sampled documents

The sample contained 155 documents from 150 trials; all were retrieved. The two passes gave the same code for 146 trials (kappa 0.96); they marked 27 and 15 trials as unsure. Agreement is summarised beside Table 2: kappa 0.96 and 4 disagreements among 150 trials.

**Table 2. Codes from two AI reading passes of 150 sampled open-label trials with a later registry date (provisional). Agreement: same code in 146 trials, kappa 0.96; 4 disagreements, which are not in the "both passes" column.**

| Code | Pass 1 | Pass 2 | Both passes, n (%; 95% CI) |
|---|---|---|---|
| A: SAP or statistical-section date on or before primary completion found in the files | 47 | 46 | 45 (30.0; 23.2 to 37.8) |
| B: earlier protocol version only | 30 | 32 | 29 (19.3; 13.8 to 26.4) |
| C: neither | 73 | 72 | 72 (48.0; 40.2 to 55.9) |
| U: unreadable | 0 | 0 | 0 |

Of the 45 trials coded A by both passes, 36 had a stated earlier version and 9 only a date on pages of the posted file (post hoc split); in 8 of these 9, pass 1 recorded that the cover carried the later registry date, so the earlier date was on other pages. The cover date matched the registry date in 147 of 150 trials in pass 1 and 146 in pass 2. A statement that the plan was fixed before database lock or access to outcome data was found in 15 and 14 trials respectively.

Post hoc sensitivity to the trials marked unsure (23 December 2026; code/sensitivity_unsure.py): 30 trials were marked unsure by at least one pass (12 by both), and 11 of the 45 trials coded A by both passes were among them. Counting every unsure trial as not A (34 trials), the implied figure without an SAP date by primary completion is 23.9% (21.7 to 25.8). Counting every unsure trial as A (64 trials, an extreme bound), it is 17.7% (15.3 to 20.1). The reported 21.7% lies between the two; the range is wide, so the figure should be read as provisional until the human check.

## Discussion

For almost one open-label randomised trial in three that posted results and an SAP, the dates of the currently posted SAP documents do not show that a plan existed at primary completion. Under the rule fixed in advance this is "intermediate": neither usual nor rare. Primary completion is also a lenient point of reference for an open-label trial. Four in five trials had no posted SAP document dated on or before study start, although the date is that of the latest version and so does not show that no plan existed then.

The registry date alone overstates how often no earlier plan date is documented. In about three in ten sampled trials with a later registry date, a posted file itself gave an SAP date on or before primary completion, mostly as a stated earlier version. If that share holds for all such trials, about 21.7% of open-label trials (19.3% to 23.7%, reflecting only the sampling of 150 trials; it ignores misclassification by the AI readers, which could move the figure in either direction) would have neither a registry date nor a date in the file by primary completion. Counting only stated earlier versions (36 of 150), the figure is 23.5% (21.2% to 25.4%). We do not apply the decision rule to these figures. The rule was fixed for registry dates, and the estimate is post hoc, not checked by a person and corrects in one direction only: files of the 4722 trials with a registry date on or before primary completion, 3534 of them with a combined file, were not read, so a file whose own dates are later than its registry date would be missed there. A statement inside a later file is also weaker evidence than the earlier file. About half of the sampled trials had files giving neither an earlier SAP nor an earlier protocol version so dated, which still does not establish that none existed.

The difference between stand-alone and combined files is large and should not be read as better practice where files are combined. A combined file carries one date, which may be that of a protocol amendment or, for an unamended document, of the original protocol; the date says little about when the statistical section was last changed. The higher figure in masked trials is not evidence of worse practice either: plans in masked trials may properly be finalised after the last visit and before unblinding, and the groups differ in sponsors and document forms.

Studies of published trials have found that dated, prespecified analysis plans are often unavailable [7,8]. Our study addresses a narrower point in a larger population: whether what is posted can be placed before a registry date. It does not assess what the plans say or whether reported analyses follow them.

The decisive missing evidence on when each document first appeared is the registry record history, which this study did not use. Without it the first finalised date of an SAP cannot be known, and the primary outcome is best read as an upper bound on how often no earlier plan can be shown, not as a measure of late planning. A labelled post hoc pull of record history for the 150 sampled trials would be the most direct next step; it needs network access and has not been done. A simple change would help. If the registry recorded, for the SAP, the date of the first finalised version and a list of later versions, as SAP guidance already asks authors to do within the document [2], a reader could answer the question without opening files or searching record histories. Sponsors can do the same now by keeping the version history in the posted document.

### Limitations

Only the currently posted documents were assessed; earlier uploads may be visible in the record history, which the API used here does not provide and which is the decisive missing evidence on first posting dates (see Discussion). Document dates are declared by sponsors, date the latest version and may reflect ethics approval of an amendment. Primary completion is not database lock, and a date on or before completion is not proof of prespecification. Registered outcome measures have their own history and may prespecify outcomes, though not analyses. The population is limited to trials that posted both results and an SAP; it says nothing about trials without posted results. Documents were identified by the registry's SAP flag, so statistical sections in files flagged only as protocols were not counted. Masking is as registered. The 25% and 50% limits are conventions. The document reading was done by two instances of one AI model, which can share errors; they did not read every page, and some version tables are images that text extraction misses; and no person has yet checked the codes; the planned check is not blind to the AI codes, which may favour agreement. The planned record-history check of 10 trials, not yet done, is small. Documents of trials with an earlier registry date were not read. The registry was open before the protocol was made public, so the public timestamp cannot show that no data were looked at earlier. The search for earlier studies, made on 17 December 2026, relied on titles and abstracts.

## Declarations

**Ethics.** The study used public registry records and documents about trials, not data on individual participants. [OWNER TO CONFIRM: whether an ethics statement or exemption is required]

**Funding.** [OWNER TO CONFIRM: funding, or none]

**Competing interests.** [OWNER TO CONFIRM: the owner of this study is the editor of the intended journal. The manuscript must be handled by an independent editor, and the owner must take no part in editorial decisions on it. State any other interests.]

**Data availability.** ClinicalTrials.gov records and documents are public (accessed 17 December 2026). The frozen protocol and code are at https://github.com/mahmood726-cyber/synthesis-sap-dates-protocol. [OWNER TO CONFIRM: public deposit of the downloaded records, trial-level results, reading codes and instructions, second program and figure code]

**Use of artificial intelligence.** An AI assistant (Claude, Anthropic) wrote the protocol and code, ran the analysis, wrote the second program, performed both reading passes, drafted this manuscript and reviewed drafts of it. [OWNER TO CONFIRM: the named authors have checked the work and take responsibility for it]

**Author contributions.** [OWNER TO CONFIRM]

## References

1. ICH Harmonised Tripartite Guideline. Statistical principles for clinical trials. International Conference on Harmonisation E9 Expert Working Group. Stat Med. 1999;18(15):1905-42. PMID: 10532877.
2. Gamble C, Krishan A, Stocken D, Lewis S, Juszczak E, Doré C, et al. Guidelines for the Content of Statistical Analysis Plans in Clinical Trials. JAMA. 2017;318(23):2337-2343. PMID: 29260229. doi:10.1001/jama.2017.18556
3. Yu Q, George SZ, Kyriakides TC, Rhon DI, Morasco BJ, Dziura J, et al. Adapting to change: experiences and recommendations from the Pain Management Collaboratory on modifying statistical analysis plans. Pain Med. 2024;25(Suppl 1):S49-S53. PMID: 39514871. doi:10.1093/pm/pnae073
4. Zarin DA, Tse T, Williams RJ, Carr S. Trial Reporting in ClinicalTrials.gov - The Final Rule. N Engl J Med. 2016;375(20):1998-2004. PMID: 27635471. doi:10.1056/NEJMsr1611785
5. Chan AW, Hróbjartsson A, Jørgensen KJ, Gøtzsche PC, Altman DG. Discrepancies in sample size calculations and data analyses reported in randomised trials: comparison of publications with protocols. BMJ. 2008;337:a2299. PMID: 19056791. doi:10.1136/bmj.a2299
6. Greenberg L, Jairath V, Pearse R, Kahan BC. Pre-specification of statistical analysis approaches in published clinical trial protocols was inadequate. J Clin Epidemiol. 2018;101:53-60. PMID: 29864539. doi:10.1016/j.jclinepi.2018.05.023
7. Kahan BC, Ahmad T, Forbes G, Cro S. Public availability and adherence to prespecified statistical analysis approaches was low in published randomized trials. J Clin Epidemiol. 2020;128:29-34. PMID: 32730852. doi:10.1016/j.jclinepi.2020.07.015
8. Cro S, Forbes G, Johnson NA, Kahan BC. Evidence of unexplained discrepancies between planned and conducted statistical analyses: a review of randomised trials. BMC Med. 2020;18(1):137. PMID: 32466758. doi:10.1186/s12916-020-01590-1
9. Spence O, Hong K, Onwuchekwa Uba R, Doshi P. Availability of study protocols for randomized trials published in high-impact medical journals: A cross-sectional analysis. Clin Trials. 2020;17(1):99-105. PMID: 31450958. doi:10.1177/1740774519868310
10. Kapp P, Esmail L, Ghosn L, Ravaud P, Boutron I. Transparency and reporting characteristics of COVID-19 randomized controlled trials. BMC Med. 2022;20(1):363. PMID: 36154932. doi:10.1186/s12916-022-02567-y
11. Dal-Ré R, Mahillo-Fernández I. Posting of clinical trial results and other critical information from completed medicines trials on ClinicalTrials.gov. Eur J Clin Pharmacol. 2023;79(10):1385-1390. PMID: 37581640. doi:10.1007/s00228-023-03550-z
12. von Elm E, Altman DG, Egger M, Pocock SJ, Gøtzsche PC, Vandenbroucke JP. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. PLoS Med. 2007;4(10):e296. PMID: 17941714. doi:10.1371/journal.pmed.0040296
13. Wilson EB. Probable Inference, the Law of Succession, and Statistical Inference. Journal of the American Statistical Association. 1927;22(158):209-212. doi:10.1080/01621459.1927.10502953
