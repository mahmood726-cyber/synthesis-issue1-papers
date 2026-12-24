"""Check every number in manuscript.md and supplement.md against the saved results.

1. Recounts the headline figures from the per-trial file, independently of analysis.py.
2. Builds each sentence fragment and table row that carries a result and requires it verbatim.
3. Sweeps what is left: any other number must be a listed protocol constant, identifier or date.
4. Checks the description of the human check (who judges what) against the amendments and the drawn
   samples, the post hoc counts, the .docx files and, once verdicts exist, every human-check figure.
Exit code 1 on any mismatch.
"""
import gzip
import hashlib
import json
import re
import sys

from docx import Document

from build_manuscript import NOT_MEASURED, complete, render, state
from common import LOCAL, RESULTS, ROOT


def load(name):
    return json.loads((RESULTS / name).read_text(encoding="utf-8"))


R, E, P, S, snap = (load(f) for f in ("results.json", "extra_counts.json", "parse_summary.json",
                                      "sample_summary_a1.json", "snapshot.json"))
P0 = load("parse_summary_before_parser_fix.json")
man = (ROOT / "manuscript.md").read_text(encoding="utf-8")
sup = (ROOT / "supplement.md").read_text(encoding="utf-8")
problems, checked = [], 0


def c(x):
    return f"{x:,}"


def p(k, n, d=2):
    return f"{100 * k / n:.{d}f}"


def expect(ok, what):
    global checked
    checked += 1
    if not ok:
        problems.append(what)


# 1. independent recount
A = ("R1", "R2", "R3", "R4", "C1", "C2", "C3", "C4")
B = ("R5", "R6", "C5", "C6", "C7")
with gzip.open(LOCAL / "trials.jsonl.gz", "rt", encoding="utf-8") as fh:
    T = [json.loads(line) for line in fh]
N = len(T)
expect(N == snap["totalCount"] == R["n_trials"] == len({t["nct"] for t in T}), "trial count")


def share(rules, trials=T, variant="base"):
    el = [t for t in trials if set(rules) & set(t["tally"][variant])]
    return sum(any(t["tally"][variant].get(r, [0, 0])[1] for r in rules) for t in el), len(el)


(ka, na), (kr, nr), (kc, nc), (kb, nb) = share(A), share(A[:4]), share(A[4:]), share(B)
for name, k, n in (("tierA", ka, na), ("tierA_R", kr, nr), ("tierA_C", kc, nc), ("tierB", kb, nb)):
    expect((R["raw"][name]["k"], R["raw"][name]["n"]) == (k, n), "raw " + name)
for r, v in R["rules"].items():
    expect(v["flags"] == sum(f["rule"] == r for t in T for f in t["flags"]), "flag count " + r)
for i, v in enumerate(("half_delta", "no_tolerance", "r6_around_005")):
    for tier, rules in (("tierA", A), ("tierB", B)):
        expect((R["sensitivity_raw"][v][tier]["k"], R["sensitivity_raw"][v][tier]["n"]) == share(rules, variant=v),
               f"sensitivity {v} {tier}")
done, third, res_a1, agr = state()
without_third = done and not third and "not measured" in man
expect(man == render(without_third), "manuscript.md is not what build_manuscript.py renders from the saved results")


# 2. fragments and rows
def need(doc, text, label):
    expect(text in doc, f"{label}: not found: {text}")


