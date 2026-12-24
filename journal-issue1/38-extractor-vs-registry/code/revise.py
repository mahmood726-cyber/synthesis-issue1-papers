"""One-off edit of write.py after the referee report (review/REVIEW.md, points 1-16)."""
from pathlib import Path

p = Path(__file__).with_name("write.py")
s = p.read_text(encoding="utf-8")


def sub(a, b):
    global s
    assert s.count(a) == 1, (s.count(a), a[:70])
    s = s.replace(a, b)


sub('(ROOT / "results" / "exploratory.json").write_text(', r'''
# Post hoc, after the referee report: the comparator without character replacement, and splits.
import baseline, re
from score import cluster_interval, mcnemar_exact, wilson


def outcome(t, key_outputs):
    return int(score_triplet(t["class"], t["printed"], key_outputs)["outcome"] == "match")


def compare(refs, base_of):
    e = [outcome(t, O[t["pmid"]]["extractor"]) for t in refs]
    b = [outcome(t, base_of[t["pmid"]]) for t in refs]
    n = len(refs)
    return {"n": n, "e": sum(e), "b": sum(b), "diff": (sum(e) - sum(b)) / n,
            "ci": cluster_interval([(t["pmid"], x - y) for t, x, y in zip(refs, e, b)]),
            "only_e": sum(x and not y for x, y in zip(e, b)), "only_b": sum(y and not x for x, y in zip(e, b)),
            "union": sum(x or y for x, y in zip(e, b))}


cleaned = {p: O[p]["baseline"] for p in P}
raw = {p: [{"type": None, "est": float(a), "lo": float(b), "hi": float(c)}
           for a, b, c in baseline.PATTERN.findall(REC[p]["text"])] for p in P}
MAIN, RAWB = compare(T, cleaned), compare(T, raw)
assert (MAIN["e"], MAIN["b"]) == (R["primary"]["recall"]["k"], R["primary"]["baseline_recall"]["k"])
RAWB["mcnemar"] = mcnemar_exact(RAWB["only_e"], RAWB["only_b"])
ratio = compare([t for t in T if t["class"] in ("HR", "OR", "RR", "RATE")], cleaned)
differ = compare([t for t in T if t["class"] in ("MD", "RD")], cleaned)
''' + '(ROOT / "results" / "exploratory.json").write_text(')

sub('"abstracts_without_effects": zero},', '"abstracts_without_effects": zero, "comparator_cleaned": MAIN,\n     "comparator_raw_text": RAWB, "ratios": ratio, "differences": differ},')

# Title and abstract
sub("# Recovery of registry-confirmed effect estimates from trial abstracts by a rule-based extractor: comparison with a single regular expression",
    "# Recovery of registry-confirmed effect estimates from trial abstracts: a rule-based extractor and a regular expression, and the effect of character clean-up")
sub("Rule-based programs that read effect estimates from trial reports are offered as aids to meta-analysis. Their accuracy is often reported on reference sets that were used in development.",
    "Rule-based programs that read effect estimates from trial reports are offered as aids to meta-analysis. We tested one against values confirmed by a trial registry.")
sub("The comparator was one short regular expression.", "The comparator was one short regular expression applied after replacing typographic dashes and middle-dot decimal points with plain characters. After seeing the results we also ran it on unaltered text.")
sub("Among values the extractor recovered,", "After the frozen commit, the only abstracts certainly unused in development, both recovered {A['recall']['k']} of {A['triplets']}. On unaltered text (post hoc) the expression recovered {pc(RAWB['b'], RAWB['n'])}; difference {100 * RAWB['diff']:.1f} points (95% CI {ci(RAWB['ci'])}). Among values the extractor recovered,")
sub("In {pc(eff['not_traceable']['k'], eff['not_traceable']['n'])} of its values with an interval, the three numbers were not all in the abstract.",
    "Of its values with an interval, {pc(eff['not_traceable']['k'], eff['not_traceable']['n'])} contained a number that was not in the abstract.")
sub("**Conclusions.** On this task the extractor recovered fewer values than a single regular expression. It returned about half as many values, a larger share of which were registry-confirmed. These results concern abstracts and values that are both printed and registered; they are not a measure of overall accuracy.",
    "**Conclusions.** The extractor recovered fewer values than a regular expression given cleaned-up characters. Most of that advantage came from the clean-up, not the expression; on unaltered text the two were not clearly different. The results concern values that are both printed and registered; they are not a measure of overall accuracy.")

# Introduction
sub("A rule-based extractor is attractive", "Ratios, confidence intervals and P values have been extracted from large numbers of MEDLINE abstracts with text patterns [4,5]. A rule-based extractor is attractive")
sub("In a PubMed search we did not find an earlier comparison of this kind; other databases were not searched.",
    "What is new here is that recall is measured against registry entries. A short PubMed search found no earlier study that did this; other databases were not searched.")

# Methods
sub("It was written by the study's author. [OWNER TO CONFIRM]", "It was written by the study's author. [OWNER TO CONFIRM] It applies several hundred text patterns and chooses a disease profile from the abstract; only the effect estimates from the abstract interface were tested.")
sub("entry dates 1 January 2022 to 15 December 2026.", "entry dates 1 January 2022 to 15 December 2026, downloaded on 16 December 2026.")
sub("The comparator was a single regular expression for \"estimate, confidence interval, two limits\", written and hashed before the run. It assigns no measure type.",
    "The comparator replaced typographic dashes and middle-dot decimal points with plain characters and then applied one regular expression for \"estimate, confidence interval, two limits\" (printed in the appendix). Both steps were written and hashed before the run. It assigns no measure type. The extractor does its own character replacement. The run on unaltered text was added after the results were seen, on a referee's finding.")

