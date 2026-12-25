# Restrictive disclosure agreements and linked results publications in ClinicalTrials.gov: an exploratory within-sponsor analysis and trend in prevalence

**Article type:** Original research (meta-research; registry-based cross-sectional study).

**Authors:** [OWNER TO CONFIRM: names, affiliations, ORCID]

## Abstract

**Background.** ClinicalTrials.gov records whether sponsors agreed with non-employee principal investigators to restrict how results are published. We described how common these agreements are among records with posted results, how this changed over time, and whether restricted records less often carry a linked results publication within the same lead sponsor. The analysis is exploratory (the plan was written after a preliminary look at the data).

**Methods.** Interventional studies with posted results and a non-employee principal investigator (snapshot of 17 December 2026). Prevalence used all 55,263 records. The linkage comparison used the 36,943 records with results first posted by 2021; the outcome was a linked results reference in the registry. The primary estimate was a Mantel-Haenszel risk difference stratified by lead sponsor (sponsor-cluster bootstrap interval), plus sensitivity analyses and control analyses.

**Results.** A restrictive agreement was flagged in 31,352 of 55,263 records (56.7%): 83.1% for industry lead sponsors and 14.6% for non-industry sponsors. The share fell from 89.9% for results posted in 2009 to 45.8% in 2025. Re-weighting to the 2009 sponsor mix gave 72.7% for 2025: part of the fall reflects fewer industry-led records, part a fall within industry (96.0% to 77.9%). Linked results references were present in 11.4% of restricted and 14.9% of unrestricted records (crude difference -3.5 points), but the sign reverses within some sponsor classes. Among the 727 lead sponsors with both kinds of record, the risk difference was -1.9 points (95% interval -5.2 to 1.2). It differed by sponsor class (post hoc): 0.9 for industry and -6.4 for non-industry sponsors (difference 7.3, interval 0.1 to 12.5). Across the planned specifications, including the two sponsor-class subsets, estimates ranged from -6.4 to 1.1. A negative-control outcome gave -7.5 (-19.6 to 0.8).

**Conclusions.** Most records carry the flag, mainly those led by industry, and the share has fallen since 2009. Within sponsor, the association with linked results references is inconclusive and differs by sponsor class, and the negative control shows record-keeping differences the design does not remove. It does not show whether agreements affect publication.

**Keywords:** ClinicalTrials.gov; Registries; Publication; Disclosure; Contracts; Meta-research

## Background

Trial sponsors and investigators often sign agreements that govern publication. Studies have examined agreements and constraints on publication in industry-initiated trials and in the contract standards of academic centres [2-4], and one retrospective cohort of protocols with industry involvement found that 70.5% mentioned an agreement on publication of results, most of which gave the industry partner a right to disapprove or review manuscripts [2]. The ClinicalTrials.gov results database [6] includes data fields on whether the principal investigator is a sponsor employee and on any agreement that restricts the investigator from discussing or publishing results; the registry exports these fields as a restrictive-agreement flag and a restriction type. A study of 388 trials, with data imported in October 2012, found that 80.7% had restrictions disclosed, 92.5% of the trials were industry-sponsored, and judged the restrictions against a good publication practice guideline [1]. We did not find a registry-wide description of how this has changed since, nor an analysis of whether such agreements go with the presence of a linked results publication.

In an older cross-sectional analysis, fewer than half of a sample of registered trials had been published [5], and a sponsor-imposed restriction is one possible reason. An association is hard to read from the registry alone, because restriction is largely a sponsor trait: industry sponsors both use restrictive terms more and differ in how they record publications. We therefore compared records within the same lead sponsor, and we asked about prevalence over time as a descriptive question. We searched PubMed on 24 December 2026 (Supplement F) and found the 2012-data study [1] and the protocol cohort [2] as the closest work. We found no registry-wide analysis relating the restriction flag to linked results publications. The search was short, read abstracts and titles only, did not include Embase, Google Scholar or a forward-citation search, and does not show that none exists.

## Methods

### Study type and reporting