cov, par = R["coverage"], P["fields"]
n_prim, n_with = cov["n_primary"], cov["n_primary_with_analysis"]
p3 = R["sensitivity_raw"]["phase3_only"]
H, S3 = load("posthoc.json"), load("sample_summary_a3.json")
M = [
    f"Among {c(N)} trials, strict rules flagged {ka} ({p(ka, na)}%)",
    f"{c(n_with)} of {c(n_prim)} primary outcomes ({p(n_with, n_prim, 1)}%) had any posted statistical analysis",
    f"{c(H['wider_analyses'])} analyses whose effect type contains the word \"ratio\" were not recognised as ratios, against {c(E['class_ratio'])} analyses that were",
    f"raised the number of flagged trials to {H['wider_tierA_trials']} ({p(H['wider_tierA_trials'], na)}%)",
    f"held {c(N)} trials with {c(n_prim)} primary outcomes. Of these outcomes, {c(n_with)} ({p(n_with, n_prim, 1)}%)",
    f"and {c(cov['trials_with_primary_analysis'])} trials ({p(cov['trials_with_primary_analysis'], N, 1)}%) had at least one",
    f"There were {c(cov['n_primary_analyses'])} analyses of primary outcomes. Of these, {c(E['analyses_without_param_type'])} gave no effect type; {c(E['class_difference'])} were classed as differences, {c(E['class_ratio'])} as ratios, {c(E['class_excluded'])} as excluded and {c(E['class_unknown'])} as unknown",
    f"Of {c(sum(v['present'] for v in par.values()))} values examined by the parser, {c(sum(v['unreadable'] for v in par.values()))} were unreadable",
    f"R4 raised {R['rules']['R4']['flags']} flags in {R['rules']['R4']['trials_flagged']} trials, with {E['max_flags_one_trial_R4']} in one trial",
    f"Tier A flag was raised in {ka} of {c(na)} trials ({p(ka, na)}%): {kr} of {c(nr)} trials eligible for the analysis rules ({p(kr, nr)}%) and {kc} of {c(nc)} eligible for the count rules ({p(kc, nc)}%)",
    f"no more than {ka} trials can be confirmed",
    f"the pre-specified figure is {ka}",
    f"{c(H['c6_at_least_twice'])} of its {c(H['c6_flags'])} flags had analysed totals at least twice the number started, {c(H['c6_more_groups_than_flow'])} had more outcome groups than flow groups in the first period, and {c(H['c6_more_than_one_period'])} were in records with more than one flow period",
    f"appeared in {E['ratio_analyses_with_a_zero']} ratio analyses in {E['trials_with_a_zero_ratio']} trials",
    f"Of the analyses classed as unknown, {c(H['wider_analyses'])} had the word \"ratio\" in their effect type. Passing them to the rules added {H['flags_R3']} R3 flags ({H['new_trials_R3']} further trials), {H['flags_R5']} R5 flags and {H['flags_R6']} R6 flags. With the added R3 trials, {H['wider_tierA_trials']} trials ({p(H['wider_tierA_trials'], na)}%)",
    f"so {H['substring_not_word_excluded']} analyses were excluded and {H['substring_not_word_unknown']} left unknown for that reason alone",
    f"{c(H['tierA_denominator_firing_rules_only'])} trials were eligible instead of {c(na)}",
    f"Across {c(N)} randomised trials with posted results, strict rules flagged {ka} records",
    f"a random {S3['n_items']} of the {S3['n_flagged_pool']} flagged items",
    "items 1 to 57 and items 58 to 113",
    "with 4 of 8 confirmed, the interval runs from about 16% to 84%",
    "If agreement on double-judged Tier A items is below 80%",
]
if not done:
    M.append(f"The sample has {S['n_items']} items: {S['n_tierA_items']} Tier A flags (one in each flagged trial), {S['n_tierB_items']} Tier B flags and {S['n_controls']} controls. Of the {S3['n_flagged_pool']} flagged items, {S3['n_items']} were drawn for the third checker: {S3['n_tierA']} Tier A and {S3['n_tierB']} Tier B, {S3['n_half1']} from the first half and {S3['n_half2']} from the second")
for label, k, n in (("Main", ka, na),):
    M.append(f"| {label} | {k} ({p(k, n)}) |")
for label, v in (("Tolerance of half a unit", "half_delta"), ("No tolerance", "no_tolerance")):
    x, xn = share(A, variant=v)
    M.append(f"| {label} | {x} ({p(x, xn)}) |")
