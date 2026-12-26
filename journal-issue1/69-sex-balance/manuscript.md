# Is the sex split between arms of randomised trials posted on ClinicalTrials.gov more lopsided than chance? A registry-wide count of imbalance

**Article type:** Original research (meta-research).

**Authors:** [OWNER TO CONFIRM: names, affiliations, ORCID]

## Abstract

**Background.** In a correctly randomised parallel trial the number of women in each arm differs from an even split only by chance, so the sex split checks baseline tables. We asked whether two-arm randomised trials in the ClinicalTrials.gov results database with a sex imbalance of exact two-sided p below 0.01 are more numerous than chance predicts.

**Methods.** Plan and code were hashed before the run. Trials with posted results, randomised parallel allocation, two arms and sex given as counts were taken from the registry API; trials flagged by text as cluster, crossover or sex-stratified were excluded. The estimand was O/E: trials with Fisher p below 0.01 over their summed exact null probabilities. The rule fixed in advance called the result "excess" if the lower 95% limit exceeded 1.5, "consistent with chance" if the upper limit was below 1.2, and otherwise "inconclusive". A p-value band analysis, a second parse and a duplicate check were added post hoc.

**Results.** Of 40,872 trials fetched, 20,690 were analysed. There were 191 trials with p below 0.01 against 126.7 expected, O/E 1.51 (95% CI 1.30 to 1.74), so the pre-specified verdict is inconclusive. The excess lay at p below 0.001 (66 observed, 11.2 expected) and included 16 trials with p below one in a million where 0.009 were expected; removing those 16 left O/E 1.38 (1.19 to 1.60). Trials with p from 0.01 to below 0.05 were fewer than expected (479 against 571.3, O/E 0.84, 0.77 to 0.92), and O/E was 1.05 (1.04 to 1.07) at p of 0.5 or above. A second parser applying the same rules reproduced all 20,690 tables exactly. O/E was 1.92 (1.60 to 2.28) with a non-industry lead sponsor and 1.06 (0.81 to 1.35) in industry-led trials.

**Conclusions.** Registry sex splits depart from simple randomisation in two directions: more extreme imbalances than chance predicts and fewer moderate ones. The excess at p below 0.01 is unlikely under chance alone, but its size is not pinned down by the pre-specified rule. The data cannot separate entry errors, unreported design features and non-random allocation. No inference about any single trial is possible.

**Keywords:** ClinicalTrials.gov; Randomized Controlled Trials as Topic; Baseline Imbalance; Data Accuracy; Meta-research

## Background

If participants are allocated by chance, the number of women in each of two arms follows a known distribution once the arm sizes and the total number of women are fixed. Departures from it in the baseline table have been used as one signal of problems in a trial. Carlisle compared baseline p-values with their expected uniform distribution in 168 trials [1] and later examined 5,087 randomised trials in anaesthetic and general medical journals for non-random sampling [2]. Bolland and colleagues reported that baseline p-value distributions were uniform for continuous but not for categorical variables [3]. Barnett developed an automated detector of over- and under-dispersion in baseline tables [4]. Bolland and colleagues also found that distributions of baseline categorical variables differed from expectation in randomised trials with integrity concerns [5] and examined spine trials [6]. The closest work known to us, published on 6 November 2026, studied combined baseline p-values over all baseline variables in a consecutive sample of 568 published trials [7].

Testing for baseline differences within a single trial is regarded as inappropriate, because any difference that exists is by definition due to chance [8,9]. We do not use the test that way. Here it is an aggregate screen: the number of small p-values across many trials is compared with the number the exact null predicts, and no single trial is judged.

All of the earlier studies work on journal samples or on all baseline variables together. We looked at a different population and a single variable: the sex split in randomised, parallel, two-arm trials with results posted in the ClinicalTrials.gov results database. Sex is a count recorded in most trial baseline tables. The contribution, if any, is a registry-wide count with the null distribution computed exactly and trial by trial. The study is a screen of registry entries in aggregate: it cannot show misconduct, no trial is named or listed, and no result is read as evidence about any single trial.

The searches behind the novelty statement were made on 17 December 2026 (PubMed, Europe PMC and the web, as recorded in the plan) and repeated on 25 December 2026 in PubMed, Europe PMC and Europe PMC preprints, which include medRxiv, with four queries (Supplement S6). The top-ranked titles of each query were read. We found no registry-wide, sex-only count of the kind described here. Embase and Google Scholar were not searched, and a short search cannot show that nothing else exists.

