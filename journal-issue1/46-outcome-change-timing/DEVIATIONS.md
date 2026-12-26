# Deviations and disclosures, study 46 (25 December 2026)

## Status of the plans
- PROTOCOL.md (draft 1, 18 December 2026) was never frozen and was not edited. It has no hash file. Its preconditions (systematic search, full reading of four 2026 preprints, precision calculation for the 400-change human sample, named coders, development sample for the fuzzy threshold) were not met. The paper does not claim to follow it as a pre-registration.
- PROTOCOL_POSTHOC.md was written on 25 December 2026 after KILL_TEST_25dec.md numbers had been seen (10.45% title-set difference at 24 months in a 15,802-trial cohort; 12.69% title or time frame; 4.86% at 12 months). It is a post hoc plan. It was hashed with the code before the first full run.

## Departures from PROTOCOL.md (by design, stated in PROTOCOL_POSTHOC.md)
- D3 (human-judged) and all human coding dropped: no coders. The paper's headline is therefore an automatic, upper-bound definition.
- Sensitivity analyses 3, 5, 6, 7 and secondary analysis S5 not done.
- Sponsor class and results-posting analyses use the current snapshot.
- The planned within-trial rate ratio around results posting became a pooled events-per-person-month ratio (bootstrap over trials).

## Changes after seeing run output
1. Before any full run, `build.py` failed closed because the January 2017 copy has no `start_date` or `primary_completion_date` columns (text month and year only). A parser for those columns was added (no data had been produced). The hash file was rewritten.
2. The first full run (results/flow_run1.json, results/build_run1.log, results/run1_glimpse.json) gave origins before the first copy for 131 trials (earliest January 1900) because the previous-copy date can be a date edited into the past. The rule was changed to "origin = later of the previous-copy date and the previous copy's month" (code/build.py), the code and the hash file were rewritten, and `build.py` was rerun (about 40 minutes). Before the change I had seen: 105,557 / 100,776 trials, the crude shares of trials with any D2 change (10.5%) and any D1 change (19.1%), and the 1900 origins. I had not seen the Aalen-Johansen estimates. PROTOCOL_POSTHOC.md itself was not edited (its clock sentence describes the previous-copy rule; the added "later of" clause is in the paper's Methods and here).
3. `run.py` was run once, after the second build. No change was made to any hashed file after the second hash.

## Second post hoc plan, after the first fresh review (25 December 2026)
- PROTOCOL_POSTHOC2.md and code/review_extra.py were written after all main results were known and hashed in PROTOCOL_POSTHOC2.sha256 (the first plan's hash file was not touched; `sha256sum -c PROTOCOL_POSTHOC.sha256` still passes). They add: date type at the clock start and postponed dates (review F2), results posting stratified by months since the origin (F3), first changes that leave an empty primary set (F4) and the composition of the "other" sponsor class (F10). build.py and run.py were not changed; the main estimates are unchanged.
- The first run of review_extra.py compared the date type with the string "ACTUAL" but the early copies store "Actual"; no trial was classed as actual, which exposed the error. The comparison was made case-insensitive, PROTOCOL_POSTHOC2.sha256 was rewritten, and the script was rerun (about one minute). The first log is kept as results/review_extra_run1_caseBug.log. The date-type result was the only output affected; the empty-set, results-posting and composition outputs were identical in both runs (checked by comparing the two outputs).
- Post-review edits to the manuscript that are not new analyses: citation numbers reordered to follow first citation (F1); "after primary completion" reworded to the registered date, with the limitation stated (F2); Wilson intervals named in Methods (F5); median time to first change labelled descriptive and biased low (F6); 12-month point of the estimator reported as the planned fixed-horizon sensitivity analysis, and the separate 12-month cohort listed under Not done (F7); wording of "rose steadily" (F9); figure axes (F8).
- Review F3 suggested the in-window months lie early in follow-up. The data show the opposite (mean 13.5 months since the origin in the window, 10.1 outside), and stratifying lowers the rate ratio (0.33 to 0.26). Reported as found.
- What I had seen before the second plan: all main results of the first plan. Nothing in the second plan was tuned; every result is reported.

## Points where the plans are wrong or unsupported (plans not edited)
- PROTOCOL.md assumes about 117 monthly copies; 85 exist (the kill test noted the download was incomplete), January 2017 to April 2024, so follow-up ends in April 2024.
- The kill test's fixed baseline (copy nearest completion) differs from the clock used here; the two figures are not comparable.
- Removal as a competing event never occurs among analysed trials (trials absent from the 2026 snapshot are excluded for lack of study type), so the competing-risk machinery has no effect here.
- The results-posting analysis is not the within-trial rate ratio in PROTOCOL.md S3.

## Not done
No systematic search; no full reading of Holst 2023 (abstract only), Purevdorj 2026, Zhang 2026, Cho/Zhao/Lo 2026 or the Research Square termination analysis. These four preprints are not cited. Overlap with them is unknown.