P3 = [t for t in T if "PHASE3" in t["phases"]]
(x, xn), (y, yn) = share(A, P3), share(B, P3)
expect((p3["tierA"]["k"], p3["tierB"]["k"]) == (x, y), "phase 3")
M.append(f"| Phase 3, including phase 2/3 ({c(len(P3))} trials) | {x} ({p(x, xn)}) |")
P3only = [t for t in T if t["phases"] == ["PHASE3"]]
x, xn = share(A, P3only)
M.append(f"| Phase 3 alone ({c(len(P3only))} trials) | {x} ({p(x, xn)}) |")
unknown_word = sum(v["analyses"] for k, v in load("paramtype_mapping.json").items()
                   if v["class"] == "unknown" and re.search(r"\bratios?\b", k, re.I))
expect(unknown_word == H["wider_analyses"] == H["eligible_R3"], "wider list size")
expect(H["c6_flags"] == R["rules"]["C6"]["flags"] and H["tierA_trials"] == ka, "post hoc counts against main results")
expect(share(A)[0] <= H["wider_tierA_trials"] == ka + H["new_trials_R3"], "wider list adds only R3 trials to Tier A")
r6 = [sum(t["tally"][v].get("R6", [0, 0])[1] for t in T) for v in ("base", "r6_around_005")]
M.append(f"it raised {r6[0]} flags at 0.01 and 0.20 and {r6[1]} at 0.045 and 0.055")
pairs = {(t["nct"], f["rule"]) for t in T for f in t["flags"] if f["rule"] in A}
expect(len(pairs) == ka == S["n_tierA_items"], "one item per flagged Tier A trial")
unit = {"R1": "analyses", "R2": "analyses", "R3": "analyses", "R4": "analyses", "R5": "analyses",
        "R6": "analyses", "C1": "group totals", "C2": "counts", "C3": "counts", "C4": "group periods",
        "C5": "group periods", "C6": "outcomes", "C7": "trials"}
for r, u in unit.items():
    v = R["rules"][r]
    row = next((l for l in man.splitlines() if l.startswith(f"| {r} |")), "")
    pcell = p(v['trials_flagged'], v['trials_eligible'])
    if v['trials_flagged'] and float(pcell) == 0:
        pcell = "<0.01"  # a non-zero count must not display as 0.00
    tail = (f"| {c(v['eligible_units'])} {u} | {c(v['flags'])} | {c(v['trials_eligible'])} | "
            f"{c(v['trials_flagged'])} ({pcell}) |")
    expect(row.endswith(tail) and row.split("|")[2].strip() == ("A" if r in A else "B"), f"Table 1 {r}: {tail}")
D = R["descriptive_tierA"]
y, s = D["year_results_first_posted"], D["lead_sponsor_class"]
for key, lead in (("to 2012", "to 2012"), ("2013-2016", "for 2013-2016"), ("2017-2019", "for 2017-2019"),
                  ("2020 on", "from 2020")):
    v = y[key]
    M.append(f"{p(v['k'], v['n'])}% {lead} ({v['k']} of {c(v['n'])}")
for cls, lead in (("INDUSTRY", "for industry lead sponsors"), ("OTHER", 'for the class "other"')):
    v = s[cls]
    M.append(f"{p(v['k'], v['n'])}% {lead} ({v['k']} of {c(v['n'])})")
# figures quoted from cited work, not results of this study; read in the PubMed abstracts of refs 9 and 11 on 17 December 2026
M += ["in 5.6% to 7.5% of reported items", "from 2001, about 11% of checked test statistics"]
for m in M:
    need(man, m, "manuscript")

