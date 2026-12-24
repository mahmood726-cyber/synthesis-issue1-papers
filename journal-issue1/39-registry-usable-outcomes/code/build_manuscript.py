"""Fill manuscript_template.md from the saved results, draw the figures, write supplement.md.

    python code/build_manuscript.py [human_results.json output_dir]   (arguments only for testing)
"""
import re
import sys
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from common import RESULTS, ROOT, read_json

BLUE, ORANGE, INK, GRID = "#2a78d6", "#eb6834", "#1a1a19", "#d9d8d4"
MEASURES = {"MEAN": "Mean", "NUMBER": "Number (percentage and other)", "COUNT_OF_PARTICIPANTS": "Count of participants",
            "MEDIAN": "Median", "LEAST_SQUARES_MEAN": "Least-squares mean", "NOT_GIVEN": "No measure type",
            "GEOMETRIC_MEAN": "Geometric mean", "COUNT_OF_UNITS": "Count of units",
            "GEOMETRIC_LEAST_SQUARES_MEAN": "Geometric least-squares mean", "LOG_MEAN": "Log mean"}
PHASES = {"EARLY_PHASE1": "Early phase 1", "PHASE1": "Phase 1", "PHASE1/PHASE2": "Phase 1/2", "PHASE2": "Phase 2",
          "PHASE2/PHASE3": "Phase 2/3", "PHASE3": "Phase 3", "PHASE4": "Phase 4", "NA": "Not applicable",
          "not given": "Not given"}
SPONSORS = {"INDUSTRY": "Industry", "OTHER": "Other", "NIH": "NIH", "FED": "US federal", "NETWORK": "Network",
            "OTHER_GOV": "Other government", "INDIV": "Individual", "UNKNOWN": "Unknown"}
YEARS = {y: y for y in ("to 2012", "2013-2016", "2017-2019", "2020 on")}
DESIGNS = {"PARALLEL": "Parallel", "CROSSOVER": "Crossover", "FACTORIAL": "Factorial", "SEQUENTIAL": "Sequential",
           "SINGLE_GROUP": "Single group", "NOT_GIVEN": "Not given"}
SENS = [("one_row", "One row only (one class, at most two categories)"), ("no_percentage", "No percentage rule"),
        ("no_least_squares", "No least-squares means"), ("medians_allowed", "Medians with quartiles or range allowed"),
        ("exact_p_allowed", "Estimate with exact p-value allowed"),
        ("unknown_types_allowed", "Unknown analysis types allowed"),
        ("crossover_removed", "Crossover trials removed"), ("phase_3_and_4_only", "Phase 3 and 4 trials only (including phase 2/3)")]


def c(x):
    return f"{x:,}"


def pct(k, n):
    return f"{100 * k / n:.1f}"


def kn(k, n):
    return f"{c(k)} ({pct(k, n)})"


def pc(x):
    return f"{100 * x:.1f}"


def bars(path, labels, series, total_labels, width=7.2, xmax=100):
    """Horizontal (stacked) bars. series: [(name, colour, values)]."""
    fig, ax = plt.subplots(figsize=(width, 0.42 * len(labels) + 1.1), dpi=200)
    left = [0] * len(labels)
    y = range(len(labels))
    for name, colour, vals in series:
        ax.barh(y, vals, left=left, height=0.62, color=colour, label=name, edgecolor="white", linewidth=1.2)
        left = [a + b for a, b in zip(left, vals)]
    for i, text in enumerate(total_labels):
        ax.text(left[i] + xmax * 0.01, i, text, va="center", fontsize=8, color=INK)
    ax.set_yticks(list(y), labels, fontsize=8, color=INK)
    ax.invert_yaxis()
    ax.set_xlim(0, xmax * 1.16)
    ax.set_xticks([t for t in range(0, int(xmax) + 1, 20)])
    ax.tick_params(axis="x", labelsize=8, colors=INK)
    ax.tick_params(axis="y", length=0)
    ax.set_xlabel("Trials (%)", fontsize=8, color=INK)
    ax.xaxis.grid(True, color=GRID, linewidth=0.6)
    ax.set_axisbelow(True)
    for s in ("top", "right", "left"):
        ax.spines[s].set_visible(False)
    if len(series) > 1:
        ax.legend(fontsize=8, frameon=False, loc="lower center", bbox_to_anchor=(0.45, 1.0), ncol=2)
    fig.tight_layout()
    fig.savefig(path, metadata={"Software": None})
    plt.close(fig)