## Methods

### Timing and what was fixed when

The plan was written on 17 December 2026 and hashed with SHA-256 together with the analysis code and the tests, before any result was computed in the primary sample. A pilot on trials outside the primary sample (three or more arms, crossover, non-randomised, cluster-worded and sex-stratified trials) was seen before the plan was frozen. The frozen run was made once, on 25 December 2026. Before that run, on the same day, a read-only check on the 17 December 2026 AACT snapshot with a rougher, separate implementation and without the text-based exclusions had given an approximate ratio (Supplement S2). That preview did not change the plan, the code or the decision rule. The run used the live registry API, not the snapshot, so the two sets of counts differ. The thresholds of the decision rule were written before the pilot and were not changed. A reference was added after freezing (Deviations, Supplement S1). After the frozen run, further analyses were added; they were written into a separate post hoc plan, hashed before they were run (Supplement S1), and are labelled post hoc throughout. Two results (the shortfall in the 0.01 to 0.05 band and the ratio after removing the 16 most extreme trials) were known from the frozen results before that plan was written. Reporting follows STROBE [10] and RECORD [11] (Supplement S4).

### Data

The ClinicalTrials.gov API (version 2.0.5, data timestamp 22 December 2026) was queried for studies with posted results, allocation randomised and interventional model parallel. Records were streamed and not stored; per-trial rows were kept locally and are not published.

### Eligibility

Included were trials with exactly two arm groups, two participant-flow groups and two baseline groups (excluding any "Total" group), and a baseline measure whose title starts with "Sex" or "Gender", given as counts, with one class containing exactly one "Female" and one "Male" row, and participant denominators for both groups. Excluded were trials whose title, summary or description indicated cluster randomisation, crossover or stratification or minimisation by sex (regular expressions in the code), trials with a group title naming a sex, sex given as percentages, female plus male above the denominator, an empty group, or no females or no males in the trial. Other or unknown sex was left out of the two-by-two table.

### Estimand and null distribution

For each trial the table of arm by sex was tested with the two-sided Fisher exact test (minimum-likelihood rule). O is the number of included trials with p below 0.01. E is the sum over the same trials of the exact probability, under the hypergeometric distribution with that trial's arm sizes and female total, that p falls below 0.01. Because the test is discrete, this probability is below 1% for most trials. The distribution of O under the null is the sum of independent Bernoulli variables with those probabilities, computed by exact convolution. The one-sided probability of observing O or more is reported.

### Decision rule

The 95% interval for O/E is the exact Poisson interval for O divided by E. The verdict is "excess" if the lower limit is above 1.5, "consistent with chance" if the upper limit is below 1.2, and "inconclusive" otherwise. The estimate and interval are reported whatever the verdict. With about 130 expected trials the pre-run power table gave the chance of each verdict for assumed true ratios (Supplement S3).

### Secondary analyses

All are descriptive, carry no verdict and have no multiplicity adjustment: thresholds of 0.05, 0.001 and 0.000001; the primary ratio after removing trials with p below 0.000001 from both O and E; baseline totals equal to or different from the number started; trials without the word "cluster"; industry and other lead sponsors; under 100 and 100 or more participants.

### Post hoc analyses

These were not in the frozen plan, are descriptive and carry no verdict. (1) Trials were grouped by observed p-value into bands (below 0.000001, 0.000001 to below 0.001, 0.001 to below 0.01, 0.01 to below 0.05, 0.05 to below 0.2, 0.2 to below 0.5, and 0.5 and above); for each band O is the count of trials in it and E the sum of the exact probabilities of falling in it, with the same exact Poisson interval and a standardised difference (O - E) divided by the square root of the sum of q(1 - q) over trials, q being the exact band probability. The p-values and band probabilities were computed with a second implementation and checked against the frozen totals. (2) The registry was fetched again with the same query and every trial parsed by a second program written separately from the frozen extraction code (it shares only the download routine and the text expressions); the frozen rows were compared with it in aggregate. (3) Tables with the same four counts, or the same counts with the arms swapped, were counted as duplicates, and O/E was recomputed with one trial per duplicate set (identical tables have identical p-values and expected probabilities, so the choice of trial does not matter). (4) Trials excluded by each text rule that the second parser could otherwise parse were added back, one rule at a time. (5) The ratio of the O/E in non-industry trials to the O/E in industry-led trials was given an interval from the log of the ratio, with the Poisson variance of the observed counts (1/O for each) and E treated as fixed. (6) The literature search was repeated and widened (Supplement S6).

