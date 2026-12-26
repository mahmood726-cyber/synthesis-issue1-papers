# How complete is cross-referencing between the EU Clinical Trials Information System and ClinicalTrials.gov, and how well can a title-and-sponsor matcher find the missing links?

**Article type:** Original research (meta-research).

**Authors:** [OWNER TO CONFIRM: names, affiliations, ORCID]

## Abstract

**Background.** Trials in the EU Clinical Trials Information System (CTIS) and ClinicalTrials.gov can be linked by registrant-entered registry numbers; how complete the links are is not documented. We measured completeness and benchmarked a title-and-sponsor matcher that must also decline to link trials with no twin.

**Methods.** Census of the public CTIS list (13,112 trials, pulled 25 and 26 December 2026) against 470,517 interventional ClinicalTrials.gov records (snapshot of 17 December 2026). Known links came from three registrant-entered routes. A logistic-regression matcher over the 50 most similar records was evaluated by 10-fold cross-fitting. The primary measure was precision at recall of at least 0.8 when half of the trials matched have a twin (removal negatives), with the curve over prevalence and the break-even prevalence for precision 0.90. The plan was hashed after a kill test on the same data; it is not a pre-registration. No independent human validation exists.

**Results.** 8,355 of 13,112 trials (63.7%) had a known link: 21.1% in both directions, 17.0% from the CTIS record only, 25.7% from the ClinicalTrials.gov record only, 36.3% none. Completeness was 83.1% for trials in two or more countries and 48.2% for one country. Among trials that all have a twin, precision at recall 0.8 was 0.988; with removal negatives it was 0.943 (95% bootstrap interval 0.936 to 0.950) at prevalence 0.5 and 0.829 (0.811 to 0.846) at 0.2. The break-even prevalence was 0.329 (0.298 to 0.362). Of 4,757 trials without a known link, 1,419 scored above the threshold; the implied share with a twin was 0.341 (0.323 to 0.357), where precision is 0.904, at break-even. A time-based split gave 0.938 at prevalence 0.5. Recall for phase I trials was 0.531.

**Conclusions.** About two thirds of public CTIS trials carry a registrant-supplied link to ClinicalTrials.gov, mostly in one direction. The matcher recovers known links well, but at the prevalence implied for unlinked trials its precision is about 0.90 with no margin, so proposed links need human confirmation. Figures are a dated snapshot, assume registrant links are correct and rest on an untested prevalence assumption.

**Keywords:** Clinical Trials Information System; ClinicalTrials.gov; Trial Registration; Record Linkage; Meta-research

## Background

A clinical trial can be registered in more than one registry, and a report, a results record or a systematic review is easier to trust when the registrations of one trial can be tied together. Registrations of one trial in different registries differ in important details [1], status and completion information is often inconsistent between them [6], and registrations that nobody has linked inflate trial counts [3,5]. Registrants can link their records by entering the other registry's identifier, and analysts can add links by comparing titles and other fields; for Indian trials and for the World Health Organization portal, the title was the best single field for finding unlinked duplicates [2,3], and finding all trials of one country across registries raises search problems of its own [7].

Since 2022 the Clinical Trials Information System (CTIS) is the registry of the European Union for trials under its clinical trials regulation, with a public portal [10]. Trials that are also registered in ClinicalTrials.gov can carry the other registry's number in either record. For the older EU register, a study of 2,895 German university trials found that of 625 potential cross-registrations 75% were linked by a registry number in at least one registry and only 17% in both, and that title matching and numbers in results publications found a further 25% [4]. We did not find a measurement of how complete the cross-references between CTIS and ClinicalTrials.gov are, or a benchmark of automatic matching for the CTIS era (search record in the supplement).

We therefore ask two questions about the CTIS public trial list: what share of trials has a registrant-supplied link to a ClinicalTrials.gov record in at least one direction, and how well can a matcher that uses titles, sponsors and start years recover known links when it also has to decline to link trials that have no twin?

## Methods

