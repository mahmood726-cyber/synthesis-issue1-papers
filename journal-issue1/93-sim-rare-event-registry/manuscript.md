# Does registry-calibrated zero structure change which rare-event meta-analysis estimator looks acceptable? A known-truth simulation

**Article type:** Original research (simulation study, ADEMP reporting).

**Authors:** [OWNER TO CONFIRM: names, affiliations, ORCID]

## Abstract

**Background.** Simulation studies of rare-event meta-analysis methods usually set control risks and zero-event shares by hand. We asked whether calibrating arm sizes and zero-event structure to ClinicalTrials.gov results changes the ranking of estimators or their failure rates, compared with a conventional grid.

**Methods.** Known-truth simulation. Calibration used two-arm randomised trials in the AACT snapshot of 17 December 2026 (17,091 serious-event trials, of which 46.9% reported no events in either arm). A logit-normal risk model with a structural-zero share reproduced the registry zero shares; a logit-normal alone did not. Seven estimators (Peto, Mantel-Haenszel, two inverse-variance methods with 0.5 corrections including REML with Hartung-Knapp-Sidik-Jonkman intervals, fixed-effect inverse variance with 0.5 added everywhere, a fixed-effect exact conditional likelihood, a binomial-normal mixed model) were run in 144 cells (nine scenarios by 16 settings; log odds ratio 0 or 0.7, tau 0 or 0.5, 3 to 20 trials), 2,000 replicates per cell (200 for the mixed model). The plan was hashed after an exploratory first run; it is not a pre-registration.

**Results.** The ranking of methods by coverage gap among non-failed fits agreed between the registry-calibrated and conventional scenarios (Kendall tau-b 0.81 at tau 0 and 0.90 at tau 0.5), about as well as two halves of the same replicates agreed (0.71 and 0.90). Failure rates did not agree: the largest difference was 16.1 points (HKSJ 16.3% against 0.3%; mixed model 15.2% against 0.2%; Mantel-Haenszel 5.9% against 0.3%). In a post hoc analysis that counted failures as misses, rank agreement fell to -0.14 and 0.43. At tau 0.5 no method passed the acceptability rule in any registry cell. A common-event control missed the frozen point-value rule in 3 of 28 rows, all within Monte Carlo error or classed indeterminate.

**Conclusions.** In this grid registry-calibrated zero structure changed failure rates and absolute coverage more than the ranking of the seven methods, provided failed fits were set aside. The findings apply to the methods run and to our choice of conventional grid; newer methods, the risk difference and random-effects exact conditional likelihood were not run.

**Keywords:** rare events; meta-analysis; simulation; ClinicalTrials.gov; zero-event studies; Peto; Mantel-Haenszel; Hartung-Knapp

## Background

Meta-analyses of rare adverse events contain trials with zero events in one or both arms. Many estimators exist, and many simulation studies compare them [1][5][7], and one compares the Peto odds ratio with the ordinary odds ratio estimator [6]. Empirical studies applied several methods to large sets of Cochrane meta-analyses [2-4], which shows how much results differ on real data but cannot say which method is closer to the truth. Protocols of safety meta-analyses seldom state how rare events will be handled [8]. A simulation has a known truth, but its answer depends on the settings chosen for control risk, arm size and the share of trials without events. Those settings are normally set by hand.

Trial registries now provide arm sizes and event counts for tens of thousands of two-arm trials. They can anchor the simulation to what trials actually report. They cannot identify the true effect size, the heterogeneity between trials or the number of trials in a meta-analysis, and registry trials are not meta-analyses. This study uses the registry only for what it can supply: arm sizes, the spread of event risks and the share of trials with no events. Our question was narrow: does anchoring the simulation to those registry features change the ranking of estimators, their failure rates, or the share of settings in which they are acceptable, compared with a conventional grid? A null answer was possible and would be reported as such.

## Methods

**Design and reporting.** Known-truth simulation reported by the aims, data-generating mechanisms, estimands, methods and performance measures (ADEMP) scheme [9]. The analysis plan (PROTOCOL.md) and the code were frozen and hashed on 26 December 2026, after an exploratory first run whose numbers the author had seen (PROTOCOL_POSTHOC.md lists them, with every change made afterwards). The design is therefore informed by that run and is not blind. Three post hoc analyses were added after the frozen results were seen; their plan was hashed before they were run (PROTOCOL_POSTHOC_2.md).

