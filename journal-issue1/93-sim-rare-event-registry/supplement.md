# Supplement, study 93

## S1. ADEMP summary

- **Aims.** Compare the ranking, failure rates and acceptability of seven rare-event pooling estimators in registry-calibrated and conventional simulation scenarios.
- **Data-generating mechanisms.** Nine scenarios (PROTOCOL.md section 4), 16 settings each (3, 6, 10 or 20 trials; log odds ratio 0 or 0.7; tau 0 or 0.5).
- **Estimand.** The mean (or common) log odds ratio theta; truth set by design.
- **Methods.** Seven estimators (manuscript Methods).
- **Performance measures.** Failure rate, bias, root mean squared error, coverage with Monte Carlo errors, three-class acceptability, rank agreement (Kendall tau-b) with a split-half noise floor.
- **Reporting.** ADEMP [9]; every cell is in `results/summary.json` and `results/cells/`.

## S2. Table S1. Rank agreement (Kendall tau-b) between the primary registry scenario REG_serious and each other scenario

| Scenario | tau 0 | tau 0.5 |
|---|---|---|
| CONVREGSIZE_p03 | 0.81 | 0.90 |
| CONV_p01 | 0.52 | 0.71 |
| CONV_p03 | 0.81 | 1.00 |
| CONV_p10 | 0.33 | 0.90 |
| CTRL_common_p20 | 0.43 | 0.90 |
| REG_M1_serious | 0.71 | 1.00 |
| REG_deaths | 0.52 | 0.90 |
| REG_serious_E | 0.81 | 0.90 |

## S3. Table S2. Mean failure rate by scenario and method (cells with 3, 6 or 10 trials)

| Scenario | Peto | Mantel-Haenszel | IV 0.5, DerSimonian-Laird | IV 0.5, REML with HKSJ | Fixed-effect IV, 0.5 to all | Exact conditional likelihood (fixed effect) | Binomial-normal mixed model |
|---|---|---|---|---|---|---|---|
| CONVREGSIZE_p03 | 0.2% | 1.4% | 0.1% | 2.5% | 0.0% | 1.4% | 2.3% |
| CONV_p01 | 0.0% | 0.8% | 0.0% | 0.8% | 0.0% | 0.8% | 0.5% |
| CONV_p03 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| CONV_p10 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| CTRL_common_p20 | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% | 0.0% |
| REG_M1_serious | 0.6% | 3.5% | 0.6% | 6.8% | 0.0% | 3.5% | 5.8% |
| REG_deaths | 12.4% | 19.2% | 12.4% | 38.6% | 0.0% | 19.2% | 37.8% |
| REG_serious | 3.2% | 5.9% | 3.2% | 16.3% | 0.0% | 5.9% | 15.2% |
| REG_serious_E | 2.7% | 4.8% | 2.7% | 14.7% | 0.0% | 4.8% | 14.2% |

## S4. Table S3. Mean coverage gap at tau 0.5 (percentage points from 95%) by scenario and method (cells with 3, 6 or 10 trials)

| Scenario | Peto | Mantel-Haenszel | IV 0.5, DerSimonian-Laird | IV 0.5, REML with HKSJ | Fixed-effect IV, 0.5 to all | Exact conditional likelihood (fixed effect) | Binomial-normal mixed model |
|---|---|---|---|---|---|---|---|
| CONVREGSIZE_p03 | 14.8 | 15.0 | 4.5 | 3.8 | 11.1 | 15.1 | 9.4 |
| CONV_p01 | 2.9 | 3.1 | 2.5 | 0.8 | 2.5 | 3.0 | 2.3 |
| CONV_p03 | 10.4 | 11.3 | 1.7 | 0.6 | 5.3 | 11.5 | 9.6 |
| CONV_p10 | 25.1 | 25.8 | 5.3 | 0.6 | 22.7 | 26.2 | 7.3 |
| CTRL_common_p20 | 33.7 | 33.9 | 6.4 | 0.8 | 32.2 | 34.5 | 8.2 |
| REG_M1_serious | 17.9 | 18.1 | 6.9 | 5.7 | 14.6 | 18.2 | 15.8 |
| REG_deaths | 16.1 | 17.0 | 8.1 | 4.5 | 10.6 | 17.0 | 14.2 |
| REG_serious | 22.6 | 22.8 | 9.3 | 5.0 | 18.5 | 22.8 | 18.7 |
| REG_serious_E | 22.3 | 22.7 | 8.7 | 4.4 | 19.7 | 22.7 | 15.4 |

## S5. Table S4. Hand-coded versus package validation

| Check | Largest absolute difference |
|---|---|
| Peto, estimate and standard error | 0.0e+00 |
| Mantel-Haenszel, estimate and standard error | 0.0e+00 |
| DerSimonian-Laird with 0.5, estimate, standard error and tau^2 | 3.3e-16 |
| HKSJ standard error (unfloored formula), table 1 | 1.1e-16 |
| HKSJ standard error (unfloored formula), table 2 | 1.4e-17 |
| Exact conditional likelihood estimate versus metafor CM.EL | 1.5e-08 |
| Exact conditional likelihood standard error versus finite-difference curvature | 4.4e-08 |
| Exact conditional likelihood standard error versus metafor CM.EL (numerical Hessian; reported only) | 1.9e-04 |

Reading: estimates and standard errors of Peto, Mantel-Haenszel and DerSimonian-Laird agreed with metafor to machine precision; the HKSJ standard error matched the formula without a floor on tables whose heterogeneity statistic divided by its degrees of freedom was below 1 (where a floor would change it); the hand-coded exact conditional likelihood agreed with metafor's CM.EL estimate to 1.5e-08. The last row (1.9e-04) is the difference between the analytic standard error and metafor's numerically differentiated one; it is reported, not treated as an error of either.

## S6. Pre-freeze information and deviations

The pre-freeze exploratory run, the timing test and the smoke run are described in PROTOCOL_POSTHOC.md; deviations in the frozen run are in DEVIATIONS.md.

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
