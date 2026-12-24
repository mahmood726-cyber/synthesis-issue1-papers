# Protocol: how often can a posted primary outcome on ClinicalTrials.gov be entered into a meta-analysis?

Fixed 16 December 2026, before any outcome of this study was computed. Hash in PROTOCOL.sha256. A hash kept with the file has no independent timestamp; publishing the plan before the analysis provides one.

## 0. What was known when this was written
- A novelty check in PubMed and Consensus, then of the papers citing the two closest studies (Europe PMC, OpenAlex) and of preprints (Europe PMC, arXiv). No registry-wide study of this question was found. The closest study (PMID 27899150, abstract read) found, for the first primary outcome of 2,823 phase 3 or 4 superiority trials in 2015, that 1,400 had a posted estimate or p-value and that a p-value could be computed from arm results for 929 of the other 1,423.
- From a companion study by the same group on within-record consistency, on the same snapshot: 48,769 trials; 107,211 primary outcomes, of which 35,090 (32.7%) had any posted statistical analysis; 20,920 trials (42.9%) had at least one; of 66,125 analyses, 19,995 gave no effect type, 25,648 were classed as differences and 9,396 as ratios. These limit one of the two routes below and were known before the rules were written.
- For this study: the registry's lists of allowed values, and the field names of three records (NCT02707965, NCT01198600, NCT03150407). Only field names were displayed. No rule below has been run on any record.

## 1. Question
In what share of randomised trials with posted results does the structured record give, for the first listed primary outcome, a between-group effect and its standard error without any outside figure or assumed value?

This is about record content. It does not say whether a particular meta-analysis can be done (that also needs comparable trials, outcomes and posting), nor whether the values are correct.

## 2. Data and cohort
- ClinicalTrials.gov API v2: interventional, randomised, results posted. The snapshot of the companion study is reused (data time stamp 2026-12-15T10:00:05, 48,769 records), after checking every file against its recorded SHA-256. No new download. Current versions only.
- **Unit:** one trial. **Outcome examined:** the first outcome measure of type PRIMARY in the results section, in posted order.
- **Excluded from the denominator:** records with no primary outcome measure in the results section (counted and reported). Outcomes not yet posted, single-group outcomes and unusable ones stay in the denominator.

## 3. What "usable" means
This definition is given to the human checkers and implemented in code. An outcome is **usable** if at least one pair of groups has route A or route B.

**Route A, a posted between-group analysis.** The analysis compares exactly two groups, states a type that is a difference or a ratio, gives a readable estimate, and either (i) a two-sided confidence interval of stated level with both limits, or (ii) for a difference, a standard error. A p-value alone is not enough.

**Route B, arm results.** Two groups each have, in at least one row (a class and category, for example one time point or one response category), all of:
- *Binary:* a number of participants with the event and the number analysed; or a percentage or proportion of participants and the number analysed.
- *Continuous:* a mean or least-squares mean with a standard deviation, standard error, or 80%, 90%, 95%, 97.5% or 99% confidence interval, and the number analysed.
- *Geometric or log mean:* with a geometric coefficient of variation, standard deviation, standard error or one of those intervals, and the number analysed.

**Not usable:** medians with ranges or quartiles; values with no dispersion; time-to-event and rate outcomes without a route A analysis; anything that needs a figure from free text, a publication or a plot, or an assumed standard deviation, correlation or distribution.

**Route B does not apply** to crossover trials (paired data) or where the units analysed are not participants.

## 4. Frozen code rules
- **Numbers** are read as in the companion study: sign, digits, thousands commas, decimal point, scientific notation. Anything else is unreadable and treated as absent. Participant counts are non-negative integers.
- **Groups:** identified by group id. A group whose title matches `\b(total|overall|combined|pooled)\b`, or begins with the word "all", cannot be in a pair.
- **Analysis type** (from `paramType`, case ignored): *ratio* if it contains "ratio", "relative risk" or "gmr", or is exactly "hr", "or" or "rr"; otherwise *difference* if it contains "diff"; otherwise unknown. Anything containing "ratio" is a ratio even if it also contains "diff". A missing type is unknown.
- **Route A:** `groupIds` has two different ids; type is ratio or difference; `paramValue` readable; and either `ciNumSides` TWO_SIDED, `ciPctValue` readable and between 50 and 99.9, `ciLowerLimit` and `ciUpperLimit` readable with lower below upper (for ratios, lower above 0); or type is difference, `dispersionType` is a standard error and `dispersionValue` is above 0. Estimate and limits are not checked against each other.
- **Denominator:** the class denominator if given, otherwise the measure denominator; its units must be "Participants".
- **Binary:** `COUNT_OF_PARTICIPANTS`, count from 0 to the denominator; or `NUMBER` whose unit, lower-cased and trimmed, matches `^(percentage|percent|%|proportion) of (participants|patients|subjects)$` with value from 0 to 100 (0 to 1 for proportion); or `NUMBER` with unit exactly "participants" or "patients" and a whole value from 0 to the denominator.
- **Continuous:** `MEAN` or `LEAST_SQUARES_MEAN` with `STANDARD_DEVIATION` or `STANDARD_ERROR` (spread 0 or more, not both arms 0), or a listed confidence interval (both limits readable). Denominator at least 2.
- **Geometric or log:** `GEOMETRIC_MEAN`, `GEOMETRIC_LEAST_SQUARES_MEAN` or `LOG_MEAN` with `GEOMETRIC_COEFFICIENT`, `STANDARD_DEVIATION`, `STANDARD_ERROR` or a listed interval. For geometric means the value, and any lower limit, must be above 0.
- **Comparator identified** (secondary): both group titles equal an arm label after lower-casing and removing non-alphanumeric characters, and exactly one of the two arms has type ACTIVE_COMPARATOR, PLACEBO_COMPARATOR, SHAM_COMPARATOR or NO_INTERVENTION.