U = []
before = sum(v["unreadable"] for v in P0["fields"].values())
after = sum(v["unreadable"] for v in par.values())
U.append(f"(unreadable values {c(before)} before, {c(after)} after)")
controls = json.loads((LOCAL / "answer_key_a1.json").read_text(encoding="utf-8"))
nc3 = sum(i["control"] and i["rule"] == "C3" for i in controls)
nan = sum(i["control"] and i["unit"] == "analysis" for i in controls)
U.append(f"{nc3} of {S['n_controls']} are baseline counts and {nan} is an analysis")
U += [f"| {k} | {c(v['present'])} | {c(v['unreadable'])} |" for k, v in par.items()]
for key, groups in D.items():
    for g, v in groups.items():
        k, n = share(A, [t for t in T if (
            key == "lead_sponsor_class" and t["sponsor"] == g) or (
            key == "phase" and ("/".join(t["phases"]) or "not given") == g) or (
            key == "year_results_first_posted" and t["year"] is not None and g == (
                "to 2012" if t["year"] <= 2012 else "2013-2016" if t["year"] <= 2016
                else "2017-2019" if t["year"] <= 2019 else "2020 on"))])
        expect((v["k"], v["n"]) == (k, n), f"descriptive {key} {g}")
        U.append(f"| {g} | {c(n)} | {c(k)} | {p(k, n)} |")
for r in unit:
    U.append(f"| {r} | {c(R['rules'][r]['flags'])} | " + " | ".join(
        c(sum(t["tally"][v].get(r, [0, 0])[1] for t in T))
        for v in ("half_delta", "no_tolerance", "r6_around_005")) + " |")
for r in unit:
    U.append(f"| {r} | {c(R['rules'][r]['trials_flagged'])} | {sum(i['rule'] == r and not i['control'] for i in controls)} |")
U += [f"| Analyses classed unknown with the word ratio in the effect type | {c(H['wider_analyses'])} |"]
for r in ("R3", "R5", "R6"):
    U += [f"| {r} on the wider list: eligible analyses | {c(H['eligible_' + r])} |",
          f"| {r} on the wider list: flags | {c(H['flags_' + r])} |",
          f"| {r} on the wider list: trials not flagged by {r} before | {c(H['new_trials_' + r])} |"]
U += [f"| {a} | {c(H[k])} |" for a, k in (
    ("Trials with a Tier A flag, with the wider list", "wider_tierA_trials"),
    ("Analyses excluded only because a longer word contains ratio", "substring_not_word_excluded"),
    ("Analyses left unknown that contain ratio only inside a longer word", "substring_not_word_unknown"),
    ("C6 flags", "c6_flags"), ("C6 flags with analysed total at least twice the number started", "c6_at_least_twice"),
    ("C6 flags with more outcome groups than first-period flow groups", "c6_more_groups_than_flow"),
    ("C6 flags in records with more than one flow period", "c6_more_than_one_period"),
    ("Trials eligible for a Tier A rule that raised a flag", "tierA_denominator_firing_rules_only"))]
U.append(f"a third person judges {S3['n_items']} of the {S3['n_flagged_pool']} flagged items ({S3['n_tierA']} Tier A, {S3['n_tierB']} Tier B; {S3['n_half1']} and {S3['n_half2']} from the two halves)")
block = sup.split("<!-- protocol start -->")[1].split("<!-- protocol end -->")[0].strip()
proto = (ROOT / "PROTOCOL.md").read_text(encoding="utf-8")
want = proto[proto.index("## 3. Reading values"):proto.index("## 5. Outcomes")].strip()
expect(block == want.replace("\n## ", "\n### ").replace("## 3.", "### 3.", 1), "protocol block differs from PROTOCOL.md")
for u in U:
    need(sup, u, "supplement")

expect({r for r, v in R["rules"].items() if not v["flags"]} == {"R1", "C2", "C4", "C5"}, "rules without flags")