**Registry data and calibration.** We used the ClinicalTrials.gov results database as distributed by AACT [10], snapshot of 17 December 2026, table of reported adverse-event totals, serious events and all-cause deaths. Trials were randomised, parallel, interventional, with one experimental and one comparator group (specification D). Arm order within a trial follows the registry group code, so the control arm is not identified, and we assumed both arms of a trial share one risk. We fitted by marginal maximum likelihood either a logit-normal distribution of trial risk, or the same distribution plus a probability that a trial reports no events in both arms whatever its risk (a structural-zero share). Fits were checked against observed double-zero and single-zero shares.

**Scenarios.** Four registry-calibrated scenarios resampled arm sizes from the registry: serious events with structural zeros (the primary scenario, REG_serious), all-cause deaths with structural zeros, serious events with both arms of at least 10 participants, and serious events without structural zeros. The conventional grid had a fixed control risk of 0.01, 0.03 or 0.10 in every trial, equal arm sizes drawn uniformly from 30 to 300, and no structural zeros; these values are the author's choice, not a summary of published simulations. A further fixed-risk scenario (0.03) used registry arm sizes to separate the effect of arm sizes from the effect of zero structure. A common-event control (risk 0.20) served as a positive control. In every scenario the trial-specific log odds ratio was theta plus tau times a standard normal draw, with theta 0 or 0.7, tau 0 or 0.5, and 3, 6, 10 or 20 trials per meta-analysis. That makes 9 scenarios by 16 settings, or 144 cells, with 2,000 replicates per cell for closed-form methods; the mixed model was fitted to the first 200 replicates of cells with at most 10 trials. Seeds were fixed by cell index. The true value for bias and coverage is theta.

**Estimators.** (1) Peto; (2) Mantel-Haenszel without correction; (3) inverse variance with 0.5 added to the cells of trials with a zero cell, trials with no events in either arm dropped, DerSimonian-Laird heterogeneity; (4) the same data with REML heterogeneity and Hartung-Knapp-Sidik-Jonkman intervals [11] on t with (usable trials minus 1) degrees of freedom, unfloored as implemented in metafor [12]; with one usable trial (zero degrees of freedom) the fit is counted as a failure; (5) fixed-effect inverse variance with 0.5 added to every cell of every trial; (6) a fixed-effect exact conditional likelihood (noncentral hypergeometric), hand-coded; (7) a binomial-normal mixed model (random study intercepts and treatment effect, maximum likelihood; metafor [12]). A fit that errors, does not converge or returns a non-finite estimate or standard error is a failure. Failures are counted, never dropped from the failure rate. The random-effects exact conditional likelihood took about 16 seconds per fit in a timing test and did not converge, so it was dropped.

**Outcomes and rules.** Per cell and method: failure rate, bias, root mean squared error, coverage of the 95% interval among non-failed fits, with Monte Carlo errors. A cell-method was classed pass if the bias was within 0.05, coverage within 0.93 to 0.97 and failure at most 5%, each judged with a 1.96 Monte Carlo error margin; fail if clearly outside any of them; otherwise indeterminate. Methods were ranked by the mean absolute gap between coverage and 0.95 over the cells with 3, 6 or 10 trials (six cells per tau). The primary estimand was the Kendall tau-b between the ranking in the primary registry scenario and in the conventional grid (mean over its three scenarios), at tau 0 and tau 0.5. The wording rule fixed in advance: if Kendall tau-b was at least 0.9 at both tau values and no method's mean failure rate differed by 2 points or more, we would report that registry anchoring did not change the conclusions. A split-half comparison (odd versus even replicates) gave a noise floor for the ranking.

**Validation.** Peto, Mantel-Haenszel, DerSimonian-Laird, the HKSJ standard error and the exact conditional likelihood were re-coded by hand and compared with metafor 5.2.1 (and, for the conditional likelihood, with its CM.EL model, which uses the BiasedUrn package 2.0.12) at a tolerance of 1e-6. Controls: a common-event scenario in which all methods should be unbiased with near-nominal coverage at tau 0 and the fixed-effect methods should undercover at tau 0.5; the known shrinkage of the 0.5-to-all correction; and a comparison of generated zero shares with the registry.

