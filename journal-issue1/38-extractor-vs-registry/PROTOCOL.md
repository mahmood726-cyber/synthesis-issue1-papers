# Protocol: how often does a rule-based extractor recover the effect estimates that trial abstracts print and ClinicalTrials.gov confirms?

Study S4 of SHORTLIST4.md. Written 16 December 2026, before the extractor was run on any abstract of this study. Hash in PROTOCOL.sha256. The folder is not under version control and nothing is registered, so the hash has no independent timestamp.

## 0. What was known when this was written
- Feasibility counts only: 1,459 PubMed records (entry date 16 July to 15 December 2026, with abstract, ClinicalTrials.gov secondary ID, publication type randomised controlled trial); 1,478 linked trials, 322 with posted results, 305 records linked to those. The counting code read PMIDs, NCT numbers and whether results were posted. No abstract was read, no posted analysis was requested, no extraction was run.
- PubMed novelty search (data/novelty_pubmed.txt). Related: automatic extraction from the registry itself (PMID 30257185); Trialstreamer (PMID 34136886, title only); arm-level extraction with rules plus a language model (PMID 43069828). No study scoring a rule-based effect extractor against posted registry analyses was found. PubMed only.
- The extractor's README states the output fields. The repository's earlier accuracy figures are not used or repeated.

## 1. Software under test
`rct-extractor-v2`, commit 6427e00 (15 July 2026), public API `rct_extractor.extract(abstract, specialty="auto")`, field `effects`. Run from a clean export of that commit. No change to the extractor during the study. It is the journal owner's own software: say so.

## 2. Frame
- PubMed query: `clinicaltrials.gov[si] AND random*[tiab] AND ("2026/07/16"[edat] : "2026/12/15"[edat]) AND hasabstract`. All records; the download date is recorded. Entry date after the frozen commit, so no abstract can have been used to tune that code. (An earlier online version of a text could still have been seen; the next rule limits this.)
- Exclude any record whose PMID or NCT number occurs in any file of the extractor repository at that commit.
- Keep records naming exactly one NCT number whose trial has posted results.
- Abstract text: all AbstractText parts in order, each prefixed by its label, joined by a space. Stored locally only and not redistributed.

## 3. Reference
From each trial's posted analyses of **primary** outcomes (API v2), keep analyses with:
- two groups;
- a two-sided 95% confidence interval;
- readable estimate, lower and upper limit;
- `paramType` mapped to HR, OR, RR, rate ratio, mean difference (including least-squares mean difference) or risk difference. Anything naming a log, percent reduction, efficacy, or an unclear type is excluded. The full mapping is saved.

An analysis is **printed** in an abstract when one passage of at most 160 characters, inside an abstract that mentions "CI" or "confidence interval", holds three numbers that match the registry estimate, lower and upper limit in that order of roles:
- a printed number matches registry value r when r, rounded half-up or truncated to the printed number of decimals, equals it;
- the estimate comes first, then two limits with lower ≤ estimate ≤ upper;
- ratio measures need at least 2 printed decimals in each of the three numbers; differences at least 1 decimal in at least one of the three;
- three orientations are tried: as posted; reciprocal (ratios: 1/estimate, 1/upper, 1/lower); negated (differences). If more than one passage or orientation matches, take the as-posted one first, then the earliest.

The **reference triplet** is the three numbers as printed. The unit is one distinct printed triplet in one abstract. A triplet printed in more than one record is kept once, for the lowest PMID.

The reference therefore measures recovery of values that are printed and registry-confirmed. It says nothing about values that differ between abstract and registry, or about effects the registry does not post.

## 4. Outcomes
An extractor effect **matches** a triplet when its estimate, lower and upper equal the printed values (absolute tolerance 1e-9).

**Primary:** share of reference triplets matched by at least one extractor effect (exact-triplet recall).

Measure classes: registry HR, OR, RR, mean difference and risk difference correspond to extractor HR, OR, RR, MD and ARD/RD; a registry rate ratio accepts IRR or RR.

**Secondary:**
1. Of matched triplets, share with the correct measure class.
2. Share of triplets not matched but returned reversed (reciprocal or negated, allowing rounding to the printed decimals): direction errors.
3. Share with the estimate returned but a wrong or missing limit.
4. Share with nothing returned.
5. The same recall for a **baseline**: one short regular expression, code/baseline.py, written and hashed before any run. The comparison is paired (McNemar exact test; difference with interval).
6. Share of extractor effects with a full interval whose three numbers do not all occur in the abstract text (values not traceable to the input).
7. From the human check: the share of extractor effects from these abstracts that are correct in value, measure, direction and endpoint label.

Strata, descriptive only: measure class; rule-detected specialty; orientation of the printed value relative to the registry; structured versus unstructured abstract.

## 5. Analysis
- Proportions with Wilson 95% intervals. Sensitivity: interval from a bootstrap over abstracts (2,000 draws, seed 20261216), because triplets in one abstract are not independent.
- Sensitivity analyses: as-posted orientation only; passage length 100 and 250 characters; one triplet per abstract (first).
- **Stop rule:** fewer than 100 reference triplets: report as a pilot and do not count it as a paper.
- Low accuracy is reported as found.

## 6. Order of work
1. Write code for the frame, reference, baseline and scoring; test on hand-written examples.
2. Download the frame and build the reference. No extraction.
3. Hash the code, the reference and the baseline (code/freeze.py).
4. Run the extractor and the baseline once. Score.
5. Human check, then write.

After step 3 only a demonstrable programming error in the study code may be fixed, reported with results before and after. A crash of the extractor on an abstract counts as nothing returned.

## 7. Human check (about 3 hours, one person, the owner)
- 40 unmatched reference triplets and 40 extractor effects (random, seed 20261217; all if fewer), shuffled together.
- For an unmatched triplet: is the reference right (the abstract states this estimate and interval for this comparison)? For an effect: are value, measure, direction and endpoint label what the abstract states? Verdicts: yes, no (which part), cannot decide.
- An AI may prepare the sheet and gives no verdict. One checker: agreement is not measured. The checker wrote the software, so is not independent: state this.
- Reported: share of unmatched triplets confirmed as true extractor misses; precision with "cannot decide" counted as wrong, and as right.

## 8. Reporting
STARD-style flow (records, trials, analyses, triplets). Limits to state: one link route (PubMed secondary ID); posted analyses only for primary outcomes; abstracts only, not full texts or PDFs; recall is conditional on the value being printed; five-month window; developer is the journal owner. Release code, PMIDs, NCT numbers and printed triplets; no abstract text. Disclose AI assistance in design and code.
