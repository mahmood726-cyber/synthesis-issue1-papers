"""Add the retest to the revised manuscript. Every retest number is read from the result files."""
import json, shutil
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
load = lambda p: json.loads((ROOT / p).read_text(encoding="utf-8"))
res, x, flow = load("retest/results/results.json"), load("results/retest_post_hoc.json"), load("retest/data/flow.json")
src = ROOT / "manuscript_before_retest.md"
if not src.exists():
    shutil.copy(ROOT / "manuscript.md", src)
text = src.read_text(encoding="utf-8")

def sub(old, new):
    global text
    assert text.count(old) == 1, old[:60]
    text = text.replace(old, new)

M, C = res["methods"], res["comparisons"]
n, na = res["triplets"], res["abstracts"]
k = lambda m: M[m]["recall"]["k"]
rec = lambda m: f"{k(m)}/{n:,} ({100 * k(m) / n:.1f}%)"
pct = lambda a, b: f"{a:,}/{b:,} ({100 * a / b:.1f}%)"
pts = lambda v: f"{100 * v:+.1f}"
diff = lambda c: f"{pts(C[c]['difference'])} points (95% CI {pts(C[c]['cluster95'][0])} to {pts(C[c]['cluster95'][1])})"
o = x["trial_overlap"]
ov = f"{100 * o['new_minus_old']:+.1f} points (95% CI {pts(o['cluster95'][0])} to {pts(o['cluster95'][1])})"

sub("# Recovery of registry-confirmed effect estimates from trial abstracts: a rule-based extractor and a regular expression, and the effect of character clean-up",
    "# Recovery of registry-confirmed effect estimates from trial abstracts: evaluation, revision and retest of a rule-based extractor")
sub("We tested one against values confirmed by a trial registry.",
    "We tested one against values confirmed by a trial registry, revised it, and tested it again on other abstracts.")
sub("After seeing the results we also ran it on unaltered text.",
    "After seeing the results we also ran it on unaltered text. We then revised the extractor using the first set and, under a plan fixed beforehand, compared old and revised versions on abstracts indexed in 2015 to 2021.")
sub("Of its values with an interval, 15/833 (1.8%) contained a number that was not in the abstract.",
    f"Of its values with an interval, 15/833 (1.8%) contained a number that was not in the abstract. In the retest ({n:,} values, {na} abstracts) the old version recovered {100*k('old')/n:.1f}% and the revised one {100*k('new')/n:.1f}%: difference {diff('new_minus_old')}. The revised version was behind the expression with cleaned characters ({100*k('regex_cleaned')/n:.1f}%) and ahead of it on unaltered text ({100*k('regex_raw')/n:.1f}%).")
a = text.index("**Conclusions.**"); b = text.index("## Introduction")
text = text[:a] + ("**Conclusions.** The first version recovered fewer values than a regular expression given cleaned-up characters. A revision improved recall on abstracts not used to make it, but still did not reach that expression. The results concern values that are both printed and registered; they are not a measure of overall accuracy.\n\n") + text[b:]
# shorter abstract
a = text.index("**Background.**"); b = text.index("**Conclusions.**")
text = text[:a] + f"""**Background.** Programs that read effect estimates from trial reports are offered as aids to meta-analysis. We tested a rule-based extractor against values confirmed by a trial registry, revised it and tested it again.

**Methods.** A reference value was an estimate with its 95% confidence limits that was printed in a PubMed abstract and agreed with a posted primary-outcome analysis on ClinicalTrials.gov. We ran a frozen extractor once on abstracts indexed from 2022 to 2026, against one regular expression given text with typographic dashes and middle-dot decimals replaced. We then revised the extractor using these data and, under a plan fixed beforehand, compared old and revised versions once on abstracts indexed from 2015 to 2021. The expression on unaltered text was also run (post hoc in the first evaluation).

**Results.** In the first evaluation (855 values, 628 abstracts) the extractor recovered 52.5% and the expression 72.3% (difference -19.8 points, 95% CI -23.5 to -16.3); on unaltered text the expression recovered 57.1% (difference -4.6, -9.8 to 0.4). On 24 values indexed after the code was written both recovered 9. The extractor gave a number not in the abstract for 15 of 833 values returned. In the retest ({n:,} values, {na} abstracts) the old version recovered {100*k('old')/n:.1f}% and the revised one {100*k('new')/n:.1f}%: difference {diff('new_minus_old')}. The revised version was behind the expression with replaced characters ({100*k('regex_cleaned')/n:.1f}%) and ahead of it on unaltered text ({100*k('regex_raw')/n:.1f}%).

""" + text[b:]
sub("and whether it does better than the simplest reasonable alternative.",
    "whether it does better than the simplest reasonable alternative, and whether a revision prompted by its failures also works on other abstracts.")
