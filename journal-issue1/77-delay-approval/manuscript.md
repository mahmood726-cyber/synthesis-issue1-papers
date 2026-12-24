# Approval within two years of a results-delay record on ClinicalTrials.gov: bounds from a registry linkage of industry drug trials, 2017 to 2022

**Article type:** Original research (meta-research).

**Authors:** [OWNER TO CONFIRM: names, affiliations, ORCID]

## Abstract

**Background.** United States law lets the sponsor of a drug trial delay posting results on ClinicalTrials.gov when approval of the product, or of a new use, is still pending. We asked how often the FDA approved the studied product for the trial sponsor within two years of the first delay record.

**Methods.** Registry-linkage cohort study with a frozen public protocol. We took interventional trials with a delay record first submitted in 2017 to 2022, led by industry, flagged as FDA-regulated drugs, and linked their experimental product to the Drugs@FDA file (export of 16 December 2026) by product name and sponsor. The outcome was an original approval or efficacy supplement of a matched application within two years of the record. We report a lower bound (unlinked trials counted as not approved), an upper bound (unlinked trials counted as approved), and compare with results posting. A 50-row human check, needed for a calibrated estimate, has not yet been done.

**Results.** Of 3,253 records, 1,323 trials were eligible; 350 could be linked. The lower bound was 17.5% (15.5 to 19.6), and 9.8% (8.3 to 11.6) counting only original approvals; the upper bound was 91.0%. Results had been posted for 90.9% (89.3 to 92.4) of trials, and 75.4% by two years and 30 days. Among linked trials, 66.0% had a qualifying approval in the window, and 349 of 350 had results. Among linked trials for an ingredient already approved, 79.9% had an in-window approval but only 18.3% an original one. A second implementation written from the protocol text gave a lower bound of 12.9%.

**Conclusions.** The bounds are nearly uninformative: 73.5% of trials could not be linked, so name-and-sponsor matching alone cannot say what share of delay records were followed by approval. The data support only that an approval within two years was identifiable for 12.9% to 17.5% of records (two implementations). The calibrated estimate awaits the human check. These are delay records, not certificates, and approval in the window is not the legal test: compliance was not assessed.

**Keywords:** Clinical Trials as Topic; Registries; Drug Approval; Information Dissemination; Disclosure

## Background

In the United States, the sponsor of an applicable drug trial must submit results to ClinicalTrials.gov, generally within 12 months of primary completion, under the Food and Drug Administration Amendments Act and its Final Rule [1]. Compliance has been low in several cohorts [2-4]. One exception in the Final Rule lets a sponsor delay submission by certifying that approval of the product, or of a new use, is still pending (42 CFR 11.44(b) for a new use of an approved product, 11.44(c) for a first approval). Results are then due 30 calendar days after the earliest of: approval for the use studied, a letter from the agency that ends the review cycle without approval, or withdrawal of the application without resubmission for at least 210 calendar days (paragraph (b)(1)); for a first approval the triggers are approval for any studied use or the same withdrawal (paragraph (c)(1)). Both paragraphs add a two-year limit: results are due "not later than the date that is 2 years after the date that the certification was submitted" (paragraph (b)(2); paragraph (c)(2) reads "not later than 2 years after the date on which the certification was submitted"). The two-year window of this study is that legal maximum, counted from the first record. The wording was taken from the eCFR text of 42 CFR 11.44 in the version dated 20 December 2026, fetched on 23 December 2026 (saved with the results). The registry records the date of such a submission, but the registry data do not say whether the delay was a certification or a request to extend for good cause, and nothing in the record shows whether approval followed.

Earlier compliance studies either dropped trials with a delay record from the denominator [3] or relied on Drugs@FDA to decide which trials were covered [4,5]. In a PubMed search on 18 December 2026 with several combinations of terms for delayed results, certification, approval and ClinicalTrials.gov, we found no study that followed delay records forward to later approval. The search was short and we may have missed a study.

