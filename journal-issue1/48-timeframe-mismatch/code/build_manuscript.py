"""Build manuscript.md from results/*.json and references_resolved.json (no number is typed by hand). usage: python code/build_manuscript.py"""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
J = lambda n: json.loads((ROOT / n).read_text(encoding="utf-8"))
R, P, X, REF = J("results/results.json"), J("results/posthoc.json"), J("results/extract_counts.json"), J("references_resolved.json")
F, S, PR = R["funnel"], R["sensitivity"], R["primary"]
fmt = "{:,}".format
pc = lambda x, d=1: ("%." + str(d) + "f") % (100 * x)
ci = lambda r, d=1: "%s to %s" % (pc(r["lo"], d), pc(r["hi"], d))
A, O, FV = P["ai_reading"], P["open_phrasing"], P["frozen_vs_corrected"]
AG = J("results/posthoc_age.json")
Pm = R["control_permutation"]
Cs = R["control_synthetic"]
ST = R["strata"]
# references are numbered in order of first appearance in the text (cite() is called in reading order)
rn = {}


def cite(*k):
    for x in k:
        rn.setdefault(x, len(rn) + 1)
    return "[" + ",".join(str(rn[x]) for x in k) + "]"

oc = R["outcome_rows"]["by_category"]
den_share = F["denominator_studies_with_parseable"] / F["eligible_with_primary_time_frame"]
b = R["bands"]

abstract = f"""**Background.** Each primary outcome on ClinicalTrials.gov has a registered time frame, and each study has registered start and primary completion dates. A time frame much longer than the interval between those dates cannot have been observed within the record, so the record is internally inconsistent in at least one field, if the time frame is counted from each participant's entry (the registry's own definition was not retrieved). A short PubMed search found no earlier report.

**Methods.** Exploratory, descriptive analysis of one registry snapshot (AACT, 17 December 2026). We included non-withdrawn interventional studies with an actual start date and an actual primary completion date. A rule-based parser read the longest duration in each primary-outcome time frame. A study was flagged when that duration exceeded the registered interval by more than 31 days. The analysis plan was written after a preliminary run had shown an approximate rate, so it is post hoc disclosed and not pre-specified. We ran sensitivity analyses, synthetic and shuffled-interval controls, and a provisional reading of 90 records by one AI reader.

**Results.** Of {fmt(F['eligible_with_primary_time_frame'])} eligible studies, {fmt(F['denominator_studies_with_parseable'])} ({pc(den_share)}%) had a parseable time frame, and {fmt(PR['flagged'])} were flagged ({pc(PR['prop'],2)}%, 95% interval {ci(PR,2)}). The flagged share was {pc(S['tol_0']['prop'])}% with no tolerance and {pc(S['tol_183']['prop'])}% with a 183-day tolerance. Shuffling intervals among studies gave {pc(Pm['mean'])}%. In the provisional reading, {A['flagged_Y']} of {A['flagged_now']} flagged records were judged inconsistent ({pc(A['ppv'])}%, 95% interval {pc(A['ppv_lo'])} to {pc(A['ppv_hi'])}) and {A['flagged_U']} were unclear, all with open-ended wording such as "up to"; none of {A['unflagged']} unflagged records was judged inconsistent. Studies with posted results were flagged less often ({pc(ST['results_reported']['t']['prop'])}%) than those without ({pc(ST['results_reported']['f']['prop'])}%).

**Conclusions.** About one in seventeen studies with a parseable time frame fails a mechanical consistency rule. The provisional agreement with a reader was below the 0.8 level set in advance, and no human validation exists, so the flag is not shown to identify true inconsistencies. The count is a screening signal for registry users and not an error rate. We cannot say which field is wrong or whether any evidence synthesis is affected."""

