# Study 78: do randomised-trial baseline tables on ClinicalTrials.gov contain more grossly or moderately unbalanced continuous measures than chance allows?

AI-drafted protocol, 18 December 2026. Larger-scale companion of study 76 (categorical baseline tables), which found an excess of extreme
tables (gross tail 135 observed v 2.65 expected; moderate window 0.92 of expected). Study 76 is not modified and none of its
data are used here. This study asks the same question of continuous baseline measures (age, weight, BMI, blood pressure, laboratory values,
scores: mean, SD and n per arm). It is a screen of registry entries in aggregate. It cannot show misconduct, no trial is named or listed, and
no result is read as evidence about any single trial. Nothing has been published or sent.

## Question
Among randomised, parallel, two-arm interventional studies with posted results, is the number of continuous baseline measures whose
arm means differ more than chance allows (two-sided pooled-variance t test, computed from the reported mean, SD and n) larger than expected
if allocation were random, and does the excess look like entry error, post-randomisation exclusion, or non-random allocation?

## Data and sample
Local AACT flat-file snapshot of 17 December 2026 (ClinicalTrials.gov), no network, files extracted to a scratch folder and deleted after
use. Code: `code/build.py` (definition of eligibility), `code/common.py` (rules and null calculations), `code/analyse.py`, `code/run.py`.

**Split.** `sha256("study78|"+id)` first 8 hex digits mod 10; buckets 0-1 = pilot (20%), 2-9 = main sample (80%). The salt differs from
study 76 (`study76|`) on purpose. Reason: study 76's main result is known in aggregate; reusing its split would make this study's pilot the
same trials on which that result was obtained and its main sample the same trials, so any later trial-level comparison of the two studies
would not be clean and the "new data" claim would be weaker. With a different salt about 80% of this study's pilot trials are, by construction, in study
76's main sample; this is disclosed, and no trial-level information from study 76 was used here (only its aggregate finding motivated the
question). The pilot was the only place the code, sample rules and margins were developed. The main sample has not been built or run.

**Included study:** interventional; allocation RANDOMIZED (or NON_RANDOMIZED for the positive control); model PARALLEL; exactly two design
arm groups and two baseline groups (excluding the group titled "Total"); results posted; no baseline group title naming a sex, age group,
race, cohort or stratum; title/summary/description wording of cluster randomisation or crossover excludes the trial.

**Included measure** (one baseline measure = title x classification x category x units): parameter type MEAN (medians, geometric and
least-squares means, counts excluded); dispersion type STANDARD_DEVIATION, or STANDARD_ERROR converted with SD = SE x sqrt(n) (rule coded and
tested; no baseline row of the snapshot carries a STANDARD_ERROR label, so it is inert); FULL_RANGE and INTER_QUARTILE_RANGE excluded; exactly one
value per arm; plain decimal strings (the number of written decimals gives the rounding unit); n per arm >= 10; SD > 0 and at least 10 units of
its own last decimal; for a positive mean, SD <= mean (otherwise probably skewed and not suited to a t test); rounding of the two means
not dominant: (unit1 + unit2) / SE of the difference <= 0.5 (depends on SDs, n and decimals only, not on the mean difference); duplicate
measures within a trial dropped; no stratification/minimisation wording near the variable's family words (age, weight/BMI, blood pressure:
window of 160 characters) or anywhere in the registry text for other families (as study 76). **Units:** the t statistic is scale-free, so
no conversion is done; an arm pair with different units strings cannot arise because units are part of the measure key.

**Per-arm n (finding about the snapshot).** The AACT field `number_analyzed` in `baseline_measurements` is unusable in this snapshot: it takes
the same few values by group position (8, 6, 5, 27, ... : 8, 6, 5 and 27 together are about 79% of age rows) and differs from the group baseline
count in 83% of 342,888 MEAN rows (example: where the group counts are 250, 122 and 372, the field says 8, 6 and 5). The study therefore uses the group baseline n
(`baseline_counts`, scope overall, units participants) as n for every measure. This can overstate n for a measure with missing values. Screen
(pre-specified, coded in build.py): where the "Total" group reports the same measure, the reported total mean must equal the n-weighted mean
of the two arm means within the rounding of the three reported means; measures failing this are dropped (539 measures in the pilot split, 5,130 kept) and a split by "verified by total row" is reported. No measure-specific n can be recovered otherwise.

