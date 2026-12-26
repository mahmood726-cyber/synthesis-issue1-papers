# PLAN_DRAFT (not frozen), registries-1

Working title: How complete is cross-referencing between the EU Clinical Trials Information System and
ClinicalTrials.gov, and can the missing links be found automatically?

Primary estimand (one): the proportion of CTIS public trials with a registrant-supplied link to a
ClinicalTrials.gov record in at least one direction (pre-freeze value 8,346 of 13,112, 63.7%).
Secondary: precision and recall of a title+sponsor+start-year matcher on held-out known links.

## Changes needed before freezing
1. Fix the snapshot dates: pull CTIS and AACT within one day, record both dates and hashes.
2. Pre-specify the gold definition (routes A, B, C), including 3-part EU numbers and a typo rule; list how
   unmatched or mistyped identifiers are counted.
3. Pre-specify threshold rule and prevalence assumption. Report precision as a function of prevalence, not one number.
4. Replace my AI-judged hand check with at least 100 pairs judged by two independent humans, sampled above
   and below the threshold, with an agreed rule for sibling studies and rollover/extension studies.
5. Decide on the 49 CTIS trials with more than one NCT, and on the 42 gold pairs outside the top-50 block.
6. Add a time-based split (train on trials authorised before a date, test after).
7. Report industry and academic sponsors separately (industry is harder: sibling studies).

## Data (open)
CTIS public API (list + retrieve); AACT flat files (`studies`, `sponsors`, `id_information`). No Cochrane data.

## Analyses
- Link completeness by direction, year of authorisation, sponsor type, country, phase.
- Matcher benchmark as in the kill test, specs: title only, title+sponsor, +year; sensitivity: Jaccard, embeddings.
- Removal-control false-positive rate; human-labelled precision for candidate links among unlinked trials.
- Release: pair table (CT number, NCT, route) and code.

## Non-goals
No claims about trial results, publication, or transparency compliance; no use of Cochrane study-level data.

## Risks
Registrant-entered gold; close prior art (PMIDs 32559240, 27422636, 42049315); the CTIS API may change.
