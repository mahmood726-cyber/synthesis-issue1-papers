# Standard deviations of five cardiovascular and metabolic outcomes posted on ClinicalTrials.gov: an automated extraction and provisional distributions

Authors: [OWNER TO CONFIRM: names, affiliations, ORCID, corresponding author]

## Abstract

**Background.** The sample size of a trial with a continuous outcome depends on the assumed standard deviation (SD), and assumed values often differ from those later observed. Results posted on ClinicalTrials.gov contain many observed SDs.

**Methods.** We took all randomised interventional studies with posted results (48,786; 16 December 2026). A program extracted one between-participant SD per trial for systolic and diastolic blood pressure, LDL cholesterol, HbA1c and six-minute walk distance, by population, value type and follow-up, under a protocol fixed before extraction. An AI assistant checked 100 random extracted rows against the saved records, after which the rules were amended once. A second check by a person, on 100 other rows, is required before the table is used; it has not been done.

**Results.** Under the first rules 88 of 100 checked rows were correct; the errors were mainly wrong participant numbers and wrong value types. The amended rules gave 6,059 trial values from 2,574 trials; 4,036, from 1,765 trials, were in a listed population. There were 60 groups of at least 10 trials with a posted SD. Within a group, the 90th percentile of the SD was typically 1.76 times the 10th (range 1.20 to 4.75). The median SD for change from baseline was lower than that for the value at a time point in 13 of 14 comparable groups (median ratio 0.93).

**Conclusions.** The registry holds enough posted SDs to describe their spread for common cardiovascular and metabolic outcomes. The accuracy of the amended extraction is unknown, so the distributions are provisional and should not be used to plan a trial.

## Introduction

To size a trial with a continuous outcome, the investigator has to state how much the outcome varies between participants. In a review of trials in six high-impact general medical journals, assumptions about the control group often differed greatly from the data later observed [1], and in an earlier study of four journals the observed SD exceeded the assumed SD for most endpoints [2]. A single small pilot study gives an imprecise SD [3-5], and using the SD or the average SD of earlier studies has been advised against in favour of higher percentiles when several estimates exist [6]. Meta-analysts also borrow SDs from other studies when a report omits them [7].

ClinicalTrials.gov has, since 2008, had a database of summary results, with tables of outcome measures and baseline characteristics [8]. These give SDs or standard errors for many trials. Using them needs rules that decide which number in a record is the SD of which outcome, at which time and for how many people.

We asked what the distribution across trials of the between-participant SD is for five continuous outcomes, by population, value type and follow-up, and whether an automated extraction from the registry is accurate enough to publish those distributions as a planning resource. This report gives the method, the first accuracy check and the provisional distributions. The second question is not yet answered.

## Methods

### Protocol
The protocol was written on 16 December 2026, and its SHA-256 hash recorded, before any SD was extracted or summarised. A probe of 100 records that printed only counts of measure types and unit strings had been run. The protocol has no external time stamp and is not registered. One amendment, dated 17 December 2026, was made after the development check and after a first table had been produced (supplement). The report follows STROBE where it applies to a study of records [9].