**Software.** R 4.6.0, metafor, BiasedUrn (validation only); Python 3.13 with pandas and scipy for the analysis. No participant data were used.

## Results

**Registry calibration.** After the restrictions, the registry held 17,091 trials for serious events and 10,980 trials for all-cause deaths (Table 1). A logit-normal model alone did not reproduce the zero structure: it gave 29.6% double-zero trials against 46.9% observed, and 22.5% single-zero against 11.1% observed for serious events. Adding a structural-zero share reproduced both. The fitted share was 38% of the trials for serious events and 57% of all-cause-death trials. The simulated generator reproduced the registry double-zero share at the null, 45.3% versus 46.9% for serious events and 66.4% versus 67.6% for deaths, both within the 3-point limit set in the plan.

**Table 1. Registry zero structure, fitted models and generated data (specification D).**

| Outcome (specification D) | Trials | Observed double-zero | Observed single-zero | Logit-normal only: double-zero / single-zero | With structural zeros: double-zero / single-zero | Fitted structural-zero share | Simulated double-zero / single-zero at the null |
|---|---|---|---|---|---|---|---|
| Serious events | 17,091 | 46.9% | 11.1% | 29.6% / 22.5% | 45.8% / 10.1% | 38.1% | 45.3% / 10.0% |
| All-cause deaths | 10,980 | 67.6% | 9.4% | 57.0% / 18.8% | 66.0% / 8.1% | 57.2% | 66.4% / 7.7% |

**Validation and controls.** All hand-coded estimators agreed with metafor to within 4.4e-08 (largest difference over all checks; supplement Table S4), and the HKSJ implementation in metafor matched the unfloored formula. The standard error of the exact conditional likelihood differed from metafor's CM.EL by 1.9e-04; metafor's value is a numerical Hessian, and the hand-coded value matched a finite-difference curvature of the same likelihood. A table with a single usable trial gave a failure, not a missing coverage value. The shrinkage control behaved as expected: bias -0.176 for the 0.5 correction against 0.023 for Mantel-Haenszel in the 1% risk scenario. In the common-event control, the four fixed-effect methods covered under 90% at tau 0.5. At tau 0 the frozen rule (every method with bias within 0.05 and coverage 0.93 to 0.97) was not met: 3 of 28 rows missed it by point value, the DerSimonian-Laird interval (coverage 0.973) and the mixed model (coverage 0.985 and 0.915, 200 replicates). Under the Monte Carlo-aware class rule, 16 passed and 12 were indeterminate and none failed (post hoc P2). By the frozen wording we therefore state that the control was not fully met; we read the misses as sampling error, mostly of the 200-replicate mixed model, and not as a failure of the closed-form methods, but this is a reading and not a result.

**Ranking.** The ranking of the seven methods by coverage gap among non-failed fits was similar in the registry scenario and the conventional grid (Tables 2 and 3): Kendall tau-b was 0.81 at tau 0 and 0.90 at tau 0.5. The split-half noise floor was 0.71 and 0.90 within the registry scenario (0.81 and 1.00 within the conventional grid), so the registry-versus-conventional agreement was of the same size as agreement between halves of the same simulation. At tau 0 all methods had mean gaps of 2.5 points or less in both settings. At tau 0.5 the gaps were larger in the registry scenario for every method (Table 2): for example Peto 22.6 against 12.8 points and the mixed model 18.7 against 6.4. REML with HKSJ had the smallest gap at tau 0.5 in both settings and DerSimonian-Laird the second smallest.

**Table 2. Failure rate and mean coverage gap (percentage points from 95%) over cells with 3, 6 or 10 trials; registry = REG_serious, conventional = mean of CONV_p01, CONV_p03, CONV_p10.**