**Design and status of the plan.** Cross-sectional census of the public CTIS list plus a benchmark of a matcher, reported following STROBE [8] and the RECORD extension [9] (item list in Supplement S5). The analysis plan was written and hashed before the frozen run, but **after** a kill test on the same raw data whose numbers were seen; it is a post-hoc-disclosed plan, not a pre-registration. The kill-test numbers are listed in a disclosure file hashed before the run. The frozen run re-computes the quantities with a changed design on the same data; it is not a replication on new data. One amendment, made after the first frozen run to remove a non-determinism in frozen code, is described in the supplement (S3); the amended run is the one reported.

**Data.** CTIS public list and trial records were pulled through the portal's public interface on 25 and 26 December 2026 (every trial in the list was retrieved). ClinicalTrials.gov records come from the AACT flat-file snapshot of 17 December 2026; the candidate pool is all interventional records [11]. CTIS was therefore pulled 8 to 9 days after the snapshot; trials authorised after the snapshot date cannot be linked from the ClinicalTrials.gov side, and a sensitivity analysis removes them. Raw pulls are not redistributed (hash values are in the repository).

**Known links.** A link is a pair of one CTIS trial and one interventional ClinicalTrials.gov record. Route A: a ClinicalTrials.gov record cites a CTIS trial number (full four-part form, or the three-part form without the suffix, which is attached to every listed trial with that prefix). Route B: the CTIS record lists an NCT number in its declared field. Route C: a ClinicalTrials.gov record cites the EudraCT number of a trial that was transitioned into CTIS. Known links are the union of the three routes. Cited numbers that are not in the public list are counted and not repaired. A trial is **linked in the ClinicalTrials.gov direction** if route A or C holds and **in the CTIS direction** if route B holds.

**Link completeness.** The primary estimand is the share of the CTIS public trials with a known link. It is a census at one date, so the Wilson 95% intervals in the tables describe size only and are not sampling uncertainty. We tabulate it by direction, decision year, sponsor class (industry if the first listed CTIS sponsor type is a pharmaceutical company or industry), phase group and one versus several countries, and in sensitivity analyses limited to trials authorised on or before the snapshot date or in 2025 or earlier, and without route C.

**Matcher.** For each CTIS trial, the 50 ClinicalTrials.gov records with the highest cosine similarity of word 1 to 2 gram TF-IDF vectors of the CTIS titles and the ClinicalTrials.gov brief plus official title are candidates. Features are five title similarities, a Jaccard score, a character 3 to 4 gram similarity of the normalised sponsor names, and whether the start years are within one year. The identifier fields that define known links are never features. A logistic regression gives each candidate a score; the highest-scoring candidate is the proposal. Six feature sets were compared; the one with titles, sponsor and year is primary.

**Prevalence-aware evaluation.** Evaluating a matcher only on trials that all have a twin never asks it to decline. We therefore score, for every trial with a known link, two things from out-of-fold models (10-fold cross-fitting, fold assignment seeded, repeated with 3 seeds): the **positive** score, the best candidate with the known twins in the pool; and the **removal-negative** score, the best candidate after the known twins are removed from the pool, so that the trial now has no twin. A trial whose twin was not among the 50 candidates stays a positive and counts as a miss, so recall is end to end. At a threshold, the true-positive rate is the share of positives whose best candidate is a known twin and scores at least the threshold, the wrong-link rate the share whose best candidate is wrong but scores at least the threshold, and the false-positive rate the share of removal negatives scoring at least the threshold. If a share pi of the trials to be matched has a twin in the pool, precision is pi x TPR divided by pi x TPR + pi x wrong-link rate + (1 - pi) x FPR. The **primary matcher estimand** is this precision at pi = 0.5 at the highest threshold with recall of at least 0.8 for the primary feature set; it is shown with the whole curve over pi (0.1 to 0.9) and with the **break-even prevalence**, the smallest pi at which precision reaches 0.90, so that no assumed prevalence carries the conclusion. Percentile bootstrap intervals resample trials (1,000 resamples). The literal metric (precision at recall of at least 0.8 among trials that all have a twin) is reported only to show how much it flatters the matcher.

