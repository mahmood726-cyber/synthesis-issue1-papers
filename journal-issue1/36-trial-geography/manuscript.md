# Where industry-led cardiovascular trials are placed, relative to cardiovascular burden, 2012-2015 and 2021-2024: cohort and pre-specified analysis plan

**Authors:** [OWNER TO CONFIRM] **Affiliations and ORCID:** [OWNER TO CONFIRM] **Correspondence:** [OWNER TO CONFIRM]

## Abstract

**Background.** Where industry-led trials place their sites determines which populations contribute to the cardiovascular evidence base, and countries that carry much of the cardiovascular burden may host few sites. Earlier work compared trial effort with burden over single periods or for single conditions. We ask whether the placement of industry-led cardiovascular trials in low- and middle-income countries (LMIC) changed between 2012-2015 and 2021-2024, relative to the LMIC share of cardiovascular disability-adjusted life years (DALYs).

**Methods.** Repeated cross-sectional analysis of one ClinicalTrials.gov snapshot (data time stamp 15 December 2026): randomised phase 2-4 trials with an industry lead sponsor, a cardiovascular MeSH condition (rule fixed in the protocol) and at least one listed country. The unit is the country placement, one trial-country pair. For each period, s is the LMIC share of placements, d the LMIC share of cardiovascular DALYs (WHO Global Health Estimates; 2015 and 2022), and R = s/d. The primary estimand is R(2021-2024)/R(2012-2015), with a percentile interval from a bootstrap over lead sponsors. LMIC means World Bank low, lower-middle and upper-middle income, so it includes countries such as China and Brazil. Placements are not patients; an enrolment-weighted sensitivity analysis is added after the protocol.

**Results.** The cohort is built: 327 trials in 2012-2015 and 272 in 2021-2024 (from 6,363 and 6,633 eligible before the condition rule). No location share, DALY share or ratio has been computed, because the WHO file is not yet held and the planned human checks of the cohort are not done. This paper therefore reports the cohort, its limits and the analysis plan only.

**Conclusions.** No conclusion about the change in placement can be drawn yet. The cohort rule leaves out 885 (13.9%) and 1,205 (18.2%) eligible trials that have no registry-derived MeSH term, and that share differs between periods; this is the main threat to the planned comparison.

## Introduction

Where a trial is run shapes who benefits from its findings, and who is available to be enrolled. Using ClinicalTrials.gov, Drain and colleagues described the global distribution and migration of trial sites between 2006 and 2012 by World Bank income group and found most trial sites in high-income OECD countries [1]. Atal and colleagues mapped 117,180 randomised trials (initiated 2006-2015) registered with the WHO registry platform to regions and to 27 disease groups and compared them with the burden of disease in DALYs; they reported that conduct of trials in non-high-income regions was misaligned with the distribution of major causes of burden [2]. For one cardiovascular condition, Baudry and colleagues compared the geographic distribution of heart failure cases from the Global Burden of Disease 2021 data with the sites and participants of pivotal phase 3 trials, and described Europe and North America as over-represented and Asia and Africa as grossly under-represented [3].

These studies leave open a narrower question that matters to sponsors and guideline groups: among industry-led randomised trials of cardiovascular conditions, has the share of placements in LMIC moved relative to the LMIC share of cardiovascular burden between a period before and a period after 2020? A limited PubMed search on 23 December 2026 (four topic queries and two reporting-guideline queries, listed in Appendix B) did not find a study that makes this comparison, but the pre-specified literature check (protocol section 6) is not complete, so we make no claim of novelty.

The objective is to estimate, with a pre-specified rule for the cohort and for the analysis, the ratio of period-specific placement-to-burden ratios, R(2021-2024)/R(2012-2015). This article describes the cohort and the analysis plan, reports the checks that remain, and sets out the limits of the design.

## Methods

### Design and protocol
This is a repeated cross-sectional analysis of trial registry records. The protocol was fixed on 16 December 2026, before any outcome was computed, and its SHA-256 hash was saved beside it; both are deposited with the data. It was not registered, and the work was not under version control, so the hash has no independent time stamp. The authors knew of earlier work comparing trials with disease burden (references 1-3), so the protocol was not written blind to the likely level or direction of the result. Departures, clarifications and post hoc additions are listed in a deviations log deposited with the protocol; the one that affects this article is the enrolment-weighted sensitivity analysis. The reporting guidelines are STROBE [4] with the RECORD extension [5]; items are listed in Appendix A.