| Method | Failure, registry | Failure, conventional | Gap at tau 0, registry | Gap at tau 0, conventional | Gap at tau 0.5, registry | Gap at tau 0.5, conventional |
|---|---|---|---|---|---|---|
| Peto | 3.2% | 0.0% | 0.9 | 0.7 | 22.6 | 12.8 |
| Mantel-Haenszel | 5.9% | 0.3% | 1.0 | 0.6 | 22.8 | 13.4 |
| IV 0.5, DerSimonian-Laird | 3.2% | 0.0% | 2.2 | 2.5 | 9.3 | 3.2 |
| IV 0.5, REML with HKSJ | 16.3% | 0.3% | 0.7 | 0.6 | 5.0 | 0.7 |
| Fixed-effect IV, 0.5 to all | 0.0% | 0.0% | 1.9 | 1.8 | 18.5 | 10.2 |
| Exact conditional likelihood (fixed effect) | 5.9% | 0.3% | 1.0 | 0.6 | 22.8 | 13.6 |
| Binomial-normal mixed model | 15.2% | 0.2% | 1.2 | 1.3 | 18.7 | 6.4 |

**Failure rates.** Failure rates differed much more than ranks. The largest difference was 16.1 points: HKSJ failed in 16.3% against 0.3% of fits, the mixed model in 15.2% against 0.2%, Mantel-Haenszel and the exact conditional likelihood in 5.9% against 0.3%, and Peto and the DerSimonian-Laird method in 3.2% against 0.0%. The failures of HKSJ were concentrated at small k: 41% of HKSJ fits failed at k = 3, because at most one trial in the meta-analysis had any events. In the death scenario the mixed model failed in 38% of fits (supplement Table S2) and, among converged fits, had a mean absolute bias of 0.57 (mean over cells). By the rule fixed in advance, the failure-rate condition was not met, so the paper does not report that anchoring left conclusions unchanged.

**Table 3. Agreement between rankings of the seven methods (Kendall tau-b).**

| Comparison | tau 0 | tau 0.5 |
|---|---|---|
| Registry versus conventional, coverage gap among non-failed fits, seven methods (frozen primary) | 0.81 | 0.90 |
| Noise floor: half A versus half B of the replicates, registry | 0.71 | 0.90 |
| Noise floor: half A versus half B, conventional grid | 0.81 | 1.00 |
| Post hoc P3: six closed-form methods, same measure | 0.73 | 1.00 |
| Post hoc P1: seven methods, failures counted as misses | -0.14 | 0.43 |
| Post hoc P1 and P3: six closed-form methods, failures counted as misses | -0.20 | 0.73 |

**Post hoc analyses.** Because the frozen ranking ignores failed fits, the registry scenario could look better for a method that often fails (REML with HKSJ had the smallest gap at tau 0.5 while failing in 16.3% of registry fits). Counting a failure as a non-covering interval (P1), the ranking agreement between registry and conventional scenarios fell to -0.14 at tau 0 and 0.43 at tau 0.5 (Table 3). Restricting to the six closed-form methods (P3) gave 0.73 and 1.00 on the frozen measure, and -0.20 and 0.73 with failures as misses. So the stability of the ranking holds for non-failed fits and does not hold once failures are counted. These analyses were chosen after the frozen results were seen.

**Acceptability.** In the registry scenario at tau 0, Peto, Mantel-Haenszel and the exact conditional likelihood passed in 50% of cells, HKSJ in 33%, and the others in none or few (Table 4). In the conventional grid Peto passed in 72% of cells and Mantel-Haenszel in 89%. At tau 0.5, 0 of 7 methods passed any cell at tau 0.5 in the registry scenario; in the conventional grid only HKSJ (56% of cells) and DerSimonian-Laird (6%) passed some. Of the 458 method-cells classed fail (of 756, with 160 pass and 138 indeterminate), 137 failed on a failure rate above 5%, 335 on coverage whose interval lay wholly outside 0.93 to 0.97 (299 below 0.93 and 36 above 0.97), and 121 on bias above 0.05 (46 on bias alone); the reasons overlap (Figure 1).

**Table 4. Share of cells classed pass (cells with 3, 6 or 10 trials).**

| Method | tau 0, registry | tau 0, conventional | tau 0.5, registry | tau 0.5, conventional |
|---|---|---|---|---|
| Peto | 50% | 72% | 0% | 0% |
| Mantel-Haenszel | 50% | 89% | 0% | 0% |
| IV 0.5, DerSimonian-Laird | 0% | 0% | 0% | 6% |
| IV 0.5, REML with HKSJ | 33% | 78% | 0% | 56% |
| Fixed-effect IV, 0.5 to all | 0% | 33% | 0% | 0% |
| Exact conditional likelihood (fixed effect) | 50% | 89% | 0% | 0% |
| Binomial-normal mixed model | 0% | 0% | 0% | 0% |

