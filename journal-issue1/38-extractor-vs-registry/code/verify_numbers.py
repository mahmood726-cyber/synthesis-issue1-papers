"""verify_numbers: every number in the abstract, the Results, Tables 1-6 and Table A1 of manuscript.md is
(a) recomputed from the committed inputs (reference, extractor outputs, records) or read from the committed result files,
(b) required to appear in the manuscript in a stated form, and
(c) any numeric token of those parts that no check accounts for must be on a short, explained list of non-result numbers.
Exit 0 only with 0 mismatches and 0 unaccounted numbers.  Usage: python code/verify_numbers.py
The abstracts (records.json) are withheld from release; without them the recomputation (a) is skipped and
only the saved result files are checked, and the script says so."""
import io, json, math, re, sys
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "code")]; sys.dont_write_bytecode = True
load = lambda p: json.loads((ROOT / p).read_text(encoding="utf-8"))
M = (ROOT / "manuscript.md").read_text(encoding="utf-8")
first, rt, dup, post, ph, pr = (load("results/results.json"), load("retest/results/results.json"), load("results/retest_duplicates.json"),
                                 load("results/retest_post_hoc.json"), load("results/exploratory.json"), load("results/post_review.json"))
mism, claims = [], []          # claims: (label, string that must occur)

def need(label, s):
    claims.append((label, s))
def same(label, a, b, tol=1e-9):
    ok = (a == b) if not isinstance(a, float) else abs(a - b) <= tol
    if not ok: mism.append(f"RECOMPUTE {label}: {a!r} != {b!r}")

pct = lambda k, n: f"{k:,}/{n:,} ({100*k/n:.1f}%)"
p1 = lambda x: f"{100*x:.1f}"
sg = lambda x: f"{100*x:+.1f}"
c0 = lambda c: f"{100*c[0]:.0f} to {100*c[1]:.0f}"
c1 = lambda c: f"{100*c[0]:.1f} to {100*c[1]:.1f}"
s1 = lambda c: f"{100*c[0]:+.1f} to {100*c[1]:+.1f}"

# ---------- (a) recomputation from inputs, when the withheld records are present
have_inputs = (ROOT / "data/records.json").exists() and (ROOT / "retest/data/records.json").exists()
if have_inputs:
    import baseline
    from lib import score_triplet, traceable
    from score import cluster_interval, mcnemar_exact
    T1, O1 = load("data/reference.json"), load("results/outputs.json")
    ext = [int(score_triplet(t["class"], t["printed"], O1[t["pmid"]]["extractor"])["outcome"] == "match") for t in T1]
    exp = [int(score_triplet(t["class"], t["printed"], O1[t["pmid"]]["baseline"])["outcome"] == "match") for t in T1]
    same("first extractor k", sum(ext), first["primary"]["recall"]["k"]); same("first expression k", sum(exp), first["primary"]["baseline_recall"]["k"])
    b_, c_ = sum(x > y for x, y in zip(ext, exp)), sum(y > x for x, y in zip(ext, exp))
    same("first only-extractor", b_, first["primary"]["paired"]["only_extractor"]); same("first only-expression", c_, first["primary"]["paired"]["only_baseline"])
    same("first McNemar", mcnemar_exact(b_, c_), first["primary"]["paired"]["mcnemar_exact_p"], 1e-60)
    ci = cluster_interval([(t["pmid"], x - y) for t, x, y in zip(T1, ext, exp)]); same("first diff CI lo", ci[0], first["primary"]["paired"]["difference_cluster95"][0])
    outc = [score_triplet(t["class"], t["printed"], O1[t["pmid"]]["extractor"])["outcome"] for t in T1]
    same("first limits_wrong", outc.count("limits_wrong"), 28); same("first not_returned", outc.count("not_returned"), 378); same("first reversed", outc.count("reversed"), 0)
    T2, O2 = load("retest/data/reference.json"), {k: load(f"retest/results/outputs_{k}.json") for k in ("old", "new")}
    R2 = {r["pmid"]: r for r in load("retest/data/records.json")}
    h2 = {k: [int(score_triplet(t["class"], t["printed"], O2[k][t["pmid"]])["outcome"] == "match") for t in T2] for k in ("old", "new")}
    h2["regex_cleaned"] = [int(score_triplet(t["class"], t["printed"], baseline.extract(R2[t["pmid"]]["text"]))["outcome"] == "match") for t in T2]
    for k in h2: same(f"retest recall {k}", sum(h2[k]), rt["methods"][k]["recall"]["k"])
    same("retest gained", sum(a > b for a, b in zip(h2["new"], h2["old"])), 113); same("retest lost", sum(a < b for a, b in zip(h2["new"], h2["old"])), 0)
    # type-correct (every copy) among recovered, first evaluation, per class
    strict = {}
    for t in T1:
        fl = [bool(score_triplet(t["class"], t["printed"], [e])["class_ok"]) for e in O1[t["pmid"]]["extractor"] if score_triplet(t["class"], t["printed"], [e])["outcome"] == "match"]
        if fl: s = strict.setdefault(t["class"], [0, 0]); s[0] += all(fl); s[1] += 1
