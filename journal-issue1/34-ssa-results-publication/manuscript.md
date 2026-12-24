# Results submission to ClinicalTrials.gov within 36 months for clinical trials with sites in sub-Saharan Africa, by lead sponsor type: a registry-based cohort study

**Article type:** Original research (meta-research).

**Authors:** [OWNER TO CONFIRM: names, affiliations, ORCID]

## Abstract

**Background.** The World Health Organization asks for trial results in a registry within 12 months. We measured how often trials with sub-Saharan African sites submitted results to ClinicalTrials.gov, by lead sponsor type.

**Methods.** Cohort of completed or terminated interventional trials with a sub-Saharan site, started 2008 to 2021, primary completion 2008 to 2022. Primary outcome: results submitted within 36 months of primary completion, publicly posted by the snapshot date. Primary contrast: industry minus academic and other non-industry sponsors, standardised for having a United States site.

**Results.** Of 3530 trials, 1350 (38.2%) met the primary outcome: industry 70.2%, US federal 55.9%, other government 4.2%, academic and other 16.4%. By public posting date, it was 35.3% at 36 months and 4.5% at 12 months. The primary difference was 34.2 points (95% CI 23.7 to 43.0). For trials run only in sub-Saharan Africa, the pre-specified, unadjusted difference was 16.7 points (3.0 to 28.5). Post hoc, this difference depended on the kind of trial: among trials with a drug-development phase it was 17.4 points (0.6 to 30.7), and among trials without a phase (phase "not applicable") -5.2 points (-14.4 to 5.8); the first exceeded the second by 22.6 points (2.9 to 39.6), and this partly rests on one industry sponsor.

**Conclusions.** Most trials with sub-Saharan sites led by academic and other non-industry sponsors did not submit results within 36 months. Across the whole cohort, industry-led trials did so more often in the primary analysis, but the size of the difference depended strongly on how the comparison was made. For region-only trials, neither a general difference nor its absence is established: industry may have submitted more often among trials with a drug-development phase, resting partly on one sponsor; no difference was shown among the others (post hoc). Among FDA-regulated trials the standardised difference was 10.6 (-9.0 to 31.8) points, an interval that includes no difference. The academic group mixes African and non-African institutions. Legal duty to post and causation were not assessed.

**Keywords:** Clinical Trials as Topic; Registries; Africa South of the Sahara; Information Dissemination; Research Support as Topic

## Background

The World Health Organization asks that the results of interventional trials be posted in a registry within 12 months of completion, and published in a journal within 24 months [1]. In the United States, the Food and Drug Administration Amendments Act and its Final Rule require results of certain trials to be posted on ClinicalTrials.gov, generally within 12 months [2]. Many trials covered, or likely covered, by that law did not report on time [3,4]. Posting and publication by type of funder or institution have been studied in other settings [5,6,7,8].

For sub-Saharan Africa, a study of 3026 randomised trials in ClinicalTrials.gov and the Pan African Clinical Trials Registry found journal publications for 65.5%, with a higher share for industry-funded trials [9]. An earlier review of registrations from 2010 to July 2020 reported that 16.5% of completed ClinicalTrials.gov trials had results, and tabulated this by sponsor categories taken from free text, without a fixed follow-up time [10]. A study of 200 maternal health and tuberculosis trials registered on ClinicalTrials.gov, two-thirds of them from low- and middle-income countries, found summary results on that registry for 15% [11]. A study of malaria trials registered worldwide reported that 81.6% did not meet the 12-month standard for posting summary results [12].

We asked how many completed or terminated interventional trials with a sub-Saharan site had results submitted to ClinicalTrials.gov within 36 months of primary completion, and whether this differed by lead sponsor type.

## Methods

### Design and protocol