![Figure 1. Failure rate (left) and mean coverage gap at tau 0.5 (right) for the seven methods in the registry-calibrated scenario REG_serious and in the conventional grid (mean over three scenarios), cells with 3, 6 or 10 trials.](figures/fig1.png)

*Figure 1 alt text: two dot plots with the seven methods on the vertical axis. Left, failure rate in percent: registry-calibrated points lie at 0 to 16 percent, conventional points near 0. Right, coverage gap at tau 0.5 in percentage points: registry points lie at 5 to 23, conventional points at 1 to 14, so every method sits further from 95 percent coverage in the registry scenario.*

**Other scenarios.** The other scenarios gave rank agreement with the primary registry scenario between 0.33 and 0.81 at tau 0 and between 0.71 and 1.00 at tau 0.5 (supplement Table S1), and failure rates followed the amount of zero structure (supplement Table S2), highest in the death scenario. The scenario with registry arm sizes but fixed risk (CONVREGSIZE_p03) failed less than the registry scenarios and, at tau 0.5, had larger gaps than CONV_p03 for most methods (supplement Table S3), so arm sizes alone explain part of the difference in coverage and little of the difference in failure.

## Discussion

In this grid, calibrating the simulation to registry arm sizes and zero structure changed how often the estimators failed and how far their coverage was from 95%, and changed little the order of the methods by coverage among fits that did not fail. The agreement of the rankings (0.81 and 0.90) was within what two halves of the same simulation showed, so we cannot say the ranking differs. The conclusion changes if failures count: when a failed fit is a missed interval, the ranking changes. The way failures are treated is therefore as consequential as the choice of grid. That choice was not specified in advance for the ranking, and the second analysis is post hoc.

Two features of the registry matter. First, a logit-normal distribution of risk does not reproduce the zero structure; a share of trials with no events in both arms, whatever their risk, was needed. That share is a modelling choice: it may reflect events not collected or not posted, and we cannot tell. Second, the zero structure makes many tables uninformative at small k, which is where the HKSJ rule (one usable trial means failure) and the mixed model fail. The finding that no method reached acceptable coverage with at most 10 trials and tau 0.5 in the registry scenario was not compared claim by claim with earlier simulation studies [1][5][7], which used other settings, and the conventional grid shows the same for all but HKSJ and, in a few cells, DerSimonian-Laird. Existing real-data studies [2-4] show how results differ across methods in Cochrane reviews. This study offers known truth with registry-realistic zero structure, for the seven methods run.

What this study does not show: it does not show that any newer method is better or worse, it does not cover the risk difference, and it does not compare with a conventional grid other than the one we chose. A different conventional grid (other risks, unequal arms) could agree more or less with the registry scenario.

### Limitations

(1) Registry trials are not meta-analyses; true effect, tau and the number of trials per meta-analysis are set by design, not estimated. (2) Structural zeros are a modelling choice and the fit is marginal; arms are assumed to share one risk, which is the null, and the control arm is not identified. (3) The conventional grid is our choice, so the ranking comparison is conditional on it. (4) The mixed model has 200 replicates (coverage Monte Carlo error about 0.015) and is not run at 20 trials; it is the main source of control misses. (5) The seven methods have different targets under heterogeneity (a conditional effect for the mixed model and the exact conditional likelihood, weighted averages for the others), and this is not corrected. (6) The plan was written after an exploratory run, so the design is not blind, and the post hoc analyses are labelled. (7) The novelty search used PubMed and Europe PMC titles only; Embase, Scopus and Google Scholar were not searched (NOVELTY.md). (8) The random-effects exact conditional likelihood, beta-binomial and zero-inflated models, Bayesian methods, pseudo-data augmentation, any method published in 2025 or 2026, and the risk difference were not run. (9) The frozen common-event control was not fully met (above). (10) Only one run of the whole simulation exists; a second run with other seeds was not done.

## Declarations

**Ethics.** Aggregate registry counts and simulated data only; no individuals studied. [OWNER TO CONFIRM: ethics statement wording.]

