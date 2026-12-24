# Standard deviations of five cardiovascular and metabolic outcomes posted on ClinicalTrials.gov: an automated extraction and provisional distributions

**Provisional: no person has yet checked the extraction. Do not use these values to plan a trial.**

Authors: [OWNER TO CONFIRM: names, affiliations, ORCID, corresponding author]

## Abstract

**Background.** The sample size of a trial with a continuous outcome depends on the assumed standard deviation (SD), and assumed values often differ from those later observed. Results posted on ClinicalTrials.gov contain many observed SDs.

**Methods.** We took all randomised interventional studies with posted results (48,786; 16 December 2026). A program extracted one SD per trial (posted, or derived from a standard error and so not a raw SD) for systolic and diastolic blood pressure, LDL cholesterol, HbA1c and six-minute walk distance, by population, value type and follow-up, under a protocol fixed before extraction. An AI assistant checked three random samples of 100 extracted rows against the saved records, and the rules were amended after each. The final rules were then measured once on a holdout of 100 further rows, read by the same AI assistant. A person's check of 100 other rows, including population, follow-up and setting, is required before use and has not been done.

**Results.** In the three development checks 88, 87 and 95 of 100 rows were accepted (the first figure was too high; see Results). On the holdout, 99 of 100 rows were judged correct (Wilson 95% interval 94.6% to 99.8%), an estimate by an AI reader that is not independent. The final rules gave 5,580 trial values from 2,367 trials; 3,819, from 1,680 trials, were in a listed population. There were 58 groups of at least 10 trials with a posted SD. Within a group, the 90th percentile of the SD was typically 1.71 times the 10th (range 1.19 to 6.95; 6.96 from tabulated percentiles). Within 72 trials that posted both, the SD of change from baseline was lower than the SD of the value at a time point in 103 of 142 pairs (median ratio 0.93, 95% interval 0.90 to 0.96).

**Conclusions.** The registry may hold enough posted SDs to describe their spread for common cardiovascular and metabolic outcomes, if a person's release check confirms the extraction. That check has not been done, so the distributions are provisional and should not be used to plan a trial.

**Keywords:** standard deviation; sample size; ClinicalTrials.gov; blood pressure; HbA1c; LDL cholesterol; six-minute walk test

## Introduction

To size a trial with a continuous outcome, the investigator has to state how much the outcome varies between participants. In a review of trials in six high-impact general medical journals, assumptions about the control group often differed greatly from the data later observed [1], and in an earlier study of four journals the observed SD exceeded the assumed SD for most endpoints [2]. A single small pilot study gives an imprecise SD [3-5], and using the SD or the average SD of earlier studies has been advised against in favour of higher percentiles when several estimates exist [6]. Sample size methods can allow for the uncertainty of a borrowed estimate [7]. Meta-analysts also borrow SDs from other studies when a report omits them [8].

ClinicalTrials.gov has, since 2008, had a database of summary results, with tables of outcome measures and baseline characteristics [9]. These give SDs or standard errors for many trials. Using the database for research needs knowledge of its structure and reporting rules [10]. Software that copies outcome and baseline data from the records into spreadsheets for meta-analysis has been described [11]. Gathering SDs across many trials needs, in addition, rules that decide which number in a record is the SD of which outcome, at which time and for how many people.

We asked what the distribution across trials of the between-participant SD is for five continuous outcomes, by population, value type and follow-up, and whether an automated extraction from the registry is accurate enough to publish those distributions as a planning resource. This report gives the method, three development checks, a holdout measurement by the same AI reader and the provisional distributions. The second question is not yet answered.

## Methods

### Protocol
The protocol was written, and its SHA-256 hash recorded, on 16 December 2026, before any SD was extracted or summarised. It had no external time stamp before extraction and is not registered. Four amendments were made after tables had been produced, three of them after development checks. The amendments, and the order in which the protocol, amendments and samples were fixed and made public, are given in the supplement (S1 and S2b). The protocol and the first two amendments were made public after the first two development checks and before the release check. The report follows STROBE where it applies to a study of records [12].