**Test unit and observed value:** the measure. Two-sided p of the pooled-variance two-sample t test from the reported summary statistics.

**Expected value per measure (exact, to quadrature accuracy).** Under normality, the probability that the observed p falls below an edge
is computed exactly from the t distribution for the measure's df, taking into account that the two means were rounded to the decimals
actually written (independent uniform rounding errors, integrated on a 16 x 16 midpoint grid; the observed SE stands in for the true SE in the
rounding term). Where rounding is negligible this equals the edge. Edges stored: 1e-6, 1e-4, 1e-3, 0.01, 0.05, 0.1 ... 0.9, 0.95. Rounding of
the SDs is not modelled (hence the "SD at least 10 units" rule). Calibration, pilot split only: six synthetic-null redraws of all 5,001 main-stratum
measures (each measure replaced by a draw from its own null with the reported rounding, then the full pipeline) gave pooled body ratio 1.030
(six runs, sd 0.075; Poisson sd of one run 0.063, so the pooled ratio is 1.2 standard errors above 1) and gross-tail count 0 against 3.03 expected
(`pilot/null_calibration.json`). An earlier run with a different row order gave 1.001 and 3 v 3.03; both are consistent with no bias, a bias of up to about 5% in the body ratio is not excluded.

## Strata (all fixed before the main run)
- **Main**: all included measures of randomised trials.
- **Positive control**: same rules, allocation NON_RANDOMIZED (parallel, two arms). Expect gross and moderate excess.
- **Negative control** (subset of main): lead sponsor class INDUSTRY, masking DOUBLE/TRIPLE/QUADRUPLE, phase PHASE3, and baseline n equal to
  participants started in both arms (multiset comparison with the first-period STARTED counts). It is the stratum with the least opportunity
  for exclusion or non-random allocation; it is not a guaranteed null.
- **Synthetic null** (pipeline control): each main measure replaced by a draw from its own null (common true mean, pooled reported SD, sample
  means and SDs from their sampling distributions, rounded as reported), then the full pipeline. Expected ratio 1.

## Estimands (two co-primary, no pooled verdict)
1. **Gross tail rate.** delta_tail = (O - E) / T, O = measures with p < 1e-4, E = sum of exact null probabilities of that event, T = measures.
   Interval: exact Poisson limits on O widened by the trial-clustered dispersion (>= 1), E taken as known. Margin 0.001 (1 gross measure per
   1,000, ten times the nominal rate; the same round figure as study 76, fixed before any p value of this study was read). "Excess" if the lower
   limit > 0.001; "consistent with chance" if the upper limit < 0.001; otherwise "inconclusive".
2. **Body ratio.** R_body = O / E for measures with 1e-4 <= p < 0.05 (E from the exact window probabilities). Interval: cluster-robust (trial-level)
   standard error on the ratio, never narrower than Poisson. Margin M = 1.20, set by the rule "smallest of (1.05, 1.10, ..., 1.50) giving >= 90%
   probability of 'consistent with chance' when the true ratio is 1, under dispersion 3 (pessimistic: many correlated measures per trial; not
   estimated from any outcome), simulated on the pilot split's expected body counts scaled x4". "Excess" if lower limit > 1.20; "consistent with
   chance" if upper limit < 1.20; otherwise "inconclusive". A ratio below 1 is reported as such.
The verdicts are reportable only if the positive control shows an excess in both estimands and the synthetic null is consistent with chance. If
the negative control shows an excess in either, no excess in main is attributed to allocation; this is stated either way.

