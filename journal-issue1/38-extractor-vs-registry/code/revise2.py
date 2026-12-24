"""Edits after review/REVIEW_2.md. Run after add_retest.py (which rebuilds manuscript.md first)."""
import json, math, re, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "code")]; sys.dont_write_bytecode = True
import baseline
from score import cluster_interval
from lib import score_triplet
load = lambda p: json.loads((ROOT / p).read_text(encoding="utf-8"))
res, d, flow = load("retest/results/results.json"), load("results/retest_duplicates.json"), load("retest/data/flow.json")
first = load("results/results.json")
text = (ROOT / "manuscript.md").read_text(encoding="utf-8")

def sub(old, new):
    global text
    assert text.count(old) == 1, old[:70]
    text = text.replace(old, new)

pct = lambda a, b: f"{a:,}/{b:,} ({100 * a / b:.1f}%)"
o, n = d["old"], d["new"]

# abstract and conclusions
sub("and ahead of it on unaltered text (" , "and ahead of it on unaltered text (")
sub("**Conclusions.**", f"The revision also added a fault: the same numbers were returned under two measure types in {n['distinct_with_two_types']} cases ({o['distinct_with_two_types']} before), and requiring every copy to be right, the type was correct for {100*n['type_right_all_copies']/n['matched']:.1f}% of recovered values against {100*o['type_right_all_copies']/o['matched']:.1f}% (post hoc).\n\n**Conclusions.**")
text = text.replace("\n\nThe revision also added a fault:", " The revision also added a fault:")
sub("but still did not reach that expression.", "but still did not reach that expression, and it introduced conflicting measure types.")

# methods: what really happened
sub("(commit d91b22d).", "(two commits, not the one planned, ending at d91b22d).")
sub("its abstracts were not read, and each version was run on it once.",
    "its abstracts were not read, and each version was run on it once. Its records began downloading before the second commit was written (130 of 553 downloaded files were on disk); file times cannot prove that none was opened.")

# first study wording and table intervals
sub("In 15 of them the correct value", "In all 15 the correct value")

def wilson(k, m):
    z = 1.959963984540054
    p = k / m; c = p + z * z / (2 * m); h = z * math.sqrt(p * (1 - p) / m + z * z / (4 * m * m))
    return f"{100 * (c - h) / (1 + z * z / m):.0f} to {100 * (c + h) / (1 + z * z / m):.0f}"

head, rest = text.split("Table 1. Recovery by registry measure type.", 1)
t1, rest = rest.split("The gap was largest", 1)
t1 = re.sub(r"(\d+)/(\d+) \((\d+\.\d)%\)", lambda m: f"{m[1]}/{m[2]} ({m[3]}%; {wilson(int(m[1]), int(m[2]))})", t1)
text = head + "Table 1. Recovery by registry measure type, with 95% Wilson intervals (%)." + t1 + "The gap was largest" + rest

sens = first["sensitivity"]
sub("| Analysis | Values | Extractor | Regular expression | Difference, 95% CI (points) |", "| Analysis | Values | Extractor | Regular expression | Difference (95% CI), points |")
head, rest = text.split("Table 2. Sensitivity analyses.", 1)
t2, rest = rest.split("**Records after the frozen commit.**", 1)
def point(line):
    cells = [c.strip() for c in line.split("|")[1:-1]]
    if len(cells) != 5 or " to " not in cells[4] or "CI" in cells[4]:
        return line
    lo, hi = cells[4].split(" to ")
    cand = [s for s in sens.values() if f"{100*s['paired']['difference_cluster95'][0]:.1f}" == lo and f"{100*s['paired']['difference_cluster95'][1]:.1f}" == hi and s["triplets"] == int(cells[1])]
    assert cand and len({round(s["paired"]["difference"], 6) for s in cand}) == 1, line
    cells[4] = f"{100*cand[0]['paired']['difference']:.1f} ({lo} to {hi})"
    return "| " + " | ".join(cells) + " |"
t2 = "\n".join(point(l) for l in t2.split("\n"))
text = head + "Table 2. Sensitivity analyses." + t2 + "**Records after the frozen commit.**" + rest