### Records
We used the ClinicalTrials.gov API, version 2 (https://clinicaltrials.gov/api/v2), with the filters study type interventional, allocation randomised and results posted, with no restriction by condition, date, phase or sponsor. The raw pages were saved with a SHA-256 hash for each file.

### Extraction
Outcomes were matched on the titles of primary and secondary outcome measures and baseline measures. Proportions, counts, responders, ratios and time-to-event measures were excluded. Population came from the registry's condition list: hypertension, diabetes, dyslipidaemia, coronary or cerebrovascular disease, heart failure, pulmonary hypertension, peripheral artery disease, chronic kidney disease and obesity. A trial could count in more than one. Value type was a value at a time point, a change from baseline, a percent change (LDL only) or a baseline value. Follow-up bands were up to 12, 13 to 26, 27 to 52 and over 52 weeks, or unclear. Blood pressure setting (ambulatory, home, central, other or unstated) came from the measure title; under the final rules, a description that speaks only of ambulatory monitoring also counts.

A posted arm-level SD was the primary source. Standard errors of means were multiplied by the square root of n; standard errors of least squares means were converted the same way and kept separate, because they come from a model. A derived SD is not the raw between-participant SD: a standard error of a least squares mean reflects covariate adjustment and the model's variance structure, so an SD derived from it can differ from the SD of the participants' values. Only posted SDs enter Tables 2 and 3 and Table S1. Intervals, medians and geometric means were not used. Arms with fewer than 10 participants were dropped, units were converted to mmHg, mg/dL, percentage points of HbA1c and metres, and SDs outside pre-set plausible ranges were excluded. Each trial gave one value per group: from the first listed primary measure, otherwise the first secondary, using the last time row. Arms were pooled as the square root of the degrees-of-freedom-weighted mean variance.

The amendments added rules for reading each row. The main one does not use a row whose arms add up to more than 1.1 times the participants in the trial's baseline table, which happens when crossover periods, factorial groups or combined columns are counted as separate arms. A value at a time point or at baseline must also lie in a range that a level of that outcome can take, and a row that names another measure is not used. The third amendment also leaves out goals set by or for participants, small dense LDL, baseline values from least-squares models and early withdrawal visits, reads lists of participant numbers written without brackets, and recognises more kinds of total column.

For each group (outcome, population, value type, setting, follow-up, source and unit) with at least 10 trials we report the median, quartiles and 10th and 90th percentiles across trials, without weighting by trial size. Secondary comparisons were the ratio of median SDs for SDs derived from standard errors against posted SDs in groups otherwise alike, and counts of exclusions. The protocol's comparison of median SDs for change and for value at a time point was replaced after review by a within-trial comparison (below); the row-level version is in the supplement.

### Post hoc analyses
These were added after review on 17 December 2026 and are not in the protocol; no extraction rule was changed for them. For each row with a posted SD we compared the observed variance of the log SD across trials with the mean variance expected from sampling alone, 1/(2 × (n − arms)), which assumes normally distributed outcomes; for skewed outcomes the sampling part would be larger. We also repeated the extraction in memory with each plausible SD range widened twofold on each side, and compared the rows.

Further post hoc analyses, added at a second review on 23 December 2026, used the saved trial values only. Trials were resampled with replacement (a trial that appears in several rows moves as a whole) to give intervals for the 10th and 90th percentiles and for the median ratio of the two; percentiles were also weighted by each trial value's number of participants; the sampling share was computed by outcome; and the SD of change was compared with the SD of the value at a time point within trials that posted both.

### Accuracy checks
For each development check, 100 trial values were drawn at random and read against the saved records by an AI assistant (Claude, Anthropic), a model that had also worked on the rules. A row was correct only if outcome, value type, unit, SD and n were all correct. Follow-up, blood pressure setting and population were noted separately. The first check tested the first rules. The second (leaving out trials and outcomes in earlier samples) tested the rules as first amended, and the third (likewise) the rules as amended twice; each was recorded before any further change. These checks are not independent.

After the third amendment was fixed, 100 further rows, leaving out every trial and outcome pair sampled or logged as read before, were read once in the same way, and no rule was changed afterwards. This holdout result is reported with a Wilson 95% interval. It measures agreement with the judgement of an AI reader that had worked on the rules, not accuracy as a person would judge it.

The release check uses 100 other rows, read against the registry website by one member of the study lead's team who did not write or test the rules (Amendment 4, supplement). The reader sees each extracted value and participant number beside the link to the record, so the reading is not blind. The protocol releases the table as a planning resource only if at least 95 are correct; otherwise it is to be reported as not reliable enough. Population, follow-up band and setting are co-reported accuracy items, added to the reporting plan after review: each is judged for every row of the release check, and the proportion correct will be reported next to the result of the 95-of-100 rule whether or not the rule is met. They do not enter the rule. They were also recorded in the development checks and the holdout (Results). The release check has not been done. The rule is a count, not an interval. If rows were independent and each were correct with probability 0.90, 0.92, 0.95 or 0.97, the table would pass with probability 0.06, 0.18, 0.62 or 0.92 (post hoc calculation).

## Results

### Development checks
In the first check 88 of 100 rows were accepted (exact 95% interval 80.0% to 93.6%). Among the 12 wrong rows, the number of participants was wrong in 6, the value type in 5, the outcome in 2 and the SD in 1; a row could have more than one fault. The first amendment addressed each. A test added later showed that 4 of the accepted rows were crossover trials with participants counted twice, so the first figure was too high.

In the second check, on the rules as first amended, 87 of 100 rows were correct (exact 95% interval 78.8% to 92.9%). This is below the level of 95 required at release. Among the 13 wrong rows, the number of participants was wrong in 6, the value type in 5, the outcome in 3 and the SD in 2. The causes included crossover, factorial and combined groups counted twice, changes classed as values at a time point, another lipid taken as LDL cholesterol, and a list of participant numbers that was not read. Outside the release items, the follow-up band was wrong or uninformative in 4 rows, the setting in 1 and the list of populations was incomplete in 3. The second amendment addressed the faults in the release items.

In the third check, on the rules as amended twice, 95 of 100 rows were correct (exact 95% interval 88.7% to 98.4%). Among the 5 wrong rows, the outcome was wrong in 2, the number of participants in 2 and the SD in 2. The causes were a small dense LDL fraction taken as LDL cholesterol, an HbA1c goal taken as a measurement, a list of participant numbers written without brackets, a column for all groups counted as an arm and a shared standard error of a model baseline. Outside the release items, the follow-up band was wrong or uninformative in 2 rows and the list of populations was wrong for the row in 4. The third amendment addressed the faults in the release items. Because the rules were written to fix the rows found in the three checks, how they handle those rows is no measure of accuracy.

### Holdout measurement
On the holdout, 99 of 100 rows were judged correct (Wilson 95% interval 94.6% to 99.8%). The 1 wrong row had the wrong outcome and therefore the wrong SD: in a measure naming both pressures, a row labelled with an abbreviation for systolic pressure was taken as diastolic. The rule was not changed. No fault was noted in follow-up, setting or population in this sample. This is an AI-read estimate by a reader that is not independent, and a person may judge more rows wrong.

### Coverage
Of 48,786 studies, the final rules found 20,101 result rows that matched one of the outcomes. Table 1 gives the exclusions.

**Table 1. Records, rows and exclusions under the final rules. The counts are in different units, named in the second column (a result row is one line of a registry outcome or baseline table; an arm is a group within a row; a trial value is one SD for one trial and one group); counts in different units are not additive.**

| Step | Unit | Number |
|---|---|---|
| Studies examined | studies | 48,786 |
| Result rows matching an outcome | result rows | 20,101 |
| Rows excluded: measure or dispersion type not used | result rows | 4,526 |
| Rows excluded: unit not recognised | result rows | 523 |
| Rows excluded: listed participant numbers could not be matched to arms | result rows | 110 |
| Rows excluded: mean not a possible level and no statement of change | result rows | 177 |
| Rows excluded: more participants than the baseline table | result rows | 1,020 |
| Rows excluded: baseline value of a model estimate | result rows | 69 |
| Rows excluded: early withdrawal visit | result rows | 9 |
| Rows excluded: one standard error repeated in every arm | result rows | 2 |
| Rows re-classed from value to change | result rows | 145 |
| Arms excluded: fewer than 10 participants | arms | 8,736 |
| Arms excluded: SD outside the plausible range | arms | 567 |
| Trial values (one per trial per group) | trial values | 5,580 |
| Trials with a value | trials | 2,367 |
| Trials with a value but no listed population | trials | 687 |
| Trial values in a listed population | trial values | 3,819 |
| Trials with a value in a listed population | trials | 1,680 |
| Table rows with at least 10 trials, all sources | table rows | 89 |

Across rule versions, counting all three SD sources, the table had 89 rows under the first rules, 93 after the first amendment, 88 after the second and 89 after the third; 87 rows were in both of the last two. Among these the median absolute change in the median SD at the third amendment was 0.00%, the largest 12.8%, and 1 changed by more than 5%.

### Provisional distributions
Fifty-eight rows had at least 10 trials with a posted SD (Table 2; full table in supplement Table S1). No row for coronary or cerebrovascular disease, peripheral artery disease or chronic kidney disease reached that number. A further 24 rows rested on standard errors of least squares means and 7 on standard errors of means (Tables S2 and S3). Within a row, the ratio of the 90th to the 10th percentile of the SD had a median of 1.71 (range 1.19 to 6.95). The largest ratio is 6.95 from unrounded percentiles; the percentiles tabulated to three decimals give 6.96 (Figure 1). Required sample size is proportional to the square of the SD, so a 1.71-fold difference in assumed SD is about a 2.9-fold difference in sample size for the same difference and power. This spread mixes real differences between trial populations and methods with sampling variation and any remaining extraction errors; the post hoc estimate of the sampling part is given below.

**Table 2. Provisional range of median SDs for change from baseline across rows with a posted SD. Not checked by a person; not for planning a trial.**

| Outcome | Rows of all value types | Change rows | Lowest median SD | Highest median SD | Populations in rows |
|---|---|---|---|---|---|
| Systolic blood pressure (mmHg) | 17 | 10 | 10.32 | 16.03 | Diabetes, hypertension, obesity |
| Diastolic blood pressure (mmHg) | 16 | 10 | 6.92 | 10.20 | Diabetes, hypertension, obesity |
| LDL cholesterol (mg/dL) | 9 | 3 | 23.06 | 30.16 | Diabetes, dyslipidaemia |
| HbA1c (percentage points) | 12 | 7 | 0.30 | 1.13 | Diabetes, obesity |
| Six-minute walk distance (m) | 4 | 2 | 57.57 | 64.79 | Heart failure, pulmonary hypertension |

The 9 LDL rows include three of percent change, with median SDs of 18.48 to 26.16 percentage points. The low end of the HbA1c range comes from trials listed under obesity, whose SDs were much smaller than those of trials listed under diabetes.

Table 3 shows, for each outcome, the change-from-baseline row with the most trials.

**Table 3. Posted SDs of change from baseline in the largest row for each outcome. Not checked by a person; not for planning a trial.**

| Outcome | Population, setting, follow-up | Trials | Median SD | Quartiles | 10th to 90th percentile |
|---|---|---|---|---|---|
| Systolic blood pressure (mmHg) | Hypertension, other or unstated setting, up to 12 weeks | 76 | 13.70 | 11.34 to 15.77 | 8.83 to 17.36 |
| Diastolic blood pressure (mmHg) | Hypertension, other or unstated setting, up to 12 weeks | 73 | 9.02 | 7.62 to 9.76 | 6.89 to 10.44 |
| LDL cholesterol (mg/dL) | Dyslipidaemia, up to 12 weeks | 17 | 30.16 | 25.45 to 31.11 | 21.37 to 36.65 |
| HbA1c (percentage points) | Diabetes, 13 to 26 weeks | 179 | 0.95 | 0.77 to 1.09 | 0.60 to 1.42 |
| Six-minute walk distance (m) | Pulmonary hypertension, 13 to 26 weeks | 21 | 64.79 | 49.15 to 75.83 | 39.68 to 83.65 |

Figure 1 shows all the rows.

**Figure 1. Distribution of posted SDs across trials, by row (rows with at least 10 trials). Thin line, 10th to 90th percentile; thick bar, quartiles; circle, median; k, trials in the row. Not checked by a person; not for planning a trial.**

![Five panels, one per outcome, each listing the rows for that outcome. For every row a horizontal line shows the 10th to 90th percentile of the posted SD across trials, a thick bar the first to third quartile and a circle the median. Rows for the same outcome overlap widely; HbA1c rows listed under obesity lie lower than those under diabetes, and systolic blood pressure rows listed under ambulatory measurement lie lower than other blood pressure rows.](results/figure1.png)

### Spread, sampling error and plausible ranges
Of the 58 rows, 28 rested on fewer than 20 trials, so their 10th and 90th percentiles are close to the extremes. Under normal theory, sampling error would account for a median of 7% of the between-trial variance of the log SD (range 0% to 30% across rows). With the plausible ranges widened twofold, the same 58 rows had at least 10 trials. The median SD changed by more than 5% in 1 row (largest change 6.3%), the 90th percentile in 1 row (largest 28.2%) and the 10th percentile in 7 rows (largest 65.2%). The tails of some rows therefore depend on the ranges chosen.

By outcome, the median sampling share was 12% for diastolic pressure, 8% for systolic pressure, 8% for six-minute walk distance, 6% for LDL cholesterol and 2% for HbA1c. Normal theory can understate the sampling variance of the SD for outcomes with skewed or heavy-tailed distributions, which six-minute walk distance and LDL cholesterol may have; the sampling share would then be larger, and the real spread between trials smaller, than shown. Doubling the sampling variance, as an illustration and not an estimate, would raise the overall median share from 7% to 13%.

Because a trial can appear in several rows and many rows are small, we resampled the 822 trials behind these rows 2,000 times, keeping each trial's values together across rows. The median over rows of the ratio of the 90th to the 10th percentile was 1.71, with a 95% interval of 1.62 to 1.91 over resamples. The 95% interval of a row's 10th percentile had a median ratio of upper to lower limit of 1.48, and that of its 90th percentile 1.35; in rows with under 20 trials these were 1.48 and 1.39. Weighting each trial value by its number of participants moved the 10th percentile by a median factor of 1.05 and the 90th percentile by 1.00, but in 29 of the 58 rows at least one of the two moved by more than 10% (largest change 72% for the 10th and 56% for the 90th percentile); the median weighted ratio was 1.66. The tails of the distributions, especially the 10th percentile, are therefore imprecise and sensitive to weighting.

### Change against value, and posted against derived SDs
Within-trial comparison (post hoc, replacing the row-level comparison of the protocol). In 72 trials that posted both an SD of change and an SD of the value at a time point for the same outcome, setting and follow-up band, giving 142 pairs, the SD of change was lower in 103 pairs. The median ratio of change to value was 0.93 (quartiles 0.84 to 1.01; 95% interval of the median 0.90 to 0.96, resampling trials). By outcome the median ratio was 0.96 for systolic pressure (44 pairs), 0.94 for diastolic pressure (46), 0.89 for HbA1c (33), 0.67 for walk distance (13) and 1.06 for LDL cholesterol (6). Pairs from one trial are not independent; the interval resamples trials. The comparison uses all trials with posted SDs, whether or not they have a listed population. The row-level comparison, in which the two rows of a pair can contain different trials, is in the supplement.

Median SDs derived from standard errors of means tended to be a little lower than posted SDs in the same group (median ratio 0.89, range 0.85 to 1.08, 7 groups). Those derived from least squares means had a median ratio of 0.96 (range 0.74 to 1.31, 24 groups).

## Discussion

A program can draw several thousand trial-level SDs for common cardiovascular and metabolic outcomes from posted registry results. The difficulty is in reading each record correctly. In the second check about one row in eight was wrong, the first check missed a class of fault, later checks each found new ones, and faults of this kind are hard to see in a summary table, because a wrong n or a value classed as a change can still give a plausible number. Reuse of registry results by rules alone should be checked row by row against the records before its output is relied on.

If the release check is passed, the distributions could serve as a starting point for the range of SDs to consider, alongside data from a population like the one planned, and could show how sensitive a sample size is to the choice. They would not replace such data. Within trials that posted both, SDs for change from baseline tended to be smaller than those for the value at a time point, by a median of 7%, and an analysis adjusted for baseline needs a different quantity again.

Software can copy the numbers in registry records into spreadsheets [11]. The errors described here arose at the next step, deciding what each number is. In the searches listed in the supplement we found no published table of SDs built from registry results. The searches were brief and not systematic, so we make no claim of novelty. A table of this kind would inform only one input to a sample size calculation; the target difference needs its own justification [13].

### Limitations
Each limitation is classed: F, addressed by analysis in this paper (disclosure alone does not close it); H, needs a short step by a person that has not been done; X, cannot be fixed within this design.

First, no person has measured the accuracy of the final rules. All development checks and the holdout were read by an AI assistant of the kind that worked on the rules; the first of them accepted rows that were wrong, so the holdout figure may be too high (class H: the release check). Second, the release rule covers outcome, value type, unit, SD and n; it does not test population, follow-up or blood pressure setting, which decide the row a value falls in. These three are now co-reported items (class F for the design); reading them for the release sample is class H. In the development checks some follow-up bands, one setting and some population lists were wrong or incomplete. A population comes from the registry's condition list for the whole trial and may not describe the participants behind a given measure (class X). The test for overlapping groups misses overlaps that stay within 1.1 times the baseline number, and can remove correct rows when the baseline table covers only part of a trial (class X, disclosed). Third, records rejected by the rules were not checked, so missed outcomes are unmeasured (class H: a person reads a random sample of rejected records). Fourth, the plausible ranges set in advance remove extreme SDs, and the post hoc analysis showed that they affect the tails of some rows (class F: estimated). Fifth, errors in the posted data themselves pass through; a standard error posted as an SD, or an SD posted as a standard error, would not be detected unless the result fell outside the plausible range (class X). Sixth, only trials that posted results are included, and their SDs describe those trial populations, not patients in general (class X). Seventh, a trial can appear in several rows, and rows are not independent (class F: trial-level resampling, reported above, which shows wide intervals for the tails). Eighth, percentiles give each trial equal weight whatever its size, and many rows rest on few trials (class F: weighted percentiles and resampling intervals reported above; the lower tail changes materially). Ninth, entry criteria that select on a measure narrow its spread at baseline and early in follow-up, so those SDs may not apply to a trial with other criteria (class X). Tenth, the release check will be read once, by one person who sees the extracted values, so it can show agreement that a blind second extraction would not (class H: a blind second reading of a subset). Eleventh, the searches for earlier work were brief and did not include Embase or Google Scholar (class H). Twelfth, SDs derived from standard errors are not raw between-participant SDs and are kept apart from posted SDs (class F). Last, the authors, funding, ethics statement, model versions, archive and other facts marked for the study lead to confirm are open (class H).

## Declarations

**Data and code availability.** Source: ClinicalTrials.gov, National Library of Medicine; records as posted on 16 December 2026. The protocol and amendments are public at https://github.com/mahmood726-cyber/synthesis-sd-reference-protocol. The code, sample files and result tables are not yet released [OWNER TO CONFIRM: repository, archive and DOI].

**Use of AI.** An AI assistant (Claude, Anthropic) worked on the extraction code and rules, made the development checks and the holdout reading, searched the literature and drafted this manuscript. [OWNER TO CONFIRM: model versions, and that the authors have reviewed the content and take responsibility for it]

**Ethics.** The study used public registry records with aggregate results and no participant-level data. [OWNER TO CONFIRM: ethics statement]

**Funding.** [OWNER TO CONFIRM]

**Author contributions.** [OWNER TO CONFIRM]

**Competing interests.** [OWNER TO CONFIRM.] The person who leads this study is the editor of the journal for which it is being prepared. That person must have no role in editorial decisions on the manuscript, and an independent editor must handle it [OWNER TO CONFIRM: name of the handling editor].

## References

1. Charles P, Giraudeau B, Dechartres A, Baron G, Ravaud P. Reporting of sample size calculation in randomised controlled trials: review. BMJ. 2009;338:b1732. doi:10.1136/bmj.b1732
2. Vickers AJ. Underpowering in randomized trials reporting a sample size calculation. J Clin Epidemiol. 2003;56:717-720. doi:10.1016/S0895-4356(03)00141-0
3. Browne RH. On the use of a pilot sample for sample size determination. Stat Med. 1995;14:1933-1940. doi:10.1002/sim.4780141709
4. Sim J, Lewis M. The size of a pilot study for a clinical trial should be calculated in relation to considerations of precision and efficiency. J Clin Epidemiol. 2012;65:301-308. doi:10.1016/j.jclinepi.2011.07.011
5. Teare MD, Dimairo M, Shephard N, Hayman A, Whitehead A, Walters SJ. Sample size requirements to estimate key design parameters from external pilot randomised controlled trials: a simulation study. Trials. 2014;15:264. doi:10.1186/1745-6215-15-264
6. Chen H, Zhang N, Lu X, Chen S. Caution regarding the choice of standard deviations to guide sample size calculations in clinical trials. Clin Trials. 2013;10:522-529. doi:10.1177/1740774513490250
7. Julious SA, Owen RJ. Sample size calculations for clinical studies allowing for uncertainty about the variance. Pharm Stat. 2006;5:29-37. doi:10.1002/pst.197
8. Furukawa TA, Barbui C, Cipriani A, Brambilla P, Watanabe N. Imputing missing standard deviations in meta-analyses can provide accurate results. J Clin Epidemiol. 2006;59:7-10. doi:10.1016/j.jclinepi.2005.06.006
9. Zarin DA, Tse T, Williams RJ, Califf RM, Ide NC. The ClinicalTrials.gov results database: update and key issues. N Engl J Med. 2011;364:852-860. doi:10.1056/NEJMsa1012065
10. Tse T, Fain KM, Zarin DA. How to avoid common problems when using ClinicalTrials.gov in research: 10 issues to consider. BMJ. 2018;361:k1452. doi:10.1136/bmj.k1452
11. Pradhan R, Hoaglin DC, Cornell M, Liu W, Wang V, Yu H. Automatic extraction of quantitative data from ClinicalTrials.gov to conduct meta-analyses. J Clin Epidemiol. 2019;105:92-100. doi:10.1016/j.jclinepi.2018.08.023
12. von Elm E, Altman DG, Egger M, Pocock SJ, Gøtzsche PC, Vandenbroucke JP. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. Lancet. 2007;370:1453-1457. doi:10.1016/S0140-6736(07)61602-X
13. Cook JA, Julious SA, Sones W, Hampson LV, Hewitt C, Berlin JA, et al. DELTA2 guidance on choosing the target difference and undertaking and reporting the sample size calculation for a randomised controlled trial. BMJ. 2018;363:k3750. doi:10.1136/bmj.k3750