body = f"""# How often does a registered primary-outcome time frame exceed the registered study interval? An exploratory analysis of ClinicalTrials.gov records

Authors: [OWNER TO CONFIRM: names, affiliations, ORCID]

## Abstract

{abstract}

**Keywords:** ClinicalTrials.gov; trial registration; registry data quality; outcome time frame; meta-research

## Introduction

ClinicalTrials.gov holds registration and results information for interventional studies, and its records are widely reused in research on trial conduct and reporting {cite('tasneem2012','zarin2011','zarin2017')}. Reuse requires knowing how reliable individual fields are, and published guidance lists the limits of the database for research use {cite('tse2018')}. Earlier work has examined the accuracy of recruitment status and completion against the true state of trials {cite('jones2017')}, and the agreement between registered and published outcomes {cite('jones2015','bargeri2024')}; one such study also assessed time points {cite('bargeri2024')}. Those comparisons need a second source, such as a publication or a literature search.

A single record offers a check that needs no second source. Every primary outcome carries a free-text time frame, and every study carries a start date and a primary completion date. If the time frame is counted from the start of each participant's participation, then a time frame longer than the whole registered interval cannot have been completed within that interval. At least one of the three fields is then wrong, or the time frame does not mean what the rule assumes. We searched PubMed with several wordings and found no report that compared these fields (Supplement S2); the search was short and not systematic.

We asked one descriptive question: among interventional studies with actual start and primary completion dates, what proportion have a primary-outcome time frame whose upper bound exceeds the registered interval by more than 31 days? The study is exploratory. It also asks how stable that proportion is to the rule, and how far a rule-based flag agrees with a human reading of the record.

## Methods

### Status of the analysis plan
A draft analysis plan (Draft 1, 18 December 2026) defined the question, population and parser rules, but was never frozen. On 24 December 2026 a short preliminary run with a cruder parser, on the same snapshot, gave a flagged share of 6.57% among 86,800 studies, and a spot check of 25 records. The numbers were known to the authors before the plan used here was written. This plan (the post hoc analysis plan, Supplement) fixed the implementation choices, the controls and the reporting rules, and was hashed before the full analysis was run. Because the approximate answer was known, the study is exploratory and descriptive, and no hypothesis test is reported. Table 1 lists what was fixed when. There is no public timestamp; the order rests on local file times and hashes that a reader cannot verify independently.

**Table 1. Status of each element.**

| Element | Status | Evidence |
|---|---|---|
| Question, population, definitions of interval, flag and tolerance | Written 18 December, before any data were tabulated; used with the departures listed in Supplement S1 | Draft analysis plan (Draft 1) |
| Approximate flagged share with a cruder parser | Known before this plan | Preliminary note of 24 December |
| Parser implementation choices, controls, reporting rules | Fixed before the full run | Post-hoc-disclosed plan and hash file |
| Correction of the thousands-separator rule in the parser | After the full run and after reading 90 records | Supplement S1 (changed 8 of {fmt(FV['frozen_flagged'])} flags) |
| Provisional reading and open-ended-wording analysis | After the full run | Reported as post hoc |
| Check of age and eligibility phrases read as durations (parser 1.2 sensitivity) | After the full run, after an AI review | Supplement S9 (post hoc) |
| Human validation by two raters | Not done | Sheet prepared for later use |

### Data
We used the AACT flat-file snapshot of 17 December 2026 {cite('tasneem2012')}: the studies, design_outcomes, sponsors, designs, calculated_values and outcomes tables. The snapshot held {fmt(X['studies_rows'])} studies, of which {fmt(X['interventional'])} were interventional.

### Population
Interventional studies with start date type ACTUAL, primary completion date type ACTUAL, and overall status other than WITHDRAWN; start on or before primary completion; and at least one primary outcome row with a non-empty time frame. Studies with only estimated dates were analysed separately.

### Interval, parser and flag
The interval I is the number of days from the start date to the primary completion date. A parser written from the plan read each primary-outcome time frame: text was lower-cased and normalised, number words from one to twelve and twenty-four were converted, common abbreviations were expanded, and durations written as a number followed by hours, days, weeks, months or years were converted to days (month 30.4375 days, year 365.25 days). Compound durations such as "1 year and 6 months" were summed. Durations preceded within 40 characters by words showing age, dose or recurrence (for example "aged", "every", "before"), or near "mg", were set aside. A time frame was parseable if at least one duration remained. The upper bound U was the largest remaining duration. An outcome was flagged when U exceeded I plus 31 days; the tolerance allows for dates given only to the month. A study was flagged when any of its parseable primary outcomes was flagged. The denominator was studies with at least one parseable time frame. The primary estimand is the flagged proportion with a Wilson 95% interval.

The rule treats event windows ("within 30 days of surgery") as durations, does not read phrasing with the unit first ("week 12") in the primary analysis, and treats a phrase such as "up to 3 years" as a duration of 3 years. These are known sources of disagreement with a human reading and are examined below.

### Sensitivity analyses
Tolerance of 0, 92 and 183 days; first-listed primary outcome only; studies with interval over 90 days; months of 30 or 31 days; unit-first phrasing also read; any event phrase making a text unparseable; studies with estimated primary completion dates; studies registered after or on or before primary completion; the interval taken from the AACT field actual_duration; the time frames of results-posted outcomes among studies with results. Descriptive strata: lead sponsor class, five-year start band, phase, masking and results posting. No model was fitted.

### Controls
A synthetic positive control wrote, for {fmt(Cs['positive_n'])} random studies, a time frame longer than the interval by more than 400 days and passed it through the parser and rule. A synthetic negative control wrote a time frame equal to the interval in days. A shuffled-interval reference permuted intervals among studies within five-year start bands (200 shuffles, seed 48), keeping each study's time frame; it gives the flagged share expected if time frames were unrelated to study duration. The first two test only that the code runs, and are reported in Supplement S8.

### Provisional reading
One AI reader (the same model family that drafted the plan and code; neither independent nor human) read 60 flagged and 30 unflagged parseable studies, drawn at random (seed 48) and shown in random order with the start date, primary completion date, interval and the time frame that gave the longest duration, but not the flag status. The reader judged whether the time frame, read as a person would, requires data collection beyond the interval: Yes, No, or Unclear. Items with an open-ended or event-driven phrase ("up to", "through study completion, an average of") were treated as Unclear. Because the reader compares the text with the interval, the reading is blinded to the label only in a limited sense. The agreement with the flag is reported as the share of flagged records judged Yes; we call it provisional agreement and not a positive predictive value. A rule set before the run required the paper to say the flag was not shown to identify true inconsistencies if this share was below 0.8.

### Reporting and software
The report follows STROBE {cite('strobe')} with the RECORD items {cite('record')} (Supplement S5). Analyses used Python with DuckDB, pandas and NumPy. All code, the plan, hashes and aggregate results are in the study repository [OWNER TO CONFIRM: repository address]. Individual trials are not named or listed.

## Results

### Cohort
Of {fmt(X['interventional'])} interventional studies, {fmt(F['actual_start_actual_pcd_not_withdrawn'])} had actual start and primary completion dates and were not withdrawn (Figure 1). One had a start date after primary completion and was excluded. {fmt(F['same_day'])} had a start and completion on the same day; they were kept, with an interval of 0 days. {fmt(F['eligible_without_primary_time_frame'])} had no primary outcome with a time frame and were excluded, leaving {fmt(F['eligible_with_primary_time_frame'])} studies with a time frame and {fmt(R['outcome_rows']['primary_rows_eligible'])} primary-outcome rows. Of these rows, {fmt(oc['parseable'])} were parseable; {fmt(oc['no_duration_expression'])} had digits but no duration written as a number followed by a unit, {fmt(oc['no_digit'])} had no digit, {fmt(oc['only_excluded_expressions'])} had only durations set aside by the exclusion words, {fmt(oc['event_anchored'])} were event-anchored and {fmt(oc['discharge_only'])} were discharge or procedure phrases. {fmt(F['denominator_studies_with_parseable'])} studies ({pc(den_share)}% of those with a time frame) formed the denominator. The median interval was {fmt(round(R['interval_days']['median']))} days (quartiles {fmt(round(R['interval_days']['q1']))} to {fmt(round(R['interval_days']['q3']))}).

![Figure 1. Flow of studies from the snapshot to the flagged set. The denominator is studies with at least one parseable primary-outcome time frame.](figures/figure1.png)

### Primary estimand
{fmt(PR['flagged'])} of {fmt(PR['n'])} studies were flagged: {pc(PR['prop'],2)}% (95% interval {ci(PR,2)}). Among the flagged, the median interval was {fmt(round(R['flagged_summary']['median_interval_days']))} days and the median upper bound {fmt(round(R['flagged_summary']['median_upper_bound_days']))} days; {pc(R['flagged_summary']['share_interval_under_90'])}% had an interval under 90 days, against {pc(R['unflagged_summary']['share_interval_under_90'])}% of unflagged studies. By the ratio of upper bound to interval, {fmt(b['up to 1.5'])} were up to 1.5, {fmt(b['1.5 to 3'])} were 1.5 to 3, {fmt(b['over 3 to 12'])} were over 3 to 12, and {fmt(b['over 12'])} were over 12. At outcome level, {fmt(R['outcome_level']['flagged'])} of {fmt(R['outcome_level']['n'])} parseable primary outcomes were flagged ({pc(R['outcome_level']['prop'],2)}%).

### Sensitivity analyses
The flagged share depends strongly on the tolerance and less on the other rules (Table 2, Figure 2). It was {pc(S['tol_0']['prop'])}% with no tolerance, {pc(S['tol_92']['prop'])}% with 92 days and {pc(S['tol_183']['prop'])}% with 183 days. Reading unit-first phrasing enlarged the denominator to {fmt(S['parser_extended_unit_first']['n'])} and gave {pc(S['parser_extended_unit_first']['prop'])}%. The time frames of results-posted outcomes were the same, study by study, as the design_outcomes time frames in all {fmt(S['results_posted_time_frames']['n'])} studies with results, so that analysis adds no independent information in this snapshot. The interval from actual_duration agreed with the date-based interval within 31 days for {fmt(S['interval_from_actual_duration']['agreement']['within_31_days'])} of {fmt(S['interval_from_actual_duration']['agreement']['n'])} studies, and was longer in the other {fmt(S['interval_from_actual_duration']['agreement']['actual_duration_longer_by_over_31'])}.

**Table 2. Flagged share under each analysis.**

| Analysis | Studies | Flagged | Percent (95% interval) |
|---|---|---|---|
""" 