This is a registry-based cross-sectional study of public records, reported following STROBE [10] and RECORD [11] (Supplement D and E). The analysis is **exploratory**. The analysis plan was fixed by a SHA-256 hash on 24 December 2026, before the main run but after a read-only preliminary look at the same snapshot that showed the cohort sizes, crude proportions and a rough within-sponsor estimate; the hash is a local file and has not been deposited with a third party. The plan fixes what was computed and does not make any result confirmatory. What was known when, and the changes after the main run, are in Supplement A.

### Data and cohort

We used the Aggregate Analysis of ClinicalTrials.gov (AACT) flat-file snapshot of 17 December 2026: the tables on results agreements, studies, sponsors and study references. We included interventional studies with a results-agreement record, a principal investigator who is not a sponsor employee, a non-blank restrictive-agreement flag, a results-first-posted date, and exactly one lead sponsor. The main cohort for the linkage analysis was limited to results first posted on or before 31 December 2021, so that every record has had about five years or more to acquire a linked publication. The prevalence cohort used all posting years. Lead sponsors were identified by exact match of the lower-cased, whitespace-collapsed name.

Sponsor class is the registry's class of the lead sponsor. Lead sponsors of class INDUSTRY are called industry sponsors and all others non-industry sponsors; the latter group covers the registry classes NIH, NETWORK, FED, INDIV, OTHER_GOV, UNKNOWN and OTHER. The registry class OTHER is a sponsor class and is not the restriction type OTHER (free text), which we call the OTHER restriction type.

### Exposure and outcome

The exposure was the registry's restrictive-agreement flag (true or false). In the analysed records the flag is true for every record with a restriction type of 60 days or less (LTE60), more than 60 days (GT60) or other (OTHER), and for some records with no type, so it includes the mild case in which the sponsor only reviews results for up to 60 days. We could not read the registry's data-element definitions in this work, so the origin of the flag and any change in its logic over time are unverified. Secondary exposures used the type: GT60 or OTHER against no restriction, and each type against no restriction.

The outcome was at least one study reference of type RESULT. Alternative outcomes were a RESULT reference with a PubMed identifier, and a RESULT or DERIVED reference. The negative-control outcome was at least one BACKGROUND reference. How the registry assigns these reference types was not verified.

### Analysis

The primary estimate was a risk difference in a linked RESULT reference, restricted minus not restricted, stratified by lead sponsor and combined with an estimator of the Mantel-Haenszel type [8]. Sponsors with only one kind of record contribute nothing; the weight of a sponsor is the product of its two group sizes divided by their sum. The interval is a percentile interval from 2,000 bootstrap replicates that resample all lead sponsors in the cohort (seed 50), so the number of sponsors with both kinds of record varies between replicates. The estimate is an association within sponsor, not the effect of an agreement.

Sensitivity analyses (S1 to S12) changed the strata (sponsor by era), the exposure, the outcome, the sponsor subset (industry, non-industry, without the ten largest, at least five records in each group) or the period, and fitted a fixed-effect linear probability model adjusted for phase, enrollment and posting year with cluster-robust errors, and a logistic model with sponsor indicators. The frozen conditional logistic model failed with a software recursion error on the largest sponsors; the sponsor-indicator model was added afterwards in its place (post hoc; its interval is model-based and ignores differences between sponsors). Three further analyses were added after the main results were seen (post hoc; Supplement A): the difference between the sponsor-stratified estimates for industry and non-industry sponsors, with the same bootstrap; a run with sponsor names normalised by removing punctuation and common company suffixes; and the sponsor-indicator logistic model with sponsor-cluster-robust errors. Prevalence by posting year used Wilson intervals; a logistic trend with sponsor-cluster-robust errors was fitted; a post hoc standardisation applied the 2009 industry share to later years.

Three checks were run. A permutation check shuffled the restriction label within sponsor 1,000 times. A negative-control outcome, background references, was analysed in the same way, on the expectation that a restriction on disclosing results should not change whether background citations are entered [9]. A positive control asked whether the linkage measure registers a within-sponsor difference that is expected (larger trials more often have a linked publication); this expectation is ours and is not taken from a cited source. The code and tests are deposited with the paper (Declarations); the run takes about one minute.

## Results

### Cohort