# 3. sweep: numbers outside the checked fragments and rows
CONSTANTS = """30 57 58 80 4 16% 84 9 113 8 1934 95 1 2 3 4 5 6 7 8 9 10 11 12 13 15 16 17 18 19 20 21 22 89 0 14 0.01 0.20 0.5 0.045 0.055 2,000 2026 2012 2013 2016 2017 2019 2020 2015""".split()


def sweep(doc, fragments, name):
    body = doc.split("## References")[0]
    if done and name == "manuscript":  # generated text: recounted below and compared with render() above
        blocks = complete(res_a1, agr if third else NOT_MEASURED, load("join_report.json")).values()
        for part in sorted((q for block in blocks for q in block.split("\n")), key=len, reverse=True):
            if len(part) > 15:  # longest first: a sentence can sit inside a longer generated line
                body = body.replace(part, " ")
    body = re.sub(r"<!-- protocol start -->.*?<!-- protocol end -->", " ", body, flags=re.S)
    for f in sorted(fragments, key=len, reverse=True):
        body = body.replace(f, " ")
    body = "\n".join(l for l in body.splitlines() if not re.match(r"\| [RC]\d \|", l))
    body = re.sub(r"(?m)^\| \d+ [A-Z].*$", " ", body)  # STROBE item numbers
    body = re.sub(r"https?://\S+|\[[\d,\- ]+\]|commits? [0-9a-f]{7}|v[0-9]\.[0-9]|Claude Sonnet 5\.5|SHA-256|Amendments? [123]|GLSM|sections 3 and 4|version 2\.0\.5|2026-12-15T10:00:05|mahmood726-cyber|"
                  r"\b[RCS]\d\b|\bS1[01]\b|`1[^`]*`|Table \d|Tables \d-\d|## S\d+\.", " ", body)
    left = [t for t in re.findall(r"\d[\d,]*(?:\.\d+)?", body) if t.rstrip(",") not in CONSTANTS]
    expect(not left, f"{name}: untraced numbers {left}")


expect(snap["version_before"]["dataTimestamp"] == "2026-12-15T10:00:05" == snap["version_after"]["dataTimestamp"]
       and snap["version_before"]["apiVersion"] == "2.0.5", "snapshot stamp")
sweep(man, M, "manuscript")
sweep(sup, U, "supplement")
abstract = man.split("## Abstract")[1].split("## Introduction")[0]
words = len(re.findall(r"\S+", abstract.replace("**", "")))
expect(words <= 350, f"abstract {words} words")
refs = load("reference_check.json")
expect(len(refs) == 14 and all(r["ok"] for r in refs), "references")
web = re.findall(r"^(1[56])\. .*Web page, accessed 16 December 2026\.$", man, re.M)
expect(web == ["15", "16"], "dated web references")
cited = set()
for g in re.findall(r"\[([\d,\- ]+)\]", man.split("## References")[0]):
    for part in g.split(","):
        a, _, b = part.strip().partition("-")
        cited |= set(range(int(a), int(b or a) + 1))
expect(cited == set(range(1, len(refs) + 3)), f"citations {sorted(cited)}")
expect(not re.search(r"NCT\d{8}", man + sup), "trial identifier in text")
amd = (ROOT / "AMENDMENT_1.md").read_text(encoding="utf-8")
for bit in (f"flag was raised in {ka} of {c(na)} trials", f"at least one Tier B flag in {c(kb)}", f"Total {S['n_items']} items", f"{S['n_tierA_items']} items. Within", f"one flag in each as above: {S['n_tierB_items']} items"):
    need(amd, bit, "amendment")
for rel in ("code/sample_a1.py", "code/analysis_a1.py", "code/rules.py", "results/frozen_hashes.txt"):
    expect(hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() in amd, "amendment hash " + rel)
expect(not re.search(r"NCT\d{8}|[A-Z]:\\\\", amd), "identifier or local path in amendment")