Order of work: write and test the code on hand-written records (for each rule one case that passes and one that fails); run parsing only and fix only reading errors, logged; record the SHA-256 of the code; run the rules once; draw the sample; human check; analysis. After freezing, only a demonstrable programming error may be fixed, reported with results before and after.

## 5. Primary outcome
The share of eligible trials whose first primary outcome **a person judges usable** under section 3.

The code alone does not give the primary figure. It sorts every trial into three strata, and people judge a random sample from each:
- **A:** code finds route A (with or without route B);
- **B:** code finds route B only;
- **N:** code finds neither.

## 6. Human check (at most 2 hours per person)
- **Who:** two people who have extracted data for a meta-analysis and did not write the code. No AI assistance in judging.
- **Sample:** 35 trials per stratum, drawn with `random.Random(f"39-{stratum}").sample` from NCT numbers sorted in each stratum. If a stratum has fewer than 35, all are taken.
- **Load:** in each stratum 5 trials are judged by both and 15 by each person alone: 105 trials, **60 per person**, at about 2 minutes each. For a shared trial, the verdict of one checker, chosen at random in advance, enters the primary estimate.
- **Order:** strata are interleaved in random order, so that an unfinished sheet is still a random sample in each stratum. A checker stops at 2 hours.
- **Sheet:** for each trial, the design model, arm labels and types, and the first primary outcome as posted (title, units, measure and dispersion type, groups, denominators, values, analyses), with a link to the record. The code's stratum is not shown.
- **Questions:** (1) Usable under section 3? Yes, no, cannot decide. (2) If yes: by a posted analysis, arm results, or both. (3) If yes: is it clear which group is the control?
- **Practice:** written instructions with examples on invented records. No sampled record is used for practice.
- An AI assistant may prepare the sheets and gives no verdict.

## 7. Analysis
- W_h is the stratum's share of eligible trials; x_h of n_h judged trials are usable. "Cannot decide" counts as not usable.
- **Estimate:** p = sum of W_h x_h / n_h.
- **95% interval:** p plus or minus 1.96 times the square root of the sum of W_h² q_h (1 − q_h) / n_h, where q_h = (x_h + 1)/(n_h + 2), cut to 0-1. The added counts keep the interval from collapsing when a stratum is all yes or all no. With 35 per stratum the half-width is expected to be about 4 to 8 percentage points.
- If any stratum has fewer than 25 judged trials, the estimate is labelled provisional.
- **Code accuracy:** share confirmed in A and B, and share judged usable in N, each with an exact 95% interval; weighted sensitivity and predictive value. If weighted sensitivity or predictive value is below 0.90, code-based breakdowns are labelled unreliable.
- **Agreement:** the number of agreeing verdicts among the 15 shared trials. Too few for a useful kappa; none will be given.

**Secondary (code-based, descriptive, no tests):** share by route; by measure type; by phase, lead sponsor class, year results were first posted (to 2012, 2013-2016, 2017-2019, 2020 on) and design model; share with comparator identified; share of trials with any usable primary outcome; share of all primary outcomes usable.

**Secondary (human-based):** share usable with a clear control group, weighted as above.

**Sensitivity analyses, all reported:**
- human: "cannot decide" counted as usable; the other checker's verdict for shared trials;
- code: one row only (one class, at most two categories); no percentage rule; no least-squares means; medians with quartiles or range allowed; an estimate with an exact p-value allowed; unknown analysis types allowed; crossover trials removed from the denominator; phase 3 and 4 trials only (a rough comparison with the 2015 study, whose selection cannot be reproduced).

## 8. How the result will be read, including a null
There is no hypothesis test. Fixed in advance:
- If the interval includes 82% (our sum of the 2015 figures), the paper says the registry-wide picture does not differ detectably from what was reported for late-phase superiority trials, and that the contribution is confirmation and the breakdowns only. **This is the null result.** The definitions differ, so it is not a test of change over time.
- If the interval lies above 82% or below it, the difference is described with the definitional reasons it may arise; no trend is claimed.
- If the upper limit is below 50%, the paper says registry records alone give the needed values for only a minority of trials.
- If the code fails the 0.90 mark, the breakdowns are not presented as findings.

A low share is reported as found. It is not evidence of non-compliance: posting an analysis is often optional, and medians are legitimate summaries.

## 9. Limitations
- Usable is not correct. Agreement between values is outside this study, and no comparison with publications is made.
- First primary outcome only; a meta-analyst may want another.
- Least-squares means with standard errors give an approximate standard error of the difference.
- A row or category that is usable arithmetically may not be the one a review wants.
- Usability does not mean the groups or direction can be matched to a review's comparison.
- Two checkers, a small shared set, and a small sample per stratum; the checkers see the sheet, not the whole record.
- Randomised trials with posted results only; nothing about trials without results.
- The snapshot and some figures on posted analyses were already seen in the companion study.
- The novelty search was limited, and a 2016 study had already covered much of the question for late-phase trials.

## 10. Reporting
STROBE where it applies to a study of records. No sponsor or trial is named in the paper. Public aggregate registry data, no participant-level data. Attribute ClinicalTrials.gov, give access date and data time stamp, check the terms of use before release. Disclose AI assistance in design, code and drafting. Disclose the companion study and the shared snapshot in the manuscript and cover letter.