**Further analyses.** Time split: trials with known links are ordered by decision date; the earliest 70% train the model and fix the threshold (highest threshold with recall of at least 0.8 on the training trials); the later 30% are tested at that fixed threshold. Sensitivity: each route as the only gold definition; strata (industry versus non-industry; phase groups with at least 200 trials with a known link) at the common threshold. **Implied prevalence:** the model is refitted on all trials with known links and applied to the trials without one; with q the share of their best candidates above the threshold, the share with a twin is estimated as (q - FPR)/(TPR - FPR) (a Rogan-Gladen type correction), clipped to the unit interval, with a bootstrap interval. This assumes that unlinked trials that have a twin score like linked ones and that unlinked trials without a twin score like removal negatives; neither can be tested here.

**Human check.** A blinded sheet of 110 pairs (above and below the threshold, plus known links) is prepared for two independent human raters, with the key held separately. It has **not** been filled. The drafter, an AI assistant, judged 50 candidate pairs before the plan was frozen (kill test); that is not independent human validation and is not used as evidence in this paper.

**Software.** Python 3.13, pandas, scikit-learn, DuckDB. All numbers in this paper are produced by the frozen scripts and are checked against the result files by a separate script.

## Results

**Data.** All 13,112 trials in the CTIS public list were retrieved. The candidate pool held 470,517 interventional ClinicalTrials.gov records. Known links numbered 8,414 pairs covering 8,355 CTIS trials (route A, a ClinicalTrials.gov record cites the CTIS number: 5,024 trials; route B, the CTIS record lists the NCT number: 4,991; route C, EudraCT number of a transitioned trial: 1,964). Forty-nine CTIS trials had more than one ClinicalTrials.gov twin. A further 573 citations of CTIS-format numbers in ClinicalTrials.gov records named a trial that is not in the public list (567 distinct numbers; one was a possible year typo of a listed number, not repaired), and 20, 75 and 25 pairs by routes A, B and C pointed to records outside the interventional pool.

**Link completeness.** 8,355 of 13,112 CTIS trials (63.7%; Wilson interval 62.9 to 64.5, a size guide for a census) had a known link in at least one direction. The CTIS record listed an NCT number for 4,991 trials (38.1%) and a ClinicalTrials.gov record cited the CTIS or EudraCT number for 6,126 (46.7%). The overlap was small: 2,762 trials had both, so a link entered in one direction is often not mirrored in the other (Table 1, Figure 1). The completeness figure was 61.1% without route C, 63.8% for the 13,075 trials authorised on or before the snapshot date and 65.8% for the 10,721 authorised in 2025 or earlier.

**Table 1.** Link status of the CTIS public trials by direction of the known link.

| Link status | Trials | Share of 13,112 |
|---|---|---|
| Link in both directions | 2,762 | 21.1% |
| CTIS record lists the NCT number only | 2,229 | 17.0% |
| ClinicalTrials.gov record cites the CTIS or EudraCT number only | 3,364 | 25.7% |
| No known link | 4,757 | 36.3% |
| All CTIS public trials | 13,112 | 100.0% |

![Stacked bars for decision years 2022 to 2026 showing, for each year, the share of CTIS trials with a link in both directions, from the CTIS record only, from the ClinicalTrials.gov record only, and with no known link. The share with no known link is smallest in 2024 and largest in 2026.](figures/fig1_link_status_by_year.png)

**Figure 1.** Link status by year of the CTIS decision date. Later years had less time for registrants to add links, so the figure does not show a trend in practice.

Completeness differed more between groups than between definitions (Table 2). It was 83.1% for trials in two or more countries and 48.2% for one country (a gap of 34.9 percentage points), 71.9% for industry sponsors and 52.8% for others (19.1 points), and highest for phase III (76.4%) and lowest for phase IV (43.8%), phase III/IV (47.4%) and phase I (49.4%). It rose from 56.6% for decisions in 2022 to 70.1% in 2024 and fell to 57.3% in 2025 and 54.6% in 2026; the CTIS-side link (listing the NCT number) fell from 49.3% to 20.5% over 2024 to 2026 while the ClinicalTrials.gov-side link stayed between 44.3% and 48.1%.

