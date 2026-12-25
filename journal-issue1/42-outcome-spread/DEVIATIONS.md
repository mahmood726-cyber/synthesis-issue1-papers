# Deviations from the frozen protocol

## 1. Extraction rules revised after results (17 December 2026)
**Trigger.** The protocol says that if more than 4 of 80 sampled rows are wrong, extraction is revised and reported as a
deviation. An AI pre-check (not the planned human check) of `results/human_check_80.csv` found all numbers copied
correctly but at least 10 trials wrong in kind: pre-treatment measurements taken as outcomes (NCT04036110,
NCT02690194), change scores classed as final values (NCT00638027, NCT00663858, NCT03112681, NCT03300570), levels classed
as changes (NCT00223080, NCT03106740), a clock time read as a duration (NCT01528787) and a model estimate
(NCT04436497).

**When.** After the frozen results had been seen. The revised rules were written and committed before the revised
analysis was run. They use titles, descriptions, row labels and the sign of the means, not treatment-placebo differences.

**Changes** (`code/extract_v2.py`): exclude outcomes that only name a pre-treatment measurement; more wording for change
scores; post-treatment rows are levels; final values with both means negative are changes; clock times ignored when
choosing the latest row; Bayesian and repeated-measures model estimates excluded.

**Reporting.** The frozen results stay the pre-specified results. The revised ones are reported beside them. A new sample
of 80 rows (seed "n4-2026-12-r2") is needed to judge the revised extraction, because the first sample informed the fix.

## 2. Further extraction fixes and post hoc analyses (17 December 2026)
**Trigger.** An AI review judged that the revised extraction still exceeded the limit of 4 wrong rows in 80.
**Changes** (`code/extract_v3.py`, committed before it was run): where a measure has rows naming a change, only those are
used; where it has a baseline row, its other rows are levels; "shift" outcomes are changes; means described as adjusted
for baseline are excluded; "before treatment" values are excluded.
**Post hoc analyses** (`code/posthoc.py`), requested by the review after it had computed some of them: CV ratio on
absolute mean change; SD ratio at equal means; subsets by observed standardised difference.

## 3. Post hoc robustness analyses after the independent review (23 December 2026)
**Trigger.** The fresh independent review of 22-23 December 2026 (`REVIEW_fresh_22dec.md`) asked for a table of the rows the
AI check judged wrong, bounds on contamination, null simulations for the subset analyses, the verdicts at a narrower margin,
and the share of trials with a mean change near zero.
**Changes.** New code `code/robustness.py` (writes `results/robustness.json`), `code/verify_numbers.py`, `code/resolve_refs.py`;
no extraction rule, analysis code or earlier result file was changed. All of these analyses are post hoc and are labelled so
in the manuscript. The contamination bounds use the latest revised extraction (the sample that was audited); the nulls use the
planned extraction, to match Table 5.
**Not changed on purpose.** `NOVELTY.md` is listed in the SHA-256 table of `FREEZE.md` and was not edited; the new search is in
`NOVELTY_SEARCH_23dec.md`.
**Timing record.** Protocol freeze, three rule versions and the analyses all fell on 17 December 2026 (commits 18:51 to 20:39 UTC).
The repository creation time (18:58 UTC) is the owner's record, not an external timestamp.

## 4. Post hoc sensitivity analyses after the second independent review (25 December 2026)
**Trigger.** `REVIEW_fresh_23dec_second.md` (F items 3 to 8).
**Changes.** New code `code/extra_sensitivity.py` (writes `results/extra_sensitivity.json`): (a) the last instead of the first eligible
primary outcome per trial under the latest revised rules, built by editing the source text of `extract.trial` at run time so no frozen
file is touched, with a check that the first-outcome rebuild equals `results_v3.json`; (b) pooling after removing the 5% of trials at each
end of the log ratio, on the planned and latest revised extraction. Both are post hoc and labelled so (Table E). Manuscript wording: abstract
sentence on contamination now says "in the 80 sampled rows"; "both means above 0.5 SD" paragraph restated on one denominator; revised
bounded-scale count added; "(read first)" removed from a heading. Abstract kept at 349 words by shortening other phrases
("with cluster-robust errors" and "Provisionally," dropped, two phrases reworded).
**Not changed.** No extraction rule, analysis code, frozen file or earlier result file was edited.

## 5. Text-only changes after the third independent review (25 December 2026)
**Trigger.** `REVIEW_fresh_24dec_third.md` (F items 1 to 4). Abstract shortened to 348 words (whitespace count including labels); Table D header and rows corrected, with a row added for the 25 December post hoc analyses; one limitation relabelled X; Methods deviations paragraph shortened. The earlier statement of 349 words above counted without the bold labels.
**Not changed.** No extraction rule, analysis code, frozen file or result file was edited.
