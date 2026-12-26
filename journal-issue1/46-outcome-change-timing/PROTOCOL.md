# Study 46. Analysis plan (DRAFT 1, not frozen; no data tabulated or opened): when are registered primary outcomes changed, relative to primary completion and results posting?

Status: draft for the owner. Written 18 December 2026 from `..\45-registry-history\STUDY45_PRIORART.md` and `PROTOCOL.md` only.
**Source status:** every statement about other papers below is second-hand, taken from the prior-art file (itself an AI search, not
systematic; items there marked AB/SN were not read in full). I opened none of the papers while drafting this. The 2026 preprints
(Purevdorj et al, doi:10.64898/2026.11.17.26368319, read at abstract level only in the prior-art file; Zhang et al, arXiv 2612.08747;
Cho, Zhao and Lo, arXiv 2612.06081; the Research Square termination analysis, rs-11447828) **must be read in full by a person or a
checked reading before this plan is frozen**, and the plan revised if they already answer the question. A systematic search is also
still to be done. No references are invented; the DOIs that appear are those in the prior-art file and have not been re-resolved.

## Question
Among interventional trials starting in 2017 or later, when, relative to the registered primary completion date and to the first
posting of results, is the registered primary-outcome set first changed, and does this differ by sponsor class?

## Primary number, estimand, population, unit
- **Primary number:** the cumulative incidence, 24 months after the registered primary completion date, of a first
  **set-level** primary-outcome change (definition D2 below) occurring on or after primary completion, with a 95% interval.
  Reported overall (all sponsors). One primary analysis only.
- **Estimand:** the probability that a trial in the population has had its primary-outcome set changed (an outcome added, dropped, or
  moved between primary and secondary) within 24 months after its registered primary completion, treating removal/withdrawal of the
  record as a competing event and lack of follow-up as censoring. The primary-completion date used is the one in the last copy
  **before** the first copy showing the change (so an edit that moves the date at the same time cannot hide the change). The same
  analysis with the final registered date is a sensitivity analysis.
- **Population:** interventional trials with a start date (anticipated or actual) in 2017 or later; present in at least one copy at
  least 3 months before their registered primary completion date; with at least one primary outcome in the first copy seen;
  and with a registered primary completion date inside the copy window. Trials first seen after their primary completion are excluded
  (their earlier history is invisible). The number excluded at each step is reported.
- **Unit:** trial. Outcome-level counts are descriptive only.
- **Time scale and censoring:** months since registered primary completion, month resolution (copies are monthly; July and August 2021 and
  August 2022 are missing, to be verified). A change is dated to the first copy in which it is visible (upper bound); the interval
  between the previous and that copy is kept for the sensitivity analysis. Censored at the last copy in which the trial appears, or
  at 24 months. Estimator: Aalen-Johansen cumulative incidence; intervals by bootstrap over trials.

