# Protocol: results posting for interventional trials with sites in sub-Saharan Africa, by sponsor type

Fixed 16 December 2026, before any outcome was computed. Hash in PROTOCOL.sha256. The folder is not under version control and nothing is registered, so the hash has no independent timestamp.

## 0. What was known when this was written
- Seen in the literature: publication proportions for SSA RCTs (PMID 42098823) and a crude posting proportion (PMID 34289892). This study is therefore not blind to the likely direction of results.
- Registry queries made: eligibility counts only (`code/count_eligible.py`, `eligibility_counts.json`). No results-posting field, results date or reference list was requested.

## 1. Question and scope
Among completed or terminated interventional trials with at least one SSA site, how many posted structured results on ClinicalTrials.gov within 36 months of primary completion, and does this differ by lead sponsor type? Secondary: how many had no public results at all (neither posted nor in a linked PubMed article).

Publication alone is not a headline result (already studied). This study does not cover trials registered only elsewhere (PACTR, ISRCTN and others).

## 2. Data source and eligibility
ClinicalTrials.gov API v2. One snapshot; record the API `dataTimestamp`; save raw responses with SHA-256.

Include all of:
1. Study type interventional (all allocations and phases).
2. Status COMPLETED or TERMINATED.
3. Start date 2008-01-01 to 2021-12-31.
4. Primary completion date 2008-01-01 to 2022-12-31, type ACTUAL. A month-only date is taken as the last day of that month.
5. At least one location whose country string is in the SSA list (exact match).

Exclude: actual enrolment of 0.

Count at snapshot 2026-12-15: 3537 retrieved, 7 excluded (completion date not actual), **3530 eligible** (3272 completed, 258 terminated; lead sponsor class: industry 1378, OTHER 1858, OTHER_GOV 119, NIH 86, NETWORK 62, FED 25, INDIV 2; 1105 with a US site). The final snapshot may differ slightly; report its counts.

## 3. Sub-Saharan countries (UN M49 definition, sovereign states, 48)
Angola, Benin, Botswana, Burkina Faso, Burundi, Cabo Verde, Cameroon, Central African Republic, Chad, Comoros, Republic of the Congo, Democratic Republic of the Congo, Côte d'Ivoire, Djibouti, Equatorial Guinea, Eritrea, Eswatini, Ethiopia, Gabon, Gambia, Ghana, Guinea, Guinea-Bissau, Kenya, Lesotho, Liberia, Madagascar, Malawi, Mali, Mauritania, Mauritius, Mozambique, Namibia, Niger, Nigeria, Rwanda, Sao Tome and Principe, Senegal, Seychelles, Sierra Leone, Somalia, South Africa, South Sudan, Tanzania, Togo, Uganda, Zambia, Zimbabwe.

Not included: Sudan (Northern Africa in M49; sensitivity analysis), non-sovereign territories. Spelling variants are in `code/common.py`.

## 4. Variables
**Sponsor group** (from `leadSponsor.class`): Industry (INDUSTRY); US federal (NIH, FED); Other government (OTHER_GOV); Academic and other non-industry (OTHER, NETWORK, INDIV, UNKNOWN). The registry class does not separate African from foreign academic sponsors.

**US site**: any location in the United States. It is a proxy for possible US legal reporting duty, not a determination of it. FDA-regulated drug/device flags are reported where filled (missing for many older records).

Also: phase, actual enrolment, completion year, number of SSA countries, any site outside SSA, status, allocation.

## 5. Outcomes and time windows
Time zero is the actual primary completion date. All 36-month windows close by 2025-12-31.

- **Primary (P):** results first submitted to ClinicalTrials.gov (`resultsFirstSubmitDate`, record publicly posted at snapshot) within 36 calendar months.
- S1: the same within 12 months.
- S2: time to first results submission; cumulative incidence to the snapshot date, censored there.
- S3: a linked results article in PubMed within 36 months (section 6).
- S4: no public results at 36 months: neither P nor S3.

