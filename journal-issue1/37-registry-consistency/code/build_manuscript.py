"""Render manuscript.md from templates/manuscript.md and the saved human-check results.

Until results/results_a1.json is complete, the manuscript states that no verdicts are reported.
After join_sheets.py has run on the returned sheets, the same command writes the results in.
"""
import json
import sys

from common import RESULTS, ROOT


def load(name):
    p = RESULTS / name
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else None


def c(x):
    return f"{x:,}"


def pc(x, d=2):
    return f"{x:.{d}f}"


def share(t):
    return f"{c(t['k'])} of {c(t['n'])} trials ({pc(t['pct'])}%)"


def state():
    res, agr = load("results_a1.json"), load("agreement_a3.json")
    done = bool(res and res["status"] == "complete")
    third = bool(done and agr and agr["status"] == "complete")
    return done, third, res, agr


def pending():
    return {
        "JUDGE": "is given", "JUDGE_VERB": "judge", "THIRD_VERB": "judges",
        "ABSTRACT_CHECK": "This version reports no verdicts from the human check, so it gives no estimate of confirmed contradictions.",
        "ABSTRACT_CONCLUSION": "Strict rules flagged few records. A flag is not a confirmed error.",
        "RESULTS_CHECK": "The sample has 113 items: 61 Tier A flags (one in each flagged trial), 32 Tier B flags and 20 controls. Of the 93 flagged items, 30 were drawn for the third checker: 21 Tier A and 9 Tier B, 16 from the first half and 14 from the second. This version reports no verdicts.",
        "DISCUSSION_CHECK": "Without verdicts this is a count of flags and not an error rate.",
        "LIMIT_CHECK": "No verdicts are reported here, so how many flags are correct is unknown.",
    }


NOT_MEASURED = {"status": "not returned"}


