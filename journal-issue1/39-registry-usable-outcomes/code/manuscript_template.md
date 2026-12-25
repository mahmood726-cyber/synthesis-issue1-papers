# How often can a posted primary outcome on ClinicalTrials.gov be entered into a meta-analysis? A cross-sectional study of randomised trials with posted results

[[banner]]

Authors: [OWNER TO CONFIRM: names, affiliations, ORCID]

## Abstract

**Background.** Meta-analyses increasingly draw on results posted at ClinicalTrials.gov. A study of completed phase 3 or 4 superiority trials in 2015 examined whether posted results allowed statistical significance to be assessed. We asked how often records of all randomised trials with posted results give a between-group effect and its standard error.

**Methods.** Cross-sectional study of one registry snapshot (15 December 2026). The unit was the trial and its first listed primary outcome. An outcome was usable if the structured record gave a between-group analysis with an estimate and its precision, or results for two groups from which an effect and standard error follow without outside figures or assumed values. Code fixed before it was run sorted trials into three strata; two people [[judge_v]] a random sample of 35 per stratum. The primary outcome is the weighted share judged usable. With 35 trials per stratum, the 95% interval of the primary estimate can be as wide as plus or minus [[prec_max]] percentage points ([[prec_note]]). The protocol was published before the analysis.

**Results.** [[abstract_primary]] The snapshot held [[n]] trials, all with a primary outcome. By code, which is not the primary measure, [[pct_A]]% of trials had a usable posted analysis, a further [[pct_B]]% had usable arm results only, and [[pct_N]]% had neither.

**Limitations.** [[abstract_limitation]] Usable does not mean correct. A route B pair is any two groups of an outcome and may be two doses of one drug; a comparator was identified from arm labels and types in only [[pct_comp]]% of trials, by a strict rule, so this is a weak proxy for a control group. Shared-control multi-arm and cluster-randomised designs were not handled. Only the first primary outcome was examined.

**Conclusions.** [[abstract_conclusion]]

**Keywords:** ClinicalTrials.gov; meta-analysis; results reporting; data extraction; randomised trials

## Introduction

The ClinicalTrials.gov results database holds tabulated results, including outcome measures by group and, for many outcomes, statistical analyses [1,2]. Posted results can be more complete than journal reports [3], differ from them in places [4], and need care when used for research [5]. Reviewers can extract them into meta-analyses, and software has been built to do so [6]. Emulated safety meta-analyses using only registered trials with posted results have also been reported [7].

A meta-analysis needs, for each trial, an effect and its precision. A posted record may give these directly, give arm-level figures from which they follow, or give neither. Dechartres and colleagues examined the first primary outcome of 2,823 completed phase 3 or 4 randomised superiority trials with posted results in 2015 [8]. A treatment effect estimate or p-value was posted for 1,400, and for 929 of the other 1,423 they could calculate a p-value from results per arm. By our addition, 2,329 of 2,823 (82.5%) had a posted or computable comparison (our protocol gives this figure as 82%). A posted p-value alone does not give a standard error, and earlier-phase and non-superiority trials were not included. In our searches of PubMed, Europe PMC, OpenAlex and arXiv we found no registry-wide study of whether posted results give an effect and its standard error; the searches were limited.

We estimated, for randomised trials with posted results, the share in which the structured record gives a between-group effect and its standard error for the first listed primary outcome, and described how this differs by the kind of record.

## Methods

### Protocol and order of work
The protocol was fixed on 16 December 2026 and published with its SHA-256 hash (tag v1.0 of `github.com/mahmood726-cyber/synthesis-registry-usable-outcomes-protocol`, 19:34:44 UTC). It is not entered in a study registry. Code was written and tested on hand-written records; the snapshot was then parsed without applying any rule; the SHA-256 of each code file was recorded at [[frozen_time]]; and the rules were run once and the sample drawn. Interpretations of points the protocol left open were written down before the rules were run (supplement). Only the protocol has an external timestamp; the code hashes and the time they were recorded come from the analyst's computer.

### Relation to a companion study
A companion study by the same group, on whether values within one record agree with each other, uses the same snapshot and cohort and is not yet published. Before this protocol was written we knew from it that 32.7% of primary outcomes had any posted statistical analysis, how many trials had at least one, and how many analyses were classed as differences or ratios. These limit one of the two routes studied here. No usability rule of this study had been run.