We asked a narrow question: among industry drug trials with a delay record, in what share did the FDA approve the studied product, or a new use of it, for the trial sponsor within two years of the first record, and how does that compare with the share whose results appeared? The question tests whether the stated reason for delay was plausible after the fact. It does not test legal compliance.

## Methods

### Design, protocol and what was seen before

The study followed a protocol frozen on 18 December 2026 and posted in a public repository (tag v1.0, commit 3ea00b3, committed at 09:38:42 UTC). The registry records of the main sample were downloaded at 09:43 UTC the same day, about four and a half minutes after the commit, and the analysis code was run once on them without change. The reporting follows STROBE [6] (supplement, S2).

Before the main run the following had been seen, and the direction of the headline was expected:

- A scout for an earlier study, which this study redesigns and which was dropped: about 68% of 8,415 delay records had posted results. The main sample here is a subset of those 8,415.
- The pilot of that earlier study, on 2,040 records from 2014 to 2016: 1,170 (57%) had posted results.
- A pilot of this design on records first submitted in 2014 to 2016 (excluded from the main sample): 1,806 eligible trials, a lower bound of 10.0% and 57.2% with posted results. The pilot was used to tune the linkage rules, which were then frozen.
- Counts only for the main sample: 3,253 interventional records in the window and 1,387 with industry lead sponsor and the FDA-regulated-drug flag.

No outcome had been computed on the main sample.

### Data

ClinicalTrials.gov (API version 2) was queried for interventional studies whose first delay-record submission date lay between 1 January 2017 and 31 December 2022. The start was set by the FDA-regulated-drug flag, which is populated only from 2017; the end by the need for the two-year window to close before the data snapshot. Drugs@FDA was taken from the openFDA download (export date 16 December 2026; 29,518 application records; file hashes are in the protocol). Only registry identifiers, sponsor organisation names, product names and dates were kept.

### Eligibility and linkage

A trial was eligible when the lead sponsor class was industry, the FDA-regulated-drug flag was true, the delay-record date was present, and at least one drug or biological intervention was used in an experimental arm (placebo-like names removed). Vaccines, immune globulins, plasma-derived and cell or gene products, which are not in Drugs@FDA, were set aside as out of scope and never counted as not approved. Month-only dates were set to the 15th.

The studied product was the single distinct experimental product after merging doses and synonyms; products also given in a non-experimental arm or in every arm were not taken as the studied product. If not exactly one product remained, the trial was ambiguous. Names were normalised (dose, route, salt and form words removed; bracketed alternates and registry synonyms used; a four-letter biosimilar suffix removed) and matched to ingredient or brand names of new drug and biologics applications in which every product has one active ingredient. A sponsor matched when the first significant token of the sponsor and applicant names was equal or both lay in one of 18 fixed corporate groups. Each trial then fell into one category: ambiguous product; no name match; name found but no matching sponsor; matched application with no qualifying approval in the window; or matched application with a qualifying approval in the window. The first three are called unlinked.

### Outcome and comparators

A qualifying approval was an approval (status "approved") of an original application, or of an efficacy supplement, of a matched application dated from the delay-record date to two years later, both days included. A strict version counted original approvals only. Drugs@FDA gives no indication, so an efficacy supplement may be for a different use from the one studied. We therefore also split linked trials by whether an original approval of a sponsor-matched application existed before the record (already-approved ingredient) or not (first approval pending). The split approximates the two certification routes of the rule, new use of an approved product and first approval; for already-approved ingredients an original approval is not the event the certification is about, so the strict version is the relevant measure only for the first-approval stratum.

The primary estimand was the share of eligible trials with a qualifying approval in the window, reported as a lower bound L (in-window approvals divided by eligible trials, unlinked trials counted as not approved), an upper bound U (unlinked trials counted as approved), and a calibrated estimate C (L plus the unlinked share times a miss rate measured by a human check, below). Comparators were the share of the same trials with results posted at any date, and with results first submitted within two years and 30 days of the delay record. We show the paired 2 by 2 table of approval against results among linked trials, descriptively. Intervals are Wilson score 95% intervals without continuity correction (method 3 in Newcombe [7]); they describe sampling variation only, treating these records as a sample of delay records, and do not include linkage error. No p-values were computed. We keep the protocol's terms, but L is a lower bound only if every in-window match is a true approval for the studied use. It is not a strict bound: an efficacy supplement for an unrelated use, or a sponsor match through a corporate group, can raise it, and a product missing from the matching file lowers it.