**Table 2.** Link completeness by group. Intervals are Wilson 95% intervals used as a size guide; the trials are a census, not a sample.

| Group | Trials | Known link, n (%; interval) | CTIS lists NCT | ClinicalTrials.gov cites CTIS or EudraCT number |
|---|---|---|---|---|
| Decision year 2022 | 212 | 120 (56.6%; 49.9 to 63.1) | 38.2% | 36.3% |
| Decision year 2023 | 1,782 | 1,138 (63.9%; 61.6 to 66.1) | 37.5% | 49.6% |
| Decision year 2024 | 6,199 | 4,344 (70.1%; 68.9 to 71.2) | 49.3% | 48.1% |
| Decision year 2025 | 2,528 | 1,448 (57.3%; 55.3 to 59.2) | 27.3% | 44.5% |
| Decision year 2026 | 2,391 | 1,305 (54.6%; 52.6 to 56.6) | 20.5% | 44.3% |
| Industry sponsor | 7,490 | 5,385 (71.9%; 70.9 to 72.9) | 40.9% | 57.5% |
| Other sponsor | 5,622 | 2,970 (52.8%; 51.5 to 54.1) | 34.2% | 32.4% |
| Phase I | 2,447 | 1,210 (49.4%; 47.5 to 51.4) | 21.5% | 40.6% |
| Phase I/II | 1,207 | 877 (72.7%; 70.1 to 75.1) | 49.3% | 52.6% |
| Phase II | 3,852 | 2,515 (65.3%; 63.8 to 66.8) | 40.7% | 45.1% |
| Phase II/III | 435 | 299 (68.7%; 64.2 to 72.9) | 44.4% | 47.8% |
| Phase III | 3,619 | 2,766 (76.4%; 75.0 to 77.8) | 47.2% | 57.6% |
| Phase III/IV | 232 | 110 (47.4%; 41.1 to 53.8) | 32.3% | 30.2% |
| Phase IV | 1,320 | 578 (43.8%; 41.1 to 46.5) | 24.7% | 30.4% |
| One country | 7,284 | 3,510 (48.2%; 47.0 to 49.3) | 27.4% | 32.9% |
| Two or more countries | 5,828 | 4,845 (83.1%; 82.2 to 84.1) | 51.4% | 64.0% |

**Matcher, headline.** The 8,355 trials with a known link were the evaluation population; for 42 of them the twin was not among the 50 candidates, and these count as misses. For the primary feature set the highest threshold with recall of at least 0.8 gave recall 0.800, a wrong-link rate of 0.010 among positives and a false-positive rate of 0.039 (bootstrap interval 0.034 to 0.043) among removal negatives. Precision was 0.943 (95% bootstrap interval 0.936 to 0.950) at prevalence 0.5, 0.829 (0.811 to 0.846) at 0.2, 0.690 at 0.1, 0.889 at 0.3, 0.968 at 0.7 and 0.983 at 0.9 (Table 3, Figure 2). The break-even prevalence, the smallest at which precision reaches 0.90, was 0.329 (0.298 to 0.362). The literal metric, in which every trial has a twin, gave top-1 accuracy 0.972 and precision 0.988 at recall 0.8, which is 15.9 percentage points above the prevalence-aware figure at 0.2. The three fold seeds changed the primary precision at prevalence 0.5 by at most 0.001.

**Table 3.** Matcher performance by feature set at the highest threshold with recall of at least 0.8 (recall 0.800 for all sets; fold seed 0, 10 folds). Precision is shown for the share of trials being matched that have a twin in the pool (0.1 to 0.9). Break-even is the smallest such share at which precision reaches 0.90.