def figures(R, outdir):
    n = R["n_eligible"]
    fd = outdir / "figures"
    fd.mkdir(parents=True, exist_ok=True)
    routes = [("Posted analysis only", "A_only"), ("Posted analysis and arm results", "both"),
              ("Arm results only", "B_only"), ("Neither", "neither")]
    vals = [100 * R["routes"][k] / n for _, k in routes]
    bars(fd / "figure1.png", [a for a, _ in routes], [("Trials", BLUE, vals)],
         [f"{v:.1f}%" for v in vals], xmax=60)
    alt1 = "Horizontal bar chart. " + "; ".join(f"{a}: {v:.1f}% of trials" for (a, _), v in zip(routes, vals)) + "."

    m = sorted((x for x in R["by_measure"].items() if x[1]["n"] >= 100), key=lambda x: -x[1]["k"] / x[1]["n"])
    a = [100 * v["route_A"] / v["n"] for _, v in m]
    b = [100 * (v["k"] - v["route_A"]) / v["n"] for _, v in m]
    bars(fd / "figure2.png", [f"{MEASURES[k]} (n = {c(v['n'])})" for k, v in m],
         [("Posted analysis", BLUE, a), ("Arm results only", ORANGE, b)], [f"{x + y:.1f}%" for x, y in zip(a, b)])
    alt2 = ("Stacked horizontal bar chart of the share classed as usable, posted analysis plus arm results only. "
            + "; ".join(f"{MEASURES[k]}: {pct(v['k'], v['n'])}% ({pct(v['route_A'], v['n'])}% with a posted analysis)"
                        for k, v in m) + ".")

    rows = [("Main rules", R["usable"])] + [(lab, R["sensitivity"][k]) for k, lab in SENS]
    vals = [100 * v["k"] / v["n"] for _, v in rows]
    bars(fd / "figure3.png", [a for a, _ in rows], [("Trials", BLUE, vals)], [f"{v:.1f}%" for v in vals])
    alt3 = "Horizontal bar chart of the share classed as usable. " + "; ".join(
        f"{a}: {v:.1f}%" for (a, _), v in zip(rows, vals)) + "."
    return alt1, alt2, alt3


TENSE_PENDING = {
    "judge_v": "judge", "use_v": "use", "see_v": "see", "answer_v": "answer", "let_v": "let",
    "unreliable_v": "are to be",
    "sample_sentence": "In each stratum 5 trials are to be judged by both and 15 by each alone, so each person has 60 "
                       "trials and at most 2 hours.",
    "shared_sentence": "For a shared trial the verdict of a checker chosen at random in advance will count.",
}
TENSE_DONE = {
    "judge_v": "judged", "use_v": "used", "see_v": "saw", "answer_v": "answered", "let_v": "let",
    "unreliable_v": "were to be",
    "sample_sentence": "In each stratum 5 trials were judged by both and 15 by each alone, so each person was given 60 "
                       "trials and at most 2 hours.",
    "shared_sentence": "For a shared trial the verdict of a checker chosen at random in advance counted.",
}


def precision(strata):
    """Largest and smallest half-width (percentage points) of the protocol interval with 35 judged per stratum."""
    n, tot = 35, sum(strata.values())
    w = [v / tot for v in strata.values()]
    def half(q):
        return 100 * 1.96 * sum(x * x * q * (1 - q) / n for x in w) ** 0.5
    return half(0.5), half(1 / 37)


def primary_texts(H):
    """Every part of the text that depends on whether the human check is done."""
    done = bool(H) and H["status"] == "COMPLETE"
    return {**(TENSE_DONE if done else TENSE_PENDING), **_primary_texts(H)}