amd2 = (ROOT / "AMENDMENT_2.md").read_text(encoding="utf-8")
amd3 = (ROOT / "AMENDMENT_3.md").read_text(encoding="utf-8")
need(amd2, "items 1 to 57 and items 58 to 113", "amendment 2")
for bit in (f"random {S3['n_items']} of the {S3['n_flagged_pool']} flagged items", f"{S3['n_half1']} from items 1 to 57 and {S3['n_half2']} from items 58 to 113",
            f"{S3['pool_half1']} and {S3['pool_half2']} flagged items", f"{S3['n_tierA']} are Tier A and {S3['n_tierB']} Tier B"):
    need(amd3, bit, "amendment 3")
for rel in ("code/sample_a3.py", "code/join_sheets.py", "code/agreement.py", "human_check/human_check_sheet_A3_third.xlsx",
            "human_check/INSTRUCTIONS_A3_third.md"):
    expect(hashlib.sha256((ROOT / rel).read_bytes()).hexdigest() in amd3, "amendment 3 hash " + rel)
expect(hashlib.sha256((ROOT / "AMENDMENT_3.md").read_bytes()).hexdigest() == (ROOT / "AMENDMENT_3.sha256").read_text().split()[0],
       "AMENDMENT_3.sha256")
expect(not re.search(r"NCT\d{8}|[A-Za-z]:\\|/Users/|@", amd3), "identifier, path or address in amendment 3")
third_items = json.loads((LOCAL / "answer_key_a3.json").read_text(encoding="utf-8"))
flagged_items = {i["item"] for i in controls if not i["control"]}
expect(len(set(third_items)) == S3["n_items"] == 30 and set(third_items) <= flagged_items and len(flagged_items) == S3["n_flagged_pool"],
       "third sample is 30 distinct flagged items")
expect((sum(i <= 57 for i in third_items), sum(i > 57 for i in third_items)) == (S3["n_half1"], S3["n_half2"]), "third sample halves")
expect("Two colleagues of the study owner" in man and "A third person" in man, "checkers described")
for stale in ("one of the authors", "one unblinded checker", "One person", "single checker, ", "no second rater", "a census"):
    expect(stale.lower() not in man.lower(), "stale wording in manuscript: " + stale)
expect("DRAFT" not in man, "draft banner in manuscript")
for name, md in (("manuscript", man), ("supplement", sup)):
    d = Document(ROOT / f"{name}.docx")
    text = "\n".join([q.text for q in d.paragraphs] + [x.text for t in d.tables for row in t.rows for x in row.cells])
    for line in md.splitlines():
        if line.strip() and not line.startswith(("|", "<!--")):
            plain = re.sub(r"^(#+ |- )", "", line).replace("**", "").replace("`", "")
            expect(plain in text, f"{name}.docx differs from {name}.md: {plain[:60]}")

# human-check figures, recounted from the joined verdicts
if done:
    V = {int(k): v for k, v in load("verdicts_joined.json").items()}
    key1 = [i for i in controls]
    yes = {(i["nct"], i["rule"]) for i in key1 if not i["control"] and i["rule"] in A and V[i["item"]] == 1}
    k_yes = len({n for n, _ in yes})
    H1 = [f"confirmed in {k_yes} of {ka} flagged trials", f"that is {k_yes} of {c(na)} trials ({p(k_yes, na)}%)"]
    for v, word in ((1, "were judged confirmed"), (2, "explained"), (3, "a rule or reading error"), (4, "undecidable")):
        H1.append(f"{sum(i['control'] and V[i['item']] == v for i in key1)} {word}")
    if third:
        W = {int(k): v for k, v in load("verdicts_third.json").items()}
        same = sum((V[i] == 1) == (W[i] == 1) for i in third_items)
        H1.append(f"as the first on {same} of {len(third_items)} items")
    for bit in H1:
        need(man, bit, "human check")
print(f"checks {checked}, abstract words {words}, mismatches {len(problems)}")
for x in problems:
    print(" -", x)
sys.exit(1 if problems else 0)
