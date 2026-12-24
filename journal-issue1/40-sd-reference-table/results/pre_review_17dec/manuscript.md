# Standard deviations of five cardiovascular and metabolic outcomes posted on ClinicalTrials.gov: an automated extraction and provisional distributions

Authors: [OWNER TO CONFIRM: names, affiliations, ORCID, corresponding author]

## Abstract

**Background.** The sample size of a trial with a continuous outcome depends on the assumed standard deviation (SD), and assumed values often differ from those later observed. Results posted on ClinicalTrials.gov contain many observed SDs.

**Methods.** We took all randomised interventional studies with posted results (48,786; 16 December 2026). A program extracted one between-participant SD per trial for systolic and diastolic blood pressure, LDL cholesterol, HbA1c and six-minute walk distance, by population, value type and follow-up, under a protocol fixed before extraction. An AI assistant checked three random samples of 100 extracted rows against the saved records, and the rules were amended after each. The final rules were then measured once on a holdout of 100 further rows, read by the same AI assistant. A check by a person, on 100 other rows, is required before the table is used; it has not been done.

**Results.** In the three development checks 88, 87 and 95 of 100 rows were accepted; the first figure was too high, because 4 accepted rows were later found to count crossover participants twice. On the holdout, 99 of 100 rows were judged correct (Wilson 95% interval 94.6% to 99.8%), an estimate by an AI reader that is not independent. The final rules gave 5,580 trial values from 2,367 trials; 3,819, from 1,680 trials, were in a listed population. There were 58 groups of at least 10 trials with a posted SD. Within a group, the 90th percentile of the SD was typically 1.71 times the 10th (range 1.19 to 6.95). The median SD for change from baseline was lower than that for the value at a time point in 13 of 14 comparable groups (median ratio 0.91).

**Conclusions.** The registry holds enough posted SDs to describe their spread for common cardiovascular and metabolic outcomes. No person has yet checked the accuracy of the extraction, so the distributions are provisional and should not be used to plan a trial.

## Introduction

To size a trial with a continuous outcome, the investigator has to state how much the outcome varies between participants. In a review of trials in six high-impact general medical journals, assumptions about the control group often differed greatly from the data later observed [1], and in an earlier study of four journals the observed SD exceeded the assumed SD for most endpoints [2]. A single small pilot study gives an imprecise SD [3-5], and using the SD or the average SD of earlier studies has been advised against in favour of higher percentiles when several estimates exist [6]. Meta-analysts also borrow SDs from other studies when a report omits them [7].

ClinicalTrials.gov has, since 2008, had a database of summary results, with tables of outcome measures and baseline characteristics [8]. These give SDs or standard errors for many trials. Using them needs rules that decide which number in a record is the SD of which outcome, at which time and for how many people.

We asked what the distribution across trials of the between-participant SD is for five continuous outcomes, by population, value type and follow-up, and whether an automated extraction from the registry is accurate enough to publish those distributions as a planning resource. This report gives the method, three development checks, a holdout measurement by the same AI reader and the provisional distributions. The second question is not yet answered.

## Methods