sub("It was not changed during the study.", "It was not changed during the first evaluation.")
sub("**Amendments.** (1)", f"""**Revision and retest.** A plan was written and hashed after the first results and before any change to the software. The first set then served as development data: the AI assistant read its missed values and changed the extractor to read a plain "difference" without the word "mean", to read bracketed abbreviations such as "[HR]", to keep minus signs and never to return part of a number (commit d91b22d). On the development data recovery rose from 449 to 570 of 855, which is not evidence of improvement. The test set used the same query, exclusions and reference rule with entry dates 1 January 2015 to 31 December 2021; its abstracts were not read, and each version was run on it once. The primary retest measure was the difference in exact recall, revised minus old, with abstracts resampled 2,000 times; improvement would be claimed only if the interval was above zero. One amendment, made before scoring, added the expression on unaltered text. The run and analysis scripts were hashed before the test set was complete.

**Amendments.** (1)""")

rows = [("Old extractor (6427e00)", "old"), ("Revised extractor (d91b22d)", "new"),
        ("Expression, characters replaced", "regex_cleaned"), ("Expression, unaltered text", "regex_raw")]
t3 = "\n".join(f"| {label} | {rec(m)} | {M[m]['values']:,} | {pct(M[m]['values_in_reference'], M[m]['values'])} | {M[m]['untraceable_after_percent_dash_correction']} |" for label, m in rows)
names = {"MD": "Mean difference", "HR": "Hazard ratio", "RD": "Risk difference", "OR": "Odds ratio", "RR": "Risk ratio", "RATE": "Rate ratio"}
t4 = "\n".join(f"| {names[c]} | {v['n']} | {v['old']} | {v['new']} | {v['regex_cleaned']} | {v['regex_raw']} |"
               for c, v in sorted(x["by_class"].items(), key=lambda kv: -kv[1]["n"]))
new_only, old_only = C["new_minus_old"]["only_first"], C["new_minus_old"]["only_second"]
sub("**Human check.**", f"""**Retest of the revised extractor.** The search for 2015 to 2021 returned {flow['records']:,} records; {flow['excluded_in_repository']:,} were excluded as found in the software folder and {flow['excluded_not_one_nct']:,} for not naming exactly one trial, and {flow['records_linked_to_posted_results']:,} had posted results. The reference had {n:,} values in {na} abstracts. The revised version recovered {rec('new')} against {rec('old')} for the old one: difference {diff('new_minus_old')}. It recovered {new_only} values the old version missed and missed {old_only} that the old version recovered. No abstract was in both sets; {o['shared_trials']} trials were, and without them the difference was {ov} (post hoc).

Table 3. Retest on 2015 to 2021 abstracts.

| Method | Reference values recovered | Values returned | Returned values in the reference | Values not in the abstract |
|---|---|---|---|---|
{t3}

Against the expression with characters replaced, the revised version differed by {diff('new_minus_regex_cleaned')}; against the expression on unaltered text, by {diff('new_minus_regex_raw')}. The correct measure type was given for {M['new']['class_correct_among_matched']}/{k('new')} recovered values ({M['old']['class_correct_among_matched']}/{k('old')} for the old version).

The last column corrects a fault in our scorer, noted before the run: it read the dash in text such as "8.0%-57.4" as a minus sign. Uncorrected, the counts were {M['old']['untraceable']}, {M['new']['untraceable']}, {M['regex_cleaned']['untraceable']} and {M['regex_raw']['untraceable']}.

The revision returned {x['values_added']['n']} values that the old version did not, of which {x['values_added']['in_reference']} were in the reference, and dropped {x['values_removed']['n']}, none of which were. The others are not necessarily wrong, for the reason given above, but were not checked.

Table 4. Retest recovery by measure type (post hoc).

| Measure | Reference values | Old | Revised | Expression, replaced | Expression, unaltered |
|---|---|---|---|---|---|
{t4}

**Human check.**""")

sub("A simple baseline is worth reporting beside a large rule set,",
    f"The revision shows that part of the shortfall was fixable with a few rules, and that the gain carried over to abstracts that played no part in making them. Most of it came from mean and risk differences. It did not close the gap with the expression on cleaned text, and about one reference value in three was still missed.\n\nA simple baseline is worth reporting beside a large rule set,")
sub("The comparator's precision for measure type cannot be assessed because it reports none.",
    "The comparator's precision for measure type cannot be assessed because it reports none. The retest abstracts are older than the development abstracts, come from the same source and reference rule, and may have been available when the software was first written; the result says nothing about other kinds of text. The revision was made and tested by the same author and AI assistant.")
sub("Code, plan, amendments, PMIDs, NCT numbers and reference values will be released;",
    "Code, plans, amendments, PMIDs, NCT numbers, reference values and the revised extractor will be released;")
(ROOT / "manuscript.md").write_text(text, encoding="utf-8")
print(len(text.split()), len(text[text.index("**Background.**"):text.index("## Introduction")].split()))