### Data source
We took one snapshot from the ClinicalTrials.gov API, version 2.0.5 (data time stamp 15 December 2026, accessed 16 December 2026): interventional, randomised, phase 2-4 studies with an industry lead sponsor and a start date in 2012-2024. The snapshot holds 21,285 records, of which 906 were withdrawn or not yet recruiting and were excluded. Raw responses were saved with SHA-256 hashes. Registry country lists show the sites as currently registered, not necessarily as they were at the start of each trial.

### Eligibility
We included trials that met all of the following: interventional; lead sponsor class industry; randomised allocation; phase 2, 3 or 4 (which leaves out trials with phase "not applicable", including most device trials); start date in 2012-2015 (period 1) or 2021-2024 (period 2); a cardiovascular condition; and at least one location with a country. We excluded withdrawn and not-yet-recruiting trials and trials with an actual enrolment of zero.

A condition was cardiovascular if a Medical Subject Headings (MeSH) term that the registry derived for the trial was, or descended from, Heart Diseases, Cerebrovascular Disorders, Hypertension, Hypertension (Pulmonary), Arterial Occlusive Diseases, Aortic Diseases, Aneurysm, or Embolism and Thrombosis. A term did not count if it was, or descended from, congenital heart defects, portal hypertension, intracranial hypertension, ocular hypertension, pregnancy-induced hypertension, vascular headaches, vascular dementia, or retinal artery or vein occlusion. Lipid disorders, diabetes and obesity alone did not qualify. Hierarchy positions came from MeSH 2026. Trials with no derived MeSH term were counted and not included.

### Cohort flow
In period 1, 6,363 trials met the criteria other than condition and location; 885 of them had no derived MeSH term, 341 had a qualifying condition, and 327 of these listed a country and were included (14 had no country). In period 2 the corresponding numbers were 6,633, 1,205, 285 and 272 (13 had no country).

The snapshot also holds trials that started in 2016-2020, which are in neither period (a third stratum of the cohort flow file, used only for the planned yearly figure). They were fetched in the same pull because the yearly secondary analysis needs them. The same rules gave 7,383 eligible trials, of which 1,244 had no derived MeSH term and 331 had a qualifying condition; 323 of these listed a country (8 did not). These 323 trials are not used for the primary estimand, the checks or the samples.

### Checks of the cohort (planned, not yet done)
One clinician will judge a random sample of 50 included trials per period (is the trial about preventing or treating a disease in ICD-10 I00-I99?) and 30 excluded trials per period, drawn from those returned by the registry condition query "cardiovascular" (should the trial have been included?). The samples were drawn by script (seed 20261217). Sheets show titles, conditions, interventions and summaries, with periods mixed and location fields left out. The analysis will stop if precision is below 85% in either period or differs by more than 10 points between periods, and the cohort rule will be revised if more than 20% of the excluded sample should have been included. The literature check will use Google Scholar, a search of five known papers and the papers that cite them, and Embase, carried out by helpers or by anyone with institutional access; an author will read every flagged paper and decide on the stop; this decision is [OWNER TO CONFIRM]. The study will stop if the change over time has already been reported for industry-led cardiovascular trials.

