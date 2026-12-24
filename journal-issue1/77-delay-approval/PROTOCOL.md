# Study 77 - Did the reason for the delay come true? Approval within the legal window after a results-delay record (frozen protocol)

Status: FROZEN when PROTOCOL.sha256 is written. Main sample NOT yet downloaded or analysed.
Redesign of dropped study 73 (73 folder untouched). Author-side: reviewer self-score 3.5/5 (borderline; see "Risks").

## 1. Question (not pre-determined)
The legal basis for delaying results on ClinicalTrials.gov is that approval of the product, or of a new use, is still pending
(42 CFR 11.44, read in eCFR; taken as given here, not re-read). Among industry drug trials with a delay record, how often did a
qualifying FDA approval of the studied product by the trial sponsor occur within 2 years of the record's first-submission date,
and how does that share compare with the share of the same trials whose results appeared?

Primary estimand: P(qualifying approval in [cert, cert + 2 years]) among ELIGIBLE trials, reported as
 (a) lower bound L = approved-in-window / eligible (unlinked trials counted as not approved),
 (b) upper bound U = (approved-in-window + unlinked) / eligible,
 (c) calibrated estimate C = L + (unlinked share) x (miss rate from the human check, section 6).
Comparator: share of the same eligible trials with posted results (any date), and with results first submitted by
cert + 2 years + 30 days. Contrast shown as paired 2x2 among linked trials, descriptively.

## 2. What was seen before (disclosure)
- Study 73 scout: of 8,415 delay records, about 68% had posted results. Seen before this design. The answer to the results half
  is therefore partly known; the approval half and the comparison were not.
- 73 pilot (2014-2016 records, 2,040): 1,170 had posted results (57%). Seen. 2014-2016 is the pilot window here and is excluded
  from the main sample.
- This design's own pilot (2014-2016) was run on linkage AND the windowed outcome, to test feasibility and tune linkage rules
  (aggregates in pilot/pilot_aggregates.json). Pilot lower bound ~10%, results ~57%: direction of the headline is therefore expected
  by the author. The main contribution is magnitude, the calibration of unlinked cases, and the strata below.
- The main sample (certification/extension first submitted 2017-01-01 to 2022-12-31) is a subset of the 8,415 seen in the scout, but no
  approval linkage has been run on it. Count only: 3,253 interventional records in the window; 1,387 industry + FDA-regulated-drug flag true.
  No outcome has been computed on the main sample.

## 3. Data (frozen sources)
- ClinicalTrials.gov API v2, fetched once on the run date (recorded in the output). Query: interventional, DispFirstSubmitDate in
  [2017-01-01, 2022-12-31]. Why 2017+: the FDA-regulated-drug flag is populated only from 2017; why stop 2022: the 2-year window plus
  30 days must close before the data snapshot.
- Drugs@FDA via openFDA download drug-drugsfda-0001-of-0001.json.zip, export date 2026-12-16 (29,518 application records).
  Zip SHA-256 e870ee7d8989133b8c98486fe9e14aabe0fb7e5eb80253b6ef06ed25dcf6e37f; json SHA-256 bf1b8e21aa9abae28ad37c4411f8ea063df613eb18441889f6742752d72a1ff7.
- Nothing personal is stored: only registry IDs, organisation sponsor names, product names, dates. Generic user agent. No retry after 401/403.

## 4. Eligibility (code: code/link.py)
Eligible = lead sponsor class INDUSTRY, isFdaRegulatedDrug = true, dispFirstSubmitDate present, at least one DRUG or BIOLOGICAL intervention
used in an experimental arm (placebo-like names removed), and not CBER-type (vaccine, immune globulin, plasma-derived, cell/gene product:
name pattern in code; these are not in Drugs@FDA, so they are reported as out of scope, never as "not approved").
Month-only dates are set to the 15th.

## 5. Linkage (frozen; all failure kinds are reported)
- Studied product = the single distinct experimental product after merging doses/synonyms; products also given in a non-experimental arm
  (active comparator) or in every arm (background) are not the studied product. If not exactly one remains: AMBIGUOUS_PRODUCT.