### Software

Python with numpy and scipy. Tests (Supplement S1) cover the Fisher p-value against scipy, the rejection probability against brute force, calibration in a simulated null, the exact tail against the binomial, the cluster, crossover and sex-stratification expressions and the extraction rules.

## Results

### Sample

The query returned 40,872 trials with posted results. Of these, 20,690 (50.6%) entered the analysis. Table 1 shows the reasons for exclusion.

**Table 1.** Flow of trials into the analysis.

| Step | Trials |
|---|---|
| Trials with posted results, allocation randomised, parallel model | 40,872 |
| Excluded: Not exactly two arm, flow and baseline groups | 14,175 |
| Excluded: No females or no males in the trial | 3,748 |
| Excluded: Sex measure absent in the required form (missing counts, several classes, no Female/Male pair) | 1,075 |
| Excluded: Cluster randomisation indicated in text | 560 |
| Excluded: Crossover indicated in text | 312 |
| Excluded: Stratification or minimisation by sex indicated in text | 166 |
| Excluded: Empty group | 114 |
| Excluded: Female plus male above group denominator | 17 |
| Excluded: Group title names a sex | 14 |
| Excluded: No participant denominator | 1 |
| **Analysed** | **20,690** |

Each trial is counted once, under the first rule that applies, in this order: the text rules (cluster wording, then crossover wording, then sex stratification wording), then the two-group structure, then the checks on the sex measure and denominators. The order of the rows above is by size, not by application, and the counts depend on the order.

### Primary result

There were 191 trials with p below 0.01 where 126.7 were expected by chance (O/E 1.51, 95% CI 1.30 to 1.74). That is 0.92% of analysed trials against an expected 0.61%. The one-sided probability of 191 or more under the null was 5.5e-08, but this is a statement about chance alone and not about the pre-specified rule. The lower limit of 1.30 is below 1.5 and the upper limit of 1.74 is above 1.2, so the pre-specified verdict is **inconclusive**. The excess count, 64.3 trials, is therefore a departure from the exact null, but its ratio to expectation is not pinned down.

### Where the excess lies

**Table 2.** Secondary analyses (descriptive; no multiplicity adjustment; no verdict).

| Analysis | Trials | Observed O | Expected E | O/E (95% CI) |
|---|---|---|---|---|
| Primary threshold, p below 0.01 | 20,690 | 191 | 126.7 | 1.51 (1.30 to 1.74) |
| p below 0.05 | 20,690 | 670 | 698.0 | 0.96 (0.89 to 1.04) |
| p below 0.001 | 20,690 | 66 | 11.2 | 5.91 (4.57 to 7.52) |
| p below 0.000001 | 20,690 | 16 | 0.009 | 1835 (1049 to 2979) |
| Primary after removing p below 0.000001 from O and E | 20,674 | 175 | 126.6 | 1.38 (1.19 to 1.60) |
| Baseline total equal to number started | 16,431 | 143 | 98.2 | 1.46 (1.23 to 1.71) |
| Baseline total different from number started | 4,259 | 48 | 28.5 | 1.69 (1.24 to 2.24) |
| No word "cluster" in text | 20,590 | 189 | 126.1 | 1.50 (1.29 to 1.73) |
| Industry lead sponsor | 8,500 | 64 | 60.5 | 1.06 (0.81 to 1.35) |
| Other lead sponsor | 12,190 | 127 | 66.2 | 1.92 (1.60 to 2.28) |
| Under 100 participants | 10,433 | 70 | 46.2 | 1.52 (1.18 to 1.92) |
| 100 or more participants | 10,257 | 121 | 80.5 | 1.50 (1.25 to 1.80) |

At p below 0.05 the observed count (670) was close to the expected count (698.0), O/E 0.96. At p below 0.001 there were 66 trials where 11.2 were expected, and at p below 0.000001 there were 16 where 0.009 were expected. Removing those 16 most extreme trials from both sides gave O/E 1.38 (1.19 to 1.60), with 175 observed and 126.6 expected, an excess of 48.4 trials. The 16 therefore account for about a quarter of the excess of 64.3 trials at p below 0.01, and the remaining three quarters do not depend on them. The ratio did not change when trials mentioning the word "cluster" were removed (1.50).