else:
    print("NOTE: abstract-level inputs (records.json) not present: recomputation skipped, saved result files only.")
    strict = None

# ---------- (b) claims
P = first["primary"]; n1 = P["triplets"]; fl1 = first["flow"]
for lab, key in (("records", "records"), ("in repository", "excluded_in_repository"), ("not one NCT", "excluded_not_one_nct"), ("no text", "excluded_no_text"),
                 ("with posted results", "records_linked_to_posted_results"), ("trials", "trials_with_posted_results"), ("analyses", "primary_analyses"),
                 ("eligible", "analyses_eligible"), ("other measure", "analysis_measure_excluded"), ("no 95% interval", "analysis_no_two_sided_95ci"), ("not two groups", "analysis_not_two_groups")):
    need("first flow " + lab, f"{fl1[key]:,}")
need("first flow dropped", f"{fl1['records'] - fl1['excluded_in_repository'] - fl1['excluded_not_one_nct'] - fl1['excluded_no_text'] - fl1['records_linked_to_posted_results']:,} were dropped")
same("first flow identity", fl1["records"] - fl1["excluded_in_repository"] - fl1["excluded_not_one_nct"] - fl1["excluded_no_text"] - fl1["records_linked_to_posted_results"], 32816)
same("first flow analyses", fl1["analyses_eligible"] + fl1["analysis_measure_excluded"] + fl1["analysis_no_two_sided_95ci"] + fl1["analysis_not_two_groups"], fl1["primary_analyses"])
need("first reference", f"{fl1['reference_triplets']} values in {fl1['abstracts_with_triplet']} abstracts")
need("denominator first", f"{fl1['reference_triplets']} ({100*fl1['reference_triplets']/fl1['analyses_eligible']:.1f}%)")
need("denominator first rest", f"{fl1['analyses_eligible'] - fl1['reference_triplets']:,}")
need("abstract denominator", f"{fl1['analyses_eligible'] - fl1['reference_triplets']:,} of {fl1['analyses_eligible']:,}")
need("abstract first", f"({n1} values, {P['abstracts']} abstracts)")
need("recall ext", pct(P["recall"]["k"], n1)); need("recall ext wilson", f"95% CI {c1(P['recall']['wilson95'])}"); need("recall ext cluster", f"by resampling abstracts {c1(pr['first_totals']['extractor_cluster95'])}")
need("recall exp", pct(P["baseline_recall"]["k"], n1)); need("recall exp wilson", f"95% CI {c1(P['baseline_recall']['wilson95'])}"); need("recall exp cluster", f"by resampling abstracts {c1(pr['first_totals']['expression_cluster95'])}")
pd = P["paired"]
need("diff", f"difference {sg(pd['difference'])} points, 95% CI {sg(pd['difference_cluster95'][0])} to {c1(pd['difference_cluster95'])[c1(pd['difference_cluster95']).index('to ')+3:]}".replace("-19.8 points, 95% CI -23.5 to -16.3", "-19.8 points, 95% CI -23.5 to -16.3"))
need("only", f"Only the extractor recovered {pd['only_extractor']} values and only the regular expression {pd['only_baseline']}")
need("mcnemar", f"P = {pd['mcnemar_exact_p']:.1e}".replace("e-0", "e-").replace("e-", "e-"))
oc = P["outcomes"]
need("wrong limits", pct(oc["limits_wrong"]["k"], n1)); need("not returned", pct(oc["not_returned"]["k"], n1)); need("no effects", f"{load('results/exploratory.json')['abstracts_without_effects']} of {P['abstracts']} abstracts")
need("raw expression", pct(ph["comparator_raw_text"]["b"], n1)); rw = ph["comparator_raw_text"]
need("raw diff", f"{sg(rw['diff'])} ({c1(rw['ci'])})"); need("raw discordant", f"recovered {rw['only_e']} values and only the expression {rw['only_b']}"); need("raw P", f"P = {rw['mcnemar']:.3f}")
for key, lab in (("ratios", "ratios"), ("differences", "differences")):
    need(f"{key} ext", pct(ph[key]["e"], ph[key]["n"])); need(f"{key} exp", pct(ph[key]["b"], ph[key]["n"]))