The snapshot held 81,487 results-agreement records, one per study. Of these, 76,725 were interventional and 55,263 had a principal investigator who was not a sponsor employee; all 55,263 had a non-blank flag, a results date and one lead sponsor (Table 1). Records whose principal investigator is a sponsor employee mostly have a blank flag and were not analysed. The main cohort held 36,943 records, 22,457 with a restrictive agreement and 14,486 without, led by 4,564 sponsors. In 727 sponsors both kinds of record were present, covering 25,143 records, of which 2,934 were in the minority group of their sponsor. The ten sponsors with most records held 22.8% of the main cohort, and the ten with most restricted records held 35.4% of its restricted records.

### Prevalence and its change over time

Across all posting years the flag was true in 31,352 of 55,263 records (56.7%): 83.1% among industry lead sponsors and 14.6% among non-industry sponsors (Table 4, Figure 1). By type, 3,594 records were LTE60, 3,018 GT60, 22,080 OTHER and 2,660 had no type; the OTHER restriction type is free text, which we did not analyse. The share fell from 89.9% of records with results first posted in 2009 to 51.7% in 2021 and 45.8% in 2025 (2008 had 35 records and is not shown in the figure). The decline had two parts. Re-weighting to the 2009 sponsor mix (below) leaves a fall of 17.2 of the 44.1 points between 2009 and 2025. The industry share of records fell from 92.5% in 2009 to 53.2% in 2025, and the prevalence within industry fell from 96.0% to 77.9%, while it fell from 15.1% to 9.5% among non-industry sponsors. Applying the 2009 industry share to later years gave 71.7% for 2021 and 72.7% for 2025. The odds of a flag fell by a factor of 0.92 per year of posting (95% interval 0.91 to 0.93; sponsor-cluster-robust). These are trends by the year results were posted, not by the year the study began.

### Linked results references, crude

Linked RESULT references were present in 2,565 of 22,457 restricted records (11.4%) and 2,161 of 14,486 unrestricted records (14.9%): a crude difference of -3.5 percentage points (95% interval -7.1 to 1.1; sponsor-cluster bootstrap). The crude difference mixes sponsor classes (Table 2). Within industry, restricted records had more linked references (10.9% against 7.6%); within the NIH class they had fewer (11.1% against 33.7%); within the registry class OTHER, 17.6% against 15.5% went the other way again.

### Primary estimate

Within the 727 sponsors with both kinds of record the Mantel-Haenszel risk difference was -1.9 percentage points (95% interval -5.2 to 1.2). Among those sponsors the difference was negative for 180, positive for 158 and zero for 389. In the permutation check the shuffled estimates had a 95% range of -1.4 to 1.3 and the observed value lay outside it (two-sided permutation p = 0.005). That check treats records within a sponsor as exchangeable and does not allow for differences between sponsors, which the bootstrap interval does; we read the two as showing that the estimate is larger than noise within sponsors but not clearly distinguishable from zero once sponsors differ.

### Heterogeneity by sponsor class (post hoc)

The primary estimate pools sponsor classes whose differences have opposite signs (Table 2). The within-sponsor risk difference was 0.9 percentage points among industry sponsors and -6.4 among non-industry sponsors; the industry minus non-industry difference was 7.3 points (95% interval 0.1 to 12.5; sponsor-cluster bootstrap, two-sided p = 0.047). The interval only just excludes zero, was computed after the main results were seen and is one of many looks, so we read it as a sign of heterogeneity and not as a finding. The primary estimate is a weighted blend of the two classes, with most of its records from industry sponsors, so its value depends on the sponsor mix.

### Sensitivity analyses