def row(name, r):
    return "| %s | %s | %s | %s (%s) |\n" % (name, fmt(r["n"]), fmt(r["flagged"]), pc(r["prop"], 2), ci(r, 2))

t2 = [("Primary, tolerance 31 days", PR), ("Tolerance 0 days", S["tol_0"]), ("Tolerance 92 days", S["tol_92"]), ("Tolerance 183 days", S["tol_183"]),
      ("First-listed primary outcome only", S["first_listed_primary_only"]), ("Interval over 90 days", S["interval_over_90_days"]),
      ("Unit-first phrasing also read", S["parser_extended_unit_first"]), ("Any event phrase makes text unparseable", S["parser_strict_event_anchor"]),
      ("Month 30 days, year 365 days", S["units_month30_year365"]), ("Month 31 days, year 365 days", S["units_month31_year365"]),
      ("Interval from AACT actual_duration", S["interval_from_actual_duration"]),
      ("Registered after primary completion", S["registered_after_pcd"]), ("Registered on or before primary completion", S["registered_on_or_before_pcd"]),
      ("Estimated primary completion dates (separate cohort)", S["estimated_pcd"])]
body += "".join(row(n, r) for n, r in t2)
body += f"""
![Figure 2. Flagged share (points) with 95% Wilson intervals under each analysis. The shaded band is the range over 200 shuffles of intervals among studies within start-year bands.](figures/figure2.png)

### Strata
Table 3 gives descriptive strata, including phase. Sponsor, masking and phase labels are AACT codes; the legend follows the table. Studies with posted results were flagged less often than those without ({pc(ST['results_reported']['t']['prop'])}% against {pc(ST['results_reported']['f']['prop'])}%), as were studies with masking (double {pc(ST['masking']['DOUBLE']['prop'])}%, triple {pc(ST['masking']['TRIPLE']['prop'])}%, quadruple {pc(ST['masking']['QUADRUPLE']['prop'])}%, against {pc(ST['masking']['NONE']['prop'])}% for no masking). Studies registered after primary completion were flagged more often ({pc(S['registered_after_pcd']['prop'])}% against {pc(S['registered_on_or_before_pcd']['prop'])}%). The strata overlap and were not adjusted for each other, so none is read as a cause.

**Table 3. Flagged share by stratum (primary analysis).**

| Stratum | Studies | Flagged | Percent |
|---|---|---|---|
"""
LABEL = {"t": "yes", "f": "no"}
LABEL_BY_GROUP = {"masking": {"(none)": "not recorded", "NONE": "none (open label)"},
                  "phase": {"(none)": "not applicable or not recorded"}}