## 6. Linkage (needed for S3 and S4 only; P needs none)
Candidates, from two sources:
1. Registry references of type RESULT or DERIVED with a PMID.
2. PubMed E-utilities: `NCTxxxxxxxx[si] OR NCTxxxxxxxx[tiab]`.

A candidate counts if all hold:
- earliest publication date (electronic or print) from primary completion to completion + 36 months;
- publication type is not Review, Systematic Review, Meta-Analysis, Clinical Trial Protocol, Editorial or Comment;
- title does not match (case-insensitive) `protocol|rationale|statistical analysis plan|study design`.

A true link (human definition): a journal article, not an abstract or preprint, that reports results for at least one registered outcome of that trial.

Requests send only registry IDs and a generic client name, no email, at most 3 per second. A failed or malformed response is retried, then stops the run; it is never read as "no publication".

## 7. Linkage validation (human, about 3 hours, one person)
Samples drawn by script, seed 20261216, without replacement. The sheet has empty judgement fields; no AI fills them in.

- **Precision** (about 50 min): 40 trials with an automated link. For each, is the earliest qualifying article a true link?
- **Recall** (about 2 h): 36 trials in S4 by the automated method (18 industry, 18 non-industry). Up to 3.5 minutes each searching PubMed and Google Scholar by title, condition, intervention, country and investigator name for a true link in the window. Record found (with PMID or DOI), not found, or unsure. Unsure counts as not found, with a sensitivity analysis counting it as found.

Use of the results:
- m = proportion of the S4 sample with a missed article, per sponsor stratum; f = proportion of false links.
- Corrected S4 = automated S4 x (1 - m), plus f x (share of trials with a link but no posted results). Corrected S3 is adjusted the same way.
- Uncertainty: Beta(x + 0.5, n - x + 0.5) draws for m and f, 10,000 draws, seed 20261217. Report corrected and uncorrected values.
- If f exceeds 0.10 or m exceeds 0.40 in either stratum, S3 and S4 are reported only as bounds (upper bound: automated S4) and left out of the abstract's conclusions.

With 18 per stratum the interval for m is wide (about plus or minus 0.2 at worst). That is a limit of the 3-hour budget.

Extra check, not a replacement: if Additional file Table S2 of PMID 42098823 lists trial IDs with publication status (not yet checked), report agreement between its hand linkage and ours on shared trials, restricted to the same window where dates allow.

## 8. Analysis
- P, S1, S3, S4: counts and percentages with Wilson 95% intervals, by sponsor group and overall.
- **One primary contrast:** risk difference in P, industry minus academic and other non-industry, standardised to the pooled distribution of US site (yes/no). 95% interval from a bootstrap resampling lead sponsors (by name), 10,000 replicates, seed 20261216. Crude and stratum-specific differences are always shown.
- Adjusted (secondary): modified Poisson regression for P with sponsor-robust standard errors; covariates sponsor group, US site, phase, log enrolment, completion year, more than one country, status.
- S2: Kaplan-Meier (1 - survival) by sponsor group.
- Other comparisons are descriptive; no significance claims.

Pre-specified subgroups: US site; completion before vs from 2017-01-18 (Final Rule in effect); FDA-regulated flag; sites only in SSA vs also elsewhere.

Sensitivity: randomised trials only (comparable with PMID 42098823); completed only; count unposted submissions under quality review (`unpostedAnnotation`) as posted; add Sudan; exclude South Africa-only trials; use results first posted date instead of submitted date.

## 9. Interpretation limits (to be stated in the paper)
Not a compliance audit: legal applicability is not determined. A sponsor class is not a single behaviour. Registry dates and status are sponsor-entered. Non-PubMed journals are missed. Trials still shown as active or unknown status are excluded and may be the least reported. No causal claim about sponsor type.

No individual trial, sponsor or investigator is named as non-compliant.

## 10. Stop rules and deviations
Before analysis, read the full text of PMID 34289892 and repeat the literature search. If a study already reports fixed-window results posting for SSA trials by sponsor type, stop. Any change after hashing goes in a dated DEVIATIONS.md.