Point estimates (Table 3, Figure 2) were negative in most specifications and positive for industry sponsors, for the GT60 and OTHER types, and when derived references were counted. Stratifying by sponsor and era gave -3.1 (-6.7 to 0.4); within sponsor, restricted records were posted on average 0.5 years earlier than unrestricted ones, which gives them more time to acquire a linked publication. Restricting to industry sponsors gave 0.9 (-1.2 to 3.0) and to non-industry sponsors -6.4 (-11.0 to 0.4); with era strata the split was 0.6 (-1.5 to 2.7) and -8.2 (-13.1 to -1.1) (post hoc). Records with a restriction of 60 days or less showed -4.1 (-9.1 to 2.1) against none, and the types GT60 and OTHER 1.0 (-2.5 to 4.2) and 1.1 (-1.2 to 3.6). Requiring a PubMed identifier gave -1.9 (-4.9 to 1.0). Counting derived references as well gave 0.5 (-1.8 to 3.1). The adjusted fixed-effect model gave -3.0 (-6.6 to 0.5). The post hoc logistic model with sponsor indicators, fitted to 340 sponsors in which the outcome varied, gave an odds ratio of 0.70 (95% interval 0.60 to 0.81), with a model-based interval that does not allow for differences between sponsors. With sponsor-cluster-robust errors the same model gave an odds ratio of 0.70 (0.47 to 1.04), so its narrow model-based interval reflects ignoring sponsor clustering. With sponsor names normalised (post hoc) the primary estimate was -1.9 (-5.2 to 1.3), with 721 of 4,549 sponsors having both kinds of record (4,564 sponsors under exact names), so name variants did not change it. Four results pointed away from no difference: the post hoc era split for non-industry sponsors, the model-based logistic interval, the post hoc heterogeneity contrast (interval 0.1 to 12.5) and the permutation check (p = 0.005); the cluster-robust version of the logistic model did not.

### Controls

The negative-control outcome, a linked background reference, was present in 8.6% of restricted and 20.1% of unrestricted records. Within sponsor the risk difference was -7.5 percentage points (95% interval -19.6 to 0.8), and -8.1 (-21.9 to 1.2) with era strata: as large as or larger than the primary estimate and not distinguishable from it. The positive control behaved as expected: within sponsor, each doubling of enrollment went with a 1.7 percentage point higher chance of a linked results reference (1.3 to 2.1).

## Discussion

### Principal findings

Among records with posted results and non-employee principal investigators, most carry the restrictive-agreement flag, and almost all of those led by industry do. The share has fallen since 2009: after re-weighting to the 2009 sponsor mix, 17.2 of the 44.1 points of fall remain, the rest following the changed mix of lead sponsors. Within a lead sponsor, records with the flag were slightly less often linked to a results publication in the registry (-1.9 percentage points), but the interval included zero, the estimate moved between -6.4 and 1.1 across planned specifications, and a negative-control outcome with no expected link to restriction showed a difference at least as large. The contrast differed by sponsor class, slightly positive for industry and negative for non-industry sponsors (post hoc), so the single pooled value is a weak summary; the accurate reading is inconclusive and heterogeneous. We cannot say whether restrictive agreements reduce linked publication, and the data do not exclude a reduction of several points or an increase of a few.

### Comparison with earlier work

The earlier registry study [1] used 388 trials from a 2012 import, so our prevalence cannot be compared one to one: its sample, its definition of restriction and its period differ, and our flag includes the 60-day review category. Our all-years prevalence in industry-led records (83.1%) is of the same order as its 80.7% across trials, of which 92.5% were industry-sponsored. The protocol cohort [2] shows that agreements giving the sponsor a right to review or disapprove are common in contracts, which fits the flag being frequent in industry-led records. The work on registration and publication [5] showed that many registered trials were not published and that industry-sponsored trials were published less often than non-industry, non-government trials (40% vs 56%), with no significant difference from government-sponsored trials, which is why the within-sponsor design matters; we add a design that holds the sponsor fixed.

### What the negative control can and cannot show

Background references may differ by the flag for reasons other than how fully references are entered: the kind of trial, the sponsor's practice in listing references, or the investigators' habits. A non-null negative control is therefore not proof that the linkage measure is biased. What it shows is that, within sponsor, a reference-entry outcome with no expected link to restriction differs by the flag by about as much as the primary outcome, so a difference of this size in linked results references cannot be told apart from a difference in record keeping. It would count as bias if the difference arose from how references are entered, and as a real difference if it arose from the studies; the registry alone cannot separate these. A check against an external source, blind to the flag, would. A null negative control would not have shown that the measure is valid.

### Interpretation

The prevalence trend is clear and is mostly a description of records. The decline within industry may reflect changed contract practice, changed use of the registry fields, or a changed mix of trials; we cannot tell which. The linkage contrast is harder. The within-sponsor design removes differences between sponsors but not differences between programmes, products and years within a sponsor, and the negative control suggests that records with and without the flag differ in how fully references are entered. The positive control shows that the linkage measure is not blind to real differences, but not that it is free of arm-specific under-ascertainment. The unrestricted records of industry sponsors may belong to different kinds of trial, such as early-phase studies. The more negative estimates among non-industry sponsors rest on fewer sponsors and were noticed after the fact. Within the NIH class the gap was the largest of any class with more than 100 records in each group (11.1% of 820 restricted records linked against 33.7% of 522 unrestricted ones; Table 2); it is crude, was noticed after the fact, and we cannot say whether it reflects the agreements or differences in record keeping between the programmes that the class contains.