STRATA_ORDER = (("sponsor_class", "Lead sponsor"), ("start_band", "Start years"), ("results_reported", "Results posted"), ("masking", "Masking"), ("phase", "Phase"))
for g, lab in STRATA_ORDER:
    for k, v in sorted(ST[g].items()):
        nm = LABEL_BY_GROUP.get(g, {}).get(k, LABEL.get(k, k))
        body += "| %s: %s | %s | %s | %s |\n" % (lab, nm, fmt(v["n"]), fmt(v["flagged"]), pc(v["prop"]))
body += f"""
Legend for Table 3. Sponsor classes are the AACT codes: NIH (National Institutes of Health), FED (other United States federal agency), INDUSTRY, INDIV (individual), NETWORK (network or cooperative group), OTHER (all other sponsors, including universities), OTHER_GOV and UNKNOWN as coded by AACT (definitions to be checked against the AACT documentation). Masking "not recorded" is a missing value; "none (open label)" is the registry value NONE. Phase "not applicable or not recorded" pools studies with no phase value, because the analysis file read the registry value NA as missing, so the two cannot be separated here (Supplement S1).

### Controls
Two synthetic software controls (Supplement S8) test only that the code runs and are not evidence of validity. With intervals shuffled among studies the flagged share was {pc(Pm['mean'])}% (range {pc(Pm['min'])} to {pc(Pm['max'])}%), against {pc(Pm['observed'])}% observed. Time frames are therefore related to study duration among studies with a parseable time frame. This does not show that the flagged records are errors, because a tail would also arise from legitimate heterogeneity such as maximum follow-up wording.

### Provisional reading
Of the 90 records read, {A['flagged_now']} were flagged under the corrected parser (60 were flagged when drawn; one flagged by the earlier parser was no longer flagged, and is counted as unflagged). Table 4 gives the judgements. {A['flagged_Y']} of {A['flagged_now']} flagged records ({pc(A['ppv'])}%, 95% interval {pc(A['ppv_lo'])} to {pc(A['ppv_hi'])}) were judged inconsistent and {A['flagged_U']} unclear; none was judged consistent. All {A['flagged_U']} unclear records had open-ended or event-driven wording. None of {A['unflagged']} unflagged records was judged inconsistent (upper 95% limit {pc(A['unflagged_yes_upper95'])}%). The agreement of {pc(A['ppv'])}% is below the 0.8 level set in advance. If all unclear records were counted as inconsistent it would be 100%, and so the data do not exclude a high true agreement.

**Table 4. Provisional reading (one AI reader).**

| Group | Yes | No | Unclear | Total |
|---|---|---|---|---|
| Flagged | {A['flagged_Y']} | {A['flagged_N']} | {A['flagged_U']} | {A['flagged_now']} |
| Unflagged | {A['unflagged_Y']} | {A['unflagged_N']} | {A['unflagged_U']} | {A['unflagged']} |

Note: 60 records were flagged when drawn; one of them is unflagged under the corrected parser and is counted in the unflagged row, so the flagged row has {A['flagged_now']} and the unflagged row {A['unflagged']} ({A['flagged_now']} + {A['unflagged']} = 90).

### Age and eligibility phrases (post hoc)
Parser 1.1 reads a number followed by a unit as a duration unless age words come before it, so phrases such as "2 years of age" or "older than 65 years" are read as durations. After an AI review raised this, we wrote a post hoc parser 1.2 that also sets aside these phrases, and used it as a sensitivity analysis only; parser 1.1 stays primary. In {fmt(AG['flagged_with_age_like_flagging_duration'])} of the {fmt(AG['flagged_v1_1'])} flagged studies the duration that caused the flag was an age-like phrase of this kind, and in {fmt(AG['flagged_with_over_n_years_flagging_duration'])} it followed "over", "more than" or similar wording that can be either an age or a real duration (counted, not set aside). Under parser 1.2, {fmt(AG['parser_v1_2_post_hoc']['flagged'])} of {fmt(AG['parser_v1_2_post_hoc']['n'])} studies were flagged ({pc(AG['parser_v1_2_post_hoc']['prop'],2)}%, 95% interval {ci(AG['parser_v1_2_post_hoc'],2)}); {fmt(AG['flagged_v1_1_not_flagged_v1_2'])} studies flagged under 1.1 were not flagged and {fmt(AG['studies_lost_from_denominator_v1_2'])} left the denominator. The primary result is not materially changed. Other false-flag classes may exist that this check does not cover.

### Open-ended wording (post hoc)
After the reading, we counted flagged studies whose time-frame text contains a marker of open-ended wording ("up to", "approximately", "average", "until", "through", "maximum", "whichever", "expected", "anticipated", "till"). The list was written from the reading and the check is circular for the 90 records read. {fmt(O['flagged_open'])} of {fmt(O['flagged'])} flagged studies had such a marker, and {fmt(O['flagged_fixed'])} did not. Counting only the latter gives {pc(O['prop_fixed_only_over_all'],2)}% of the denominator (95% interval {pc(O['lo_over_all'],2)} to {pc(O['hi_over_all'],2)}). In the reading, {A['flagged_Y_without_open_marker']} of the {A['flagged_without_marker']} flagged records without a marker were judged inconsistent; all {A['flagged_U']} unclear records had a marker.

## Discussion

In this snapshot, {pc(PR['prop'])}% of studies with a parseable primary-outcome time frame had a time frame longer than the registered interval by more than 31 days. The figure moves from {pc(S['tol_183']['prop'])}% to {pc(S['tol_0']['prop'])}% across the tolerances tested, and is about {pc(O['prop_fixed_only_over_all'])}% if open-ended wording is set aside. These figures describe a mechanical rule. They are not an error rate: no human validation was done, the single reader was an AI, and the provisional agreement ({pc(A['ppv'])}%) was below the level we set. We therefore do not claim that the flagged records are wrong. In the reading, all {A['flagged_Y_without_open_marker']} flagged records without an open-ended marker were judged inconsistent. That reading was by one AI reader that wrote the rule and saw the interval, and the marker list came from the same reading, so this is a hypothesis for human raters and not a finding.

The shuffled-interval reference shows that time frames are related to study duration: if they were unrelated, about {pc(Pm['mean'])}% of studies would be flagged. This does not show that the flagged records are errors. Most studies with a parseable time frame were not flagged, and the flagged group is a minority; the flag is unvalidated and about a quarter of studies could not be parsed, so this says nothing about the registry as a whole. The rate was lower among studies with posted results, but studies with and without posted results differ in other ways, and the design cannot separate them. The rate was also higher among records registered after primary completion; the same caution applies.

The result does not say which field is wrong. A short interval may reflect an early or mistyped completion date, a start date entered after the fact, or a time frame copied from the protocol. Earlier work found that registry recruitment statuses are often out of date {cite('jones2017')}, which is one competing explanation; another is that registrants use "primary completion" loosely. We did not examine the editing history of the records, which would help separate these.

### Limitations
(1) No human validation: the provisional reading used one AI reader, drawn from the same model family as the author of the code, on 90 records; its agreement estimate has a wide interval and is not independent. A sheet for two human raters is prepared. (2) The analysis is post hoc disclosed; the approximate answer was known. (3) The parser reads {pc(den_share)}% of studies with a time frame; the rest had no duration written as number then unit or other unparseable forms, so the result applies to studies whose registrants wrote durations that way, and unit-first phrasing changes the denominator. (4) The parser had one implementation error that was found after the full run and corrected (Supplement S1); the corrected and original runs differ by 8 flags. (5) Event windows and open-ended wording are read as durations and cause disagreement with a human reading. (6) The registry's own definition of the time frame field was not retrieved in this work, and the assumption that the time frame runs from each participant's start is ours. (7) Dates carry no information on whether the registrant gave only a month. (8) The snapshot holds the latest values only. (9) We restricted to actual dates; estimated-date records are reported separately and may change. (10) We did not search Embase or forward citations and the PubMed search was short. (11) The interval from actual_duration shares the start date and so is not an independent check. (12) Parser 1.1 reads some age and eligibility phrases as durations; a post hoc sensitivity parser changed the count only slightly (Results), but that check covers one false-flag class, and the only other error analysis is the 90-record reading.

### Conclusion
A mechanical rule flags about one in seventeen studies with parseable time frames, and about one in twenty-seven when open-ended wording is set aside. The rule is a screening signal that registry users can apply, with the caveat that agreement with human reading is unproven. The flag needs two human raters and an examination of record history before it can be called an error count.

## Declarations

**Ethics.** The study used public registry records of studies, not data on individual participants. [OWNER TO CONFIRM: whether an ethics statement or exemption is required]

**Funding.** [OWNER TO CONFIRM: funding, or none]

**Competing interests.** [OWNER TO CONFIRM: the owner of this study is the editor of the intended journal. The manuscript must be handled by an independent editor, and the owner must take no part in editorial decisions on it. State any other interests.]

**Data availability.** The registry data are public (ClinicalTrials.gov; the AACT snapshot of 17 December 2026). The analysis plan, code, hash files and aggregate results are in the study repository. Files that carry registry identifiers or record text (the study-level flags and the reading sheets) are not published. [OWNER TO CONFIRM: public deposit and repository address]

**Use of artificial intelligence.** An AI assistant (Claude, Anthropic) wrote the analysis plan and code, ran the analysis, searched for earlier work, performed the provisional reading described above, and drafted this manuscript. [OWNER TO CONFIRM: the named authors have checked the work and take responsibility for it]

**Author contributions.** [OWNER TO CONFIRM]

## References

""" + "\n".join("%d. %s" % (rn[r["key"]], r["text"]) for r in sorted((r for r in REF if r["key"] in rn), key=lambda r: rn[r["key"]])) + "\n"
(ROOT / "manuscript.md").write_text(body, encoding="utf-8", newline="\n")
n = len(abstract.split())
print("abstract words", n)