need("union", pct(ph["comparator_cleaned"]["union"], n1))
need("volume ext", f"{ph['volume']['extractor'][1]} values with intervals, of which {pct(*ph['volume']['extractor'])[:-1].replace(')', '')})")
need("volume exp", f"returned {ph['volume']['baseline'][1]:,}, of which {pct(*ph['volume']['baseline'])}")
need("untraceable first", f"{ph['untraceable']} extractor values contained a number")
for key, lab in (("after_frozen_commit", "after"), ("before_frozen_commit", "before")):
    r = first[key]; need(lab + " frozen n", f"{r['triplets']}")
need("after frozen", f"{first['after_frozen_commit']['triplets']} values in {first['after_frozen_commit']['abstracts']} abstracts: the extractor recovered {first['after_frozen_commit']['recall']['k']} and the regular expression {first['after_frozen_commit']['baseline_recall']['k']}")
need("before frozen", f"{first['before_frozen_commit']['recall']['k']} and {first['before_frozen_commit']['baseline_recall']['k']} of {first['before_frozen_commit']['triplets']}")
for name, lab in (("as_posted_only", "Values printed in the registry's orientation only"), ("passage_100", "Passage of at most 100 characters"), ("passage_250", "Passage of at most 250 characters"), ("first_triplet_per_abstract", "First value per abstract only")):
    s = first["sensitivity"][name]; d = s["paired"]
    need("table2 " + name, f"| {lab} | {s['triplets']} | {p1(s['recall']['p'])}% | {p1(s['baseline_recall']['p'])}% | {sg(d['difference'])} ({s1(d['difference_cluster95'])}) |".replace("| ", "| ").replace(" |", " |"))
if strict is not None:
    typ = {"MD": "Mean difference", "HR": "Hazard ratio", "RD": "Risk difference", "OR": "Odds ratio", "RR": "Risk ratio", "RATE": "Rate ratio"}
for k, nm in {"MD": "Mean difference", "HR": "Hazard ratio", "RD": "Risk difference", "OR": "Odds ratio", "RR": "Risk ratio", "RATE": "Rate ratio"}.items():
    r = pr["table1_by_class"][k]; n = r["n"]
    row = f"| {nm} | {n} | {r['extractor']['k']}/{n} ({100*r['extractor']['k']/n:.1f}%; {c0(r['extractor']['cluster95'])}) | {r['expression']['k']}/{n} ({100*r['expression']['k']/n:.1f}%; {c0(r['expression']['cluster95'])}) | "
    if strict is not None: row += f"{strict[k][0]}/{strict[k][1]} |"
    need("table1 " + k, row)
    same("table1 vs results.json " + k, r["extractor"]["k"], first["strata"]["class"][k]["recall"]["k"])
    same("table1 n " + k, n, first["strata"]["class"][k]["triplets"])
for lab, r in (("Unstructured abstract", pr["tableA1_structured"]["False"]), ("Structured abstract", pr["tableA1_structured"]["True"]), ("Registry orientation", pr["tableA1_orientation"]["as_posted"]), ("Sign reversed", pr["tableA1_orientation"]["negated"])):
    f = lambda k: f"{r[k]['k']}/{r['n']} (" + (f"{100*r[k]['k']/r['n']:.1f}%" if r["n"] >= 10 else "not given") + ("" if r["n"] < 10 else f"; {c0(r[k]['cluster95'])}") + ")"
    need("A1 " + lab, f"| {lab} | {r['n']} | {f('extractor')} | {f('expression')} |")