- Name keys: normalised name (dose, route, salt, form words removed), bracketed alternates, registry synonyms, 4-letter biosimilar suffix removed.
- Drugs@FDA applications: NDA and BLA only; application counted only if every product has exactly one active ingredient (single-ingredient).
  Matches on ingredient name or brand name.
- Sponsor match: first significant sponsor token equal, or both in one fixed alias group (list in code).
- Categories: AMBIGUOUS_PRODUCT; NO_NAME_MATCH (no application with that name); NO_SPONSOR_MATCH (name found, applicant differs);
  APPROVED_OUTSIDE_WINDOW; APPROVED_IN_WINDOW. "Unlinked" = first three.
- Qualifying approval event = approval (status AP) of an ORIGinal NDA/BLA, or of an EFFICACY supplement, of a matched application with date in
  [cert, cert + 2 years] (inclusive; leap day to 28 Feb). Strict version (sensitivity) = original approvals only.
  Drugs@FDA gives no indication, so an efficacy supplement may be for a different use than the one studied: this inflates the
  main outcome for already-approved ingredients. Strata: first-approval pending (no ORIG before cert) vs already-approved ingredient (prior_orig).

## 6. Human check (<= 1 hour, 50 rows, code/make_check_sheet.py, seed 77)
One checker, with the sheet (NCT, sponsor, product names, cert date) and public Drugs@FDA/FDA labels. 20 linked rows (is the link right, and is there
an approval in the window by the sponsor), 20 unlinked rows with a name-token overlap in Drugs@FDA (likely misses), 10 unlinked rows without overlap.
The checker answers Y/N: "FDA approved this product (or a new use) for this sponsor within 2 years of the cert date". Miss rate m = N-to-Y
corrections among unlinked, weighted by stratum size; link precision = share of linked rows confirmed. Checker must not see the pipeline's
in-window label before answering (column hidden in the sheet given to them). Pre-set stopping: if precision < 80% or weighted miss rate > 25%,
the paper is reported as "linkage insufficient; bounds only".

## 7. Analysis (code/analyze.py, run once)
Counts by category; L, U, C with Wilson 95% CI (C CI by simple propagation, stated as approximate); results share (any date; within 2y+30d);
paired 2x2 among linked (approved in window vs results posted); strata (prior_orig; sponsor top-10 vs other); sensitivities: strict ORIG-only;
ambiguous trials dropped from denominator; flag-missing trials added. No p-values for the headline; descriptive. Run refuses main mode unless
PROTOCOL.sha256 verifies.

## 8. Pre-stated expectations (not tests)
Lower bound well under 50%; results share higher than approval share; among linked trials results posting tracks approval strongly (pilot 176/180
approved-in-window had results). A reversal of either would be reported as a surprise.

## 9. Risks a referee will raise (author's own list)
1. dispFirstSubmitDate covers certifications AND good-cause extension requests; extensions have no approval basis. Not separable in the API
   (the reason 73 failed). Here it is a stated limitation: the estimand is "among delay records", not "among certificates".
2. Unlinked trials are mostly never-approved codes, but some are approved drugs under a new name; only the 50-row check calibrates this.
3. Drugs@FDA has no indication: efficacy supplement may be an unrelated use; strict ORIG sensitivity and strata mitigate, not remove.
4. Approval in window is not the legal test; the legal test also includes the 30-days-after-approval due date and the filed certification contents.
   The paper audits plausibility of the stated basis, not compliance.
5. 68% results already seen; pilot outcome seen; direction predictable.
6. Sponsor alias list is judgement; applicant may be a licensee.
7. Single checker, 50 rows: wide uncertainty on m.
8. Combination products and CBER biologics are excluded, so the result does not generalise to them.
9. Snapshot of Drugs@FDA after the fact; withdrawn approvals still count (status AP in history).

## 10. Outputs
Aggregates only; no record-level file is published except the 50-row sheet (public identifiers only). Nothing is sent or published by this study folder.