### Human check

A 50-row sheet was drawn with a fixed seed: 20 linked trials, 20 unlinked trials sharing a name token of six or more letters with some Drugs@FDA ingredient, and 10 unlinked trials without such a token. One checker, using public FDA sources, answers yes or no to whether the FDA approved the product, or a new use, for that sponsor in the window. The pipeline label is hidden from the checker. The miss rate is the share of yes answers among unlinked rows, weighted by stratum size, and link precision the share of linked rows whose answer agrees with the pipeline. The checker is asked about a new use or first approval, while the pipeline counts any efficacy supplement, so disagreement on a linked row can reflect that difference. If precision is below 80% or the weighted miss rate above 25%, the study is to be reported as linkage insufficient, with bounds only. These rules were fixed before any answer existed. At the time of writing the sheet has not been answered.

### Independent second implementation

A second implementation was written by a separate AI session that had the protocol text only, with no access to the code or results. It is independent of the first code but not of the protocol, and the same model family wrote both, so it checks the open rules and is not an independent human replication. It chose its own lists of placebo-like words, vaccine and biologic name patterns, salt and form words and corporate groups. Its results are reported beside the first, as a measure of how much the unspecified choices matter.

### Departures from the protocol

Six are listed in the supplement (S1): the strata, sponsor split and sensitivities named in the protocol were computed by a separate script after the main run, because the frozen analysis script did not contain them; the check sheet given to the checker was derived from the frozen sheet to remove pipeline labels; the scoring rules for the check were fixed before any answer; a defect in the frozen sheet script that writes a stray quotation mark into empty cells was left unchanged; the checker's question (a new use) is narrower than the pipeline's outcome (any efficacy supplement); and the second implementation and the analysis by record year were added. The frozen analysis code and linkage code were not changed.

## Results

### Cohort

The query returned 3,253 records, of which 2,758 had an industry lead sponsor; 1,387 of those carried a true FDA-regulated-drug flag (1,371 did not: 176 had the flag false and 1,195 had it absent). Of the 1,387, 26 had no usable drug or biological experimental product and 38 were biologics out of scope, leaving 1,323 eligible trials (Figure 1A). Of these, 231 (17.5%) had a qualifying approval in the window, 119 (9.0%) were linked without one, 92 (7.0%) had the product name in Drugs@FDA but no matching sponsor, 708 (53.5%) had no name match, and 173 (13.1%) were ambiguous. Unlinked trials therefore numbered 973 (73.5%).

![Two-panel chart. Panel A is a bar chart of the 1,323 eligible trials in five linkage categories, from approved in the window (231 trials) to product ambiguous (173 trials). Panel B is a dot-and-interval chart with Wilson 95% intervals: lower bound 17.5%, lower bound counting original approvals only 9.8%, upper bound 91.0%, results posted at any date 90.9%, and results posted within two years and 30 days 75.4%.](figures/figure1.png)

**Figure 1. Linkage categories (A) and bounds and comparators (B) for 1,323 eligible trials.** Panel B shows the lower bound, the lower bound counting only original approvals, the upper bound, and the shares with results posted at any date and by two years and 30 days, with Wilson 95% intervals. The upper bound is as high as the share with results, so the unlinked trials decide the answer.

### Primary estimand

The lower bound was 17.5% (15.5 to 19.6); counting original approvals only it was 9.8% (8.3 to 11.6; 130 trials). The upper bound was 91.0% (89.3 to 92.4), or 83.4% with original approvals only. The two bounds are so far apart that they cannot by themselves say what share of delay records were followed by approval. Of the 800 trials unlinked by name or sponsor (ambiguous trials excluded), 591 (73.9%; screen applied by the check-sheet script and saved with the results) shared no word of six or more letters with any active ingredient anywhere in the Drugs@FDA file, of any application type. That is a crude screen: such trials lack a similarly named ingredient, but an approved product could still be registered under a brand or code name. The calibrated estimate is not reported because the human check has not been done.