Subgroups were in the same direction and of similar size by trial size (under 100 and 100 or more participants) and by whether the baseline total equalled the number started. The ratio was 1.92 (1.60 to 2.28) in trials whose lead sponsor was not industry and 1.06 (0.81 to 1.35) in industry-led trials. Post hoc, the ratio of these two ratios was 1.81 (95% CI 1.34 to 2.45, z 3.9; interval from the log of the ratio, E treated as fixed). The contrast was not pre-specified as a test, no multiplicity adjustment was made, and sponsor class is confounded with trial size, field and registration practice.

### The whole p-value distribution (post hoc)

**Table 3.** Observed and expected numbers of trials by observed p-value band (post hoc; descriptive).

| p-value band | Observed O | Expected E | O/E (95% CI) | Standardised difference |
|---|---|---|---|---|
| below 0.000001 | 16 | 0.009 | 1835 (1049 to 2979) | 171.2 |
| 0.000001 to below 0.001 | 50 | 11.2 | 4.48 (3.32 to 5.90) | 11.6 |
| 0.001 to below 0.01 | 125 | 115.5 | 1.08 (0.90 to 1.29) | 0.9 |
| 0.01 to below 0.05 | 479 | 571.3 | 0.84 (0.77 to 0.92) | -3.9 |
| 0.05 to below 0.2 | 2,097 | 2,364.5 | 0.89 (0.85 to 0.93) | -5.9 |
| 0.2 to below 0.5 | 4,936 | 5,309.3 | 0.93 (0.90 to 0.96) | -6.0 |
| 0.5 and above | 12,987 | 12,318.2 | 1.05 (1.04 to 1.07) | 9.6 |

The excess is confined to the lowest two bands. Between p of 0.001 and below 0.01 the count was close to expectation (125 against 115.5). In the next three bands the count was below expectation: in the band from 0.01 to below 0.05 there were 479 trials where 571.3 were expected (O/E 0.84, 0.77 to 0.92; 3.9 standard deviations below), and the ratios were 0.89 and 0.93 in the two bands above it. At p of 0.5 or above there were 12,987 trials against 12,318.2 (1.05, 1.04 to 1.07). The shortfall in the 0.01 to below 0.05 band was present in both sponsor classes (O/E 0.88 in industry-led and 0.81 in other trials) and in both size groups (0.82 under 100 participants, 0.85 for 100 or more). No multiplicity adjustment was made across bands.

### Independent check of parsing (post hoc)

The registry was fetched again with the same query; its data timestamp was unchanged (22 December 2026). A second parser, written separately from the frozen extraction code, found 20,693 eligible trials. It reproduced all 20,690 trials of the frozen sample with identical tables in every cell and in arm order, none missing and none different. The three extra trials were ones in which the first Sex or Gender measure could not be used and a later one could. With the three added, O was still 191 and E was 126.70. The second implementation of the p-values and band probabilities gave the frozen totals (O 191, E 126.7 at p below 0.01; O 670, E 698.0 at p below 0.05).

Among the 40,872 fetched trials, 42 had more than one Sex or Gender measure in Female/Male table form, 32 had more than one that passed every check, and in 24 of these the usable tables differed; the frozen code takes the first. Of the 22 of these in the analysed sample, using the last usable measure instead of the first would flag 1 trial that the first does not flag (O 192 instead of 191). In 1,410 of the 20,690 analysed trials the baseline groups were listed in a different order from the participant-flow groups; this does not affect the table, which comes from the baseline groups alone. This check shows that the parsing is reproducible by a second program using the same rules. It does not show that the registry entries are correct, and no entry was compared with a source publication.

### Duplicate tables (post hoc)

There were 3,957 analysed trials (19.1%) whose table equalled that of at least one other trial, up to swapping the arms, in 1,347 sets of up to 31 trials. None of the 191 trials with p below 0.01, and none of the 16 most extreme, belonged to such a set. Keeping one trial per set left 18,080 tables with 191 observed and 118.8 expected, O/E 1.61 (1.39 to 1.85).

### Text exclusions added back (post hoc)