| Feature set | Removal false-positive rate | Precision at 0.1 | at 0.2 | at 0.3 | at 0.5 | at 0.7 | at 0.9 | Break-even prevalence |
|---|---|---|---|---|---|---|---|---|
| Title only | 0.052 | 0.625 | 0.785 | 0.858 | 0.927 | 0.960 | 0.980 | 0.401 |
| Title word overlap (Jaccard) only | 0.147 | 0.374 | 0.570 | 0.691 | 0.832 | 0.912 | 0.963 | 0.663 |
| Five title similarities | 0.037 | 0.697 | 0.833 | 0.891 | 0.943 | 0.968 | 0.982 | 0.324 |
| Titles and sponsor | 0.041 | 0.681 | 0.823 | 0.884 | 0.940 | 0.967 | 0.982 | 0.340 |
| Titles, sponsor and start year (primary) | 0.039 | 0.690 | 0.829 | 0.889 | 0.943 | 0.968 | 0.983 | 0.329 |
| Titles, sponsor and start year (2-year window) | 0.040 | 0.684 | 0.825 | 0.886 | 0.942 | 0.968 | 0.983 | 0.335 |

![Precision of proposed links against the share of trials with a twin in the pool, for six feature sets, with the primary set in black. Precision rises steeply from low values at low prevalence and crosses 0.90 near 0.33 for the primary set; a shaded band marks the implied prevalence among trials without a known link, which sits on the crossing.](figures/fig2_precision_by_prevalence.png)

**Figure 2.** Precision against twin prevalence at the recall 0.8 operating point. The shaded band is the 95% bootstrap interval of the implied prevalence among trials without a known link; the dotted line is the break-even prevalence of the primary set.

**Sensitivity.** Across the six feature sets and three seeds, precision at prevalence 0.5 ranged from 0.832 to 0.944 and at 0.2 from 0.569 to 0.836; the word-overlap set was the weakest and adding sponsor and start year to titles changed little (Table 3). With each route as the only gold definition the primary set gave precision at prevalence 0.5 of 0.943 (route A), 0.937 (route B) and 0.944 (route C), and break-even prevalences of 0.329, 0.350 and 0.330.

**Time split.** Trials were split at the decision date 2025-02-07 (5,851 earlier trials for training, 2,504 later for testing). With the threshold fixed on the earlier trials, recall in the later trials was 0.841 and the false-positive rate 0.046; precision was 0.938 at prevalence 0.5 and 0.812 at 0.2, a drop of 0.005 from the cross-fitted figure at prevalence 0.5 (Table 4). The fixed threshold gave a higher recall than the 0.800 of the primary figure, so this comparison is not like for like. The protocol also planned a test at the later trials' own recall-0.8 point (threshold 1.841): there recall was 0.800, the false-positive rate 0.038, and precision 0.944 at prevalence 0.5 and 0.831 at 0.2, a difference of 0.001 from the cross-fitted figure at prevalence 0.5 (Table 4).