## Definition of change (fixed before any tabulation)
Compare the primary-outcome set in consecutive copies, per trial.
- **D1, any text change:** any difference in the raw strings of title, description or time frame.
- **D2, set-level change (the primary definition):** an outcome added, dropped, or moved between primary and secondary, after matching
  outcomes across the two versions (Holst 2023 "major" idea, per the prior-art file; the exact Holst definitions to be copied from the
  paper's text on reading it).
- **D3, human-judged meaningful change:** the verdict of two blind coders on a sample (below).
Headline results are reported under all three, in one table; D2 is the primary because it is the only one that needs no judgement and is
reproducible from the files alone. D3 is estimated for the whole population from the coded sample (stratified weights), not coded for all.

Rules, in order (code in `code\outcome_text.py`, tested on made-up strings only):
1. **Tier 1, deterministic normalisation:** Unicode form, case, dash/quote variants, whitespace, edge punctuation; time-frame units
   (week/wk, month/mo, year/yr, day, hour) mapped to one form. Differences only in these are `FORMAT_ONLY` and count for D1, not D2.
2. **Tier 2, frozen fuzzy matcher:** exact normalised-title matches first, then pairs with similarity at or above a threshold, best first.
   The threshold (placeholder 0.85 in the code, **not frozen**) is set on a separate development sample of pairs that are *not* used in
   the coded sample, then frozen with the protocol hash together with the code version. Matching is one-to-one and tie-broken by
   position.
3. **Classification** into NONE, FORMAT_ONLY, TIMEFRAME_EDIT, DESCRIPTION_EDIT, TITLE_EDIT_MINOR, ADDED, DROPPED, REPLACED,
   MOVED_TO_SECONDARY, PROMOTED_FROM_SECONDARY, MULTIPLE.
4. **Tier 3, people:** at least 400 changes (see below).
Known weaknesses of the rules: an outcome rewritten beyond the threshold is counted as drop plus add (REPLACED); this overstates D2 and
is exactly what the human sample measures. Moves are detected by title match with the secondary list, so a move combined with a rewrite
is seen as drop plus add.

## Human coding (needs people)
- At least 400 changes, drawn at random within strata of rule category (and not stratified on sponsor or results status, which coders do
  not see), oversampling the uncertain categories (REPLACED, TITLE_EDIT_MINOR, MULTIPLE). The number 400 comes from the prior-art
  file's target; no power calculation has been done, and one is needed to show the precision it gives for the proportion judged
  meaningful in each stratum (to do before freezing).
- Two coders, independent and blind to each other, to sponsor, and to results status and to whether the change came before or after
  completion. Each sees the two versions of the outcome text and picks: not meaningful (format, typo, clarification),
  meaningful (different measure, different time point, different threshold, outcome added or removed or moved), cannot tell. Third
  person resolves disagreements. Report Cohen's kappa (and raw agreement) overall and per stratum; Holst 2023 reported kappa 0.81 within-
  registry for a similar task, which is a comparison point, not a target.
- **LLM only as a second reader:** it may triage or flag disagreement, its agreement with the humans is reported, and it never sets a
  label. The prior-art file records a published micro-F1 of 0.78 for such a model, so it cannot be an arbiter.
- Needs two named coders and a third adjudicator. None have been named. Owner to decide.

## Secondary analyses (labelled exploratory unless stated)
- S1. Same cumulative incidence under D1 and under D3 (from the coded sample). Always shown next to the primary.
- S2. By sponsor class (industry; NIH and other US federal; other), taken from the 17 December 2026 snapshot (current class, not
  historical; a limitation). The one sponsor contrast treated as confirmatory is industry against other, as a difference in the
  24-month cumulative incidence; the three pairwise contrasts are Holm-adjusted. Everything else is descriptive with intervals.
- S3. Timing relative to results posting, among trials that post results: share of first changes in the 3 months before the
  results-first-posted date versus other post-completion time, as a within-trial rate ratio; interpreted as description only, because
  change at results submission can be a legitimate correction to match the protocol (needs protocol comparison, not available here).
  Reporters are a selected subset (prior art cites 40 to 64 percent posting when due).
- S4. Before-completion changes, reported separately (change between start and primary completion), because the prior-art file notes the
  2026 preprint finds weaker associations when changes were only pre-completion.
- S5. Calendar period (start 2017 to 2019, 2020 to 2022, 2023 or later), phase, region; calendar effects only described.
Multiplicity: one primary; S2 contrast with Holm as above; no p-values for the rest.

## Sensitivity analyses
1. Change dated at interval midpoint, and at interval lower bound, instead of first-visible copy.
2. Drop trials with a neighbour copy missing (the three known gaps).
3. Final registered primary-completion date instead of previous-copy date.
4. Fuzzy threshold at 0.80 and 0.90.
5. Only trials whose first copy is within 3 months of registration (needs the registration date; verify field).
6. Trials registered before first being seen are excluded versus included (left truncation check).
7. Excluding trials whose primary completion date moved by more than 12 months in the window.
8. Competing event treated as censoring.

## What is already seen
**None.** No AACT table was opened, counted or tabulated for this plan; the download is still running and was not touched. The
only numbers here are from the prior-art file. Before freezing: confirm the schema (the table and column names for primary
completion date, results-first-posted date, outcome type and sponsor class are to be checked against the copies, not assumed;
`design_outcomes` as named in the brief is checked against a file listing only, not contents), then freeze by hash and public
deposit (needs the owner's yes). The human-coded sample is drawn only after the freeze, and the fuzzy threshold is set on a
development sample drawn before it and excluded from it.

## Limitations known in advance
Monthly copies: changes inside a month and intermediate versions are invisible, and several edits within a month merge into one. Three
missing copies. Interval censoring. Changes before first appearance are invisible, so the population is restricted. Primary completion
date is itself edited. Schema and vocabulary changes over ten years need mapping and checking (outcome type labels, status words).
Sponsor class is current, not historical. Changes in the registry are not changes in the trial: a change may correct an earlier error.
No protocol or publication comparison, so no claim about outcome switching or reporting bias; this is registry behaviour. Text
rules cannot read meaning; hence the human sample, and D3 carries sampling error. The per-trial history pages (as used by Holst) give
every version, which the monthly copies do not; the copies' value here is a uniform registry-wide denominator and calendar coverage.

## How it differs from sister study 45
Study 45 asks how long records that are overdue by their own dates stay uncorrected (status and date fields, time-to-event, Kaplan-Meier,
episode as unit, rule-only with a human check on 200 episodes). Study 46 asks when the content of the registered primary outcome
changes relative to completion and results posting (text fields, cumulative incidence with competing risk, trial as unit, text
classification with at least 400 human-coded changes). Shared: the same 117 copies, the missing-copy handling, and the sponsor
classes. Interaction to handle: an overdue record can be corrected by moving the completion date, which affects the clock in study 46,
hence the previous-copy date rule. The two studies should declare each other, use one shared sponsor-class derivation, and not share
a coded sample. Study 45 is the lead per the prior-art recommendation; 46 should not be submitted as if independent.

## How it differs from competitors, and what is and is not new
Not new (per the prior-art file): that primary outcomes are changed after completion; association of changes with industry sponsors and
with positive results (Ramagopalan 2014, doi:10.12688/f1000research.3784.1; Holst 2023, doi:10.1371/journal.pmed.1004306; Florez 2023,
doi:10.1001/jamanetworkopen.2023.13819; the 2026 preprint by Purevdorj et al); the Holst-style major/minor split; LLM-assisted
detection of changes. New, if the search and the full reading of the preprints confirm it: (a) registry-wide denominator from regular
monthly copies rather than a snapshot flag, a regional hand-coded cohort or a publication-linked sample; (b) timing stated as an
incidence curve relative to the registry's own primary completion date, with interval censoring and competing removal, and sponsor
stratification at scale; (c) the same estimate under three definitions with a double-coded sample of at least 400 so the definition
spread is measured (prior estimates run about 15 to 95 percent depending on definition, per the prior-art file); (d) timing around results
posting. Honest verdict carried over from the prior-art file: as a Q1-only outcome-change paper it is incremental; its value depends on
the preprints leaving (b) to (d) open, and on being paired with, or secondary to, study 45.

## Order of work
1. Systematic search; read the 2026 preprints and Holst 2023 in full; revise this plan. 2. Check schema and field names against a copy
listing and schema only, with the owner's go and after the download finishes. 3. Power or precision calculation for the 400. 4. Name
coders; build the coding sheet from the rule output on the development sample only. 5. Set and freeze the fuzzy threshold; freeze plan,
code and hash; public deposit (owner's yes). 6. Run the full classification; draw the coded sample. 7. Human coding, kappa, adjudication.
8. Primary and secondary analyses, sensitivity. 9. Manuscript; declare the author's Cochrane employment; Cochrane data are not used.

## Hardcode and claim disclosure
| Item | Static (fixed here) | Dynamic (from data later) |
|---|---|---|
| Population start year, 24 months, 3-month lead, 400 changes | static, taken from the brief and prior-art file | counts of trials and changes |
| Fuzzy threshold | placeholder 0.85, unfrozen | set on development sample |
| Unit and time-frame maps in code | static, small | none |
| Sponsor class | rule only | read from the 17 December 2026 snapshot |
| All figures about other papers | second-hand from the prior-art file | to be verified on reading |
| All results | none exist | everything |

Code and tests: `code\outcome_text.py`, `code\test_outcome_text.py` (made-up strings only; 15 tests passing on 18 December 2026).