### Results posting

Results had been posted for 1,203 of 1,323 trials (90.9%, 89.3 to 92.4) at any date up to 18 December 2026, and 997 (75.4%, 73.0 to 77.6) by the delay date plus two years and 30 days. The lower bound is far below both shares. The upper bound is about the same as the share with results at any date. Follow-up to 18 December 2026 is longer for records from 2017 than for those from 2022, so the any-date share is not comparable across years.

### Linked trials: approval and results

Of 350 linked trials, 66.0% (60.9 to 70.8) had a qualifying approval in the window and 349 had posted results (Table 1). Results at any date were posted for 231 of the 231 approved trials and 118 of the 119 not approved in the window. Because 349 of 350 linked trials had results, posting could not discriminate between the groups here and no inference is drawn from it. By two years and 30 days, results had been posted for 94.8% of the approved and 81.5% of the others.

**Table 1. Linked trials by approval in the window and results posting.**

| | Results at any date | No results | Results within 2 y + 30 d | No results by then |
|---|---|---|---|---|
| Approved in window | 231 | 0 | 219 | 12 |
| No approval in window | 118 | 1 | 97 | 22 |

### Strata and sponsors

Among linked trials for an ingredient with an earlier original approval (164 trials), 79.9% (73.1 to 85.3) had an approval in the window, but only 18.3% (30 trials) an original one, so most were efficacy supplements whose indication is unknown. Among 186 trials with first approval pending, 53.8% (46.6 to 60.8) had an in-window approval. The ten sponsors with most eligible trials (316 trials) had a lower bound of 33.2% (28.3 to 38.6) and an unlinked share of 57.9%; the other sponsors (1,007 trials) 12.5% (10.6 to 14.7) and 78.5%. Results posting was 98.1% (310 of 316) and 88.7% (893 of 1,007). The lower bound by record year, post hoc, ranged from 11.9% (2019) to 23.0% (2022).

### Sensitivity analyses

Dropping ambiguous trials from the denominator (1,150 trials) gave a lower bound of 20.1% (17.9 to 22.5) and an upper bound of 89.7%. Not requiring the regulated-drug flag, so that trials with the flag false or absent were added (2,384 trials in all), gave 14.6% (13.2 to 16.0) and 92.8%.

### Independent implementation

The second implementation agreed with the first on the category of 2,918 of 3,253 records (89.7%). It found 1,220 eligible trials and a lower bound of 12.9% (11.1 to 14.9) with an upper bound of 93.3%; 157 trials with an approval in the window against 231 in the first, of which 154 were common to both. Ambiguity accounts for much of the difference in the lower bound: 56 of the 231 trials with an in-window approval in the first were ambiguous in the second. Of the 322 trials the second implementation called ambiguous, 136 were also ambiguous in the first and 186 were in another category in the first, among them those 56 (Table 2); of the 173 ambiguous in the first, 37 were in another category in the second. The categories do not show why a trial was called ambiguous, and the reason for each difference was not recorded. The rule for products also given in a non-experimental arm is a likely source, but we did not test this. The share with results (91.3%), the strict lower bound (7.4%) and the stratum pattern (already-approved ingredient 78.0%, first approval pending 52.6%) were similar. The lower bound therefore depends on rules the protocol left open, by 4.6 percentage points.

**Table 2. Trials called ambiguous by only one implementation, by the category given by the other.** Post hoc and descriptive. Both implementations called 136 trials ambiguous.

| Category given by the other implementation | Ambiguous in the first only | Ambiguous in the second only |
|---|---|---|
| Approved in window | 0 | 56 |
| Linked, no approval in window | 0 | 25 |
| No name match | 7 | 91 |
| Name found, sponsor differs | 1 | 13 |
| Not eligible | 23 | 0 |
| Out of scope (biologic) | 6 | 1 |
| Total | 37 | 186 |