If the trials excluded by a text rule were added back (those that could otherwise be parsed), the primary ratio would be 1.65 with the 309 cluster-wording trials (22 observed against 2.5 expected among them), 1.50 with the 144 crossover-wording trials (none observed against 0.8 expected) and 1.51 with the 93 sex-stratification-wording trials (1 observed against 0.6 expected). The crossover rule matches the word anywhere in the title, summary or description: 38 of the 312 excluded trials matched in a title and 274 only in the summary or description, and all 312 have a parallel design model by the query. Adding back only the 128 parseable trials that matched in the summary or description alone leaves the ratio at 1.50.

### Context from the pilot

In the pilot on trials outside the primary sample, O/E at p below 0.01 was 1.26 in trials with three or more arms (first two groups), 2.16 in crossover trials, 6.83 in non-randomised parallel trials and 8.96 in trials with cluster wording (127 trials). The primary figure of 1.51 sits between the three-arm and crossover strata and far below the non-randomised stratum. These strata are not clean nulls and are given for orientation only.

## Discussion

**Principal finding.** Under the exact null, the registry contains more two-arm randomised trials with a sex imbalance of p below 0.01 than chance predicts: 191 against 126.7. The pre-specified rule could not call this an excess (lower limit 1.30, threshold 1.5) and could not call it consistent with chance (upper limit 1.74, threshold 1.2), so the honest verdict is inconclusive. The point estimate, 1.51, sits at the excess threshold; we did not choose the threshold after seeing it, and the result should not be rounded into a verdict that the rule did not give.

**Shape.** The distribution of p-values departs from the exact null in two directions (Table 3). There is an excess at p below 0.001 (66 against 11.2), of which 16 trials with p below one in a million are the most striking part but only about a quarter of the excess at p below 0.01. And there is a shortfall in the moderate bands, 0.84 in the band from 0.01 to below 0.05 and 0.89 and 0.93 above it, with O/E of 1.05 at p of 0.5 or above. The bulk of the registry is therefore not simply at the null: trials are on average more evenly split than simple randomisation predicts, and a minority are far less evenly split. One reading is a mixture of a larger group of trials with unreported allocation constraints that balance sex (or a correlated factor) and a smaller group with entry errors or non-random allocation. That is one of several readings, was not tested, and a general departure from randomness also cannot be excluded. The primary ratio at p below 0.01 mixes both forces, and the threshold has no special status.

**What the data cannot say.** The excess cannot be assigned to a cause. Candidates are data-entry or transposition errors in the baseline table, baseline sets defined after randomisation (the baseline total differed from the number started in 4,259 trials, but the ratio was similar in both halves), unreported cluster designs or crossover entries not caught by the text rules, non-random allocation recorded as random, and unrecorded sex-based allocation. Adding back the trials excluded by the text rules does not change the primary ratio materially except for the cluster-wording trials, which move it from 1.51 to 1.65; a few unrecognised cluster trials could therefore matter. The difference by sponsor is a hypothesis for later work, not a finding.

**Direction of bias.** Stratification or minimisation by sex, often not reported in the registry, makes large imbalances rarer than the hypergeometric calculation assumes. Trials that did so but did not say so push O/E down, so E is an upper bound for correctly run stratified trials and the excess is, if anything, conservatively estimated for that reason. The shortfall in the moderate bands is what such constraints would produce, though other causes were not excluded. In the other direction, missed cluster or crossover designs push O/E up.

**Relation to earlier work.** Earlier studies examined published trials and all baseline variables [1-7]. Direct comparison is not possible: the population, the variable and the null differ. The registry-wide, sex-only, exact-null count appears to be new in the searches described, which were limited.

## Limitations

1. Only trials with posted results are included (50.6% of fetched trials entered the analysis); nothing is claimed for other trials.
2. The excess cannot be attributed to any cause, as above.
3. Cluster, crossover and stratification are detected from registry text only. A few missed cluster trials could create an excess by themselves, and the pilot ratios for cluster wording and crossover show how large that could be. The crossover rule also matches the word in any context, so some of the 312 excluded trials may be valid parallel trials; adding them back leaves the ratio unchanged (post hoc).
4. Stratification by sex, often unreported, lowers O and can hide an excess. "Consistent with chance" would not have meant that every trial was randomised properly.
5. The test uses sex only and has little power in small trials; 2,299 included trials had no probability of p below 0.01 (informative trials: 18,391 of 20,690).
6. The registry is a moving source; the timestamp is recorded and counts will change.
7. Trials are treated as independent, though some sponsors contribute many trials with the same data-entry process, and the interval for O/E is a Poisson interval that does not allow for this. Duplicate tables are common (19.1% of trials) but none of the flagged trials was one; the interval still does not allow for sponsor-level clustering.
8. Parsing was re-checked by a second program using the same rules and the same registry snapshot (post hoc). No parsed count was compared with a registry web page or a source publication, so errors in the registry entries themselves are outside this check (Supplement S5).
9. The one-sided tail probability assumes the Bernoulli probabilities are exact; it does not allow for model misspecification.
10. The band analysis, the second parse, the duplicate check and the sponsor ratio of ratios are post hoc and were prompted by results already seen.