## Mechanism signatures (pre-specified, descriptive, no verdict, no multiplicity adjustment)
| Mechanism | Expected signature | Measured by |
|---|---|---|
| Entry error, SE/SD or unit mix-up, wrong arm | gross tail, isolated, same whether or not baseline n equals n started | tail rate; share of tail measures whose other measures in the trial are all at p >= 0.05; tail by baseline-n-equals-started; tail by SD/mean floor 0.02 (an SE written as SD gives tiny SD/mean) |
| Post-randomisation exclusion | body shift, higher where baseline n differs from n started | ratio of R_body (differs) to R_body (equal) |
| Non-random allocation | excess in tail and body, several variable families extreme in one trial | positive-control profile; trials with low p (< 0.01) in >= 2 distinct variable families versus expected under independence of families (age, anthropometry, blood pressure, laboratory, score, other); correlated variables make the expectation too low, so it is compared with the positive control, not read alone |
Other descriptive splits: p < 0.05, 0.01, 0.001, 1e-4, 1e-6; variable family; rounding-sensitive (ratio > 0.1) v insensitive; verified v not verifiable
by total row; no stratification wording at all; under 100 v 100 or more participants; industry v other lead sponsors.

**Uniformity of the whole p distribution (Carlisle-style; descriptive only, no verdict, not an estimand).** (a) Ten equal bins of p, observed v
exact expected (sum of per-measure null probabilities); (b) trial level: for trials with >= 5 measures a Kolmogorov-Smirnov test of that trial's p
values against uniform, reporting the shares below 0.01/0.05 and above 0.95/0.99. Measures of one trial are correlated (age, weight, BMI), which
inflates low KS p even for perfect data; the synthetic null (independent measures) is the comparator, and nothing is concluded about any trial.

## Expected precision and power (pilot/design.json; from expected counts only)
Pilot split, main stratum: 5,001 measures in 2,845 trials; expected gross-tail count 0.50; expected body count 250.2. Scaled x4 for the main sample
(the main sample has not been built, so this is a projection): about 20,000 measures, 11,400 trials, E_tail about 2.0, E_body about 1,000.
Positive control: pilot 129 measures (97 trials), about 520 projected; negative control: pilot 635 measures (390 trials), about 2,500 projected
(E_tail about 0.26: a negative-control tail verdict will be "inconclusive" almost surely and is reported as such).
Tail (Poisson, noise floor about 2 gross measures): true excess rate 0: consistent 1.00; 0.0005: consistent 0.57, inconclusive 0.43; 0.001:
inconclusive 0.97; 0.002: excess 0.93; 0.003 or more: excess 1.00. Body, dispersion 3: true ratio 1.0: consistent 0.94; 1.05: consistent 0.75;
1.1: inconclusive 0.62; 1.2: inconclusive 0.94; 1.3: excess 0.44, inconclusive 0.56; 1.5 or more: excess 1.00 (dispersion 1: 1.3 excess 0.81).
The study can therefore tell "no gross excess" from "2 or more per 1,000", and "no body excess" from "ratio 1.5 or more"; it cannot resolve body
ratios 1.1-1.3 or gross rates 0.5-1.5 per 1,000. Power is stated from expected counts, not from the pilot outcome.

## Pilot outcome (pilot split only; main not computed)
Main stratum: gross tail 15 observed v 0.50 expected (3 per 1,000; 11 below 1e-6 v 0.00 expected); body 215 v 250.2 (0.859, 0.748-0.987). Positive
control: tail 13 v 0.01, body 14 v 6.5 (2.17, 1.29-3.66). Negative control: tail 0 v 0.06, body 22 v 31.8 (0.69, 0.44-1.10). Synthetic null: tail 0 v 0.50,
body 273 v 250.3 (1.09, 0.97-1.23; six-seed mean 1.03). Pooled p-distribution (ten bins) shows ratios 0.95, 0.88, 0.99, 1.00, 0.94, 0.96, 1.10, 1.04, 1.05, 1.10 from
the lowest to the highest bin. These resemble study 76's pilot pattern (tail 27 v 0.63, body ratio 0.905) in a different variable class; the main
sample is a replication in disjoint studies of one snapshot, not a first detection, and is said to be so.