### Pre-stated expectations

The protocol expected a lower bound well under 50% and a results share above the approval share: both held. It also expected results posting to track approval strongly among linked trials, as in the pilot; in the main sample it did not, because nearly all linked trials had results whether or not they were approved in the window.

## Discussion

Delay records in this cohort were followed by an FDA approval, found by name and sponsor within two years, in 17.5% of eligible trials by the frozen rules (12.9% in the independent implementation). The main figure includes efficacy supplements of unknown indication; counting only original approvals it falls to 9.8%. Between these figures and the upper bound of 91.0% lies the large group of trials that could not be linked, and what the group contains decides the answer. The human check is designed to measure that, and until it is done the calibrated estimate does not exist. We do not guess it.

What a reader can conclude before the human check is limited. The two bounds, 17.5% and 91.0%, are nearly uninformative, because 73.5% of trials were unlinked and the answer depends on them. The lower bound is not an estimate of the share followed by approval: it moves with unspecified rules (12.9% in the second implementation), counts supplements of unknown indication, and misses fixed-dose combinations and products registered under code names. The approval share among linked trials (66.0%) cannot be generalised either, because linkage itself requires that a product with that name exists in Drugs@FDA. What can be said is narrower: under these matching rules, an approval was identifiable for 12.9% to 17.5% of delay records, and a larger share cannot be excluded or confirmed. No statement about how many delays were justified, or about compliance, follows.

Two descriptive points stand without the check. First, results had been posted by 18 December 2026 for almost all trials, whether or not approval followed in the window; we have no comparison group of trials without a delay record. Second, an approval matched by name and sponsor was found for a minority of trials. Whether the rest were early programmes that never reached the agency, or approved products our matching missed, is what the check is for.

Earlier work estimated compliance with the reporting deadline [2-4] and used Drugs@FDA to decide which trials were covered [4,5]. We use Drugs@FDA instead to follow a stated legal reason forward in time. Here 24.6% of trials had no results by two years and 30 days. Late reporting has been described in other cohorts [3,8], but those are not cohorts of delay records and we make no comparison of rates.

### Limitations

- **What a delay record is.** The first-submission date in the registry covers both certifications and requests to extend for good cause. We cannot separate them, so the estimand is delay records, not certificates. Extension requests have no approval basis. This cannot be fixed with public registry fields.
- **Unlinked trials.** Most trials (73.5%) were unlinked, mainly because the product name was not in Drugs@FDA. Some are approved products registered under a code name. Only the human check can calibrate this, and it is not done; one checker and 50 rows will give a wide interval.
- **No indication in Drugs@FDA.** An efficacy supplement may be for another use. The strict original-approval version and the strata reduce but do not remove the problem; among already-approved ingredients the two versions differ greatly. Drugs@FDA holds no indication, so this cannot be fixed with public regulatory fields alone; the human check asks about the new use for a sample.
- **Not the legal test.** The law also asks for results within 30 days of approval, or by two years after certification, and for the certification to meet its conditions (for a new use, that an application is or will be filed within a year). Results were due by the end of the window whether or not approval followed, unless an extension was granted, which the registry data here do not show. Approval in the window is a plausibility check on the stated basis, not a finding of compliance or breach.
- **Researcher choices.** The sponsor-group, placebo and name-word lists are judgements, and the rule for deciding which product a trial studied decides many trials (173 ambiguous here, 322 in the second implementation; Table 2). A second implementation lowered the lower bound by 4.6 percentage points.
- **Seen beforehand.** The direction of the headline was expected from the pilot and scout, and in the 2014 to 2016 pilot 57.2% of trials had results.
- **Scope and combination products.** Vaccines, blood products and cell and gene products were set aside by a name pattern (38 trials; none was matched by the word albumin). Fixed-dose combination products were not set aside, but the matching file keeps only single-ingredient applications, so they appear as having no name match and count as not approved in the lower bound. Only United States approvals were considered. Withdrawn approvals still count, and the Drugs@FDA snapshot was taken after the window closed.
- **Clustering by sponsor.** Trials from one sponsor share product types, naming and corporate groups, but the Wilson intervals treat trials as independent. The ten sponsors with most eligible trials (316 trials) had a lower bound of 33.2% against 12.5% for the others, so trials are clearly not exchangeable across sponsors and the intervals are probably too narrow. No interval allowing for clustering was computed.
- **Single analyst and AI use.** The code, the second implementation and the text were produced by AI systems; no person has yet checked the linkage.