**Competing interests.** [OWNER TO CONFIRM] The owner is the editor of the journal to which this paper may be submitted and works for Cochrane; both must be declared. A handling editor independent of the owner must be named, and the owner must have no role in decisions on this paper.

**Funding.** [OWNER TO CONFIRM]

**Use of AI.** The analysis plan, code, tests, text and figures were produced by an AI assistant (Claude, Anthropic) under the owner's direction. All numbers are recomputed from saved results by a script. The owner is responsible for the content. [OWNER TO CONFIRM: wording.]

**Data and code availability.** Registry data: AACT, snapshot of 17 December 2026 (open); the two trial-level tables built from it (arm sizes and event counts per trial) are in the study folder, as are the code, the hashed plan files, the per-cell simulation results and the validation output. Code and archive: [OWNER TO CONFIRM: public repository address and archive DOI]. AACT terms of use: [OWNER TO CONFIRM: wording].

**Author contributions.** [OWNER TO CONFIRM]

## References
1. Bradburn MJ, Deeks JJ, Berlin JA, Russell Localio A. Much ado about nothing: a comparison of the performance of meta-analytical methods with rare events. Stat Med. 2007;26(1):53-77. PMID: 16596572. doi:10.1002/sim.2528
2. Ren Y, Lin L, Lian Q, Zou H, Chu H. Real-world Performance of Meta-analysis Methods for Double-Zero-Event Studies with Dichotomous Outcomes Using the Cochrane Database of Systematic Reviews. J Gen Intern Med. 2019;34(6):960-968. PMID: 30887438. doi:10.1007/s11606-019-04925-8
3. Schulz M, Kramer M, Kuss O, Mathes T. A re-analysis of about 60,000 sparse data meta-analyses suggests that using an adequate method for pooling matters. Res Synth Methods. 2024;15(6):978-987. PMID: 39136358. doi:10.1002/jrsm.1748
4. Tsujimoto Y, Tsutsumi Y, Kataoka Y, Shiroshita A, Efthimiou O, Furukawa TA. The impact of continuity correction methods in Cochrane reviews with single-zero trials with rare events: A meta-epidemiological study. Res Synth Methods. 2024;15(5):769-779. PMID: 38750630. doi:10.1002/jrsm.1720
5. Jansen K, Holling H. Random-effects meta-analysis models for the odds ratio in the case of rare events under different data-generating models: A simulation study. Biom J. 2023;65(3):e2200132. PMID: 36216590. doi:10.1002/bimj.202200132
6. Brockhaus AC, Grouven U, Bender R. Performance of the Peto odds ratio compared to the usual odds ratio estimator in the case of rare events. Biom J. 2016;58(6):1428-1444. PMID: 27546483. doi:10.1002/bimj.201600034
7. Hodkinson A, Kontopantelis E. Applications of simple and accessible methods for meta-analysis involving rare events: A simulation study. Stat Methods Med Res. 2021;30(7):1589-1608. PMID: 34139915. doi:10.1177/09622802211022385
8. Zhou Y, Zhu B, Lin L, Kwong JSW, Xu C. Protocols for meta-analysis of intervention safety seldom specified methods to deal with rare events. J Clin Epidemiol. 2020;128:109-117. PMID: 32987158. doi:10.1016/j.jclinepi.2020.09.023
9. Morris TP, White IR, Crowther MJ. Using simulation studies to evaluate statistical methods. Stat Med. 2019;38(11):2074-2102. PMID: 30652356. doi:10.1002/sim.8086
10. Tasneem A, Aberle L, Ananth H, Chakraborty S, Chiswell K, McCourt BJ, et al. The database for aggregate analysis of ClinicalTrials.gov (AACT) and subsequent regrouping by clinical specialty. PLoS One. 2012;7(3):e33677. PMID: 22438982. doi:10.1371/journal.pone.0033677
11. IntHout J, Ioannidis JP, Borm GF. The Hartung-Knapp-Sidik-Jonkman method for random effects meta-analysis is straightforward and considerably outperforms the standard DerSimonian-Laird method. BMC Med Res Methodol. 2014;14:25. PMID: 24548571. doi:10.1186/1471-2288-14-25
12. Viechtbauer W. Conducting Meta-Analyses in R with the metafor Package. Journal of Statistical Software. 2010;36(3). doi:10.18637/jss.v036.i03