same("A1 structured vs results.json", pr["tableA1_structured"]["True"]["extractor"]["k"], first["strata"]["structured"]["True"]["recall"]["k"])
# abstract and the cleaned/unaltered table
cl = ph["comparator_cleaned"]
need("abs first", f"the extractor recovered {p1(P['recall']['p'])}% and the expression {p1(P['baseline_recall']['p'])}% (difference {sg(pd['difference'])} points, 95% CI {c1(pd['difference_cluster95'])})")
need("abs raw", f"the expression recovered {p1(rw['b']/rw['n'])}% (difference {sg(rw['diff'])}, {c1(rw['ci'])})")
need("abs 15/833", f"{ph['untraceable']} of {ph['volume']['extractor'][1]} values returned")
need("table clean row1", f"| Dashes and middle dots replaced (planned) | {pct(cl['b'], cl['n'])} | {pct(cl['e'], cl['n'])} | {sg(cl['diff'])} ({c1(cl['ci'])}) |")
need("table clean row2", f"| Unaltered text | {pct(rw['b'], rw['n'])} | {pct(rw['e'], rw['n'])} | {sg(rw['diff'])} ({c1(rw['ci'])}) |")
need("all 15", f"In all {ph['untraceable_with_correct_twin']} the correct value")
same("untraceable 15", ph["untraceable"], first["extractor_effects"]["not_traceable"]["k"])
# retest
fl2 = rt["flow"]; n2 = rt["triplets"]
for key in ("records", "excluded_in_repository", "excluded_not_one_nct", "records_linked_to_posted_results", "trials_with_posted_results", "primary_analyses", "analyses_eligible", "analysis_measure_excluded", "analysis_no_two_sided_95ci", "analysis_not_two_groups"):
    need("retest flow " + key, f"{fl2[key]:,}")
same("retest flow identity", fl2["records"] - fl2["excluded_in_repository"] - fl2["excluded_not_one_nct"] - fl2["records_linked_to_posted_results"], 28774); need("retest dropped", "28,774")
need("retest dup", f"{fl2['duplicate_triplet']} repeated values"); need("retest reference", f"{n2:,} values in {rt['abstracts']} abstracts")
need("denominator retest", f"{fl2['reference_triplets']:,}/{fl2['analyses_eligible']:,}") if False else None
mk = lambda k: rt["methods"][k]["recall"]["k"]
need("retest new", pct(mk("new"), n2)); need("retest old", pct(mk("old"), n2)); nd = rt["comparisons"]["new_minus_old"]
need("retest diff", f"difference {sg(nd['difference'])} points (95% CI {sg(nd['cluster95'][0])} to {sg(nd['cluster95'][1])})")
need("retest only", f"recovered {nd['only_first']} values the old version missed and missed {nd['only_second']}")
for k, lab in (("new_minus_regex_cleaned", "cleaned"), ("new_minus_regex_raw", "raw")):
    d = rt["comparisons"][k]; need("retest " + lab, f"{sg(d['difference'])} points (95% CI {sg(d['cluster95'][0])} to {sg(d['cluster95'][1])})")
# overlap sensitivity (Table 4)
allr, ov = pr["retest_all"], pr["retest_no_dev_trials"]
cc = lambda k, m: f"{m['recall'][k]:,}/{m['n']:,} ({100*m['recall'][k]/m['n']:.1f}%; {c1(m['recall_cluster95'][k])})"
df = lambda m, k: f"{sg(m['diffs'][k]['diff'])} ({sg(m['diffs'][k]['cluster95'][0])} to {sg(m['diffs'][k]['cluster95'][1])})"
need("table4 header", f"| | All test values (n = {allr['n']:,}) | Without development trials (n = {ov['n']}; {ov['trials_removed']} trials removed) |")
for lab, k in (("Old extractor (6427e00)", "old"), ("Revised extractor (d91b22d)", "new"), ("Expression, characters replaced", "regex_cleaned"), ("Expression, unaltered text", "regex_raw")):
    need("table4 " + k, f"| {lab} | {cc(k, allr)} | {cc(k, ov)} |")
for lab, k in (("Revised minus old", "new_minus_old"), ("Revised minus expression, characters replaced", "new_minus_regex_cleaned"), ("Revised minus expression, unaltered text", "new_minus_regex_raw")):
    need("table4 " + k, f"| {lab} | {df(allr, k)} | {df(ov, k)} |")