### Records
We used the ClinicalTrials.gov API, version 2 (https://clinicaltrials.gov/api/v2), with the filters study type interventional, allocation randomised and results posted, with no restriction by condition, date, phase or sponsor. The raw pages were saved with a SHA-256 hash for each file.

### Extraction
Outcomes were matched on the titles of primary and secondary outcome measures and baseline measures. Proportions, counts, responders, ratios and time-to-event measures were excluded. Population came from the registry's condition list: hypertension, diabetes, dyslipidaemia, coronary or cerebrovascular disease, heart failure, pulmonary hypertension, peripheral artery disease, chronic kidney disease and obesity. A trial could count in more than one. Value type was a value at a time point, a change from baseline, a percent change (LDL only) or a baseline value. Follow-up bands were up to 12, 13 to 26, 27 to 52 and over 52 weeks, or unclear. Blood pressure setting (ambulatory, home, central, other or unstated) came from the measure title.

A posted arm-level SD was the primary source. Standard errors of means were multiplied by the square root of n; standard errors of least squares means were converted the same way and kept separate, because they come from a model. Intervals, medians and geometric means were not used. Arms with fewer than 10 participants were dropped, units were converted to mmHg, mg/dL, percentage points of HbA1c and metres, and SDs outside pre-set plausible ranges were excluded. Each trial gave one value per group: from the first listed primary measure, otherwise the first secondary, using the last time row. Arms were pooled as the square root of the degrees-of-freedom-weighted mean variance.

For each group (outcome, population, value type, setting, follow-up, source and unit) with at least 10 trials we report the median, quartiles and 10th and 90th percentiles across trials, without weighting by trial size. Secondary comparisons were the ratio of median SDs for change and for value at a time point in groups otherwise alike, the same ratio for SDs derived from standard errors against posted SDs, and counts of exclusions.

### Accuracy checks
For the development check, 100 trial values were drawn at random (seed 1) and read against the saved records by an AI assistant (Claude, Anthropic), which had also worked on the rules. A row was correct only if outcome, value type, unit, SD and n were all correct. This check is not independent. The release check uses 100 other rows (seed 2), read by the study owner against the registry website after the rules are final. The protocol releases the table as a planning resource only if at least 95 are correct; otherwise it is to be reported as not reliable enough. The release check has not been done.

## Results

### Development check
Under the first rules 88 of 100 rows were correct (exact 95% interval 80.0% to 93.6%). This is below the level of 95 required at release. Among the 12 wrong rows, the number of participants was wrong in 6, the value type in 5, the outcome in 2 and the SD in 1; a row could have more than one fault. The causes were whole-study denominators used where the row title gave smaller numbers, values at a time point or at baseline classed as something else, a minimum or maximum reading taken as the outcome, and "before" and "after" groups pooled as separate arms. The rules were changed to address each. All 12 rows were then handled as intended. Because the rules were written to fix these rows, this is no measure of the accuracy of the amended rules.

The amendment changed the table from 89 to 93 rows, counting all three sources; 88 rows were in both. Among these the median absolute change in the median SD was 0.31%, the largest 15.2%, and 7 changed by more than 5%.

### Coverage
Of 48,786 studies, the amended rules found 21,406 result rows that matched one of the outcomes. Table 1 gives the exclusions.

**Table 1. Records, rows and exclusions under the amended rules.**

| Step | Number |
|---|---|
| Studies examined | 48,786 |
| Result rows matching an outcome | 21,406 |
| Rows excluded: measure or dispersion type not used | 4,735 |
| Rows excluded: unit not recognised | 574 |
| Rows excluded: listed participant numbers could not be matched to arms | 5 |
| Arms excluded: fewer than 10 participants | 9,174 |
| Arms excluded: SD outside the plausible range | 870 |
| Trial values (one per trial per group) | 6,059 |
| Trials with a value | 2,574 |
| Trials with a value but no listed population | 809 |
| Trial values in a listed population | 4,036 |
| Trials with a value in a listed population | 1,765 |
| Table rows with at least 10 trials, all sources | 93 |

### Provisional distributions
Sixty rows had at least 10 trials with a posted SD (Table 2; full table in supplement Table S1). No row for coronary or cerebrovascular disease, peripheral artery disease or chronic kidney disease reached that number. A further 25 rows rested on standard errors of least squares means and 8 on standard errors of means (Tables S2 and S3). Within a row, the ratio of the 90th to the 10th percentile of the SD had a median of 1.76 (range 1.20 to 4.75). Required sample size is proportional to the square of the SD, so a 1.76-fold difference in assumed SD is about a 3.1-fold difference in sample size for the same difference and power. This spread mixes real differences between trial populations and methods with sampling variation and any remaining extraction errors.

**Table 2. Provisional range of median SDs for change from baseline across rows with a posted SD. Not checked by a person; not for planning a trial.**

| Outcome | Rows of all value types | Change rows | Lowest median SD | Highest median SD | Populations in rows |
|---|---|---|---|---|---|
| Systolic blood pressure (mmHg) | 17 | 10 | 10.68 | 16.64 | Diabetes, hypertension, obesity |
| Diastolic blood pressure (mmHg) | 16 | 10 | 6.92 | 10.07 | Diabetes, hypertension, obesity |
| LDL cholesterol (mg/dL) | 10 | 4 | 23.20 | 32.66 | Diabetes, dyslipidaemia |
| HbA1c (percentage points) | 12 | 7 | 0.30 | 1.15 | Diabetes, obesity |
| Six-minute walk distance (m) | 5 | 2 | 57.57 | 65.68 | Heart failure, pulmonary hypertension |

The 10 LDL rows include three of percent change, with median SDs of 18.48 to 26.16 percentage points. The low end of the HbA1c range comes from trials listed under obesity, whose SDs were much smaller than those of trials listed under diabetes.

### Change against value, and posted against derived SDs
In 14 pairs of rows that differed only in value type, both with posted SDs, the median SD for change was lower than for the value at a time point in 13; the median ratio was 0.93 (range 0.71 to 1.08). By outcome the median ratio was 0.93 for systolic pressure (5 pairs), 0.94 for diastolic pressure (4), 0.84 for HbA1c (4) and 0.96 for LDL cholesterol (1); walk distance had no pair. The two rows of a pair can contain different trials, so this is not a within-trial comparison.

Median SDs derived from standard errors of means were close to posted SDs in the same group (median ratio 1.00, range 0.83 to 1.15, 8 groups). Those derived from least squares means had a median ratio of 0.96 (range 0.71 to 1.15, 25 groups).

## Discussion

A program can draw several thousand trial-level SDs for common cardiovascular and metabolic outcomes from posted registry results. The difficulty is in reading each record correctly. In the first check about one row in eight was wrong, and faults of this kind are hard to see in a summary table, because a wrong n or a value classed as a change can still give a plausible number. Reuse of registry results by rules alone should be checked row by row against the records before its output is relied on.

If the release check is passed, the distributions could serve as a starting point for the range of SDs to consider, alongside data from a population like the one planned, and could show how sensitive a sample size is to the choice. They would not replace such data. SDs for change from baseline tended to be smaller than those for the value at a time point, but the rows compared can contain different trials, and an analysis adjusted for baseline needs a different quantity again.

In the searches listed in the supplement we found no published table of SDs built from registry results. The searches were brief and not systematic, so we make no claim of novelty.

### Limitations
First, the accuracy of the amended rules has not been measured, and the only check so far was made by the AI assistant that worked on the rules. Second, the release check covers outcome, value type, unit, SD and n; it does not test population, follow-up or blood pressure setting, which decide the row a value falls in. In the development check some follow-up bands and one setting were wrong or uninformative. Third, records rejected by the rules were not checked, so missed outcomes are unmeasured. Fourth, population comes from the registry's condition list and may not describe the participants behind a given measure. Fifth, the plausible ranges set in advance remove extreme SDs and so may narrow the distributions. Sixth, errors in the posted data themselves pass through; a standard error posted as an SD would not be detected unless it fell outside the plausible range. Seventh, only trials that posted results are included, and their SDs describe those trial populations, not patients in general. Eighth, a trial can appear in several rows, and rows are not independent. Ninth, percentiles give each trial equal weight whatever its size, and many rows rest on few trials.

## Declarations

**Data and code availability.** Source: ClinicalTrials.gov, National Library of Medicine; records as posted on 16 December 2026. The code, protocol, amendment, sample files and result tables are not yet released [OWNER TO CONFIRM: repository, archive and DOI].

**Use of AI.** An AI assistant (Claude, Anthropic) worked on the extraction code and rules, made the development check, searched the literature and drafted this manuscript. [OWNER TO CONFIRM: model versions, and that the authors have reviewed the content and take responsibility for it]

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