def _primary_texts(H):
    if not H or H["status"] != "COMPLETE":
        return {
            "banner": "**DRAFT. THE PRIMARY RESULT IS AWAITING THE HUMAN CHECK. No person has yet judged any trial. "
                      "Every share in this draft comes from code and is a secondary result.**",
            "abstract_primary": "**Primary outcome: awaiting the human check; no estimate is available.**",
            "abstract_limitation": "Code classification is not yet checked against human judgement.",
            "abstract_conclusion": "No conclusion on the primary question can be drawn until the human check is done.",
            "results_primary": "**Awaiting the human check.** The sample of 105 trials has been drawn (35 per stratum, "
                               "15 judged by both checkers, 60 per checker). No verdict has been recorded. No estimate, "
                               "code accuracy or agreement figure is available.",
            "code_status": "not yet checked by people",
            "discussion_primary": "We cannot yet say what share of trials gives what a meta-analysis needs: the primary "
                                  "estimate awaits the human check.",
            "discussion_code": "The code classification suggests two things that the human check will test.",
            "limitation_check": "The primary outcome awaits the human check; until then every share above rests on "
                                "code, and if the code fails the pre-set 0.90 mark the breakdowns should not be "
                                "treated as findings.",
        }
    m = H["primary"]
    est = f"{pc(m['p'])}% (95% interval {pc(m['low'])} to {pc(m['high'])})"
    provisional = "a stratum has fewer than 25 judged trials"
    prov = f" This estimate is provisional because {provisional}." if H["provisional"] else ""
    ok = H["code_breakdowns_reliable"]
    lo, hi = m["low"], m["high"]
    differ = ("The 2015 figure is a posted or computable comparison, mostly a p-value, in completed phase 3 or 4 "
              "superiority trials; ours is an effect with its standard error in all randomised trials. Because the "
              "quantities differ, neither closeness nor distance between them can be read as similarity or difference "
              "in the registry, or as a trend.")
    if lo <= 0.82 <= hi:
        reading = ("The interval includes 82%, which the protocol fixed in advance as the null result: the "
                   "registry-wide picture does not differ detectably from the 2015 figure for late-phase superiority "
                   "trials, and the contribution is confirmation "
                   + ("and the breakdowns only. " if ok else
                      "only, since the breakdowns did not pass the code check. ") + differ)
        short = ("The interval includes 82%, the pre-set null result. The 2015 figure measures something else, so "
                 "this does not show that the two are similar.")
    else:
        side = "above" if lo > 0.82 else "below"
        reading = (f"The interval lies {side} 82%. {differ} A gap may arise from requiring a standard error rather "
                   "than a p-value, from including earlier-phase and non-superiority trials, from the rules for arm "
                   "results, or from the later years covered.")
        short = (f"The interval lies {side} 82%. The 2015 figure measures something else, so this shows neither a "
                 "difference in the registry nor a trend.")
    if (lo <= 0.82 <= hi) != (lo <= 0.825 <= hi):
        note = (" The 2015 sum is 82.5%, not the 82% fixed in the protocol, and using 82.5% would change whether the "
                "interval includes it.")
        reading += note
        short += note
    if hi < 0.5:
        minority = " Registry records alone give the needed values for only a minority of trials."
        reading += minority
        short += minority

    def ci(x):
        return f"{pc(x['p'])}% (95% interval {pc(x['low'])} to {pc(x['high'])})"

    def exact_text(h):
        a = H["code_accuracy"][h]
        return f"{a['x']} of {a['n']} ({pc(a['p'])}%, exact 95% interval {pc(a['low'])} to {pc(a['high'])})"

    judged = sum(H["counts"][h]["judged"] for h in "ABN")
    usable = sum(H["counts"][h]["usable"] for h in "ABN")
    s, v = H["code_weighted_sensitivity"], H["code_weighted_predictive_value"]

    def two(x):
        return "not defined" if x is None else f"{x:.3f}"

    mark = ("Both reached the pre-set 0.90 mark." if ok else
            "At least one is below the pre-set 0.90 mark, so the code-based breakdowns are unreliable.")
    how = H["how_usable"]
    results = [
        f"The weighted estimate was {est}.{prov} {reading}",
        f"Of the 105 sampled trials, {judged} had a verdict that entered the estimate.",
        f"The code's class was confirmed for {exact_text('A')} in stratum A and {exact_text('B')} in stratum B; "
        f"in stratum N, {exact_text('N')} were judged usable.",
        f"The code's weighted sensitivity was {two(s)} and its weighted predictive value {two(v)}. {mark}",
        f"Of the {usable} judged trials found usable (unweighted), {how['Posted analysis']} were usable by a posted "
        f"analysis only, {how['Arm results']} by arm results only and {how['Both']} by both.",
        f"The weighted share usable with a clear control group was {ci(H['usable_with_clear_control'])}.",
        f"Counting \"cannot decide\" as usable ({H['cannot_decide']} trials), the estimate was "
        f"{ci(H['sensitivity_cannot_decide_as_usable'])}; using the other checker for shared trials, "
        f"{ci(H['sensitivity_other_checker'])}.",
        f"The checkers agreed on {H['agreement']['agree']} of the {H['agreement']['shared_judged_by_both']} shared "
        "trials that both reached.",
    ]
    return {
        "banner": "**DRAFT. Human check complete; text around the primary result needs author review.**",
        "abstract_primary": f"**Primary outcome: {est} of trials were judged usable.**{prov}",
        "abstract_limitation": "The primary estimate rests on a small sample judged by two people.",
        "abstract_conclusion": short,
        "results_primary": " ".join(results),
        "code_status": "checked by people on a sample only",
        "discussion_primary": f"We estimate that {est} of randomised trials with posted results give what a "
                              f"meta-analysis needs for the first primary outcome.{prov} {reading}",
        "discussion_code": ("The code classification, which passed the pre-set check on a sample, suggests two things."
                            if ok else "The code classification did not pass the pre-set check, so the two points "
                                       "below are not findings."),
        "limitation_check": f"The primary estimate rests on {judged} sampled trials judged by two people. "
                            + ("The code-based shares were checked on that sample only." if ok else
                               "The code did not reach the pre-set 0.90 mark, so the code-based shares and breakdowns "
                               "should not be treated as findings."),
    }