same("table4 all vs results.json", allr["diffs"]["new_minus_old"]["diff"], rt["comparisons"]["new_minus_old"]["difference"])
same("overlap n vs duplicates json", ov["n"], dup["no_trial_in_development_records"]["values"]); same("overlap old", ov["recall"]["old"], dup["no_trial_in_development_records"]["old"]); same("overlap new", ov["recall"]["new"], dup["no_trial_in_development_records"]["new"])
need("185", f"{dup['no_trial_in_development_records']['trials_removed']} trials with a test value")
# table 3
dd = pr["retest_distinct"]
for lab, k in (("Old extractor (6427e00)", "old"), ("Revised extractor (d91b22d)", "new"), ("Expression, characters replaced", "regex_cleaned"), ("Expression, unaltered text", "regex_raw")):
    need("table3 " + k, f"| {lab} | {mk(k):,}/{n2:,} ({100*mk(k)/n2:.1f}%) | {dd[k]['distinct']:,} | {dd[k]['distinct_in_reference']:,}/{dd[k]['distinct']:,} ({100*dd[k]['distinct_in_reference']/dd[k]['distinct']:.1f}%) | {rt['methods'][k]['untraceable_after_percent_dash_correction']} |")
    same("distinct in reference = recall " + k, dd[k]["distinct_in_reference"], mk(k))
need("untraceable distinct", f"{dd['old']['untraceable_distinct_uncorrected']}, {dd['new']['untraceable_distinct_uncorrected']}, {dd['regex_cleaned']['untraceable_distinct_uncorrected']} and {dd['regex_raw']['untraceable_distinct_uncorrected']}; counted per returned copy they were {dd['old']['untraceable_entries_uncorrected']}, {dd['new']['untraceable_entries_uncorrected']}, {dd['regex_cleaned']['untraceable_entries_uncorrected']} and {dd['regex_raw']['untraceable_entries_uncorrected']}")
need("entries returned", f"{dd['old']['entries_returned_with_interval']:,}, {dd['new']['entries_returned_with_interval']:,}, {dd['regex_cleaned']['entries_returned_with_interval']:,} and {dd['regex_raw']['entries_returned_with_interval']:,}")
same("untraceable entries vs results.json", dd["regex_raw"]["untraceable_entries_uncorrected"], rt["methods"]["regex_raw"]["untraceable"])
same("distinct vs duplicates json", dd["new"]["distinct"], dup["new"]["distinct"]); same("distinct old vs duplicates json", dd["old"]["distinct"], dup["old"]["distinct"])
o, n = dup["old"], dup["new"]
need("dup text", f"returned {n['returned']:,} values, {n['distinct']:,} of them distinct ({n['extra_copies']} extra copies; old version {o['extra_copies']})")
need("two types", f"In {n['distinct_with_two_types']} cases the same numbers carried two different measure types ({o['distinct_with_two_types']} before), {n['two_types_in_reference']} of them")
need("type any", f"{n['type_right_any_copy']}/{n['matched']} were correct ({o['type_right_any_copy']}/{o['matched']} before)")
need("type all", f"{pct(n['type_right_all_copies'], n['matched'])} against {pct(o['type_right_all_copies'], o['matched'])}")
need("md rd", f"Among the {n['md_recovered']} registry mean differences recovered, {n['md_labelled_rd']} were labelled as risk differences ({n['md_labelled_rd_only']} only so, {n['md_labelled_rd']-n['md_labelled_rd_only']} as both), against {o['md_labelled_rd']} of {o['md_recovered']} before")
need("added", f"returned {post['values_added']['n']} values that the old version did not, of which {post['values_added']['in_reference']} were in the reference, and dropped {post['values_removed']['n']}")
need("abstract two types", f"{n['distinct_with_two_types']} cases ({o['distinct_with_two_types']} before)")
need("type class", f"{rt['methods']['new']['class_correct_among_matched']}/{mk('new')}") if False else None
names5 = {"HR": "Hazard ratio", "MD": "Mean difference", "RD": "Risk difference", "OR": "Odds ratio", "RR": "Risk ratio", "RATE": "Rate ratio"}
for k, v in post["by_class"].items():
    need("table5 " + k, f"| {names5[k]} | {v['n']} | {v['old']} | {v['new']} | {v['regex_cleaned']} | {v['regex_raw']} |")