### Strengths

The analysis covers all eligible records with a flag in the snapshot, uses a design that holds the sponsor fixed, includes controls, and can be re-run from the open snapshot: counts and point estimates reproduce exactly, while bootstrap limits and the permutation p vary slightly between runs (limitation 8). The frozen sensitivity analyses that ran are all reported; one failed and was replaced post hoc, and several analyses named in the first draft plan (weighting, matching, an E-value, a text-rule exposure and a check against PubMed) were not done (Supplement A).

### Limitations

1. The analysis is exploratory and was shaped by a preliminary look; no result is confirmatory.
2. The outcome is a registry link, not publication. It is narrow (11% to 15% of records) and partly entered by sponsors. If sponsors with restrictive agreements enter publications differently, the contrast is biased in an unknown direction. We did not check a sample of records against PubMed and the negative control points to differences in record keeping.
3. The flag includes the 60-day review category, and its origin and history were not verified. The OTHER restriction type was not examined.
4. The within-sponsor estimate rests on 727 of 4,564 sponsors; it does not represent sponsors that use one kind of agreement only. Sponsors were identified by name; a run with normalised names gave the same estimate, but other name variants may remain.
5. Association within sponsor is not an effect: restriction varies with programme, product and era.
6. Only studies with posted results are included; the findings say nothing about studies without results.
7. The prevalence trend is by results-posting year, from one snapshot; records can be edited after posting, and registry data carry known pitfalls [7].
8. The permutation check and the bootstrap interval disagree about how unusual the primary estimate is. The model-based logistic interval is narrow because it ignores differences between sponsors; with cluster-robust errors it is wide and includes no difference, as the bootstrap does. We give the bootstrap and cluster-robust results more weight because they allow for differences between sponsors, but we have not shown that the permutation check is the wrong guide. Re-running the frozen code from the raw snapshot reproduced all counts and point estimates but not the bootstrap limits or the permutation p exactly, because the order in which sponsors are drawn depends on the row order of a database query. Over ten seeds (50 to 59) with a fixed order the lower limit of the primary interval ranged from -5.3 to -4.9 and the upper limit from 1.1 to 1.3, and the permutation p from 0.003 to 0.009; the crude upper limit ranged from 0.6 to 1.1; at one decimal, limits quoted in this paper can differ by up to about 0.5 points on a re-run (Supplement A). No conclusion depends on it.
9. One AI system wrote the code, ran the analysis and drafted the paper; no second program or human replication has been done.

## Conclusions

Restrictive-agreement flags are frequent in ClinicalTrials.gov records with posted results, mainly in those led by industry, and the share has fallen since 2009. Within lead sponsor the association between the flag and a linked results reference is inconclusive and differs by sponsor class (post hoc); the interval is compatible with a difference of a few points either way, and a negative control shows that the comparison is not free of record-keeping differences. A sample check against PubMed, blind to the flag, would be the next step.

## Declarations

- **Ethics:** Public registry records; no participants contacted. [OWNER TO CONFIRM: ethics statement wording]
- **Competing interests:** The owner of this project is the editor of the journal to which this paper may be submitted and takes no part in its handling; an independent handling editor is required. [OWNER TO CONFIRM: other competing interests]
- **Funding:** [OWNER TO CONFIRM]
- **Use of AI:** The analysis code, the analysis and the first draft of this paper were produced by an AI system (Claude, Anthropic) working under the owner's direction. [OWNER TO CONFIRM: wording of the responsibility statement and author contributions]
- **Data and code availability:** The data are the public AACT snapshot of 17 December 2026. Analysis code, tests, aggregate results and the hash file accompany this submission. [OWNER TO CONFIRM: public repository address and archive identifier]

## References