# retest flow and trial overlap
sub("and " + f"{flow['records_linked_to_posted_results']:,} had posted results.",
    f"{flow['records'] - flow['excluded_in_repository'] - flow['excluded_not_one_nct'] - flow['records_linked_to_posted_results']:,} for lack of posted results; {flow['records_linked_to_posted_results']:,} remained, from {flow['trials_with_posted_results']:,} trials with {flow['primary_analyses']:,} primary analyses, of which {flow['analyses_eligible']:,} were eligible ({flow['analysis_measure_excluded']:,} had another measure, {flow['analysis_no_two_sided_95ci']:,} no two-sided 95% interval, {flow['analysis_not_two_groups']:,} not two groups; {flow['duplicate_triplet']} repeated values were counted once).")

T, dev = load("retest/data/reference.json"), load("data/records.json")
O = {k: load(f"retest/results/outputs_{k}.json") for k in ("old", "new")}
dev_nct = {x for r in dev for x in r["ncts"]}
keep = [t for t in T if t["nct"] not in dev_nct]
hit = lambda k, t: int(score_triplet(t["class"], t["printed"], O[k][t["pmid"]])["outcome"] == "match")
diffs = [(t["pmid"], hit("new", t) - hit("old", t)) for t in keep]
ci = cluster_interval(diffs, seed=20261219)
s = d["no_trial_in_development_records"]
a = text.index("No abstract was in both sets;"); b = text.index("Table 3. Retest")
text = text[:a] + (f"No abstract was in both sets. More strictly (post hoc), {s['trials_removed']} trials with a test value appear somewhere in the development records; without them there were {s['values']} values, recovered {pct(s['old'], s['values'])} by the old and {pct(s['new'], s['values'])} by the revised version (difference {100*sum(v for _, v in diffs)/len(diffs):+.1f} points, 95% CI {100*ci[0]:+.1f} to {100*ci[1]:+.1f}).\n\n") + text[b:]

# table 3 on distinct values
truth = {(t["pmid"], tuple(map(float, t["printed"]))) for t in T}
R = {r["pmid"]: r for r in load("retest/data/records.json")}
P = sorted({t["pmid"] for t in T}, key=int)
def distinct(f):
    got = {(p, (float(e[0]), float(e[1]), float(e[2]))) for p in P for e in f(p)}
    return len(got), len(got & truth)
regex = {"Expression, characters replaced": distinct(lambda p: [(e["est"], e["lo"], e["hi"]) for e in baseline.extract(R[p]["text"])]),
         "Expression, unaltered text": distinct(lambda p: baseline.PATTERN.findall(R[p]["text"]))}
counts = {"Old extractor (6427e00)": (o["distinct"], o["distinct_in_reference"]), "Revised extractor (d91b22d)": (n["distinct"], n["distinct_in_reference"]), **regex}
sub("| Values returned | Returned values in the reference |", "| Distinct values returned | Distinct values in the reference |")
for label, (total, ok) in counts.items():
    pattern = re.compile(r"(\| " + re.escape(label) + r" \| [^|]+ \| )[^|]+ \| [^|]+( \| \d+ \|)")
    text, k = pattern.subn(lambda m: m[1] + f"{total:,} | {pct(ok, total)}" + m[2], text)
    assert k == 1, label

# measure type, stated strictly
a = text.index(" The correct measure type was given for"); b = text.index("The last column corrects")
text = text[:a] + f"""

**Measure type and duplicates (post hoc, after review).** The revised version returned {n['returned']:,} values, {n['distinct']:,} of them distinct ({n['extra_copies']} extra copies; old version {o['extra_copies']}). In {n['distinct_with_two_types']} cases the same numbers carried two different measure types ({o['distinct_with_two_types']} before), {n['two_types_in_reference']} of them reference values. Counting a value as correct when any copy had the registry's type, {n['type_right_any_copy']}/{n['matched']} were correct ({o['type_right_any_copy']}/{o['matched']} before); requiring every copy to be correct, which is what matters to a user who cannot tell which to take, {pct(n['type_right_all_copies'], n['matched'])} against {pct(o['type_right_all_copies'], o['matched'])}. Among the {n['md_recovered']} registry mean differences recovered, {n['md_labelled_rd']} were labelled as risk differences ({n['md_labelled_rd_only']} only so, {n['md_labelled_rd']-n['md_labelled_rd_only']} as both), against {o['md_labelled_rd']} of {o['md_recovered']} before. Many were continuous outcomes written with a percent sign, such as HbA1c or percentage change in LDL cholesterol; a few were proportion differences that the registry itself had posted as mean differences. A user pooling such output could combine unlike measures.

""" + text[b:]
sub("The revision returned", "Post hoc, the revision returned")
sub("Most of it came from mean and risk differences.", "Post hoc, most of it came from mean and risk differences. It also made measure labels less reliable for mean differences, which must be fixed and tested on further abstracts before the revision is used.")
sub("The revision was made and tested by the same author and AI assistant.",
    "The revision was made and tested by the same author and AI assistant. No person has checked any retest value; the planned human check covers only the first evaluation. The registry's measure type, used as the standard for type, is itself sometimes wrong.")