**Table 4.** Primary specification, cross-fitted and by time split (threshold fixed on the earlier trials, and the later trials' own recall-0.8 threshold).

| Evaluation | Trials | Recall | Removal false-positive rate | Precision at 0.5 | Precision at 0.2 |
|---|---|---|---|---|---|
| Cross-fitted, all trials with a known link (primary) | 8,355 | 0.800 | 0.039 | 0.943 | 0.829 |
| Later 30% by decision date, threshold fixed on the earlier 70% | 2,504 | 0.841 | 0.046 | 0.938 | 0.812 |
| Later 30% by decision date, own recall-0.8 threshold | 2,504 | 0.800 | 0.038 | 0.944 | 0.831 |

**Strata.** At the common threshold the matcher behaved differently by group (Table 5). The removal false-positive rate was 0.055 for industry sponsors and 0.009 for other sponsors, and 0.082 for phase III against 0.011 for phase I. Precision at prevalence 0.2 was 0.777 for industry and 0.711 for phase III. Recall was only 0.531 for phase I, so at this threshold the matcher misses almost half of the phase I trials that have a known twin.

**Table 5.** Matcher performance by sponsor class and phase at the common threshold (primary specification, cross-fitted). Groups with fewer than 200 trials with a known link are not shown.

| Group | Trials with a known link | Recall | Removal false-positive rate | AUC | Precision at 0.5 | Precision at 0.2 |
|---|---|---|---|---|---|---|
| Industry sponsor | 5,385 | 0.809 | 0.055 | 0.931 | 0.923 | 0.777 |
| Other sponsor | 2,970 | 0.784 | 0.009 | 0.967 | 0.983 | 0.949 |
| Phase I | 1,210 | 0.531 | 0.011 | 0.892 | 0.974 | 0.920 |
| Phase I/II | 877 | 0.823 | 0.022 | 0.960 | 0.964 | 0.896 |
| Phase II | 2,515 | 0.861 | 0.019 | 0.971 | 0.972 | 0.912 |
| Phase II/III | 299 | 0.856 | 0.033 | 0.952 | 0.952 | 0.856 |
| Phase III | 2,766 | 0.856 | 0.082 | 0.930 | 0.895 | 0.711 |
| Phase IV | 578 | 0.765 | 0.009 | 0.974 | 0.987 | 0.955 |

**Trials without a known link.** The model was refitted on all 8,355 trials with a known link and applied to the 4,757 without one. 1,419 of them (29.8%) had a best candidate above the threshold. Solving the share above the threshold for the prevalence of twins gives 0.341 (95% bootstrap interval 0.323 to 0.357), or about 1,622 of the 4,757 trials. At that prevalence the precision is 0.904, which is the break-even point (0.329) rather than clearly above it, and about 1,283 of the 1,419 proposals would be correct if the assumptions hold. The 50 pairs judged by the drafter (an AI) before the plan was frozen are not independent human validation and are not used here; the blinded sheet for human raters has not been filled.

**Reproducibility of the first run.** A first frozen run, which contained a non-deterministic tie-break in the mapping of 3-part numbers, gave 8,404 pairs and a primary precision of 0.941 at prevalence 0.5 against 0.943 (Supplement S3).

## Discussion

**Principal findings.** Two thirds of the trials in the public CTIS list (63.7%) carry a registrant-supplied link to an interventional ClinicalTrials.gov record, but the links are mostly one-directional: 21.1% of trials have links in both directions, 17.0% only in the CTIS record and 25.7% only in the ClinicalTrials.gov record. An analyst who follows only the NCT numbers listed in CTIS would find 38.1% of the trials, and one who follows only the ClinicalTrials.gov citations 46.7%. A title-and-sponsor matcher recovers known links well when judged on trials that all have a twin (precision 0.988 at recall 0.8), but that figure does not describe the task of searching the 4,757 trials without a known link, where some have no twin. With removal negatives, precision at recall 0.8 is 0.943 if half of the trials have a twin and 0.829 if one fifth do, and it reaches 0.90 only when about a third do. The prevalence implied for the unlinked trials is 0.341, so the matcher would operate at the break-even point, with no margin that this study can demonstrate.

**Comparison with earlier work.** For trials at German university medical centres, 17% of potential cross-registrations with the older EU register were linked by a number in both registries [4]; the 21.1% here is a different register, population and definition and is not a change over time. Earlier work found the title to be the most useful single field [2,3]; this study did not compare single fields, so it cannot confirm that. It shows only that the title alone carries most of the performance: the title-only matcher reaches precision 0.927 at prevalence 0.5, and sponsor and start year add 0.016. What is added is the CTIS era, a benchmark of 8,355 trials with known links, and the demonstration that the figure depends on how many of the trials being matched have a twin: the literal metric, as in an evaluation on known pairs alone, gives 0.988 where the prevalence-aware figure at prevalence 0.2 is 0.829.

**What the results do and do not show.** The completeness figure is the share of trials with a known link, not the share that should have one: a trial that was never registered in ClinicalTrials.gov, as may be the case for a single-country academic trial, has no link to make. The large gap by number of countries (83.1% against 48.2%) and by sponsor class (71.9% against 52.8%) fits that reading, but the study did not test it. The decline in completeness for decisions in 2025 and 2026 reflects, at least in part, less time to add links (and the CTIS-side link fell the most); the data cannot separate lag from a change in practice. Phase I trials were the hardest for the matcher (recall 0.531 at the common threshold), and phase III trials the least precise (false-positive rate 0.082). No industry-by-phase stratum was computed. Sibling studies of one programme looking alike may explain the phase III figure, but the study did not test this.

**Implications.** For evidence synthesis and registry monitoring, following identifier links alone leaves unseen the twins of about 1,622 of the 4,757 trials without a known link (the implied prevalence of 0.341, under the assumptions above). Matcher proposals at this threshold could be used to prioritise human checking, not to add links automatically. A stricter threshold trades recall for confidence: recall at precision 0.90 is 0.771 at prevalence 0.3 and 0.903 at 0.5.

## Limitations

1. **No independent human validation.** The blinded sheet of 110 pairs for two human raters exists but has not been filled. The only human-like check, 50 pairs judged by the drafter before the plan was frozen, is an AI judgement using fields the matcher also sees and is not independent human validation. Precision for the unlinked trials therefore rests on the removal-negative design and the prevalence step.
2. **Known links as gold.** Links are entered by registrants and are not audited (one probable year typo was found). Registrants who cross-reference may copy titles, so linked pairs may be easier than unlinked twins; recall on unlinked twins may then be lower than on known pairs.
3. **Removal negatives.** A trial with its known twin removed may still have an unlisted twin or a close sibling, which raises the false-positive rate; the removal design may also make negatives easier than the trials that really have no twin. The direction of the net bias is not known.
4. **Implied prevalence.** It assumes unlinked twins score like linked ones and unlinked trials without a twin score like removal negatives. Its interval is a bootstrap interval for sampling variation only and does not cover these assumptions. Because the implied prevalence (0.341) and its interval sit on the break-even prevalence (0.329), a modest violation of either assumption would move the matcher on either side of 0.90.
5. **Plan status and data re-use.** The plan was hashed after a kill test on the same raw data; the frozen run is not a replication on new data. A defect in frozen code (non-deterministic mapping of 3-part numbers) was found and handled by a hashed amendment; the first run is kept for comparison.
6. **Snapshots.** CTIS was pulled 8 to 9 days after the ClinicalTrials.gov snapshot; the pool is interventional records only; CTIS shows only public trials. A sensitivity analysis limited to trials authorised by the snapshot date changed the completeness figure by 0.1 percentage points (63.8% against 63.7%).
7. **Intervals.** Bootstrap intervals treat trials as independent although sponsors contribute many trials, so they are too narrow; seed-to-seed variation of the fold assignment was negligible.
8. **Scope of the matcher.** One model family and three kinds of feature; embeddings, enrolment, country and phase features were not tried. Search for prior work was incomplete (Supplement S4).
9. **Phase I recall.** At the common threshold the matcher recovers only about half of the phase I trials with a known twin, so the headline precision applies to the proposals it makes and not to the phase I trials it misses.

## Conclusion

About two thirds of public CTIS trials carry a registrant-supplied link to ClinicalTrials.gov, usually in one direction only, so following either set of identifiers alone leaves many links unseen. A title-and-sponsor matcher finds known links reliably, but when it must also decline to link trials without a twin, its precision at the prevalence implied for the unlinked trials is about 0.90 with no demonstrated margin. Human confirmation of proposed links, which has not yet been done, is needed before any claim that the missing links can be found automatically.

## Declarations

**Ethics.** Aggregate registry metadata only; no individuals studied. [OWNER TO CONFIRM: ethics statement wording.]

**Competing interests.** [OWNER TO CONFIRM] The owner is the editor of the journal to which this paper may be submitted and works for Cochrane; both must be declared. A handling editor independent of the owner must be named, and the owner must have no role in decisions on this paper.

**Funding.** [OWNER TO CONFIRM]

**Use of AI.** The analysis plan, code, tests, text and figures were produced by an AI assistant (Claude, Anthropic) under the owner's direction. All numbers are recomputed from saved results by a script. The AI assistant also judged a pilot sample of candidate pairs; this is not independent human validation. The owner is responsible for the content. [OWNER TO CONFIRM: wording.]

**Data and code availability.** Data: the CTIS public portal and the AACT flat files of ClinicalTrials.gov (both public); pull scripts, hash values of the raw files and a blinded human label sheet (without key) are in the repository; the raw pulls are not redistributed. Code: [OWNER TO CONFIRM: public repository address and archive DOI]. Terms of use of the CTIS and AACT data: [OWNER TO CONFIRM: wording].

**Author contributions.** [OWNER TO CONFIRM]

## References
1. Speich B, Gloy VL, Klatte K, Gryaznov D, Taji Heravi A, Ghosh N, et al. Reliability of Trial Information Across Registries for Trials With Multiple Registrations: A Systematic Review. JAMA Netw Open. 2021;4(11):e2128898. PMID: 34724557. doi:10.1001/jamanetworkopen.2021.28898
2. Kumari S, Mohan A, Saberwal G. Hidden duplicates: 10s or 100s of Indian trials, registered with ClinicalTrials.gov, have not been registered in India, as required by law. PLoS One. 2020;15(6):e0234925. PMID: 32559240. doi:10.1371/journal.pone.0234925
3. van Valkenhoef G, Loane RF, Zarin DA. Previously unidentified duplicate registrations of clinical trials: an exploratory analysis of registry data worldwide. Syst Rev. 2016;5(1):116. PMID: 27422636. doi:10.1186/s13643-016-0283-8
4. Fernandez L, Bascunan Atria E, Yerunkar SS, Salholz-Hillel M, Nachev V, Schorr SG, et al. Accounting for cross-registration in monitoring transparency in clinical trials: a cross-sectional study of trials at German university medical centres. BMJ Open. 2026;16(4):e105173. PMID: 42049315. doi:10.1136/bmjopen-2025-105173
5. Namiot ED, Smirnovová D, Sokolov AV, Chubarev VN, Tarasov VV, Schiöth HB. The international clinical trials registry platform (ICTRP): data integrity and the trends in clinical trials, diseases, and drugs. Front Pharmacol. 2023;14:1228148. PMID: 37790806. doi:10.3389/fphar.2023.1228148
6. Fleminger J, Goldacre B. Prevalence of clinical trial status discrepancies: A cross-sectional study of 10,492 trials registered on both ClinicalTrials.gov and the European Union Clinical Trials Register. PLoS One. 2018;13(3):e0193088. PMID: 29513684. doi:10.1371/journal.pone.0193088
7. Borah R, Samanta AD, Mendiratta J, Mishra M, Saberwal G. Identifying trials run in India that are registered in other clinical trial registries: a cross-sectional study. BMC Med Res Methodol. 2024;24(1):201. PMID: 39266975. doi:10.1186/s12874-024-02336-w
8. von Elm E, Altman DG, Egger M, Pocock SJ, Gøtzsche PC, Vandenbroucke JP. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. PLoS Med. 2007;4(10):e296. PMID: 17941714. doi:10.1371/journal.pmed.0040296
9. Benchimol EI, Smeeth L, Guttmann A, Harron K, Moher D, Petersen I, et al. The REporting of studies Conducted using Observational Routinely-collected health Data (RECORD) statement. PLoS Med. 2015;12(10):e1001885. PMID: 26440803. doi:10.1371/journal.pmed.1001885
10. European Medicines Agency. Clinical Trials Information System public portal. https://euclinicaltrials.eu/. Accessed 26 December 2026.
11. Clinical Trials Transformation Initiative. Aggregate Analysis of ClinicalTrials.gov (AACT) database. https://aact.ctti-clinicaltrials.org/. Accessed 26 December 2026.