### Outcomes
The unit is the country placement: one unique trial-country pair. For each period p, s(p) is the share of placements in LMIC (World Bank low, lower-middle and upper-middle income), d(p) is the share of cardiovascular DALYs in those countries, and R(p) = s(p)/d(p). R above 1 means that LMIC hold a larger share of placements than of cardiovascular DALYs. The primary estimand is R(period 2)/R(period 1), a ratio of ratios: a value above 1 means the LMIC placement-to-burden ratio rose between periods, and a value below 1 means it fell. It says nothing about the absolute level of either ratio, so s, d and R are reported for each period. Because upper-middle-income countries such as China and Brazil are in the LMIC group, a change in s may reflect a few large countries; the secondary analyses split the group by income level and a sensitivity analysis drops China. A placement is a site-country listing, not a patient: trials differ greatly in enrolment, so s does not describe the distribution of enrolled participants. An enrolment-weighted version (each trial's actual or estimated enrolment split across its countries) is added as a sensitivity analysis after the protocol was fixed (see the deviations log).

### Burden and income data
DALYs will come from the WHO Global Health Estimates 2023 (country files, all ages, both sexes, cardiovascular diseases): 2015 for period 1 and 2022 for period 2. These years do not coincide with the start windows (2012-2015 and 2021-2024): the period 1 burden year is the last year of its window, and the period 2 burden year lies inside its window but not at its end. Burden and the set of countries in which trials are placed are not measured at the start date of each trial. Permission from WHO for this use is not confirmed: no written wording is held [OWNER TO CONFIRM]. One income classification, the World Bank list saved with the snapshot, will apply to both periods; countries without an income group in that list are left out and listed. Numerator and denominator use the same countries (those in the WHO file that have an income group). Placements elsewhere will be counted, listed and left out. Any country name that cannot be matched to an ISO 3166-1 alpha-3 code stops the run.

### Analysis
Lead sponsors are resampled within period (10,000 bootstrap replicates, seed 20261216) to give percentile 95% intervals for s, R and the primary estimand; DALYs and income groups are treated as fixed. No significance claim will be made beyond the primary interval. The bootstrap treats lead sponsors as independent and does not model the clustering of placements within trials or within sponsor-country pairs. Sponsor names are used as registered, so subsidiaries of one company with different registered names count as different sponsors. The included cohort has 174 distinct lead sponsors in period 1 and 151 in period 2; 118 and 107 of them have a single trial, and the largest sponsor holds 19 of 327 trials in period 1 and 21 of 272 in period 2. A percentile interval from this many heavy-tailed sponsors can be unstable, and a replicate in which a period has no placements in the country set is dropped and counted. The outcome pipeline reports the number of dropped replicates and the largest sponsor share of placements.

Descriptive secondary analyses: upper-middle, lower-middle and low income separately; ischaemic heart disease, stroke, hypertensive disease and rheumatic heart disease, each against the matching WHO cause (counts only if fewer than 10 trials in a period; hypertension trials correspond poorly to the WHO "hypertensive heart disease" category); yearly s for 2012-2024; and the ten countries with most placements in each period.

Sensitivity analyses of the primary estimand: trial-weighted (each trial has weight 1, split over its countries); enrolment-weighted (post hoc); facility-weighted; without China; multinational trials only; phase 3 only; completed or terminated trials only; including countries listed as removed; including lipid disorder trials; DALY years 2010 (period 1) with 2021 and 2023 (period 2); the 2023 DALY file for both periods; the World Bank calendar-year 2013 classification for both periods; and placements outside the country set added to the numerator as high income.

### Software and tests
The cohort and outcome code and the tests are deposited with the data (see Data and code availability). The outcome functions are tested on small synthetic fixtures, including a zero-DALY country set, an unmatched country name, a country outside the income list, a period with no placements, a trial with missing enrolment, and a bootstrap with a single sponsor. The outcome script refuses to run unless the human checks are declared done and a WHO file is supplied. A number-checking script confirms that each count in this article agrees with the cohort flow file and the cohort files.

## Results

### Cohort
Table 1 gives the flow. Of 21,285 snapshot records, 6,363 (period 1) and 6,633 (period 2) met the criteria other than condition and location. The cohort has 327 trials in period 1 and 272 in period 2. The excluded-sample frame (eligible trials with a country that the condition query "cardiovascular" returned but the MeSH rule did not include) has 163 trials in period 1 and 168 in period 2.

**Table 1. Cohort flow by period.**

| Step | 2012-2015 | 2021-2024 | 2016-2020 (not analysed) |
|---|---|---|---|
| Eligible before condition rule | 6,363 | 6,633 | 7,383 |
| No registry-derived MeSH term (not included) | 885 | 1,205 | 1,244 |
| Qualifying cardiovascular condition | 341 | 285 | 331 |
| of these, no country listed | 14 | 13 | 8 |
| Included | 327 | 272 | 323 |
| Excluded-sample frame (query "cardiovascular", rule not met) | 163 | 168 | not drawn |

The share of eligible trials with no derived MeSH term was 13.9% in period 1 and 18.2% in period 2. These trials were not judged for cardiovascular content.

### Outcomes
Not computed. The WHO DALY file is not yet downloaded and the human checks that gate the analysis (protocol section 6) are not done. No location was counted, listed or compared. The study will stop, by protocol, if the checks fail the rules above.

## Limitations

1. **Trials without a MeSH term are not in the cohort.** In period 1, 885 of 6,363 eligible trials (13.9%) and in period 2, 1,205 of 6,633 (18.2%) have no registry-derived MeSH term and were not included. Some are cardiovascular. The share rose between periods, so the cohort could drift in composition even if true placement did not change. The checks sample only trials returned by the query "cardiovascular", not these trials. A free-text check of a sample of the no-MeSH trials was not planned and is not done.
2. **The excluded frame covers one query.** The proportion of missed trials estimated in the checks applies only to the 163 and 168 excluded trials that the query "cardiovascular" returned. It is not the proportion of all cardiovascular trials missed.
3. **One rater, no agreement measure.** One clinician judges each item, and can tell which sheet holds included and which excluded trials. The checks are not yet done.
4. **The checks have low power.** Precision is judged on 50 trials per period and passes with at least 43 YES in each period and a gap of 5 or fewer. The chance of passing is 0.98 if true precision is 95% in both periods, 0.76 at 90%, 0.46 at 87%, 0.27 at 85% and 0.04 at 80%; with true precision 95% in one period and 85% in the other it is 0.46, so a 10-point difference between periods is often not detected. A result of 43/50 has a 95% Wilson interval of 73.8% to 93.0%. For missed trials (60 judged; the rule triggers at 13 or more) the chance of triggering is 0.11 if the true proportion is 15%, 0.42 at 20%, 0.77 at 25% and 0.94 at 30%; 12/60 has an interval of 11.8% to 31.8%. A pass is a screen against gross failure, not proof. The literature search cannot show that no earlier study exists.
5. **Estimand.** R is a ratio of shares and the primary estimand a ratio of ratios, so it can move because of a change in the denominator (burden shares) rather than in trial placement. LMIC includes upper-middle-income countries such as China and Brazil; the result may reflect a few large countries. Placements are site-country listings, not patients or enrolment. The enrolment-weighted analysis addresses this only partly and is post hoc.
6. **Time mismatch.** DALY years (2015, 2022) do not coincide with the start windows. Registry country lists reflect the current record, not the start-time sites. One income list is used for both periods.
7. **Bootstrap.** The bootstrap is over lead sponsors and ignores clustering within trials and sponsor-country pairs; with 174 and 151 sponsors, many with one trial, intervals may be unstable. The sensitivity analyses do not address this, and no coverage simulation was done.
8. **Registry-based sponsor class.** Registered industry-led trials undercount unregistered trials, and ClinicalTrials.gov lists are incomplete for sites in some countries.
9. **Not registered; no independent time stamp.** The protocol hash does not prove timing.
10. **Permissions and licences.** Written WHO wording, whether derived shares can appear under CC BY, and the World Bank licence are not confirmed.
11. **No results yet.** The outcome analysis cannot be reported until the WHO file is held and the checks are done. If the checks show that the change over time has already been reported for industry-led cardiovascular trials, the study stops.

## Discussion
This article reports a registry cohort and a pre-specified analysis plan; it reports no finding about where trials are placed. The cohort has 327 and 272 trials in the two periods, but two features limit it before any outcome is seen: a rising share of trials without a MeSH term, and the narrow frame used to check missed trials. The main interpretive risks are the mixing of upper-middle-income countries into the LMIC group, the use of placements rather than patients, and burden years that do not match the start windows. A reader should treat any later estimate as a description of registered industry-led trials with a MeSH-derived cardiovascular condition, not of trials or of patients in general.

## Declarations

**Competing interests.** An author (the study owner) is the editor of the journal to which this article is submitted [OWNER TO CONFIRM wording]. Handling must be by an independent editor of the journal who has no connection with the authors, and that author must take no part in decisions on this article; the independent handling editor's name is [OWNER TO CONFIRM]. Other competing interests: [OWNER TO CONFIRM].

**Funding.** [OWNER TO CONFIRM]

**Ethics.** The analysis uses public registry records and aggregate national statistics, with no individual participant data. Ethics statement: [OWNER TO CONFIRM].

**Data and code availability.** The saved ClinicalTrials.gov snapshot (with hashes), the MeSH 2026 files, the World Bank country list, the cohort files, the cohort flow file, the code and the tests are intended to be deposited in a public repository [OWNER TO CONFIRM: repository and identifier]. The WHO Global Health Estimates file has not been downloaded; terms of reuse are not confirmed (limitation 10).

**Use of AI.** An AI model (Claude, Anthropic) was used to write the cohort and outcome code, the tests, the number-checking script and drafts of this text, and to find and check the references. The authors are responsible for the content [OWNER TO CONFIRM: author verification of the text]. No AI model is an author.

## References
1. Drain PK, Parker RA, Robine M, et al. Global migration of clinical research during the era of trial registration. PLoS One. 2018;13:e0192413. doi:10.1371/journal.pone.0192413. PMID 29489839. Correction in: PLoS One. 2018;13(6):e0199952, PMID 29944725.
2. Atal I, Trinquart L, Ravaud P, et al. A mapping of 115,000 randomized trials revealed a mismatch between research effort and health needs in non-high-income regions. J Clin Epidemiol. 2018;98:123-132. doi:10.1016/j.jclinepi.2018.01.006. PMID 29360559.
3. Baudry G, Li G, Wang R, et al. Global heart failure epidemiology versus enrolment in pivotal trials: A formidable mismatch. Eur J Heart Fail. 2025;27:1237-1241. doi:10.1002/ejhf.3707. PMID 40436420.
4. von Elm E, Altman DG, Egger M, et al. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. PLoS Med. 2007;4:e296. doi:10.1371/journal.pmed.0040296. PMID 17941714.
5. Benchimol EI, Smeeth L, Guttmann A, et al. The REporting of studies Conducted using Observational Routinely-collected health Data (RECORD) statement. PLoS Med. 2015;12:e1001885. doi:10.1371/journal.pmed.1001885. PMID 26440803.

## Appendix A. Reporting checklist (STROBE [4] with RECORD [5]; item wording abbreviated)

| Item | Where | Status |
|---|---|---|
| STROBE 1a, 1b Title and abstract state design; informative abstract | Title, Abstract | Reported; abstract has no outcome results |
| 2 Background and rationale | Introduction | Reported |
| 3 Objectives | Introduction | Reported |
| 4 Key design elements | Methods, Design and protocol | Reported |
| 5 Setting, dates | Data source | Reported |
| 6 Eligibility, sources | Eligibility | Reported (cohort study of registry records, no persons) |
| 7 Variables | Outcomes | Reported |
| 8 Data sources and measurement | Data source; Burden and income data | Reported; WHO file not yet held |
| 9 Bias | Limitations 1, 2, 5, 6, 8 | Reported |
| 10 Study size | Cohort flow | Reported; no sample-size calculation (all eligible records) |
| 11 Quantitative variables | Outcomes | Reported |
| 12 Statistical methods (a-e) | Analysis | Reported; no missing-data methods other than listed exclusions |
| 13 Participants at each stage | Cohort flow; Table 1 | Reported |
| 14 Descriptive data | Table 1 | Partly; no outcome data |
| 15 Outcome data | Results | Not available: not computed |
| 16 Main results | Results | Not available: not computed |
| 17 Other analyses | Results | Not available: not computed |
| 18 Key results | Discussion | Cohort only |
| 19 Limitations | Limitations | Reported |
| 20 Interpretation | Discussion | Cautious; no outcome |
| 21 Generalisability | Discussion | Reported |
| 22 Funding | Declarations | [OWNER TO CONFIRM] |
| RECORD 1.1 Type of data in title or abstract | Title, Abstract | Reported (registry records) |
| 1.2 Geographic region and time frame | Abstract, Data source | Reported |
| 1.3 Linkage in title or abstract | Abstract | Registry records are linked to MeSH, income and WHO data by code; stated in Methods |
| 6.1 Population selection | Eligibility | Reported |
| 6.2 Validation of selection codes | Checks of the cohort | Planned, not done |
| 6.3 Linkage flow | Cohort flow | Reported for the cohort; WHO and income linkage not yet run |
| 7.1 Codes and algorithms | Eligibility; cohort code (deposited) | Reported |
| 12.1 Extent of access to the database population | Data source | Whole queried registry snapshot |
| 12.2 Data cleaning | Eligibility; deviations log | Reported |
| 12.3 Linkage methods | Burden and income data | Reported; country names that cannot be matched stop the run |
| 13.1 Selection of the study population | Table 1 | Reported |
| 19.1 Limitations from data errors and misclassification | Limitations 1-3, 8 | Reported |
| 22.1 Availability of protocol, raw data, code | Declarations; Data and code availability | Reported; repository [OWNER TO CONFIRM] |

## Appendix B. Literature queries (PubMed, 23 December 2026)

1. `clinical trials location disease burden low- and middle-income countries cardiovascular`
2. `globalization of clinical trials ClinicalTrials.gov sites location`
3. `distribution of clinical trials global burden of disease mismatch`
4. `cardiovascular randomized trials participants low- and middle-income countries representation`
5. `STROBE statement reporting observational studies`
6. `RECORD statement reporting routinely-collected health data Benchimol`

Hits were screened by title and abstract. This does not replace the planned literature check.