# Results
sub("We excluded {F['excluded_in_repository']:,} found", "We excluded {F['excluded_in_repository']:,} found")
sub("had posted results. These trials", "had posted results; {F['records'] - F['excluded_in_repository'] - F['excluded_not_one_nct'] - F['excluded_no_text'] - F['records_linked_to_posted_results']:,} were dropped for lack of them. These trials")
sub("of which {F['analyses_eligible']:,} were eligible.", "of which {F['analyses_eligible']:,} were eligible ({F['analysis_measure_excluded']:,} had another or unclear measure, {F['analysis_no_two_sided_95ci']} no two-sided 95% interval, {F['analysis_not_two_groups']} not two groups).")
sub("No value was returned reversed;", "No value was returned reversed, although the design gave little chance to see it, as almost all reference values were in the registry's orientation;")
sub("The gap was largest for mean differences. Risk differences were seldom given the correct type.",
    """The gap was largest for mean differences. Risk differences were seldom given the correct type. Post hoc, for ratios the extractor recovered {pc(ratio['e'], ratio['n'])} and the expression {pc(ratio['b'], ratio['n'])}; for mean and risk differences {pc(differ['e'], differ['n'])} and {pc(differ['b'], differ['n'])}. Either method or both recovered {pc(MAIN['union'], MAIN['n'])}.

**Effect of character clean-up (post hoc).**

| Comparator input | Expression | Extractor | Difference, points (95% CI) |
|---|---|---|---|
| Dashes and middle dots replaced (planned) | {pc(MAIN['b'], MAIN['n'])} | {pc(MAIN['e'], MAIN['n'])} | {100 * MAIN['diff']:.1f} ({ci(MAIN['ci'])}) |
| Unaltered text | {pc(RAWB['b'], RAWB['n'])} | {pc(RAWB['e'], RAWB['n'])} | {100 * RAWB['diff']:.1f} ({ci(RAWB['ci'])}) |

On unaltered text only the extractor recovered {RAWB['only_e']} values and only the expression {RAWB['only_b']}.""")
sub("which cannot have been used to develop the frozen code,", "which were indexed after the frozen code was written (an earlier online version could have been seen),")
sub("were not all in the abstract", "were not all in the abstract") if False else None
sub("**Untraceable values.** {len(bad)} extractor values contained a number absent from the abstract. In {twins} of them the correct value was also returned, and the extra one was a mean difference with its second decimal cut off.",
    "**Wrong values.** {len(bad)} extractor values contained a number that is not in the abstract: each was a wrong point estimate for a mean difference, with the last decimal digit lost (for example -5.33 returned as -5.3). In {twins} of them the correct value was returned as well, so a user would see two conflicting estimates.")

# Discussion and limitations
sub("A frozen rule-based extractor recovered about half of the effect estimates that abstracts printed and the registry confirmed, and a single regular expression recovered considerably more.",
    "A frozen rule-based extractor recovered about half of the effect estimates that abstracts printed and the registry confirmed. A regular expression recovered considerably more only when typographic dashes had first been replaced.")
sub("Neither method recovered enough to replace a human reader.", "It also returned wrong point estimates. Neither method recovered enough to replace a human reader.")
sub("The result shows why a large rule set should be compared with a trivial baseline, and tested on records it has not seen, before accuracy is claimed for it.",
    "A simple baseline is worth reporting beside a large rule set, but its text preparation must be stated, since here it mattered more than the pattern. The records certainly unused in development were too few to settle the comparison.")

# Declarations and references
sub("abstract text will not be redistributed.", "abstract text will not be redistributed, and files holding it (records, extractor outputs, check sheet) will be withheld. Run with Python 3.13.")
sub("PMID 43069828.\n", """PMID 43069828.
4. Georgescu C, Wren JD. Algorithmic identification of discrepancies between published ratios and their reported confidence intervals and P-values. Bioinformatics. 2018;34(10):1758-1766. doi:10.1093/bioinformatics/btx811. PMID 29309530.
5. Barnett AG, Wren JD. Examination of CIs in health and medical journals from 1976 to 2019: an observational study. BMJ Open. 2019;9(11):e032506. doi:10.1136/bmjopen-2019-032506. PMID 31753893.

## Appendix

Comparator expression (case-insensitive), where N is `-?(digits with optional decimals)`:

```
{baseline.PATTERN.pattern}
```

Table A1. Recovery by abstract structure and by orientation of the printed value.

| Stratum | Values | Extractor | Expression |
|---|---|---|---|
{strata_rows}

Recovery by rule-detected disease profile (many small groups) is in results/results.json.
""")
sub('eff = R["extractor_effects"]', '''eff = R["extractor_effects"]
labels = {"structured": {"True": "Structured abstract", "False": "Unstructured abstract"},
          "orientation": {"as_posted": "Registry orientation", "negated": "Sign reversed", "reciprocal": "Reciprocal"}}
strata_rows = "\\n".join(f"| {labels[k][v]} | {d['triplets']} | {d['recall']['k']} | {d['baseline_recall']['k']} |"
                        for k in labels for v, d in R["strata"][k].items())''')
p.write_text(s, encoding="utf-8")