This is a retrospective cohort study of registry records. The protocol and its SHA-256 hash were published on 16 December 2026 at 11:15:15 UTC (https://github.com/mahmood726-cyber/synthesis-ssa-results-protocol, tag v1.0, commit 0f2d0c2). The registry records used for outcomes were downloaded after that, at 11:19:19 UTC. Only eligibility counts had been requested before. The authors had already read publication and posting proportions from earlier studies, so they were not blind to the likely direction. Analyses added after the results were seen are labelled post hoc. Departures and later clarifications are listed in the supplement, by when each was written. Reporting follows the STROBE statement [13].

### Data source and eligibility

We used the ClinicalTrials.gov API, version 2.0.5, snapshot 2026-12-15T10:00:05. Eligible trials were interventional; completed or terminated; started from 2008-01-01 to 2021-12-31; with an actual primary completion date from 2008-01-01 to 2022-12-31; and with at least one location in one of 48 sub-Saharan sovereign states (United Nations M49 definition). Trials with actual enrolment of zero were excluded. All eligible trials were included; there was no sample-size calculation. All 36-month windows closed by the end of 2025.

### Variables

Lead sponsor class in the registry was grouped as industry; US federal (NIH and other federal); other government; and academic and other non-industry (other, network, individual and unknown). The registry class does not separate African from foreign academic sponsors. A US site was any location in the United States. It is a proxy for a possible US reporting duty, not a determination of it. Phase "not applicable" is the registry's entry for trials without a drug-development phase, such as many trials of behaviour, procedures or devices.

### Outcomes

Time zero was the actual primary completion date; a month-only date was taken as the last day of the month. The primary outcome was results first submitted within 36 calendar months and publicly posted at the snapshot. The protocol did not record why 36 months was chosen. It is a lenient limit, three times the 12 months that WHO and the US rule ask for [1,2], and every trial could be followed for that long. Secondary outcomes were the same within 12 months, and time to first results submission, censored at the snapshot date. The protocol also set two publication outcomes, based on results articles in PubMed. They are not reported in this article, because the human check of the automated record linkage that they require is not complete. Automated, unchecked values for them had been computed and seen before they were left out. They will be reported separately [OWNER TO CONFIRM: where].

### Analysis

Proportions are given with Wilson 95% intervals [14]. The one primary contrast was the difference in the primary outcome between industry and academic and other sponsors, standardised to the pooled distribution of US site (yes or no) in those two groups. Its 95% interval came from 10000 bootstrap samples of lead sponsors (seed 20261216). The only characteristic it adjusts for is a US site. A standardised difference is an average of the differences within strata, and it depends on the mix of trials that the average is taken over (the target population). Unless stated otherwise, every standardised figure in this article and its supplement uses the industry and the academic and other trials together (pooled), in the set of trials being compared. A secondary model was a modified Poisson regression [15] with sponsor-clustered standard errors and covariates for sponsor group, US site, phase, log enrolment, completion year, more than one country (any country) and terminated status; trials with a missing covariate were left out of the model only. Time to submission used the Kaplan-Meier method [16]; every trial without a publicly posted submission was followed to the snapshot.

The protocol fixed four subgroup analyses: US site or not; primary completion before, or from, 2017-01-18, the date the US Final Rule took effect [2]; the registry's FDA-regulation flag; and sites only in sub-Saharan Africa or also elsewhere. It planned no interaction tests. It fixed six sensitivity analyses: randomised trials only; completed trials only; counting submissions recorded as made but not yet posted; adding Sudan; excluding trials run only in South Africa; and using the date results were first posted instead of submitted.

The Poisson regression uses 3529 of the 3530 trials, because enrolment, which enters the model as a log term, is missing for 1 trial (Table 2 note; supplement S5).

Possible sources of bias, and how they were handled, were: selection by trial status (excluded statuses examined post hoc); confounding by the kind of trial (standardisation, regression and the post hoc adjustments below); dependence between trials of one sponsor (sponsor bootstrap and clustered errors); and errors in sponsor-entered fields, which we could not check.

### Post hoc analyses

After the results were seen, we added: intervals for percentages that resample lead sponsors, because trials of one sponsor are not independent (10000 samples); the primary contrast without the five industry lead sponsors with the most trials; the contrast standardised also for any site outside sub-Saharan Africa and for phase, and within trials with and without phase "not applicable", with the same bootstrap (strata containing only one of the two groups were left out); and a count and sensitivity analysis of trials with other statuses, taken from a second registry snapshot (2026-12-16T10:00:05). We also added: a separate analysis of trials with sites only in sub-Saharan Africa (standardised for phase, for phase "not applicable", for completion year and for combinations of these, and the Poisson model restricted to them); completion year as a further variable in the whole-cohort standardisation; a second Poisson model with a term for any site outside sub-Saharan Africa; percentages in which each lead sponsor counts once; and 12-month figures by date of public posting. Finally, we added every standardisation in Table 3 repeated with the mix of the industry trials alone and of the academic and other trials alone; for trials run only in the region, the difference within trials with and without a drug-development phase, and without the largest industry sponsors. We also estimated, for those trials, how much the difference in one kind of trial exceeded that in the other (an interaction on the percentage-point scale), with and without the industry sponsor that led most of them, resampling lead sponsors across both kinds of trial.

## Results

### Trials

The country searches returned 3537 trials with a sub-Saharan site; 7 were excluded because the primary completion date was not actual, leaving 3530 (Figure 1, Table 1). Industry led 1378, academic and other non-industry sponsors 1922, other government 119 and US federal bodies 111. A US site was present for 71.1% of industry trials and 4.4% of academic and other trials, and phase was "not applicable" for 3.6% and 62.4%. Median time from primary completion to the snapshot was 119 months (shortest 47). Enrolment was missing for 1 trial and the FDA-regulation flag was not recorded for 2072; 1572 completion dates gave the month only.

![Flow diagram: records returned, records excluded with reasons, eligible trials and the four lead sponsor groups with their numbers.](figures/figure1.png)

**Figure 1. Flow of registry records into the cohort and the four lead sponsor groups.**

**Table 1. Characteristics of eligible trials by lead sponsor group.**

| Characteristic | Industry | US federal | Other government | Academic and other | All trials |
|---|---|---|---|---|---|
| Trials, n | 1378 | 111 | 119 | 1922 | 3530 |
| Lead sponsors, n | 265 | 10 | 37 | 485 | 796 |
| Any US site, n (%) | 980 (71.1) | 40 (36.0) | 0 (0.0) | 85 (4.4) | 1105 (31.3) |
| Any site outside sub-Saharan Africa, n (%) | 1211 (87.9) | 48 (43.2) | 12 (10.1) | 207 (10.8) | 1478 (41.9) |
| More than one sub-Saharan country, n (%) | 60 (4.4) | 34 (30.6) | 25 (21.0) | 168 (8.7) | 287 (8.1) |
| Randomised, n (%) | 1135 (82.4) | 90 (81.1) | 84 (70.6) | 1554 (80.9) | 2863 (81.1) |
| Terminated, n (%) | 190 (13.8) | 4 (3.6) | 2 (1.7) | 62 (3.2) | 258 (7.3) |
| Completion from 2017-01-18, n (%) | 553 (40.1) | 67 (60.4) | 67 (56.3) | 1083 (56.3) | 1770 (50.1) |
| Median completion year | 2015 | 2018 | 2017 | 2017 | 2017 |
| Enrolment, median (quartiles) | 458 (164 to 921) | 232 (70 to 710) | 255 (74 to 1084) | 341 (106 to 1251) | 390 (120 to 1072) |
| FDA-regulated: yes, n (%) | 382 (27.7) | 43 (38.7) | 0 (0.0) | 66 (3.4) | 491 (13.9) |
| FDA-regulated: no, n (%) | 99 (7.2) | 9 (8.1) | 56 (47.1) | 803 (41.8) | 967 (27.4) |
| FDA-regulated: not recorded, n (%) | 897 (65.1) | 59 (53.2) | 63 (52.9) | 1053 (54.8) | 2072 (58.7) |

### Results submission

Results were submitted within 36 months for 1350 of 3530 trials, 38.2% (36.7 to 39.9) (Table 2, Figure 2; sponsor-bootstrap interval, post hoc, 31.9 to 44.4), and within 12 months for 20.4% (19.1 to 21.8). At any time up to the snapshot, 1568 (44.4%) had results posted; for 218 of these, submission came after 36 months. Public posting follows submission. Counted by the date results were first posted (post hoc for 12 months), 35.3% of trials had public results within 36 months and 4.5% within 12 months: 66.9% and 8.8% for industry, and 13.7% and 1.8% for academic and other sponsors (supplement, S7).

**Table 2. Outcomes by lead sponsor group: number; percentage (95% CI). Wilson intervals (pre-specified) treat trials as independent and are too narrow; the sponsor-bootstrap intervals allow for clustering. No interval is given for US federal sponsors. The counts are for all 3530 trials; the regression in the text uses 3529 because enrolment is missing for 1 trial.**

| Outcome, % (95% CI) | Industry | US federal | Other government | Academic and other | All trials |
|---|---|---|---|---|---|
| Trials, n | 1378 | 111 | 119 | 1922 | 3530 |
| Lead sponsors, n | 265 | 10 | 37 | 485 | 796 |
| Submitted within 36 months (primary) | 968; 70.2% (67.8 to 72.6) | 62; 55.9% | 5; 4.2% (1.8 to 9.5) | 315; 16.4% (14.8 to 18.1) | 1350; 38.2% (36.7 to 39.9) |
| The same, sponsor-bootstrap 95% CI (post hoc) | 64.2 to 75.1 | not informative | 0.8 to 9.6 | 12.6 to 20.3 | 31.9 to 44.4 |
| Submitted within 12 months | 575; 41.7% (39.2 to 44.4) | 29; 26.1% | 0; 0.0% (0.0 to 3.1) | 117; 6.1% (5.1 to 7.2) | 721; 20.4% (19.1 to 21.8) |
| The same, sponsor-bootstrap 95% CI (post hoc) | 34.4 to 47.4 | not informative | not estimable (no events) | 4.2 to 8.1 | 15.5 to 25.4 |

![Dot plot for four lead sponsor groups, with error bars for all but US federal: industry highest, then US federal, academic and other, and other government lowest, at both 36 and 12 months. Values are in Table 2.](figures/figure2.png)

**Figure 2. Percentage of trials with results submitted within 12 and 36 months of primary completion, by lead sponsor group, with 95% sponsor-bootstrap intervals (post hoc; none for US federal sponsors).**

### Primary contrast

The difference between industry and academic and other sponsors, standardised for US site, was 34.2 percentage points (95% CI 23.7 to 43.0; 750 lead sponsors). The crude difference was 53.9 points, and the crude ratio of the two proportions 4.3. With a US site, the proportions were 779/980, 79.5% for industry and 35/85, 41.2% for academic and other sponsors (difference 38.3 points). Without one, they were 189/398, 47.5% and 280/1837, 15.2% (difference 32.2 points).

Large sponsors affect these levels. When each lead sponsor counts once (post hoc), the average percentage of a sponsor's trials with results was 50.9% for industry and 10.6% for academic and other sponsors, against 70.2% and 16.4% when each trial counts once.

In the adjusted model (3529 trials; supplement), the risk ratio for results submission, compared with academic and other sponsors, was 2.02 (95% CI 1.45 to 2.82) for industry and 0.23 (95% CI 0.08 to 0.63) for other government sponsors. The US federal estimates are not informative: that group has 10 lead sponsors, and two of them held 103 of its 111 trials (59 of 82 and 3 of 21 submitted). The risk ratio for having a US site was 1.36 (95% CI 1.15 to 1.61). This model has no term for sites outside sub-Saharan Africa, a main difference between the groups; adding one (post hoc) gave a risk ratio for industry of 1.98 (95% CI 1.40 to 2.80).

### How the difference depends on the trials compared (post hoc)

The two groups ran different kinds of trials at different times (median completion year 2015 for industry and 2017 for academic and other sponsors), and the difference between them was not the same in all kinds of trial. A standardised difference therefore depends both on what is allowed for and on the target population (Table 3). The primary figure changed little with the target: 36.6 points with the mix of industry trials and 32.5 with that of academic and other trials.

With other characteristics added, the whole-cohort difference ranged from 13.4 to 38.4 points with the pooled mix, from 22.8 to 39.9 with the industry mix and from 5.0 to 37.3 with the academic mix. With the academic mix, 3 of these 8 adjusted intervals included no difference. In general, phase and sites outside the region made the difference smaller and completion year made it larger.

Two cautions apply to the rows that include completion year. The strata that hold both groups change from one bootstrap sample to another, so their percentile intervals, several of them lopsided, are probably biased. The row with both phase levels and year keeps only 697 of the 1378 industry trials.

**Table 3. Industry minus academic and other: percentage-point difference (95% CI) in results submission within 36 months, by adjustment and target population. The primary analysis is the first row, pooled column. The first row for sites only in sub-Saharan Africa is the pre-specified subgroup. Everything else is post hoc. Trial numbers are those in strata holding both groups. A dash means there is nothing to weight. This table shows 7 of the 20 rows; the full table is in supplement S9a.**

| Standardised for, or restricted to | Industry trials | Academic and other trials | Pooled mix | Industry mix | Academic and other mix |
|---|---|---|---|---|---|
| US site (pre-specified, primary) | 1378 | 1922 | 34.2 (23.7 to 43.0) | 36.6 (25.8 to 47.0) | 32.5 (20.9 to 42.0) |
| US site, outside sub-Saharan Africa and phase (all levels) | 1370 | 1922 | 14.8 (3.6 to 25.4) | 28.6 (6.8 to 47.6) | 5.0 (-3.2 to 13.4) |
| Sites only in sub-Saharan Africa: not adjusted (crude) | 167 | 1715 | 16.7 (3.0 to 28.5) | - | - |
| Sites only in sub-Saharan Africa: phase (all levels) | 167 | 1715 | 2.2 (-6.6 to 11.1) | 13.1 (-1.2 to 25.2) | 1.1 (-7.5 to 10.3) |
| Sites only in sub-Saharan Africa: only trials with a drug-development phase, not adjusted | 141 | 628 | 17.4 (0.6 to 30.7) | - | - |
| Sites only in sub-Saharan Africa: only trials with phase not applicable, not adjusted | 26 | 1087 | -5.2 (-14.4 to 5.8) | - | - |
| Sites only in sub-Saharan Africa: only trials with a drug-development phase, standardised for phase level | 141 | 628 | 12.9 (-1.3 to 27.2) | 16.5 (-0.4 to 30.1) | 12.1 (-2.1 to 27.3) |

The five industry lead sponsors with the most trials led 414 of the 1378 industry trials. Leaving out one of them at a time gave standardised differences from 31.6 to 35.3 points; leaving out all five gave 26.7 (17.9 to 34.5) points (post hoc).

### Trials with sites only in sub-Saharan Africa

Of the 2052 trials with sites only in sub-Saharan Africa, 167 were led by industry and 1715 by academic and other sponsors. None can have a US site, so the pre-specified standardisation changes nothing and the difference of 16.7 (3.0 to 28.5) points is the crude one (31.7% against 15.0% submitted). All that follows is post hoc.

The difference was not the same in the two kinds of trial. Among trials with a drug-development phase, results were submitted for 51 of 141 (36.2%) industry trials and 118 of 628 (18.8%) academic and other trials, a difference of 17.4 (95% CI 0.6 to 30.7) points; standardised for the phase level it was 12.9 (95% CI -1.3 to 27.2) points. Among trials with phase "not applicable", the figures were 2 of 26 (7.7%) and 140 of 1087 (12.9%), a difference of -5.2 (95% CI -14.4 to 5.8) points. The first interval reaches nearly zero and the second rests on 26 industry trials.

Most industry trials here have a drug-development phase and most academic and other trials do not. A single figure for all region-only trials therefore depends heavily on the target population. Standardised for phase, it was 2.2 (95% CI -6.6 to 11.1) with the pooled mix, 13.1 (95% CI -1.2 to 25.2) with the industry mix and 1.1 (95% CI -7.5 to 10.3) with the academic and other mix. The pooled mix in this subgroup is 91% academic and other trials.

A few sponsors also matter. One industry sponsor led 30 of the 167 industry trials and 16 of their 53 submissions. Without it the crude difference was 12.0 (95% CI 0.4 to 24.7) points, and without the five largest industry sponsors (61 trials) 13.3 (95% CI 1.8 to 24.8) points. When each sponsor counts once, the average percentage with results submitted was 23.5% for industry and 9.5% for academic and other sponsors. In the Poisson model restricted to these trials (2051 trials), the risk ratio for industry was 1.60 (95% CI 0.99 to 2.58).

Among region-only trials with a drug-development phase, leaving out that largest industry sponsor changed the difference from 17.4 (95% CI 0.6 to 30.7) to 11.9 (95% CI -2.1 to 26.8) points.

The difference among trials with a drug-development phase exceeded that among trials with phase "not applicable" by 22.6 points (95% CI 2.9 to 39.6; post hoc). Without the largest industry sponsor the excess was 16.1 points (-1.1 to 34.1), an interval that includes zero. That the difference depends on the kind of trial therefore rests partly on one sponsor.

### Time to submission

The cumulative percentage with results submitted by 36 months was 70.2% for industry and 16.4% for academic and other sponsors, and by 60 months 76.9% and 18.6% (Figure 3). These values differ slightly from Table 2 because the curves use months of average length and Table 2 uses calendar months.

![Four rising step curves. Industry and US federal rise steeply at 12 months; academic and other and other government stay far lower. Numbers still at risk are listed below the axis.](figures/figure3.png)

**Figure 3. Cumulative percentage of trials with results submitted to ClinicalTrials.gov, by months from primary completion and lead sponsor group (Kaplan-Meier). Below: number still at risk, that is, trials with no submission by that month and still followed then. Shorter follow-up also removes trials, so at later months this is fewer than all trials without a submission. The vertical line marks 36 months.**

### Subgroups and sensitivity analyses

For trials completed before 2017-01-18 the standardised difference was 31.1 (19.7 to 41.6) points, and from that date 41.0 (27.2 to 52.6) points (Table 4). For trials also run elsewhere (1478 trials) it was 38.9 (26.0 to 51.3) points. Across the pre-specified sensitivity analyses it ranged from 32.7 to 37.6 points. None of those analyses adjusts for phase or for sites outside the region, so this narrow range does not show that the size of the difference is stable.

**Table 4. Primary outcome in pre-specified subgroups. Differences are industry minus academic and other, standardised for US site (pooled mix within the subgroup) where both values of it occur. No trial with sites only in sub-Saharan Africa has a US site, so that row is unadjusted.**

| Subgroup | Industry, submitted/trials (%) | Academic and other, submitted/trials (%) | Difference, points (95% CI) |
|---|---|---|---|
| US site | 779/980 (79.5) | 35/85 (41.2) | 38.3 (24.9 to 51.7) |
| No US site | 189/398 (47.5) | 280/1837 (15.2) | 32.2 (20.4 to 42.3) |
| Completion before 2017-01-18 | 511/825 (61.9) | 103/839 (12.3) | 31.1 (19.7 to 41.6) |
| Completion from 2017-01-18 | 457/553 (82.6) | 212/1083 (19.6) | 41.0 (27.2 to 52.6) |
| FDA-regulated: yes | 326/382 (85.3) | 46/66 (69.7) | 10.6 (-9.0 to 31.8) |
| FDA-regulated: no | 55/99 (55.6) | 132/803 (16.4) | 33.9 (12.4 to 50.6) |
| FDA-regulated: not recorded | 587/897 (65.4) | 137/1053 (13.0) | 33.8 (22.0 to 43.5) |
| Sites only in sub-Saharan Africa | 53/167 (31.7) | 258/1715 (15.0) | 16.7 (3.0 to 28.5) |
| Sites also elsewhere | 915/1211 (75.6) | 57/207 (27.5) | 38.9 (26.0 to 51.3) |

### Trials with other statuses (post hoc)

The cohort leaves out trials not recorded as completed or terminated. With the same country, start-date and completion-date ranges, the registry held 339 trials with another unfinished status (withdrawn trials not counted): 303 of unknown status (265 academic and other, 25 other government, 13 industry), 34 active and not recruiting (7 academic and other, 23 industry, 4 US federal) and 2 suspended. Within 36 months, 2 of the unknown-status trials and 25 of the active trials had submitted results. Adding the 75 unknown or active trials whose completion date was recorded as actual left the overall proportion unchanged at 38.2% and changed the standardised difference to 34.3 (24.1 to 43.3) points. Adding all 337 unknown or active trials, and treating estimated dates as completion dates, gave 35.6% overall, 14.5% for academic and other sponsors, 69.9% for industry and a difference of 35.2 (25.0 to 44.0) points.

## Discussion

Within 36 months of primary completion, 38.2% of completed or terminated interventional trials with a sub-Saharan site had results submitted to ClinicalTrials.gov: 70.2% of industry trials and 16.4% of academic and other non-industry trials. Across the whole cohort, industry trials submitted results more often in the primary analysis, with and without a US site. For trials run only in sub-Saharan Africa the result appeared to depend on the kind of trial (post hoc), although that rests partly on one sponsor. Results became public later than they were submitted: within 12 months of completion, 4.5% of trials had results posted.

The size of the difference should not be read as one number. It depended on which characteristics were allowed for and on whose trials were averaged over (Table 3), because industry and academic trials differ in US site, sites elsewhere, phase and completion year, and the difference varies across these. The regression model gave a risk ratio for industry of 2.02, against a crude ratio of 4.3. For trials run only in the region, the data establish neither a general advantage for industry nor its absence. Among trials recorded as FDA-regulated the standardised difference was 10.6 (-9.0 to 31.8) points, an interval that includes no difference. Most industry trials (87.9%) also had sites outside the region, so the overall industry figure does not describe industry trials run only in Africa.

The academic and other group combines African and non-African universities, hospitals, non-governmental organisations and networks. We cannot say how sponsors based in the region performed.

Many of these trials may have had no legal duty to post on ClinicalTrials.gov, and this study did not determine which did. The WHO position applies to all interventional trials, whatever the law requires [1]. Where no law applies, ethics committees, regulators, funders and sponsors can still ask for results. They could make a registry results entry a condition of approval or funding, check for it at a fixed time after completion, and help academic teams to prepare it. This study did not test whether any of these steps works.

An earlier review of this region found results for 18.2% (30 of 165) of completed industry or international non-governmental organisation trials on ClinicalTrials.gov against 8.1% (72 of 891) of university trials, with 17.2% for research institutions and 21.2% for hospitals or clinics, using overlapping categories and no fixed follow-up time [10]. Its overall figure, 16.5%, is much lower than the 44.4% posted at any time in our cohort; periods, eligibility and extraction differ, and we have not established the reason. On the European register, results were posted for 68.1% of trials with commercial sponsors and 11.0% with non-commercial sponsors [7]. A study of 45620 drug trials found that, among its 27835 completed phase 2 to 4 trials, industry disseminated results (registry or journal) more often than non-profit funders (59.3% against 45.3%), and that non-profit funders' results appeared mainly as journal articles [5]. Dissemination was also incomplete for trials led by United States academic medical centres [6] and for trials funded by the US National Institutes of Health [8]. Our study adds, for this region, a fixed follow-up time, the registry's own sponsor class, the split by US site and time to submission.

A registry posting and a journal article are different routes to public results. A trial without submitted results may be published, so the primary outcome must not be read as the share of trials whose results are unknown.

### Limitations

[H] The two pre-specified publication outcomes are not reported, so this article cannot say how many trials had no public results. [X] This is not a compliance audit: legal duty was not determined, and a US site and the FDA-regulation flag are imperfect markers. Trials registered only in other registries, including the Pan African Clinical Trials Registry, are not covered. Dates, status, phase and sponsor class are entered by sponsors. The excluded-status analysis used a later snapshot and, in one version, estimated completion dates. The primary contrast adjusts only for a US site; the fuller adjustments are post hoc, use coarse registry fields and cannot remove all differences between trials. The results for trials run only in sub-Saharan Africa are post hoc, rest on 167 industry trials led disproportionately by a few sponsors, and change with the kind of trial, the variables and the target population. The lead sponsor's class does not describe who was responsible for reporting in every partnership, and academic sponsors inside and outside Africa are not separated [H: a sponsor-location check is prepared but not done]. The bootstrap and the clustered errors treat each sponsor name as independent, so subsidiaries of one company count as separate sponsors. The post hoc layer is large: Table 3 and its supplement version hold 20 rows, each with up to three target populations (54 intervals in all), plus the other post hoc intervals; no correction for multiple comparisons was made, and none of these intervals is meant as confirmatory. The pre-specified primary interval and the post hoc intervals are percentile bootstrap intervals over lead sponsors, and several strata are sparse (for example, the stratum with a US site holds few academic and other trials), so the intervals may be too narrow or lopsided; the percentile intervals for rows that include completion year are probably biased (see Results). The 36-month window was fixed in the protocol, which recorded no reason for it. Figures at 12 and 60 months are given, but the choice of 36 months is not justified by other evidence, and other windows could give other differences. The cohort excludes 7 trials whose primary completion date was not an actual date, so the time zero of the primary outcome is unknown for them. Sudan was not counted as sub-Saharan, as the protocol says; adding the 15 trials with a Sudan site and none elsewhere in the region gave a standardised difference of 34.2 (23.9 to 43.1) points (sensitivity analysis, supplement S7). The Poisson model uses 3529 of 3530 trials because one has no enrolment. The study is descriptive; differences between sponsor groups are not causal effects. (Classes: H, a short human step is prepared and not yet done; X, the limit cannot be removed by further work on these data. Unmarked limitations are disclosed here and, where stated, examined in the analyses above.)

## Declarations

**Data availability:** A data and code package has been prepared: the analysis code and templates, the protocol, amendment and list of departures, the result files, and a file with one row per trial. That file holds the registry number, a sponsor key, sponsor group, sites and countries, dates and the submission outcomes. It holds no PubMed identifiers. They are withheld until the publication outcomes have been checked by a person. No licence has yet been chosen for the package [OWNER TO CONFIRM: licence]. The primary contrast and the post hoc standardisations can be recomputed from that file alone. Table 1, the Poisson models, time to submission and the counts and sensitivity analyses for trials with other statuses can be recomputed from it and a second row file for those trials. The package does not hold the raw registry responses (they contain investigators' names and some e-mail addresses in free text), only their query and file hashes, or raw PubMed records (they contain authors' contact details). Public location: [OWNER TO CONFIRM].

**Ethics:** Only public registry and bibliographic records were used; no participant data. [OWNER TO CONFIRM: ethics statement]

**Funding:** [OWNER TO CONFIRM]

**Competing interests:** [OWNER TO CONFIRM]. The person responsible for this study is the editor of the intended journal. An independent handling editor with no part in the study, not yet named [OWNER TO CONFIRM: name], must take all editorial decisions.

**Author contributions:** [OWNER TO CONFIRM]

**Use of AI:** An AI system (Claude, Anthropic) drafted the protocol and its amendment, wrote the analysis code, ran the registry, PubMed and literature searches, reviewed drafts as an automated reviewer (which led to the amendment and the post hoc analyses) and drafted the text. The authors are responsible for the content. [OWNER TO CONFIRM after review]

## References

1. Moorthy VS, Karam G, Vannice KS, Kieny MP. Rationale for WHO's new position calling for prompt reporting and public disclosure of interventional clinical trial results. PLoS Med. 2015;12(4):e1001819. PMID 25874642. doi:10.1371/journal.pmed.1001819
2. Zarin DA, Tse T, Williams RJ, Carr S. Trial Reporting in ClinicalTrials.gov - The Final Rule. N Engl J Med. 2016;375(20):1998-2004. PMID 27635471. doi:10.1056/NEJMsr1611785
3. Anderson ML, Chiswell K, Peterson ED, Tasneem A, Topping J, Califf RM. Compliance with results reporting at ClinicalTrials.gov. N Engl J Med. 2015;372(11):1031-9. PMID 25760355. doi:10.1056/NEJMsa1409364
4. DeVito NJ, Bacon S, Goldacre B. Compliance with legal requirement to report clinical trial results on ClinicalTrials.gov: a cohort study. Lancet. 2020;395(10221):361-369. PMID 31958402. doi:10.1016/S0140-6736(19)33220-9
5. Zwierzyna M, Davies M, Hingorani AD, Hunter J. Clinical trial design and dissemination: comprehensive analysis of clinicaltrials.gov and PubMed data since 2005. BMJ. 2018;361:k2130. PMID 29875212. doi:10.1136/bmj.k2130
6. Chen R, Desai NR, Ross JS, Zhang W, Chau KH, Wayda B, et al. Publication and reporting of clinical trial results: cross sectional analysis across academic medical centers. BMJ. 2016;352:i637. PMID 26888209. doi:10.1136/bmj.i637
7. Goldacre B, DeVito NJ, Heneghan C, Irving F, Bacon S, Fleminger J, et al. Compliance with requirement to report results on the EU Clinical Trials Register: cohort study and web resource. BMJ. 2018;362:k3218. PMID 30209058. doi:10.1136/bmj.k3218
8. Ross JS, Tse T, Zarin DA, Xu H, Zhou L, Krumholz HM. Publication of NIH funded trials registered in ClinicalTrials.gov: cross sectional analysis. BMJ. 2012;344:d7292. PMID 22214755. doi:10.1136/bmj.d7292
9. Hohlfeld A, Bennie LDM, Kredo T, Clarke M. Publication bias and time to the publication of randomised trials conducted in sub-Saharan Africa: a cross-sectional study. Trials. 2026;27(1):456. PMID 42098823. doi:10.1186/s13063-026-09753-w
10. Edem B, Onwuchekwa C, Wariri O, Nkereuwem E, Nkereuwem OO, Williams V. Trends in clinical trial registration in sub-Saharan Africa between 2010 and 2020: a cross-sectional review of three clinical trial registries. Trials. 2021;22(1):472. PMID 34289892. doi:10.1186/s13063-021-05423-1
11. Yerunkar SS, Hildebrand N, Strech D. Towards monitoring of global health research: an exploratory analysis of transparency and stakeholder engagement. BMJ Open. 2025;15(12):e102010. PMID 41387014. doi:10.1136/bmjopen-2025-102010
12. Pool L, Ruiz Del Portal Luyten C, van der Pluijm RW, Soentjens P, Hanscheid T, Grobusch MP, et al. Dissemination and outcome reporting bias in clinical malaria intervention trials: a cross-sectional analysis. Malar J. 2024;23(1):293. PMID 39350104. doi:10.1186/s12936-024-05115-6
13. von Elm E, Altman DG, Egger M, Pocock SJ, Gøtzsche PC, Vandenbroucke JP, et al. Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. BMJ. 2007;335(7624):806-8. PMID 17947786. doi:10.1136/bmj.39335.541782.AD
14. Wilson EB. Probable Inference, the Law of Succession, and Statistical Inference. Journal of the American Statistical Association. 1927;22(158):209-212. doi:10.1080/01621459.1927.10502953
15. Zou G. A modified poisson regression approach to prospective studies with binary data. Am J Epidemiol. 2004;159(7):702-6. PMID 15033648. doi:10.1093/aje/kwh090
16. Kaplan EL, Meier P. Nonparametric Estimation from Incomplete Observations. Journal of the American Statistical Association. 1958;53(282):457-481. doi:10.1080/01621459.1958.10501452