def build(human=None, outdir=ROOT):
    R = read_json(RESULTS / "results_code.json")
    P = read_json(RESULTS / "parse_summary.json")
    n = R["n_eligible"]
    if R["excluded"] or R["n_records"] != n:
        raise RuntimeError("text assumes no exclusions")
    frozen = (RESULTS / "frozen_hashes.txt").read_text().split()[2]
    V = primary_texts(human)
    extra = read_json(RESULTS / "posthoc.json")
    V["alt1"], V["alt2"], V["alt3"] = figures(R, outdir)
    bm, rt = R["by_measure"], R["routes"]

    def share(x):
        return pct(x["k"], x["n"])

    hi_, lo_ = precision(R["strata"])
    V.update({
        "prec_max": f"{hi_:.1f}",
        "prec_note": f"{lo_:.1f} if every stratum is all usable or all not usable; the protocol had expected about 4 to 8",
        "n_p3": c(R["by_phase"]["PHASE3"]["n"]), "n_p4": c(R["by_phase"]["PHASE4"]["n"]),
        "n_p23": c(R["by_phase"]["PHASE2/PHASE3"]["n"]), "n_p34": c(R["sensitivity"]["phase_3_and_4_only"]["n"]),
        "n_not_posted": c(extra["first_primary_reporting_status"]["NOT_POSTED"]),
        "n_no_status": c(extra["first_primary_reporting_status"]["NOT_GIVEN"]),
        "n_substring": c(sum(extra["whole_word_ratio_strata_changed"].values())),
        "n": c(n), "raw_files": str(P["raw_files_verified"]), "frozen_time": frozen[11:19] + " UTC",
        "n_usable": c(R["usable"]["k"]), "pct_usable": share(R["usable"]), "n_both": c(rt["both"]),
        "pct_m_COUNT": share(bm["COUNT_OF_PARTICIPANTS"]), "pct_m_MEAN": share(bm["MEAN"]),
        "pct_m_LS": share(bm["LEAST_SQUARES_MEAN"]), "pct_m_MEDIAN": share(bm["MEDIAN"]),
        "n_m_NONE": c(bm["NOT_GIVEN"]["n"]),
        "n_comp": c(R["comparator_identified"]["k"]), "pct_comp": share(R["comparator_identified"]),
        "pct_comp_u": share(R["comparator_among_usable"]),
        "n_any": c(R["any_primary_usable"]["k"]), "pct_any": share(R["any_primary_usable"]),
        "n_outcomes": c(R["all_primary_outcomes"]["n"]), "n_outcomes_u": c(R["all_primary_outcomes"]["k"]),
        "pct_outcomes_u": share(R["all_primary_outcomes"]),
        "pct_s_one_row": share(R["sensitivity"]["one_row"]),
        "pct_s_medians_allowed": share(R["sensitivity"]["medians_allowed"]),
    })
    for h, key in zip("ABN", "ABN"):
        V["n_" + h] = c(R["strata"][key])
        V["pct_" + h] = pct(R["strata"][key], n)

    lines = ["| Measure type | Trials | Usable | With route A | With route B |", "|---|---|---|---|---|"]
    for k, v in sorted(bm.items(), key=lambda x: -x[1]["n"]):
        lines.append(f"| {MEASURES[k]} | {c(v['n'])} | {kn(v['k'], v['n'])} | {kn(v['route_A'], v['n'])} | "
                     f"{kn(v['route_B'], v['n'])} |")
    V["table_measure"] = "\n".join(lines)
    lines = ["| Characteristic | Trials | Usable (%) | With route A (%) |", "|---|---|---|---|"]
    for title, key, names in (("Phase", "by_phase", PHASES), ("Lead sponsor class", "by_sponsor", SPONSORS),
                              ("Year results first posted", "by_year", YEARS), ("Design model", "by_design", DESIGNS)):
        lines.append(f"| **{title}** | | | |")
        for k in names:
            v = R[key].get(k)
            if v:
                lines.append(f"| {names[k]} | {c(v['n'])} | {kn(v['k'], v['n'])} | {kn(v['route_A'], v['n'])} |")
        missing = set(R[key]) - set(names)
        if missing:
            raise RuntimeError(f"unlabelled {key} {missing}")
    V["table_chars"] = "\n".join(lines)
    lines = ["| Specification | Trials | Usable (%) |", "|---|---|---|",
             f"| Main rules | {c(n)} | {kn(R['usable']['k'], n)} |"]
    lines += [f"| {lab} | {c(R['sensitivity'][k]['n'])} | {kn(R['sensitivity'][k]['k'], R['sensitivity'][k]['n'])} |"
              for k, lab in SENS]
    V["table_sens"] = "\n".join(lines)

    text = (ROOT / "code" / "manuscript_template.md").read_text(encoding="utf-8")
    text = re.sub(r"\[\[(\w+)\]\]", lambda g: V[g.group(1)], text)
    (outdir / "manuscript.md").write_text(text, encoding="utf-8", newline="\n")
    supplement(outdir, bool(human and human["status"] == "COMPLETE"))
    print("built manuscript.md, supplement.md, figures")


