"""Write supplement.md: protocol sections 3 and 4 verbatim, term lists from the code, tables from results."""
import json

from build_manuscript import state
from common import EXCLUDE_TERMS, RATIO_TERMS, RESULTS, ROOT
from rules import ALL_RULES, COMMENT_FIELDS, POOLED, R5_EXCL, R6_EXCL, SUPERIORITY


def load(n):
    return json.loads((RESULTS / n).read_text(encoding="utf-8"))


def protocol_block():
    s = (ROOT / "PROTOCOL.md").read_text(encoding="utf-8")
    return s[s.index("## 3. Reading values"):s.index("## 5. Outcomes")].strip()


def terms(rx):
    return ", ".join(f"`{t}`" for t in rx.pattern[len(r"\b(?:"):-1].split("|"))


def main():
    R, P, S = load("results.json"), load("parse_summary.json"), load("sample_summary_a1.json")
    c = lambda x: f"{x:,}"
    H, S3 = load("posthoc.json"), load("sample_summary_a3.json")
    L = ["# Supplement", "",
         "## S1. Departures from the protocol and interpretations", "", "The protocol file itself is unchanged.", "",
         "- Added: the protocol was published in a public repository before the download (commit aaae90e).",
         "- Amendment 1 (commit 97c93c3), after raw flag counts were seen and before any human verdict: one flag checked in every flagged Tier A trial; up to 8 trials per Tier B rule; no precision model, Beta interval or Wilson interval; no combined Tier B adjusted share; reliability judged on the confirmed share of flagged Tier A trials.",
         "- Reason for Amendment 1: the sample as first specified drew flags and not trials, all 10 of its R4 items came from one record, and its interval could exclude its own point estimate. No verdict had been entered on it.",
         "- Amendment 2 (commit fc800c9), before any verdict: two colleagues of the owner, instead of the owner alone, each judge half of the items (items 1 to 57 and items 58 to 113).",
         f"- Amendment 3, written after the first two checkers had been sent their items and before any verdict had been returned: a third person judges {S3['n_items']} of the {S3['n_flagged_pool']} flagged items ({S3['n_tierA']} Tier A, {S3['n_tierB']} Tier B; {S3['n_half1']} and {S3['n_half2']} from the two halves); rules for joining the sheets, for disagreement and for reporting agreement.",
         "- Wording: the protocol calls Tier A values that cannot all be true. The paper calls them displayed values incompatible with their labels, because a value may be mislabelled. The rules and the checkers' standard are unchanged.",
         "- Reporting: rule-firing rates of Tier B are no longer given as findings, and C6 and C7 are described as screening signals. The protocol lists the Tier B share as a secondary outcome.",
         "- Parser fix before any rule was run: counts with a zero decimal part are read as integers (unreadable values 2,421 before, 2,044 after).",
         "- Effect types were classed by the listed substrings only; other names of ratios stay unknown.",
         "- R3 applies when every present value among estimate and limits is readable. R4 reads the number after any operator.",
         "- Counts use denominators in participants. C6 is applied per primary outcome.",
         "- Controls were drawn from analyses and group-level counts; 14 of 20 are baseline counts and 1 is an analysis.",
         "- Added after the freeze: a script for the zero-ratio count that the protocol asks for. No rule or threshold changed.",
         "- Added after review, post hoc: a wider ratio list, a description of the C6 flags and a recount of the Tier A denominator (S9). No frozen rule, threshold or exclusion changed.",
         "- After the run, AI assistants examined some flagged records and flag patterns; no rule, threshold or exclusion was changed.",
         "- C5 cannot raise a flag, because the registry calculates Not Completed from Started and Completed.",
         "", "## S2. Reading values and rules, as fixed in the protocol", "",
         "The following is copied from PROTOCOL.md, sections 3 and 4.", "", "<!-- protocol start -->",
         protocol_block().replace("\n## ", "\n### ").replace("## 3.", "### 3.", 1), "<!-- protocol end -->",
         "", "## S3. Term lists as implemented", "",
         "- Effect type excluded, substring of the lower-cased text: " + ", ".join(f"`{t.strip()}`" for t in EXCLUDE_TERMS) + " (the `ln` term is followed by a space); or a ratio together with `difference`.",
         "- Ratio: " + ", ".join(f"`{t}`" for t in RATIO_TERMS) + ", or the whole text is `hr`, `or` or `rr`. Difference: `difference` without `ratio`.",
         "- Fields searched for exclusion words: " + ", ".join(f"`{f}`" for f in COMMENT_FIELDS) + ".",
         "- R5 exclusion words, matched at the start of a word: " + terms(R5_EXCL) + ".",
         "- R6 exclusion patterns, matched at the start of a word (`[- ]?` allows a hyphen, a space or neither): " + ", ".join(f"`{t}`" for t in [r"one[- ]?sided", r"1[- ]?sided", r"non[- ]?inferior", "equivalence", "adjusted p", "bonferroni", "holm", "hochberg", "interaction", "trend", r"within[- ]group", "wilcoxon", r"mann[- ]whitney", r"van[- ]elteren", "sign test"]) + ".",
         "- R5 conditions: hazard ratios, odds ratios from logistic methods and geometric mean ratios, with estimate and limits above zero after subtracting the tolerance. R5 flags a gap between the range of ln(estimate) and the range of the midpoint of the logged limits that is more than 10% of the half-width of the logged interval. Analyses whose method or comments indicate exact, profile, bootstrap, score-based, Bayesian or Firth methods are excluded.",
         "- R6 conditions: a ratio or difference with a two-sided 95% interval, two groups and a superiority hypothesis. R6 flags p of at most 0.01 with the null value inside the interval, or p of at least 0.20 with the null value outside it. Analyses whose method or comments indicate one-sided, non-inferiority, equivalence, multiplicity-adjusted, interaction, trend, within-group or rank-based testing are excluded.",
         "- R6 hypothesis types: " + ", ".join(f"`{t}`" for t in SUPERIORITY) + ".",
         "- Pooled-group words for C6 and C7, whole words: `total`, `all`, `overall`, `combined`, `pooled`.",
         "", "## S4. Unreadable values, by field", "", "| Field | Values present | Unreadable |", "|---|---|---|"]
    L += [f"| {k} | {c(v['present'])} | {c(v['unreadable'])} |" for k, v in P["fields"].items()]
    for n, (key, title) in enumerate([("year_results_first_posted", "year results first posted"),
                                      ("lead_sponsor_class", "lead sponsor class"), ("phase", "phase")], 5):
        L += ["", f"## S{n}. Unadjusted share of trials with a Tier A flag, by {title}", "",
              f"| {title.capitalize()} | Trials eligible | Trials flagged | % |", "|---|---|---|---|"]
        L += [f"| {g} | {c(v['n'])} | {c(v['k'])} | {v['pct']:.2f} |" for g, v in R["descriptive_tierA"][key].items()]
    V = R["sensitivity_raw"]
    L += ["", "## S8. Flags under tolerance and threshold variants", "",
          "Flags are rule firings and not confirmed errors. Tier B counts have no meaning as a prevalence.", "",
          "| Rule | Main | Half unit | No tolerance | R6 at 0.045/0.055 |", "|---|---|---|---|---|"]
    L += [f"| {r} | {c(R['rules'][r]['flags'])} | " + " | ".join(
        c(V[v]["flags"][r]) for v in ("half_delta", "no_tolerance", "r6_around_005")) + " |" for r in ALL_RULES]
    L += ["", "## S9. Post hoc analyses (added after review, before any verdict had been returned)", "",
          "| Measure | Count |", "|---|---|",
          f"| Analyses classed unknown with the word ratio in the effect type | {c(H['wider_analyses'])} |"]
    for r in ("R3", "R5", "R6"):
        L += [f"| {r} on the wider list: eligible analyses | {c(H['eligible_' + r])} |",
              f"| {r} on the wider list: flags | {c(H['flags_' + r])} |",
              f"| {r} on the wider list: trials not flagged by {r} before | {c(H['new_trials_' + r])} |"]
    L += [f"| Trials with a Tier A flag, with the wider list | {c(H['wider_tierA_trials'])} |",
          f"| Analyses excluded only because a longer word contains ratio | {c(H['substring_not_word_excluded'])} |",
          f"| Analyses left unknown that contain ratio only inside a longer word | {c(H['substring_not_word_unknown'])} |",
          f"| C6 flags | {c(H['c6_flags'])} |",
          f"| C6 flags with analysed total at least twice the number started | {c(H['c6_at_least_twice'])} |",
          f"| C6 flags with more outcome groups than first-period flow groups | {c(H['c6_more_groups_than_flow'])} |",
          f"| C6 flags in records with more than one flow period | {c(H['c6_more_than_one_period'])} |",
          f"| Trials eligible for a Tier A rule that raised a flag | {c(H['tierA_denominator_firing_rules_only'])} |",
          "", "For the wider list, names containing geometric, GMT, GMC, gMean or GLSM were treated as geometric mean ratios, names containing hazard or odds as hazard or odds ratios, and all others as ratios to which R5 does not apply.",
          "", "## S10. Human-check sample", "", "| Rule | Trials flagged | Items to check |", "|---|---|---|"]
    L += [f"| {r} | {c(R['rules'][r]['trials_flagged'])} | {S['sampled_per_rule'][r]} |" for r in ALL_RULES]
    done = state()[0]
    res = lambda a, b: a if done else b
    items = [
        ("1a Design in title or abstract", "Partly", "Abstract names one snapshot of registry records; the title does not use the word cross-sectional"),
        ("1b Informative, balanced abstract", "Met", "Abstract"),
        ("2 Background and rationale", "Met", "Introduction"),
        ("3 Objectives", "Met", "Introduction, last paragraph"),
        ("4 Study design", "Met", "Methods: Protocol and amendments"),
        ("5 Setting and dates", "Met", "Methods: Data"),
        ("6a Eligibility and selection", "Met", "Methods: Data; all eligible records"),
        ("6b Matching", "Not applicable", "No matched design"),
        ("7 Variables", "Met", "Methods: Reading values, Rules; S2, S3"),
        ("8 Data sources and measurement", "Met", "Methods: Data, Reading values"),
        ("9 Bias", "Met", "Methods: Human check; Limitations"),
        ("10 Study size", "Met", "All records in the snapshot; human sample sizes in Methods: Human check"),
        ("11 Quantitative variables", "Met", "Methods: Reading values; S2"),
        ("12a Statistical methods", "Met", "Methods: Analysis"),
        ("12b Subgroups and interactions", "Met", "Methods: Analysis; descriptive, no tests"),
        ("12c Missing data", "Met", "Methods: Reading values (unreadable values not guessed); S4"),
        ("12d Sampling strategy", "Met", "Methods: Human check"),
        ("12e Sensitivity analyses", "Met", "Methods: Analysis"),
        ("13a Numbers at each stage", "Met", "Results: Coverage; Table 2"),
        ("13b Reasons for non-participation", "Not applicable", "No record was excluded; rule eligibility is in Table 2"),
        ("13c Flow diagram", "Not met", "No diagram; the numbers are in text and Table 2"),
        ("14a Characteristics of units", "Partly", "Year, sponsor class and phase in S5 to S7"),
        ("14b Missing data per variable", "Met", "S4"),
        ("14c Follow-up time", "Not applicable", "Cross-sectional"),
        ("15 Outcome data", "Met", "Results: Flags; Table 2"),
        ("16a Main estimates and precision", res("Met", "Not met"), res("Results: Human check", "No verdicts in this version; flags only")),
        ("16b Category boundaries", "Met", "Table 2 and S2"),
        ("16c Absolute risk", "Not applicable", "No relative risks estimated"),
        ("17 Other analyses", "Met", "Table 4; S8, S9"),
        ("18 Key results", res("Met", "Partly"), "Discussion"),
        ("19 Limitations", "Met", "Limitations"),
        ("20 Interpretation", "Met", "Discussion"),
        ("21 Generalisability", "Met", "Discussion and Limitations: randomised trials, current records, rules tested"),
        ("22 Funding", "Not met", "Declarations: owner to confirm")]
    L += ["", "## S11. STROBE items (cross-sectional checklist)", "", "| Item | Status | Where or why |", "|---|---|---|"]
    L += [f"| {a} | {b} | {w} |" for a, b, w in items]
    (ROOT / "supplement.md").write_text("\n".join(L) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main()