## Design history (disclosed)
Fixed before any p value of this study was read: question, estimands, tail margin 0.001, windows, strata and negative-control definition (carried from
study 76), the margin rule (candidates extended downward to 1.05 because continuous tests are less discrete). Changed after looking at
**expected** counts or raw reported numbers only: (1) `number_analyzed` found degenerate and replaced by the group n with the total-mean
consistency screen; (2) a first expected-count run showed the exact null probability of p < 1e-4 was 5.7e-4 per measure (rounding-dominated
measures), so the rounding-dominance exclusion (ratio <= 0.5) was added; (3) the n >= 10, SD <= mean and SD resolution rules came from reasoning
on the t test, set before the pilot outcome. The observed pilot p values were read once, after all of these, and no rule changed after that. A referee may
still judge the sample rules pilot-informed; the main-sample margins and rules are not altered after this freeze.

## Honest rating (before the main run)
3.5 out of 5, at the threshold for going ahead, not above it. For: pre-specified, split, exact expected counts that account for rounding and are
calibrated by synthetic redraws, three controls, registry scale (about 11,000 trials projected), a documented defect in the snapshot, and a cross-class
check on study 76 (continuous v categorical variables). Against: the question is a registry-scale extension of Carlisle's and Bolland's
work and the cause of any excess stays untestable here; per-measure n is a proxy; the t test assumes normality; variables within a trial are
correlated (handled by trial-clustered errors for the estimands but not for the descriptive uniformity check); the negative-control tail has no power;
no human or cross-vendor review has been done. If the main sample does not replicate the pilot tail, or the positive control fails, the paper
is a null or uninterpretable result and the rating falls below 3.5.

## Limits
1. Only studies with posted results (about 60% of registered trials publish results; not "all trials").
2. A tail excess cannot be attributed: wrong n for a measure with missing values, SE written as SD, arm/baseline group mismatches, skewed variables,
   entry error, non-random allocation recorded as randomised. No individual check of any trial is made or reported.
3. Cluster, crossover and stratification are found from registry text only; missed cases would create an excess; unreported minimisation lowers the body ratio.
4. Normality: reported means of skewed variables in small arms have heavier tails than the t distribution; the SD <= mean and n >= 10 rules reduce this.
5. Measures within a trial are dependent (cluster-robust errors for the estimands only).
6. The snapshot is dated and its `number_analyzed` field is defective; results are not an estimate for trials registered later.
7. Rounding is modelled for the means only, with independent uniform errors and plug-in SE.

## Prior work (searched 18 December 2026: general web and PubMed; OSF and Google Scholar were not searchable here, Embase not searched)
Closest: Carlisle (Anaesthesia 2012; 168 trials, and 2017; 5,087 journal trials, continuous baseline variables, combined p values); Carlisle 2021
(Anaesthesia; false individual patient data); Al-Marzouki et al. 2005 (BMJ; baseline comparison to detect fabrication); Bolland et al. 2023 and 2025 (baseline
variables, J Clin Epidemiol; Royal Society Open Science); Barnett 2022 (F1000Research; dispersion in PMC trials); Sherry et al. 2023 (PMC11512581;
significance testing of baselines in ClinicalTrials.gov cancer trials, a different question); a 2026 article on the distribution of combined p values
for baseline variables in a consecutive sample of 568 randomised trials (BMC Med Res Methodol, doi:10.1186/s12874-026-03082-x, read from its search
summary only), which reports that correlation between baseline variables can produce false positives for Carlisle's method (why the uniformity check here is
descriptive and uses a synthetic-null comparator); a 2024 narrative review of integrity statistics for groups of trials (J Clin Epidemiol) reporting uniform baseline p values for
continuous but not categorical variables (from its search summary only). No registry-wide screen of continuous baseline measures on ClinicalTrials.gov
using exact rounding-aware expected counts and a split design was found; the claim is hedged to these sources. All citations must be DOI-resolved by code before any manuscript.

## Run and reporting
`python code/run.py build --aact DIR --aact-tables DIR --split main` (once), then `python code/run.py main` once, after the hashes verify (the code
refuses otherwise). Aggregates only go to results/results.json. Per-measure rows stay in data/ and are never published. Any change after freezing
goes into DEVIATIONS.md. Pilot reproduction: `python code/run.py build ... --split pilot`, then `design`, `pilot`; `python code/calibrate_null.py`.