### Protocol
The protocol was written on 16 December 2026, and its SHA-256 hash recorded, before any SD was extracted or summarised. A probe of 100 records that printed only counts of measure types and unit strings had been run. The protocol had no external time stamp before extraction and is not registered. Four amendments, all dated 17 December 2026, were made after tables had been produced; the first three each followed a development check (supplement). The protocol and the first two amendments were made public on 17 December 2026 (https://github.com/mahmood726-cyber/synthesis-sd-reference-protocol, tag v1.0), after the first two development checks and before the release check. The third amendment was hashed on the same day, before the holdout was read, and was added to the same repository (tag v1.1) after the holdout was read and before the release check. A fourth amendment (tag v1.2), made before any release-check row had been answered, changed who reads the release sample, from the owner to a member of the owner's team who did not write or test the rules. The report follows STROBE where it applies to a study of records [9].

### Records
We used the ClinicalTrials.gov API, version 2 (https://clinicaltrials.gov/api/v2), with the filters study type interventional, allocation randomised and results posted, with no restriction by condition, date, phase or sponsor. The raw pages were saved with a SHA-256 hash for each file.

### Extraction
Outcomes were matched on the titles of primary and secondary outcome measures and baseline measures. Proportions, counts, responders, ratios and time-to-event measures were excluded. Population came from the registry's condition list: hypertension, diabetes, dyslipidaemia, coronary or cerebrovascular disease, heart failure, pulmonary hypertension, peripheral artery disease, chronic kidney disease and obesity. A trial could count in more than one. Value type was a value at a time point, a change from baseline, a percent change (LDL only) or a baseline value. Follow-up bands were up to 12, 13 to 26, 27 to 52 and over 52 weeks, or unclear. Blood pressure setting (ambulatory, home, central, other or unstated) came from the measure title; under the final rules, a description that speaks only of ambulatory monitoring also counts.

A posted arm-level SD was the primary source. Standard errors of means were multiplied by the square root of n; standard errors of least squares means were converted the same way and kept separate, because they come from a model. Intervals, medians and geometric means were not used. Arms with fewer than 10 participants were dropped, units were converted to mmHg, mg/dL, percentage points of HbA1c and metres, and SDs outside pre-set plausible ranges were excluded. Each trial gave one value per group: from the first listed primary measure, otherwise the first secondary, using the last time row. Arms were pooled as the square root of the degrees-of-freedom-weighted mean variance.

The amendments added rules for reading each row. The main one does not use a row whose arms add up to more than 1.1 times the participants in the trial's baseline table, which happens when crossover periods, factorial groups or combined columns are counted as separate arms. A value at a time point or at baseline must also lie in a range that a level of that outcome can take, and a row that names another measure is not used. The third amendment also leaves out goals set by or for participants, small dense LDL, baseline values from least-squares models and early withdrawal visits, reads lists of participant numbers written without brackets, and recognises more kinds of total column.

For each group (outcome, population, value type, setting, follow-up, source and unit) with at least 10 trials we report the median, quartiles and 10th and 90th percentiles across trials, without weighting by trial size. Secondary comparisons were the ratio of median SDs for change and for value at a time point in groups otherwise alike, the same ratio for SDs derived from standard errors against posted SDs, and counts of exclusions.

### Accuracy checks
For each development check, 100 trial values were drawn at random and read against the saved records by an AI assistant (Claude, Anthropic), a model that had also worked on the rules. A row was correct only if outcome, value type, unit, SD and n were all correct. Follow-up, blood pressure setting and population were noted separately. The first check (seed 1) tested the first rules. The second (seed 3, leaving out trials and outcomes in earlier samples) tested the rules as first amended, and the third (seed 5, likewise) the rules as amended twice; each was recorded before any further change. These checks are not independent.

After the third amendment was fixed, 100 further rows (seed 6), leaving out every trial and outcome pair sampled or logged as read before, were read once in the same way, and no rule was changed afterwards. This holdout result is reported with a Wilson 95% interval. It measures agreement with the judgement of an AI reader that had worked on the rules, not accuracy as a person would judge it.

The release check uses 100 other rows (seed 7; the protocol named seed 2), read against the registry website by one member of the owner's team who did not write or test the rules (Amendment 4; the protocol named the owner). The protocol releases the table as a planning resource only if at least 95 are correct; otherwise it is to be reported as not reliable enough. The checker is also asked about follow-up, setting and population, which do not enter that rule. The release check has not been done.

## Results

### Development checks
In the first check 88 of 100 rows were accepted (exact 95% interval 80.0% to 93.6%). Among the 12 wrong rows, the number of participants was wrong in 6, the value type in 5, the outcome in 2 and the SD in 1; a row could have more than one fault. The first amendment addressed each. A test added later showed that 4 of the accepted rows were crossover trials with participants counted twice, so the first figure was too high.

In the second check, on the rules as first amended, 87 of 100 rows were correct (exact 95% interval 78.8% to 92.9%). This is below the level of 95 required at release. Among the 13 wrong rows, the number of participants was wrong in 6, the value type in 5, the outcome in 3 and the SD in 2. The causes included crossover, factorial and combined groups counted twice, changes classed as values at a time point, another lipid taken as LDL cholesterol, and a list of participant numbers that was not read. Outside the release items, the follow-up band was wrong or uninformative in 4 rows, the setting in 1 and the list of populations was incomplete in 3. The second amendment addressed the faults in the release items.

In the third check, on the rules as amended twice, 95 of 100 rows were correct (exact 95% interval 88.7% to 98.4%). Among the 5 wrong rows, the outcome was wrong in 2, the number of participants in 2 and the SD in 2. The causes were a small dense LDL fraction taken as LDL cholesterol, an HbA1c goal taken as a measurement, a list of participant numbers written without brackets, a column for all groups counted as an arm and a shared standard error of a model baseline. Outside the release items, the follow-up band was wrong or uninformative in 2 rows and the list of populations was wrong for the row in 4. The third amendment addressed the faults in the release items. Because the rules were written to fix the rows found in the three checks, how they handle those rows is no measure of accuracy.

### Holdout measurement
On the holdout, 99 of 100 rows were judged correct (Wilson 95% interval 94.6% to 99.8%). The 1 wrong row had the wrong outcome and therefore the wrong SD: in a measure naming both pressures, a row labelled with an abbreviation for systolic pressure was taken as diastolic. The rule was not changed. No fault was noted in follow-up, setting or population in this sample. This is an AI-read estimate by a reader that is not independent, and a person may judge more rows wrong.

Counting all three sources, the table had 89 rows under the first rules, 93 after the first amendment, 88 after the second and 89 after the third; 87 rows were in both of the last two. Among these the median absolute change in the median SD at the third amendment was 0.00%, the largest 12.8%, and 1 changed by more than 5%.

### Coverage
Of 48,786 studies, the final rules found 20,101 result rows that matched one of the outcomes. Table 1 gives the exclusions.

**Table 1. Records, rows and exclusions under the final rules.**

| Step | Number |
|---|---|
| Studies examined | 48,786 |
| Result rows matching an outcome | 20,101 |
| Rows excluded: measure or dispersion type not used | 4,526 |
| Rows excluded: unit not recognised | 523 |
| Rows excluded: listed participant numbers could not be matched to arms | 110 |
| Rows excluded: mean not a possible level and no statement of change | 177 |
| Rows excluded: more participants than the baseline table | 1,020 |
| Rows excluded: baseline value of a model estimate | 69 |
| Rows excluded: early withdrawal visit | 9 |
| Rows excluded: one standard error repeated in every arm | 2 |
| Rows re-classed from value to change | 145 |
| Arms excluded: fewer than 10 participants | 8,736 |
| Arms excluded: SD outside the plausible range | 567 |
| Trial values (one per trial per group) | 5,580 |
| Trials with a value | 2,367 |
| Trials with a value but no listed population | 687 |
| Trial values in a listed population | 3,819 |
| Trials with a value in a listed population | 1,680 |
| Table rows with at least 10 trials, all sources | 89 |

### Provisional distributions
Fifty-eight rows had at least 10 trials with a posted SD (Table 2; full table in supplement Table S1). No row for coronary or cerebrovascular disease, peripheral artery disease or chronic kidney disease reached that number. A further 24 rows rested on standard errors of least squares means and 7 on standard errors of means (Tables S2 and S3). Within a row, the ratio of the 90th to the 10th percentile of the SD had a median of 1.71 (range 1.19 to 6.95). Required sample size is proportional to the square of the SD, so a 1.71-fold difference in assumed SD is about a 2.9-fold difference in sample size for the same difference and power. This spread mixes real differences between trial populations and methods with sampling variation and any remaining extraction errors.

**Table 2. Provisional range of median SDs for change from baseline across rows with a posted SD. Not checked by a person; not for planning a trial.**

| Outcome | Rows of all value types | Change rows | Lowest median SD | Highest median SD | Populations in rows |
|---|---|---|---|---|---|
| Systolic blood pressure (mmHg) | 17 | 10 | 10.32 | 16.03 | Diabetes, hypertension, obesity |
| Diastolic blood pressure (mmHg) | 16 | 10 | 6.92 | 10.20 | Diabetes, hypertension, obesity |
| LDL cholesterol (mg/dL) | 9 | 3 | 23.06 | 30.16 | Diabetes, dyslipidaemia |
| HbA1c (percentage points) | 12 | 7 | 0.30 | 1.13 | Diabetes, obesity |
| Six-minute walk distance (m) | 4 | 2 | 57.57 | 64.79 | Heart failure, pulmonary hypertension |

The 9 LDL rows include three of percent change, with median SDs of 18.48 to 26.16 percentage points. The low end of the HbA1c range comes from trials listed under obesity, whose SDs were much smaller than those of trials listed under diabetes.

### Change against value, and posted against derived SDs
In 14 pairs of rows that differed only in value type, both with posted SDs, the median SD for change was lower than for the value at a time point in 13; the median ratio was 0.91 (range 0.70 to 1.02). By outcome the median ratio was 0.90 for systolic pressure (5 pairs), 0.93 for diastolic pressure (4), 0.78 for HbA1c (4) and 0.94 for LDL cholesterol (1); walk distance had no pair. The two rows of a pair can contain different trials, so this is not a within-trial comparison.

Median SDs derived from standard errors of means tended to be a little lower than posted SDs in the same group (median ratio 0.89, range 0.85 to 1.08, 7 groups). Those derived from least squares means had a median ratio of 0.96 (range 0.74 to 1.31, 24 groups).

## Discussion

A program can draw several thousand trial-level SDs for common cardiovascular and metabolic outcomes from posted registry results. The difficulty is in reading each record correctly. In the second check about one row in eight was wrong, the first check missed a class of fault, later checks each found new ones, and faults of this kind are hard to see in a summary table, because a wrong n or a value classed as a change can still give a plausible number. Reuse of registry results by rules alone should be checked row by row against the records before its output is relied on.

If the release check is passed, the distributions could serve as a starting point for the range of SDs to consider, alongside data from a population like the one planned, and could show how sensitive a sample size is to the choice. They would not replace such data. SDs for change from baseline tended to be smaller than those for the value at a time point, but the rows compared can contain different trials, and an analysis adjusted for baseline needs a different quantity again.

In the searches listed in the supplement we found no published table of SDs built from registry results. The searches were brief and not systematic, so we make no claim of novelty.

### Limitations
First, no person has measured the accuracy of the final rules. All development checks and the holdout were read by an AI assistant of the kind that worked on the rules; the first of them accepted rows that were wrong, so the holdout figure may be too high. Second, the release rule covers outcome, value type, unit, SD and n; it does not test population, follow-up or blood pressure setting, which decide the row a value falls in. In the development checks some follow-up bands, one setting and some population lists were wrong or incomplete. A population comes from the registry's condition list for the whole trial and may not describe the participants behind a given measure. The test for overlapping groups misses overlaps that stay within 1.1 times the baseline number, and can remove correct rows when the baseline table covers only part of a trial. Third, records rejected by the rules were not checked, so missed outcomes are unmeasured. Fourth, the plausible ranges set in advance remove extreme SDs and so may narrow the distributions. Fifth, errors in the posted data themselves pass through; a standard error posted as an SD, or an SD posted as a standard error, would not be detected unless the result fell outside the plausible range. Sixth, only trials that posted results are included, and their SDs describe those trial populations, not patients in general. Seventh, a trial can appear in several rows, and rows are not independent. Eighth, percentiles give each trial equal weight whatever its size, and many rows rest on few trials.

## Declarations

**Data and code availability.** Source: ClinicalTrials.gov, National Library of Medicine; records as posted on 16 December 2026. The protocol and amendments are public at https://github.com/mahmood726-cyber/synthesis-sd-reference-protocol. The code, sample files and result tables are not yet released [OWNER TO CONFIRM: repository, archive and DOI].

**Use of AI.** An AI assistant (Claude, Anthropic) worked on the extraction code and rules, made the development checks and the holdout reading, searched the literature and drafted this manuscript. [OWNER TO CONFIRM: model versions, and that the authors have reviewed the content and take responsibility for it]

**Ethics.** The study used public registry records with aggregate results and no participant-level data. [OWNER TO CONFIRM: ethics statement]

**Funding.** [OWNER TO CONFIRM]

**Author contributions.** [OWNER TO CONFIRM]

**Competing interests.** [OWNER TO CONFIRM.] The owner of this study is the editor of the journal for which it is being prepared. The owner must have no role in editorial decisions on the manuscript, and an independent editor must handle it [OWNER TO CONFIRM: name of the handling editor].

## References

1. Charles P, Giraudeau B, Dechartres A, Baron G, Ravaud P. Reporting of sample size calculation in randomised controlled trials: review. BMJ. 2009;338:b1732. doi:10.1136/bmj.b1732
2. Vickers AJ. Underpowering in randomized trials reporting a sample size calculation. J Clin Epidemiol. 2003;56:717-720. doi:10.1016/S0895-4356(03)00141-0
3. Browne RH. On the use of a pilot sample for sample size determination. Stat Med. 1995;14:1933-1940. doi:10.1002/sim.4780141709
4. Sim J, Lewis M. The size of a pilot study for a clinical trial should be calculated in relation to considerations of precision and efficiency. J Clin Epidemiol. 2012;65:301-308. doi:10.1016/j.jclinepi.2011.07.011
5. Teare MD, Dimairo M, Shephard N, Hayman A, Whitehead A, Walters SJ. Sample size requirements to estimate key design parameters from external pilot randomised controlled trials: a simulation study. Trials. 2014;15:264. doi:10.1186/1745-6215-15-264
6. Chen H, Zhang N, Lu X, Chen S. Caution regarding the choice of standard deviations to guide sample size calculations in clinical trials. Clin Trials. 2013;10:522-529. doi:10.1177/1740774513490250
7. Furukawa TA, Barbui C, Cipriani A, Brambilla P, Watanabe N. Imputing missing standard deviations in meta-analyses can provide accurate results. J Clin Epidemiol. 2006;59:7-10. doi:10.1016/j.jclinepi.2005.06.006
8. Zarin DA, Tse T, Williams RJ, Califf RM, Ide NC. The ClinicalTrials.gov results database: update and key issues. N Engl J Med. 2011;364:852-860. doi:10.1056/NEJMsa1012065
9. von Elm E, Altman DG, Egger M, Pocock SJ, Gøtzsche PC, Vandenbroucke JP. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. Lancet. 2007;370:1453-1457. doi:10.1016/S0140-6736(07)61602-X