sub("Code, plans, amendments, PMIDs, NCT numbers, reference values and the revised extractor will be released;",
    "Code, plans, amendments, PMIDs, NCT numbers, reference values and the revised extractor (now on a local branch only) will be released;")
sub("files holding it (records, extractor outputs, check sheet) will be withheld.",
    "files holding it (records, raw downloads, extractor outputs including the development outputs, check sheet) will be withheld.")
(ROOT / "manuscript.md").write_text(text, encoding="utf-8")
print(len(text.split()), len(text[text.index("**Background.**"):text.index("## Introduction")].split()))

# round 3: strict type column in Table 1, scorer note under Table 3 on distinct values, conclusion
text = (ROOT / "manuscript.md").read_text(encoding="utf-8")
T1, O1 = load("data/reference.json"), load("results/outputs.json")
strict = {}
for t in T1:
    hits = [score_triplet(t["class"], t["printed"], [e]) for e in O1[t["pmid"]]["extractor"]]
    flags = [bool(h["class_ok"]) for h in hits if h["outcome"] == "match"]
    if flags:
        s = strict.setdefault(t["class"], [0, 0]); s[0] += all(flags); s[1] += 1
names = {"MD": "Mean difference", "HR": "Hazard ratio", "RD": "Risk difference", "OR": "Odds ratio", "RR": "Risk ratio", "RATE": "Rate ratio"}
for c, (ok, m) in strict.items():
    text, k = re.subn(r"(\| " + names[c] + r" \| \d+ \| [^|]+ \| [^|]+ \| )\d+/" + str(m) + r" \|", lambda g: g[1] + f"{ok}/{m} |", text)
    assert k == 1, c
sub("| Correct type among recovered |", "| Correct type among recovered (every copy) |")
ok_all = sum(v[0] for v in strict.values())
a = text.index("The last column corrects"); b = text.index("Post hoc, the revision returned")
note = text[a:b]; text = text[:a] + text[b:]
def bad(entries):  # distinct values not traceable, before the correction
    from lib import traceable
    return len({(p, (e["est"], e["lo"], e["hi"])) for p, e in entries if not traceable(e, R[p]["text"])})
full = lambda f: [(p, e) for p in P for e in f(p) if None not in (e["est"], e["lo"], e["hi"])]
u = [bad(full(lambda p: O["old"][p])), bad(full(lambda p: O["new"][p])), bad(full(lambda p: baseline.extract(R[p]["text"]))),
     bad(full(lambda p: [{"est": float(x), "lo": float(y), "hi": float(z)} for x, y, z in baseline.PATTERN.findall(R[p]["text"])]))]
note = re.sub(r"Uncorrected, the counts were [^.]+\.", f"Uncorrected, the counts of distinct values were {u[0]}, {u[1]}, {u[2]} and {u[3]}.", note)
sub("\n\nAgainst the expression with characters replaced", "\n\n" + note.strip() + "\n\nAgainst the expression with characters replaced")
sub("but still did not reach that expression, and it introduced conflicting measure types.",
    "beating the expression on unaltered text but not on cleaned text, and it introduced conflicting measure types.")
(ROOT / "manuscript.md").write_text(text, encoding="utf-8")
print("strict", strict, ok_all, "untraceable distinct", u)