def complete(res, agr, join):
    m = res["main"]
    a, up = m["tierA"], res["cannot_decide_confirmed"]["tierA"]
    flagged = sum(v["flagged_trials"] for v in m["tierA_per_rule"].values())
    pct_flagged = pc(100 * m["share_of_flagged_tierA_trials_confirmed"], 1)
    reliable = m["automatic_flags_reliable"]
    verdict = ("At least half of the flagged trials were confirmed." if reliable else
               "Fewer than half of the flagged trials were confirmed, so the automatic flags are not reliable without review.")
    ctrl = res["controls"]
    head = (f"The checked Tier A flag was confirmed in {a['k']} of {flagged} flagged trials ({pct_flagged}%), "
            f"that is {share(a)}.")
    first = [
        head + f" Counting trials with further flags that were not looked at, the upper figure was {c(a['k_upper'])} trials ({pc(a['pct_upper'])}%). {verdict}",
        f"By rule family, the figures were {share(m['tierA_R'])} for the analysis rules and {share(m['tierA_C'])} for the count rules. "
        f"With \"cannot decide\" counted as confirmed the figure was {c(up['k'])} trials ({pc(up['pct'])}%). "
        f"With a tolerance of half a unit it was {c(m['half_delta']['k'])} confirmed (upper figure {c(m['half_delta']['k_upper'])}), and with no tolerance {c(m['no_tolerance']['k'])} (upper figure {c(m['no_tolerance']['k_upper'])}). "
        f"Of the 20 controls, {ctrl['1']} were judged confirmed, {ctrl['2']} explained, {ctrl['3']} a rule or reading error and {ctrl['4']} undecidable.",
    ]
    outside = ([f"Verdicts entered outside a checker's assigned half ({len(join['outside_own_half'])}) were not used."]
               if join["outside_own_half"] else [])
    table = ["**Table 5. Verdicts of the first checkers by rule.** Tier B counts are too small to estimate precision.", "",
             "| Rule | Tier | Trials flagged | Trials checked | Confirmed | Exact 95% interval (%) |", "|---|---|---|---|---|---|"]
    table += [f"| {r} | A | {v['flagged_trials']} | {v['flagged_trials']} | {v['confirmed_trials']} | all checked |"
              for r, v in m["tierA_per_rule"].items() if v["flagged_trials"]]
    table += [f"| {r} | B | {c(v['flagged_trials'])} | {v['checked_trials']} | {v['confirmed']} | {pc(100 * v['interval95'][0], 0)} to {pc(100 * v['interval95'][1], 0)} |"
              for r, v in m["tierB_per_rule"].items()]
    conclusion = ("At least half of the flagged trials held a contradiction that a person confirmed." if reliable else
                  "Automatic flags were not reliable without review by a person.")
    out = {"JUDGE": "was given", "JUDGE_VERB": "judged", "THIRD_VERB": "judged",
           "LIMIT_CHECK": "The verdicts are those of colleagues of the study owner."}
    if agr["status"] == "not returned":
        lines = first + ["The third check was not returned, so agreement between checkers was not measured."] + outside
        out.update(ABSTRACT_CHECK=head + " Agreement between checkers was not measured.", ABSTRACT_CONCLUSION=conclusion,
                   DISCUSSION_CHECK=head, RESULTS_CHECK="\n\n".join(lines) + "\n\n" + "\n".join(table))
        return out
    s = agr["all"]
    sa = agr["tierA"]
    rng = [agr["both_must_confirm"]["tierA"], agr["either_confirms"]["tierA"]]
    agree = (f"The third checker gave the same answer (confirmed or not) as the first on {s['agree_confirmed_or_not']} of {s['n']} items "
             f"and on {sa['agree_confirmed_or_not']} of {sa['n']} Tier A items.")
    if not agr["reproducible"]:
        agree += (" Tier A agreement was below 80%, so the verdicts were not reproducible; "
                  f"the confirmed share ranged from {pc(rng[0]['pct'])}% to {pc(rng[1]['pct'])}% of trials.")
    if agr["both_must_confirm"]["reliable"] != agr["either_confirms"]["reliable"]:
        agree += " Whether at least half of flagged trials were confirmed depended on which checker was followed."
    primary = head if agr["reproducible"] else (
        f"Agreement between checkers was too low for a single figure: trials with a confirmed Tier A flag ranged from {share(rng[0])} to {share(rng[1])}.")
    k = s["kappa_confirmed_or_not"]
    k4 = s["kappa_four_categories"]
    lines = first + [
        agree + f" The exact 95% interval for the share of all items in agreement was {pc(100 * s['interval95'][0], 0)}% to {pc(100 * s['interval95'][1], 0)}%. "
        + (f"Cohen's kappa was {pc(k)}" if k is not None else "Cohen's kappa was not defined")
        + (f" for confirmed or not and {pc(k4)} for the four verdicts." if k4 is not None else " for confirmed or not and not defined for the four verdicts.")
        + f" Counting a double-judged item as confirmed only if both confirmed gave {c(rng[0]['k'])} trials, and if either did, {c(rng[1]['k'])}.",
    ]
    lines += outside
    cells = agr["all"]["table_first_by_third"]
    table += ["", "**Table 6. Verdicts on the double-judged items: first checker (rows) by third checker (columns).**", "",
              "| First checker | Confirmed | Explained | Rule or reading error | Cannot decide |", "|---|---|---|---|---|"]
    table += [f"| {name} | " + " | ".join(str(x) for x in row) + " |"
              for name, row in zip(("Confirmed", "Explained", "Rule or reading error", "Cannot decide"), cells)]
    out.update(
        ABSTRACT_CHECK=primary if not agr["reproducible"] else head + f" The third checker agreed on {s['agree_confirmed_or_not']} of {s['n']} double-judged items.",
        ABSTRACT_CONCLUSION=conclusion if agr["reproducible"] else "The verdicts were not reproducible between checkers.",
        DISCUSSION_CHECK=primary, RESULTS_CHECK="\n\n".join(lines) + "\n\n" + "\n".join(table))
    return out


def render(without_third=False):
    done, third, res, agr = state()
    if done and not third and without_third:
        agr = NOT_MEASURED
    elif done and not third:
        raise SystemExit("first verdicts are complete but results/agreement_a3.json is not: run join_sheets.py with --third")
    values = complete(res, agr, load("join_report.json")) if done else pending()
    text = (ROOT / "templates" / "manuscript.md").read_text(encoding="utf-8")
    for k, v in values.items():
        text = text.replace("{{" + k + "}}", v)
    if "{{" in text:
        raise SystemExit("unfilled token in the manuscript template")
    return text


def main():
    (ROOT / "manuscript.md").write_text(render("--without-third" in sys.argv), encoding="utf-8", newline="\n")
    print("built manuscript.md (" + ("with verdicts" if state()[0] else "no verdicts") + ")")


if __name__ == "__main__":
    main()