1. Stretton S, Lew RA, Ely JA, Snape MJ, Carey LC, Haley C, et al. Sponsor-imposed publication restrictions disclosed on ClinicalTrials.gov. Account Res. 2016;23(2):67-78. PMID: 26193425. doi:10.1080/08989621.2015.1020375
2. Kasenda B, von Elm E, You JJ, Blümle A, Tomonaga Y, Saccilotto R, et al. Agreements between industry and academia on publication rights: a retrospective study of protocols and publications of randomized clinical trials. PLoS Med. 2016;13(6):e1002046. PMID: 27352244. doi:10.1371/journal.pmed.1002046
3. Gøtzsche PC, Hróbjartsson A, Johansen HK, Haahr MT, Altman DG, Chan AW. Constraints on publication rights in industry-initiated clinical trials. JAMA. 2006;295(14):1645-6. PMID: 16609085. doi:10.1001/jama.295.14.1645
4. Mello MM, Clarridge BR, Studdert DM. Academic medical centers' standards for clinical-trial agreements with industry. N Engl J Med. 2005;352(21):2202-10. PMID: 15917385. doi:10.1056/NEJMsa044115
5. Ross JS, Mulvey GK, Hines EM, Nissen SE, Krumholz HM. Trial publication after registration in ClinicalTrials.Gov: a cross-sectional analysis. PLoS Med. 2009;6(9):e1000144. PMID: 19901971. doi:10.1371/journal.pmed.1000144
6. Zarin DA, Tse T, Williams RJ, Califf RM, Ide NC. The ClinicalTrials.gov results database: update and key issues. N Engl J Med. 2011;364(9):852-60. PMID: 21366476. doi:10.1056/NEJMsa1012065
7. Tse T, Fain KM, Zarin DA. How to avoid common problems when using ClinicalTrials.gov in research: 10 issues to consider. BMJ. 2018;361:k1452. PMID: 29802130. doi:10.1136/bmj.k1452
8. Mantel N, Haenszel W. Statistical aspects of the analysis of data from retrospective studies of disease. J Natl Cancer Inst. 1959;22(4):719-48. PMID: 13655060.
9. Lipsitch M, Tchetgen Tchetgen E, Cohen T. Negative controls: a tool for detecting confounding and bias in observational studies. Epidemiology. 2010;21(3):383-8. PMID: 20335814. doi:10.1097/EDE.0b013e3181d61eeb
10. von Elm E, Altman DG, Egger M, Pocock SJ, Gøtzsche PC, Vandenbroucke JP. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. PLoS Med. 2007;4(10):e296. PMID: 17941714. doi:10.1371/journal.pmed.0040296
11. Benchimol EI, Smeeth L, Guttmann A, Harron K, Moher D, Petersen I, et al. The REporting of studies Conducted using Observational Routinely-collected health Data (RECORD) statement. PLoS Med. 2015;12(10):e1001885. PMID: 26440803. doi:10.1371/journal.pmed.1001885

## Tables

**Table 1. Cohort.** Source: AACT snapshot of 17 December 2026.

| Step | Records |
|---|---|
| Results-agreement records (one per study) | 81,487 |
| Interventional | 76,725 |
| Principal investigator not a sponsor employee (flag, results date and one lead sponsor all present) | 55,263 |
| Main cohort: results first posted by 31 December 2021 | 36,943 |
| of which restrictive agreement | 22,457 |
| of which no restrictive agreement | 14,486 |
| Lead sponsors in the main cohort | 4,564 |
| Lead sponsors with both kinds of record | 727 |
| Records of those sponsors | 25,143 |
| Records in the minority group of their sponsor | 2,934 |

**Table 2. Records with a linked results reference by lead-sponsor class and restriction flag, main cohort.** Class codes are those of the registry. Linked = at least one RESULT reference.

| Class | Restricted records | Linked (%) | Not restricted records | Linked (%) |
|---|---|---|---|---|
| INDUSTRY | 20,267 | 2,201 (10.9) | 3,482 | 264 (7.6) |
| OTHER | 1,024 | 180 (17.6) | 9,768 | 1,518 (15.5) |
| NIH | 820 | 91 (11.1) | 522 | 176 (33.7) |
| NETWORK | 287 | 76 (26.5) | 246 | 85 (34.6) |
| FED | 22 | 9 (40.9) | 359 | 101 (28.1) |
| INDIV | 12 | 2 (16.7) | 40 | 5 (12.5) |
| OTHER_GOV | 11 | 3 (27.3) | 69 | 12 (17.4) |
| UNKNOWN | 14 | 3 (21.4) | 0 | 0 (-) |
| All | 22,457 | 2,565 (11.4) | 14,486 | 2,161 (14.9) |

