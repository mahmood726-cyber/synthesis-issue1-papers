"""Write manuscript.md from the result files. Every number in the text is computed here; none is typed."""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "code")]
sys.dont_write_bytecode = True
from lib import score_triplet, traceable

load = lambda p: json.loads((ROOT / p).read_text(encoding="utf-8"))
R, T, O = load("results/results.json"), load("data/reference.json"), load("results/outputs.json")
REC = {r["pmid"]: r for r in load("data/records.json")}
F = R["flow"]

P = sorted({t["pmid"] for t in T})
truth = {}
for t in T:
    truth.setdefault(t["pmid"], set()).add(tuple(map(float, t["printed"])))
vol = {}
for m in ("extractor", "baseline"):
    vals = [(p, (e["est"], e["lo"], e["hi"])) for p in P for e in O[p][m] if None not in (e["est"], e["lo"], e["hi"])]
    vol[m] = (sum(tuple(map(float, v)) in truth[p] for p, v in vals), len(vals))
full = lambda e: None not in (e["est"], e["lo"], e["hi"])
bad = [(p, e) for p in P for e in O[p]["extractor"] if full(e) and not traceable(e, REC[p]["text"])]
twins = sum(any(full(x) and (x["lo"], x["hi"]) == (e["lo"], e["hi"]) and traceable(x, REC[p]["text"])
                for x in O[p]["extractor"]) for p, e in bad)
zero = sum(not O[p]["extractor"] for p in P)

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
(ROOT / "results" / "exploratory.json").write_text(json.dumps(
    {"volume": vol, "untraceable": len(bad), "untraceable_with_correct_twin": twins, "abstracts_without_effects": zero, "comparator_cleaned": MAIN,
     "comparator_raw_text": RAWB, "ratios": ratio, "differences": differ},
    indent=1), encoding="utf-8")


def pc(k, n):
    return f"{k:,}/{n:,} ({100 * k / n:.1f}%)"


def prop(d):
    return f"{pc(d['k'], d['n'])}; 95% CI {100 * d['wilson95'][0]:.1f} to {100 * d['wilson95'][1]:.1f}"


def ci(pair):
    return f"{100 * pair[0]:.1f} to {100 * pair[1]:.1f}"


M, A, B = R["primary"], R["after_frozen_commit"], R["before_frozen_commit"]
pair = M["paired"]
names = {"HR": "Hazard ratio", "MD": "Mean difference", "OR": "Odds ratio", "RR": "Risk ratio",
         "RATE": "Rate ratio", "RD": "Risk difference"}
class_rows = "\n".join(
    f"| {names[c]} | {v['triplets']} | {pc(v['recall']['k'], v['triplets'])} | "
    f"{pc(v['baseline_recall']['k'], v['triplets'])} | {v['class_correct_among_matched']['k']}/{v['recall']['k']} |"
    for c, v in sorted(R["strata"]["class"].items(), key=lambda kv: -kv[1]["triplets"]))
sens = {"as_posted_only": "Values printed in the registry's orientation only", "passage_100": "Passage of at most 100 characters",
        "passage_250": "Passage of at most 250 characters", "first_triplet_per_abstract": "First value per abstract only"}
sens_rows = "\n".join(
    f"| {label} | {R['sensitivity'][k]['triplets']} | {100 * R['sensitivity'][k]['recall']['p']:.1f}% | "
    f"{100 * R['sensitivity'][k]['baseline_recall']['p']:.1f}% | {ci(R['sensitivity'][k]['paired']['difference_cluster95'])} |"
    for k, label in sens.items())
eff = R["extractor_effects"]
labels = {"structured": {"True": "Structured abstract", "False": "Unstructured abstract"},
          "orientation": {"as_posted": "Registry orientation", "negated": "Sign reversed", "reciprocal": "Reciprocal"}}
strata_rows = "\n".join(f"| {labels[k][v]} | {d['triplets']} | {d['recall']['k']} | {d['baseline_recall']['k']} |"
                        for k in labels for v, d in R["strata"][k].items())