### Data
ClinicalTrials.gov API, version 2.0.5 (https://clinicaltrials.gov/api/v2): interventional, randomised studies with results posted, current record versions, data time stamp 2026-12-15T10:00:05, downloaded on 16 December 2026 for the companion study. All [[raw_files]] stored files matched their recorded SHA-256 before use. There was no new download. The unit was the trial. The outcome examined was the first outcome measure of type primary in the results section. Records with no primary outcome measure there were excluded and counted; outcomes not yet posted or with a single group remained in the denominator.

### Definition of usable
An outcome was usable if at least one pair of groups had route A or route B.

Route A is a posted analysis comparing exactly two groups, stating a type that is a difference or a ratio, with a readable estimate and either a two-sided confidence interval of stated level with both limits or, for a difference, a standard error. A p-value alone did not count.

Route B is arm results, in two groups, of: a number or percentage of participants with an event and the number analysed; or a mean or least-squares mean with a standard deviation, standard error or 80%, 90%, 95%, 97.5% or 99% confidence interval, and the number analysed; or a geometric or log mean with a geometric coefficient of variation or one of those measures, and the number analysed. Route B did not apply to crossover trials or where the units analysed were not participants. Medians with ranges or quartiles, values without dispersion, and time-to-event or rate outcomes without a route A analysis were not usable, nor was anything needing free text, a publication, a plot, or an assumed standard deviation, correlation or distribution.

The exact field rules used by the code are in the protocol, sections 3 and 4. The code requires both groups of a route B pair to have values in the same row.

### Strata, sample and human check
Code assigned each trial to stratum A (route A, with or without route B), B (route B only) or N (neither). The code is not the measure of the primary outcome: 35 trials per stratum were drawn with a fixed random seed for judgement by two people who have extracted data for meta-analyses, did not write the code and [[use_v]] no AI assistance. [[sample_sentence]] [[shared_sentence]] The checkers [[see_v]] the design model, arm labels and types, and the outcome as posted, not the code's stratum. They [[answer_v]] whether the outcome is usable (yes, no, cannot decide), by which route, and whether the control group is clear. An AI assistant prepared the sheets and gives no verdict. After the sample was drawn and before any verdict, the checkers' instructions were made more explicit about rows, zero spreads, pooled columns, percentages and analysis types (supplement). On percentages they [[let_v]] the outcome title as well as the unit show what a number is, which is wider than the code.

### Analysis
The estimate is the sum over strata of the stratum's population share multiplied by the share of judged trials found usable, with "cannot decide" counted as not usable. The 95% interval is the estimate plus or minus 1.96 times the square root of the sum of W²q(1 − q)/n, where W is the stratum share, n the number judged and q = (x + 1)/(n + 2) for x usable. The estimate is labelled provisional if any stratum has fewer than 25 judged trials. The code's accuracy is given per stratum with exact intervals [9]; if its weighted sensitivity or predictive value is below 0.90, code-based breakdowns [[unreliable_v]] labelled unreliable. Fixed in advance: an interval including 82% means the registry-wide picture does not differ detectably from the 2015 figure, which is the null result; an upper limit below 50% means records alone give the values for only a minority of trials. The two figures measure different things: the 2015 figure is a posted or computable comparison, mostly a p-value, in completed phase 3 or 4 superiority trials, and ours is an effect with its standard error in all randomised trials. Neither closeness nor distance between them can be read as similarity or difference in the registry, or as change over time.

Code-based secondary results are descriptive, without tests: share by route, measure type, phase, lead sponsor class, year results were first posted and design model; share with the comparator identified from arm types; share of trials with any usable primary outcome; share of all primary outcomes usable; and pre-specified changes to the rules. Reporting follows STROBE where it applies to a study of records [10].

## Results

### Primary outcome
[[results_primary]]

### Code classification (secondary; [[code_status]])
The snapshot held [[n]] randomised trials with posted results. All had a primary outcome measure in the results section, so none was excluded. By code, [[n_A]] ([[pct_A]]%) fell in stratum A, [[n_B]] ([[pct_B]]%) in stratum B and [[n_N]] ([[pct_N]]%) in stratum N (Figure 1). Together, [[n_usable]] ([[pct_usable]]%) had a first primary outcome the code classed as usable. Route A applied to [[n_A]] trials, of which [[n_both]] also had route B.

![Figure 1. Trials by the route the code found for the first primary outcome. Code classification, [[code_status]].](figures/figure1.png "[[alt1]]")

Figure 1. Trials by the route the code found for the first primary outcome (n = [[n]]). Code classification, [[code_status]].

The share classed as usable differed by measure type (Table 1, Figure 2). It was [[pct_m_COUNT]]% for counts of participants, [[pct_m_MEAN]]% for means and [[pct_m_LS]]% for least-squares means, and [[pct_m_MEDIAN]]% for medians, which the rules accept only through a posted analysis. None of the [[n_m_NONE]] outcomes with no measure type was usable.

**Table 1. Code classification of the first primary outcome by measure type, trials (%).**

[[table_measure]]

![Figure 2. Share of trials classed as usable by code, by measure type and route.](figures/figure2.png "[[alt2]]")

Figure 2. Share of trials classed as usable by code, by measure type of the first primary outcome. Measure types with fewer than 100 trials are in Table 1 only.

The comparator could be identified from arm labels and types for [[n_comp]] trials: [[pct_comp]]% of all trials and [[pct_comp_u]]% of those classed as usable. This rule needs both group titles to match arm labels exactly after punctuation is removed, so it is likely to miss comparators that a reader would recognise. At least one primary outcome was usable in [[n_any]] trials ([[pct_any]]%). Of all [[n_outcomes]] primary outcomes, [[n_outcomes_u]] ([[pct_outcomes_u]]%) were classed as usable.

Table 2 gives the shares by trial characteristics. These are unadjusted and confounded with one another, not least with measure type and design.

**Table 2. Trials classed as usable by code, by trial characteristics.**

[[table_chars]]

### Changes to the rules
The share classed as usable depended on the rules (Table 3, Figure 3). The largest fall came from allowing only outcomes with one row ([[pct_s_one_row]]%), and the largest rise from allowing medians with quartiles or range ([[pct_s_medians_allowed]]%).

**Table 3. Pre-specified changes to the code rules.**

[[table_sens]]

Note to Table 3. "Estimate with exact p-value allowed": route A also accepts a posted analysis that gives an estimate and an exact p-value (a plain or "=" value strictly between 0 and 1, and for a ratio an estimate above 0) without a confidence interval or standard error; a standard error is then implied, not posted. "Unknown analysis types allowed": route A also accepts an analysis whose stated type names neither a difference nor a ratio, if it has a two-sided confidence interval or a standard error. Both rows only add trials to the usable group and use the same other rules as the main analysis.

![Figure 3. Share of trials classed as usable under each pre-specified change to the rules.](figures/figure3.png "[[alt3]]")

Figure 3. Share of trials classed as usable under the main rules and under each pre-specified change. The last two rows change the set of trials.

The restriction to phase 3 and 4 trials includes trials registered as phase 2/3: [[n_p3]] in phase 3, [[n_p4]] in phase 4 and [[n_p23]] in phase 2/3, [[n_p34]] in all. It is only a rough counterpart of the 2015 study: its selection (completed superiority trials) cannot be reproduced, and it counted p-values, not standard errors.

## Discussion

[[discussion_primary]]

[[discussion_code]] First, much of what could be entered into a meta-analysis would come from arm results, not from posted analyses: [[pct_B]]% of trials had usable arm results only, with no usable posted analysis. Extraction from the registry that relies on posted analyses alone would therefore miss most usable trials, if the classification holds. Second, design and form of summary matter: crossover trials, medians and outcomes without a posted measure type are often classed as unusable.

A low or high share here is not evidence about compliance. Posting a statistical analysis is often optional, and medians are legitimate summaries of skewed data. The first primary outcome was marked as not yet posted in [[n_not_posted]] of [[n]] trials ([[n_no_status]] records gave no reporting status).

### Limitations
**Design of the check.** [[limitation_check]] Usable is not correct: we did not check whether values agree with each other or with publications. The human check uses two people, a small shared set and 35 trials per stratum, and the checkers see the sheet, not the whole record. With 35 trials per stratum and two checkers the primary interval will be wide; if the code does not reach the pre-set 0.90 mark, what remains is a methods note on the rules, not a registry-wide estimate. The checkers' instructions let them read a percentage from the outcome title as well as the unit, which is wider than the code (DEVIATIONS E4); this can only lower agreement in the stratum of numbers that are percentages, so a shortfall there may come from instruction wording and not from a rule error.

**Definition of usable.** Only the first listed primary outcome was judged in the main analysis, and a reviewer may want another. A row or category that is arithmetically usable may not be the one a review needs, and usability does not mean that groups or direction can be matched to a review's comparison. The code finds the word ratio inside other words, such as concentration, and so treats some differences as ratios; matching whole words only would change the stratum of [[n_substring]] of [[n]] trials (checked after the run). Least-squares means with standard errors give only an approximate standard error of a difference.

**Route B and trial designs.** Pairs were formed from any two groups not titled as total or pooled, including two doses of one drug, so a usable pair need not include a control. Route B also ignores two features of design: in multi-arm trials with a shared control, pairs sharing a group are not independent, and a pooled analysis that treats each pair as a separate trial would double-count the shared group; and in cluster-randomised trials the unit analysed is not the participant, which route B excludes only when the record says so, and a design effect is not applied. Neither was examined, so the shares for such trials describe only whether numbers are present.

**Scope and novelty.** Only randomised trials with posted results were studied, which says nothing about trials without results. The snapshot and some figures on posted analyses were already known from the companion study. The novelty search used four sources and did not include Google Scholar, and the 2015 study had covered much of the question for late-phase trials.

**AI-written code.** The rules were designed and coded with AI assistance and no independent person has reviewed the code.

## Declarations

**Data and code availability.** Source: ClinicalTrials.gov, National Library of Medicine, data processed at 15 December 2026 (data time stamp) and downloaded on 16 December 2026. Record content was not modified; values were parsed and classified as described here, and no proprietary right is claimed over it. The protocol is public. Code, aggregate results and the raw snapshot are not yet released [OWNER TO CONFIRM: repository, archive and DOI]. Lists of trials by classification and the check sheets are not released with this draft. The registry does not serve past snapshots through this interface, so exact reproduction needs the archived raw files. No trial or sponsor is named.

**Ethics.** The study used public registry records with no participant-level data. [OWNER TO CONFIRM: ethics statement]

**Use of AI.** An AI assistant (Claude, Anthropic; code and drafting by Claude Sonnet 5.5) helped design the study, wrote the code, ran the analysis, prepared the check sheets and drafted this manuscript. No AI gives a verdict in the human check. [OWNER TO CONFIRM: authors have reviewed and take responsibility]

**Funding.** [OWNER TO CONFIRM]

**Competing interests.** [OWNER TO CONFIRM.] If submitted to the journal of which the owner is editor: the owner is the journal's editor, has no role in editorial decisions on this manuscript, and an independent editor must handle it.

## References

1. Zarin DA, Tse T, Williams RJ, Califf RM, Ide NC. The ClinicalTrials.gov results database: update and key issues. N Engl J Med. 2011;364:852-860. PMID: 21366476. doi:10.1056/NEJMsa1012065
2. Zarin DA, Fain KM, Dobbins HD, Tse T, Williams RJ. 10-year update on study results submitted to ClinicalTrials.gov. N Engl J Med. 2019;381:1966-1974. doi:10.1056/NEJMsr1907644
3. Riveros C, Dechartres A, Perrodeau E, Haneef R, Boutron I, Ravaud P. Timing and completeness of trial results posted at ClinicalTrials.gov and published in journals. PLoS Med. 2013;10:e1001566. PMID: 24311990. doi:10.1371/journal.pmed.1001566
4. Hartung DM, Zarin DA, Guise JM, McDonagh M, Paynter R, Helfand M. Reporting discrepancies between the ClinicalTrials.gov results database and peer-reviewed publications. Ann Intern Med. 2014;160:477-483. PMID: 24687070. doi:10.7326/M13-0480
5. Tse T, Fain KM, Zarin DA. How to avoid common problems when using ClinicalTrials.gov in research: 10 issues to consider. BMJ. 2018;361:k1452. doi:10.1136/bmj.k1452
6. Pradhan R, Hoaglin DC, Cornell M, Liu W, Wang V, Yu H. Automatic extraction of quantitative data from ClinicalTrials.gov to conduct meta-analyses. J Clin Epidemiol. 2019;105:92-100. PMID: 30257185. doi:10.1016/j.jclinepi.2018.08.023
7. Yu T, Yang X, Clark J, Lin L, Furuya-Kanamori L, Xu C. Accelerating evidence synthesis for safety assessment through ClinicalTrials.gov platform: a feasibility study. BMC Med Res Methodol. 2024;24:165. PMID: 39080524. doi:10.1186/s12874-024-02225-2
8. Dechartres A, Bond EG, Scheer J, Riveros C, Atal I, Ravaud P. Reporting of statistically significant results at ClinicalTrials.gov for completed superiority randomized controlled trials. BMC Med. 2016;14:192. PMID: 27899150. doi:10.1186/s12916-016-0740-1
9. Clopper CJ, Pearson ES. The use of confidence or fiducial limits illustrated in the case of the binomial. Biometrika. 1934;26:404-413. doi:10.1093/biomet/26.4.404
10. von Elm E, Altman DG, Egger M, Pocock SJ, Gøtzsche PC, Vandenbroucke JP. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. Lancet. 2007;370:1453-1457. doi:10.1016/S0140-6736(07)61602-X