## Declarations

**Data availability:** The protocol, linkage and analysis code, tests, pilot aggregates, result files and the second implementation will be deposited at a public location [OWNER TO CONFIRM: repository and archive DOI]. The frozen protocol and code are public (tag v1.0, github.com/mahmood726-cyber/synthesis-delay-approval-protocol). Raw registry downloads (which contain free-text fields) and the Drugs@FDA file are not redistributed; the file hashes are in the protocol and both sources can be re-fetched.

**Ethics:** Only public registry and regulatory records were used; no participant data. [OWNER TO CONFIRM: ethics statement]

**Funding:** [OWNER TO CONFIRM]

**Competing interests:** The person responsible for this study works for Cochrane, which has no part in the question; this is declared as a matter of course. [OWNER TO CONFIRM: full statement] That person is also the editor of the intended journal, so an independent handling editor with no part in the study, not yet named [OWNER TO CONFIRM: name], must take all editorial decisions.

**Author contributions:** [OWNER TO CONFIRM]

**Use of AI:** An AI system (Claude, Anthropic) drafted the protocol, wrote the analysis code, ran the registry and literature searches, ran the analysis and drafted the text, and a second instance wrote the independent implementation. The authors are responsible for the content. [OWNER TO CONFIRM after review]

## References

1. Zarin DA, Tse T, Williams RJ, Carr S. Trial Reporting in ClinicalTrials.gov - The Final Rule. N Engl J Med. 2016;375(20):1998-2004. PMID 27635471. doi:10.1056/NEJMsr1611785
2. Anderson ML, Chiswell K, Peterson ED, Tasneem A, Topping J, Califf RM. Compliance with results reporting at ClinicalTrials.gov. N Engl J Med. 2015;372(11):1031-9. PMID 25760355. doi:10.1056/NEJMsa1409364
3. DeVito NJ, Bacon S, Goldacre B. Compliance with legal requirement to report clinical trial results on ClinicalTrials.gov: a cohort study. Lancet. 2020;395(10221):361-369. PMID 31958402. doi:10.1016/S0140-6736(19)33220-9
4. Prayle AP, Hurley MN, Smyth AR. Compliance with mandatory reporting of clinical trial results on ClinicalTrials.gov: cross sectional study. BMJ. 2012;344:d7373. PMID 22214756. doi:10.1136/bmj.d7373
5. Miller JE, Korn D, Ross JS. Clinical trial registration, reporting, publication and FDAAA compliance: a cross-sectional analysis and ranking of new drugs approved by the FDA in 2012. BMJ Open. 2015;5(11):e009758. PMID 26563214. doi:10.1136/bmjopen-2015-009758
6. von Elm E, Altman DG, Egger M, Pocock SJ, Gotzsche PC, Vandenbroucke JP. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. BMJ. 2007;335(7624):806-8. PMID 17947786. doi:10.1136/bmj.39335.541782.AD
7. Newcombe RG. Two-sided confidence intervals for the single proportion: comparison of seven methods. Stat Med. 1998;17(8):857-72. PMID 9595616. doi:10.1002/(SICI)1097-0258(19980430)17:8<857::AID-SIM777>3.0.CO;2-E
8. Nilsonne G, Wieschowski S, DeVito NJ, et al. Results reporting for clinical trials led by medical universities and university hospitals in the nordic countries was often missing or delayed. J Clin Epidemiol. 2025;181:111710. PMID 39900256. doi:10.1016/j.jclinepi.2025.111710