STROBE = [
    ("1", "Title and abstract: design and balanced summary", "Title; Abstract"),
    ("2", "Background and rationale", "Introduction"), ("3", "Objectives", "Introduction, last paragraph"),
    ("4", "Study design", "Abstract; Methods, Protocol"), ("5", "Setting and dates", "Methods, Data"),
    ("6", "Eligibility and selection", "Methods, Data"), ("7", "Variables", "Methods, Definition of usable"),
    ("8", "Data sources and measurement", "Methods, Data; Strata, sample and human check"),
    ("9", "Bias", "Methods (random strata sample, stratum hidden); Limitations"),
    ("10", "Study size", "Methods, Strata, sample and human check: fixed by the 2-hour limit per checker"),
    ("11", "Quantitative variables and groupings", "Methods, Analysis; Tables 1 to 3"),
    ("12", "Statistical methods, missing data, sensitivity analyses", "Methods, Analysis; supplement S2"),
    ("13", "Participants (here records): numbers at each stage", "Results; Figure 1"),
    ("14", "Descriptive data", "Tables 1 and 2"), ("15", "Outcome data", "Results (primary awaiting human check)"),
    ("16", "Main results with precision", "Awaiting the human check"), ("17", "Other analyses", "Results, Tables 1 to 3"),
    ("18", "Key results", "Discussion"), ("19", "Limitations", "Discussion, Limitations"),
    ("20", "Interpretation", "Discussion"), ("21", "Generalisability", "Limitations"),
    ("22", "Funding", "Declarations [OWNER TO CONFIRM]"),
]


def supplement(outdir, checked):
    dev = (ROOT / "DEVIATIONS.md").read_text(encoding="utf-8")
    interp = dev[dev.index("## A."):].replace("\n## ", "\n### ").replace("## A.", "### A.", 1)
    frozen = (RESULTS / "frozen_hashes.txt").read_text().splitlines()
    out = ["# Supplement", "", "## S1. STROBE items", "", "| Item | Topic | Where |", "|---|---|---|"]
    after = {"15": "Results (primary outcome)", "16": "Results (primary outcome)"}
    out += [f"| {a} | {b} | {after.get(a, w) if checked else w} |" for a, b, w in STROBE]
    out += ["", "## S2. Deviations and interpretations", "", interp.strip(), "",
            "## S3. SHA-256 of files before the rules were run", "", frozen[0].lstrip("# "), ""]
    out += [f"- {l.split()[1]}: {l.split()[0]}" for l in frozen[1:] if l.strip()]
    out += ["", "DEVIATIONS.md has had sections D and E added since its hash was taken. The hash is that of the text "
            "before section D, which is unchanged. The code hashes have no external timestamp."]
    (outdir / "supplement.md").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    if len(sys.argv) == 3:
        build(read_json(Path(sys.argv[1])), Path(sys.argv[2]))
    else:
        p = RESULTS / "human_results.json"
        build(read_json(p) if p.exists() else None)