text = f"""# Recovery of registry-confirmed effect estimates from trial abstracts: a rule-based extractor and a regular expression, and the effect of character clean-up

[OWNER TO CONFIRM: authors, affiliations, ORCID]

## Abstract

**Background.** Rule-based programs that read effect estimates from trial reports are offered as aids to meta-analysis. We tested one against values confirmed by a trial registry.

**Methods.** We froze one extractor (rct-extractor-v2, commit 6427e00) and ran it once on abstracts of randomised trials indexed in PubMed from January 2022 to 15 December 2026 and linked to ClinicalTrials.gov records with posted results. A reference value was an estimate with its 95% confidence limits that was printed in the abstract and agreed with a posted primary-outcome analysis. Records whose identifiers appeared in the software folder were excluded. The primary measure was the share of reference values returned exactly. The comparator was one short regular expression applied after replacing typographic dashes and middle-dot decimal points with plain characters. After seeing the results we also ran it on unaltered text.

**Results.** There were {M['triplets']} reference values from {M['abstracts']} abstracts. The extractor returned {pc(M['recall']['k'], M['recall']['n'])} (cluster 95% CI {ci(M['recall_cluster95'])}) and the regular expression {pc(M['baseline_recall']['k'], M['baseline_recall']['n'])}; difference {100 * pair['difference']:.1f} percentage points (95% CI {ci(pair['difference_cluster95'])}). After the frozen commit, abstracts indexed after the code was written, both recovered {A['recall']['k']} of {A['triplets']}. On unaltered text (post hoc) the expression recovered {pc(RAWB['b'], RAWB['n'])}; difference {100 * RAWB['diff']:.1f} points (95% CI {ci(RAWB['ci'])}). Among values the extractor recovered, {pc(M['class_correct_among_matched']['k'], M['class_correct_among_matched']['n'])} had the correct measure type. Of its values with an interval, {pc(eff['not_traceable']['k'], eff['not_traceable']['n'])} contained a number that was not in the abstract.

**Conclusions.** The extractor recovered fewer values than a regular expression given cleaned-up characters. Most of that advantage came from the clean-up, not the expression; on unaltered text the two were not clearly different. The results concern values that are both printed and registered; they are not a measure of overall accuracy.

## Introduction

Data extraction is a slow step in systematic reviews. ClinicalTrials.gov holds structured results, and programs have been written to take data from the registry itself [1]. Other systems read published abstracts [2], and recent work combines rules with a language model to take arm-level counts from full reports [3]. Ratios, confidence intervals and P values have been extracted from large numbers of MEDLINE abstracts with text patterns [4,5]. A rule-based extractor is attractive because it is cheap and gives the same output every time. Its usefulness depends on how often it returns the estimate a reader would take from the text.

Posted registry analyses offer a reference that was entered separately from the abstract. We asked how often a frozen rule-based extractor returns values that are printed in an abstract and confirmed by the registry, and whether it does better than the simplest reasonable alternative. What is new here is that recall is measured against registry entries. A short PubMed search found no earlier study that did this; other databases were not searched.

## Methods

The plan was fixed and hashed before the extractor was run on any study abstract, and amended twice, also before any extraction. It was not registered, so the hashes have no independent time stamp.

**Software.** rct-extractor-v2 at commit 6427e00 (15 July 2026), called as `extract(abstract, specialty="auto")`. It was not changed during the study. It was written by the study's author. [OWNER TO CONFIRM] It applies several hundred text patterns and chooses a disease profile from the abstract; only the effect estimates from the abstract interface were tested.

**Records.** PubMed query `clinicaltrials.gov[si] AND random*[tiab] AND hasabstract`, entry dates 1 January 2022 to 15 December 2026, downloaded on 16 December 2026. We excluded records whose PMID, PMCID or NCT number appeared in any file or file name of the local software folder, and kept records naming one NCT number whose trial had posted results.

**Reference.** From each trial we took posted primary-outcome analyses with two groups, a two-sided 95% confidence interval and a hazard ratio, odds ratio, risk ratio, rate ratio, mean difference or risk difference. A reference value required the estimate and both limits to appear, in that order, within 160 characters in an abstract mentioning a confidence interval, each agreeing with the registry after rounding or truncation. Ratios needed two decimals and differences one decimal in each number. Reciprocal or sign-reversed forms were also accepted. A value printed in several records counted once.

**Outcomes and comparator.** The primary outcome was exact recovery of all three printed numbers. Secondary outcomes were the measure type, reversed direction, wrong limits, and values not traceable to the abstract. The comparator replaced typographic dashes and middle-dot decimal points with plain characters and then applied one regular expression for "estimate, confidence interval, two limits" (printed in the appendix). Both steps were written and hashed before the run. It assigns no measure type. The extractor does its own character replacement. The run on unaltered text was added after the results were seen, on a referee's finding.

**Analysis.** Proportions have Wilson intervals. Because abstracts can hold several values, we also resampled abstracts (2,000 draws). The paired comparison used the exact McNemar test.

**Amendments.** (1) The first window, after the date of the frozen commit, gave 26 reference values, below the planned minimum of 100, so it was extended back to 2022 and the exclusion widened. (2) A check of the reference showed that bare whole numbers could match by rounding, so all three numbers of a difference were then required to have a decimal.

## Results

The search returned {F['records']:,} records. We excluded {F['excluded_in_repository']:,} found in the software folder, {F['excluded_not_one_nct']:,} without exactly one NCT number and {F['excluded_no_text']} without text. {F['records_linked_to_posted_results']:,} records, from {F['trials_with_posted_results']:,} trials, had posted results; {F['records'] - F['excluded_in_repository'] - F['excluded_not_one_nct'] - F['excluded_no_text'] - F['records_linked_to_posted_results']:,} were dropped for lack of them. These trials held {F['primary_analyses']:,} primary analyses, of which {F['analyses_eligible']:,} were eligible ({F['analysis_measure_excluded']:,} had another or unclear measure, {F['analysis_no_two_sided_95ci']} no two-sided 95% interval, {F['analysis_not_two_groups']} not two groups). The reference had {M['triplets']} values in {M['abstracts']} abstracts.

**Recovery.** The extractor recovered {prop(M['recall'])}. The regular expression recovered {prop(M['baseline_recall'])}. Only the extractor recovered {pair['only_extractor']} values and only the regular expression {pair['only_baseline']} (exact McNemar P = {pair['mcnemar_exact_p']:.1e}). No value was returned reversed, although the design gave little chance to see it, as almost all reference values were in the registry's orientation; {pc(M['outcomes']['limits_wrong']['k'], M['triplets'])} had the right estimate with wrong or missing limits, and {pc(M['outcomes']['not_returned']['k'], M['triplets'])} were not returned. The extractor returned nothing from {zero} of {len(P)} abstracts.

Table 1. Recovery by registry measure type.

| Measure | Reference values | Extractor | Regular expression | Correct type among recovered |
|---|---|---|---|---|
{class_rows}

The gap was largest for mean differences. Risk differences were seldom given the correct type. Post hoc, for ratios the extractor recovered {pc(ratio['e'], ratio['n'])} and the expression {pc(ratio['b'], ratio['n'])}; for mean and risk differences {pc(differ['e'], differ['n'])} and {pc(differ['b'], differ['n'])}. Either method or both recovered {pc(MAIN['union'], MAIN['n'])}.

**Effect of character clean-up (post hoc).**

| Comparator input | Expression | Extractor | Difference, points (95% CI) |
|---|---|---|---|
| Dashes and middle dots replaced (planned) | {pc(MAIN['b'], MAIN['n'])} | {pc(MAIN['e'], MAIN['n'])} | {100 * MAIN['diff']:.1f} ({ci(MAIN['ci'])}) |
| Unaltered text | {pc(RAWB['b'], RAWB['n'])} | {pc(RAWB['e'], RAWB['n'])} | {100 * RAWB['diff']:.1f} ({ci(RAWB['ci'])}) |

On unaltered text only the extractor recovered {RAWB['only_e']} values and only the expression {RAWB['only_b']} (exact McNemar P = {RAWB['mcnemar']:.3f}, which ignores clustering within abstracts; the clustered interval includes zero).

Table 2. Sensitivity analyses.

| Analysis | Values | Extractor | Regular expression | Difference, 95% CI (points) |
|---|---|---|---|---|
{sens_rows}

**Records after the frozen commit.** For abstracts indexed from 16 July 2026, which were indexed after the frozen code was written (an earlier online version could have been seen), there were {A['triplets']} values in {A['abstracts']} abstracts: the extractor recovered {A['recall']['k']} and the regular expression {A['baseline_recall']['k']}. For earlier abstracts the figures were {B['recall']['k']} and {B['baseline_recall']['k']} of {B['triplets']}. The recent subset is too small to compare the methods.

**Output volume (post hoc).** From the same abstracts the extractor returned {vol['extractor'][1]:,} values with intervals, of which {pc(*vol['extractor'])} were reference values; the regular expression returned {vol['baseline'][1]:,}, of which {pc(*vol['baseline'])} were. A value outside the reference is not necessarily wrong: abstracts report secondary outcomes, subgroups and within-group intervals that were not in the reference.

**Wrong values.** {len(bad)} extractor values contained a number that is not in the abstract: each was a wrong point estimate for a mean difference, with the last decimal digit lost (for example -5.33 returned as -5.3). In {twins} of them the correct value was returned as well, so a user would see two conflicting estimates.

**Human check.** Not yet done. [OWNER TO COMPLETE: 40 missed reference values and 40 extractor values, results/human_check_sheet.csv]

## Discussion

A frozen rule-based extractor recovered about half of the effect estimates that abstracts printed and the registry confirmed. A regular expression recovered considerably more only when typographic dashes had first been replaced. The extractor did add information the expression does not give, namely a measure type that was usually correct for ratios, and it produced less output to sift. It also returned wrong point estimates. Neither method recovered enough to replace a human reader.

A simple baseline is worth reporting beside a large rule set, but its text preparation must be stated, since here it mattered more than the pattern. The records indexed after the code was written were too few to settle the comparison.

**Limitations.** The reference contains only values printed in an abstract and matching a posted primary analysis, found by a rule requiring a nearby confidence interval. That rule and the comparator were written by the same author and share this assumption, which favours the comparator. The reference itself has not yet been checked by a person. Most abstracts predate the frozen commit; we can only say their identifiers were not found in the software folder, and compressed files were not searched. Trials were linked by one route, PubMed's registry identifier. Full texts and PDF tables were not tested, although the software also accepts them. The developer of the software is the author of this study. The comparator's precision for measure type cannot be assessed because it reports none.

## Declarations

**Competing interests.** The author wrote the software under test and is the editor of the journal to which this is submitted; an independent editor is required. [OWNER TO CONFIRM]

**Funding.** [OWNER TO CONFIRM]  **Ethics.** Published abstracts and public aggregate registry records only; no participant-level data.

**Data and code.** Code, plan, amendments, PMIDs, NCT numbers and reference values will be released; abstract text will not be redistributed, and files holding it (records, extractor outputs, check sheet) will be withheld. Run with Python 3.13. [OWNER TO CONFIRM: repository]

**Use of AI.** An AI model (Claude) helped design the study, write the code, run the analysis and draft this text. [OWNER TO CONFIRM wording and responsibility]

## References

1. Pradhan R, Hoaglin DC, Cornell M, Liu W, Wang V, Yu H. Automatic extraction of quantitative data from ClinicalTrials.gov to conduct meta-analyses. J Clin Epidemiol. 2019;105:92-100. doi:10.1016/j.jclinepi.2018.08.023. PMID 30257185.
2. Nye BE, Nenkova A, Marshall IJ, Wallace BC. Trialstreamer: mapping and browsing medical evidence in real-time. Proc Conf. 2020;2020:63-69. doi:10.18653/v1/2020.acl-demos.9. PMID 34136886.
3. Lu Y, Wang C, O'Connor AM. Automated approaches to extracting arm-level numerical results from published studies for meta-analysis. Campbell Syst Rev. 2026;22(4):18911803261500439. doi:10.1177/18911803261500439. PMID 43069828.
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
"""
(ROOT / "manuscript.md").write_text(text, encoding="utf-8", newline="\n")
print("words", len(text.split()), "abstract", len(text.split("## Abstract")[1].split("## Introduction")[0].split()))