**Table 3. Within-sponsor risk differences in a linked results reference (percentage points, restricted minus not; 95% sponsor-cluster bootstrap interval unless stated).** Records in strata with both groups are those that contribute to the estimate.

| Analysis | Estimate (95% interval) | Records contributing |
|---|---|---|
| Primary: stratified by lead sponsor | -1.9 (-5.2 to 1.2) | 25,143 |
| S1 sponsor by era | -3.1 (-6.7 to 0.4) | 19,509 |
| S2 GT60 or OTHER against none | 0.8 (-1.3 to 3.0) | 21,049 |
| S3 LTE60 against none | -4.1 (-9.1 to 2.1) | 8,912 |
| S3 GT60 against none | 1.0 (-2.5 to 4.2) | 5,998 |
| S3 OTHER against none | 1.1 (-1.2 to 3.6) | 18,376 |
| S4 reference with PubMed identifier | -1.9 (-4.9 to 1.0) | 25,143 |
| S5 RESULT or DERIVED reference | 0.5 (-1.8 to 3.1) | 25,143 |
| S6 industry sponsors | 0.9 (-1.2 to 3.0) | 16,459 |
| S7 non-industry sponsors | -6.4 (-11.0 to 0.4) | 8,684 |
| S8 without the ten largest sponsors | -0.7 (-3.0 to 1.7) | 16,717 |
| S9 posted to 2015 | -2.9 (-8.1 to 2.7) | 8,870 |
| S9 posted 2016 to 2021 | -2.2 (-5.1 to 0.6) | 12,725 |
| S10 at least five records in each group | -3.4 (-7.6 to 0.9) | 15,193 |
| S11 fixed-effect model, adjusted (cluster-robust) | -3.0 (-6.6 to 0.5) | 25,141 |
| Negative control: background reference | -7.5 (-19.6 to 0.8) | 25,143 |
| Post hoc: sponsor names normalised | -1.9 (-5.2 to 1.3) | 25,160 |
| Crude, not stratified | -3.5 (-7.1 to 1.1) | 36,943 |

Note: S11 has 25,141 records because 2 of the 25,143 records have no positive enrollment value, which the model needs. The post hoc row is not part of the frozen plan; its record count differs because merged sponsor names change which sponsors have both kinds of record.

**Table 4. Restrictive-agreement flag by year results were first posted, all records.**

| Year | Records | All (%) | Industry lead (%) | Non-industry lead (%) | GT60 or OTHER (%) |
|---|---|---|---|---|---|
| 2009 | 973 | 89.9 | 96.0 | 15.1 | 84.7 |
| 2012 | 2,049 | 70.7 | 88.6 | 21.1 | 61.5 |
| 2015 | 2,689 | 62.3 | 86.3 | 24.2 | 52.6 |
| 2018 | 3,302 | 57.8 | 85.7 | 12.2 | 48.8 |
| 2021 | 3,911 | 51.7 | 76.6 | 11.6 | 38.8 |
| 2025 | 4,518 | 45.8 | 77.9 | 9.5 | 31.4 |

## Figure legends

![Figure 1. Share of records with a restrictive-agreement flag by year results were first posted: all records (solid blue, with 95% Wilson band), industry lead sponsors (orange), non-industry lead sponsors (grey), and all records re-weighted to the 2009 industry share (dashed blue). The all-records share falls from about 90% to about 45%; the industry share from 96% to 77%; the re-weighted share ends near 72%.](figures/figure1.png)

**Figure 1.** Restrictive-agreement flag by year results were first posted (years with at least 100 records).

![Figure 2. Within-sponsor risk differences in a linked results reference, in percentage points, with 95% intervals, for the primary analysis, sensitivity analyses S1 to S11 and the negative-control outcome (orange). Most intervals cross zero; the negative-control interval is the widest and its point estimate is the most negative.](figures/figure2.png)

**Figure 2.** Within-sponsor risk differences (restricted minus not restricted) across specifications, and the negative-control outcome.