## Declarations

**Competing interests.** [OWNER TO CONFIRM: the owner is the journal's editor. A handling editor independent of the owner must be named, and the owner must have no role in decisions on this manuscript.]

**AI use.** The plan, code, analysis and draft were produced by an AI assistant under the owner's direction. [OWNER TO CONFIRM wording]

**Funding.** [OWNER TO CONFIRM]

**Ethics.** Aggregate analysis of public registry records; no participant-level data were used. [OWNER TO CONFIRM statement]

**Data and code availability.** The registry is open. The code, plan, hashes, pilot files and aggregate results are in the study folder; per-trial rows are deliberately not shared, since they carry registry identifiers and no trial is to be listed. The public repository address and archive DOI are [OWNER TO CONFIRM].

**Author contributions.** [OWNER TO CONFIRM]

## References

1. Carlisle JB. The analysis of 168 randomised controlled trials to test data integrity. Anaesthesia. 2012;67(5):521-537. PMID: 22404311. doi:10.1111/j.1365-2044.2012.07128.x

2. Carlisle JB. Data fabrication and other reasons for non-random sampling in 5087 randomised, controlled trials in anaesthetic and general medical journals. Anaesthesia. 2017;72(8):944-952. PMID: 28580651. doi:10.1111/anae.13938

3. Bolland MJ, Gamble GD, Avenell A, Grey A, Lumley T. Baseline P value distributions in randomized trials were uniform for continuous but not categorical variables. J Clin Epidemiol. 2019;112:67-76. PMID: 31125614. doi:10.1016/j.jclinepi.2019.05.006

4. Barnett A. Automated detection of over- and under-dispersion in baseline tables in randomised controlled trials. F1000Res. 2022;11:783. PMID: 37360941. doi:10.12688/f1000research.123002.2

5. Bolland MJ, Gamble GD, Avenell A, Cooper DJ, Grey A. Distributions of baseline categorical variables were different from the expected distributions in randomized trials with integrity concerns. J Clin Epidemiol. 2023;154:117-124. PMID: 36584733. doi:10.1016/j.jclinepi.2022.12.018

6. Bolland MJ, Avenell A, Grey A. Accuracy and distribution of baseline categorical variables and p-values in spine randomized controlled trials. R Soc Open Sci. 2025;12(1):240170. PMID: 39829675. doi:10.1098/rsos.240170

7. Klang R, Olsson L. Distribution of combined p-values for baseline variables in a consecutive sample of randomized controlled trials. BMC Med Res Methodol. 2026;26(1). PMID: 42995542. doi:10.1186/s12874-026-03082-x

8. Moher D, Hopewell S, Schulz KF, Montori V, Gøtzsche PC, Devereaux PJ, et al. CONSORT 2010 explanation and elaboration: updated guidelines for reporting parallel group randomised trials. BMJ. 2010;340:c869. PMID: 20332511. doi:10.1136/bmj.c869

9. Senn S. Testing for baseline balance in clinical trials. Stat Med. 1994;13(17):1715-26. PMID: 7997705. doi:10.1002/sim.4780131703

10. von Elm E, Altman DG, Egger M, Pocock SJ, Gøtzsche PC, Vandenbroucke JP. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. PLoS Med. 2007;4(10):e296. PMID: 17941714. doi:10.1371/journal.pmed.0040296

11. Benchimol EI, Smeeth L, Guttmann A, Harron K, Moher D, Petersen I, et al. The REporting of studies Conducted using Observational Routinely-collected health Data (RECORD) statement. PLoS Med. 2015;12(10):e1001885. PMID: 26440803. doi:10.1371/journal.pmed.1001885