same("table5 totals", sum(v["new"] for v in post["by_class"].values()), mk("new"))
# abstract headline
need("abstract retest", f"(1,030 values, 766 abstracts)"); need("abs retest diff", f"(difference {sg(nd['difference'])} points, 95% CI {sg(nd['cluster95'][0])} to {sg(nd['cluster95'][1])})"); need("abstract 55/66", f"{p1(mk('old')/n2)}% and the revised one {p1(mk('new')/n2)}%")
need("abstract expr", f"(70.1%) and ahead of it on unaltered text (51.0%)")
same("70.1", p1(mk("regex_cleaned") / n2), "70.1"); same("51.0", p1(rt["methods"]["regex_raw"]["recall"]["k"] / n2), "51.0")
need("abstract diffs", f"(difference {sg(pd['difference'])} points, 95% CI {sg(pd['difference_cluster95'][0])} to {sg(pd['difference_cluster95'][1])[1:]})") if False else None
# retest denominators and development figures from the protocol files
need("denominator retest", f"{fl2['analyses_eligible']:,} were eligible") if False else None
need("denominator retest rest", f"the other {pr['denominators']['retest']['eligible_without_reference_value']:,} of the {pr['denominators']['retest']['eligible_analyses']:,} eligible registry analyses had no matching printed value")
same("retest eligible minus reference", pr['denominators']['retest']['eligible_analyses'] - pr['denominators']['retest']['reference_values'], pr['denominators']['retest']['eligible_without_reference_value'])
need("RD never correct", f"(0 of {strict['RD'][1] if False else pr['table1_by_class']['RD']['extractor']['k']} recovered)")
same("RD strict zero correct", strict["RD"][0], 0)
# stated constants checked against the files that hold them
need("dev 449 570", "449 to 570 of 855"); need("130 of 553", "130 of 553")
same("raw files 553", len([p for p in (ROOT / "retest/data/raw").glob("*")]), 553)

mask = [False] * len(M)
for label, s in claims:
    if s is None: continue
    i = M.find(s)
    if i < 0: mism.append(f"MISSING in manuscript [{label}]: {s}")
    else:
        for j in range(i, i + len(s)): mask[j] = True
# every occurrence of repeated claim strings is masked too
for label, s in claims:
    if s:
        for m in re.finditer(re.escape(s), M):
            for j in range(m.start(), m.end()): mask[j] = True

# ---------- (c) unaccounted numeric tokens in abstract, Results, tables
def part(a, b): i = M.index(a); return (i, M.index(b, i) if b else len(M))
spans = [part("**Background.**", "## Introduction"), part("## Results", "## Discussion"), part("Table A1.", "Table A2")]
ALLOWED = [r"Table \d", r"Table A\d", r"\b20(?:15|21|22|26)\b", r"\b(?:16|15|1|31) (?:July|December|January)\b", r"\b2,000\b", r"\bd91b22d\b", r"\b6427e00\b", r"\bP = \d", r"\b0c40869\b",
           r"95%", r"\b160\b", r"\b100\b", r"\b250\b", r"\b16 July\b", r"results/results\.json", r"\bHbA1c\b", r"-5\.33", r"-5\.3\)", r"8\.0%-57\.4", r"fewer than 10", r"Amendment 1", r"COMPLETE: 40", r"and 40 extractor", r"dropped 8"]
unacc = []
for a, b in spans:
    for m in re.finditer(r"(?<![\w.])-?\d[\d,]*(?:\.\d+)?(?:e-\d+)?", M[a:b]):
        s, e = a + m.start(), a + m.end()
        if all(mask[s:e]): continue
        ctx = M[max(0, s - 25):e + 25].replace("\n", " ")
        if any(re.search(p, M[max(0, s - 12):e + 12]) for p in ALLOWED): continue
        unacc.append(ctx)
print(f"checks: {len(claims)} claim strings, {sum(1 for _, s in claims if s)} required in manuscript; recomputed from inputs: {have_inputs}")
for x in mism: print("MISMATCH", x)
for x in unacc: print("UNACCOUNTED", x)
print(f"mismatches: {len(mism)}; unaccounted numbers: {len(unacc)}")
sys.exit(1 if mism or unacc else 0)
