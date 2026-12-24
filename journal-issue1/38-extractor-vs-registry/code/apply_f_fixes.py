"""One-off edit of manuscript.md for F1-F10 of REVIEW_fresh_22dec.md. Numbers come from results/post_review.json
and the other results files. Not idempotent by design: every replacement asserts that its target occurs exactly once."""
import json, re
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
load = lambda p: json.loads((ROOT / p).read_text(encoding="utf-8"))
pr, first, rt, dup = load("results/post_review.json"), load("results/results.json"), load("retest/results/results.json"), load("results/retest_duplicates.json")
text = (ROOT / "manuscript.md").read_text(encoding="utf-8")
def sub(old, new):
    global text
    assert text.count(old) == 1, old[:80]
    text = text.replace(old, new)
pct = lambda k, n: f"{k:,}/{n:,} ({100*k/n:.1f}%)"
ci0 = lambda c: f"{100*c[0]:.0f} to {100*c[1]:.0f}"
ci1 = lambda c: f"{100*c[0]:.1f} to {100*c[1]:.1f}"
sd = lambda v: f"{100*v:+.1f}"
d1, d2 = pr["denominators"]["first"], pr["denominators"]["retest"]
ov, allr = pr["retest_no_dev_trials"], pr["retest_all"]

# ---- abstract (F3, F4, F9, F10)
a = text.index("**Methods.**"); b = text.index("**Results.**")
text = text[:a] + (
 "**Methods.** A reference value was an estimate with both 95% confidence limits that was printed in a PubMed abstract and agreed with a primary-outcome analysis posted on ClinicalTrials.gov. "
 f"Recall is therefore conditional on this rule: only values printed with an interval beside the estimate can be counted, the comparator looks for the same pattern, and the {d1['eligible_without_reference_value']:,} of {d1['eligible_analyses']:,} eligible registry analyses with no such printed value lie outside the denominator. "
 "The extractor reads full texts and PDFs as well as abstracts, so recall on abstracts is not its overall recall. "
 "We ran the frozen extractor once on abstracts indexed from 2022 to 2026 and compared it with one regular expression, applied to text in which typographic dashes and middle-dot decimal points had been replaced (planned) and to unaltered text (added after the first results). "
 "We then revised the extractor using these abstracts and compared the old and revised versions once on abstracts indexed from 2015 to 2021. "
 "The two primary outcomes were the extractor's recall in the first evaluation and the change in recall from the revision; all other comparisons are secondary or post hoc, and their P values are descriptive.\n\n") + text[b:]
sub("The results concern values that are both printed and registered; they are not a measure of overall accuracy.",
    "The results concern values that are both printed with an interval and registered; they are not a measure of overall accuracy.")

# ---- introduction (F6)
sub("Other systems read published abstracts [2], and recent work combines rules with a language model to take arm-level counts from full reports [3].",
    "Other systems read published abstracts [2], and recent work combines rules with a language model to take arm-level counts from full reports [3]. A systematic review of automated extraction found that reports covered few data elements and that no unified framework existed [6]. Small studies of a language model report accuracy near 96% for 160 data elements from ten trial reports [7], a different task and measure from the one used here.")
sub("A short PubMed search found no earlier study that did this; other databases were not searched.",
    "A PubMed search of four queries, run for the protocol of 16 December 2026 (record in data/novelty_pubmed.txt), found no earlier study that did this; other databases were not searched.")

# ---- methods
a = text.index("The plan was fixed and hashed"); b = text.index("**Software.**")
text = text[:a] + (
 "The plan was fixed and hashed before the extractor was run on any study abstract, and amended twice, also before any extraction. It was not registered. The study folder is not under version control, so the order of events rests on SHA-256 hashes (PROTOCOL.sha256, AMENDMENT_1.sha256, AMENDMENT_2.sha256, FREEZE.json, and the .sha256 files of the retest) and on file times, which have no independent time stamp. The files were written on 16 December 2026 in this order: protocol 12:04, amendments 12:37 and 12:46, freeze of code and reference 12:47, first run 12:49; retest plan 13:37, retest amendment 14:21, retest version record 14:24, retest test data 14:43, retest runs 14:46 to 14:50. "
 "The software versions are git commits: 6427e00 (15 July 2026), and 0c40869 (16 December 2026, 14:11 UTC) and d91b22d (16 December 2026, 14:23 UTC), both made after the retest plan was hashed; the version record was written at 14:24, a minute after d91b22d, on what appears to be the same clock. "
 "We report this study following STARD 2015 [8], adapted to a study of recall against a registry standard (Table A2).\n\n") + text[b:]
sub("It applies several hundred text patterns and chooses a disease profile from the abstract; only the effect estimates from the abstract interface were tested.",
    "It applies several hundred text patterns and chooses a disease profile from the abstract. Only its abstract-text route and only its effect estimates were tested. The software's README describes it first as a reader of RCT PDFs, and it also accepts full text and PDF tables, so recall on abstracts is not its overall recall. [OWNER TO CONFIRM: whether abstracts were a secondary interface of the tool]")
sub("Reciprocal or sign-reversed forms were also accepted. A value printed in several records counted once.",
    "Reciprocal or sign-reversed forms were also accepted. A value printed in several records counted once. Because the rule needs an interval printed beside the estimate, the reference leaves out values with no printed interval, and the comparator, which also needs an interval, searches for the same pattern; this favours the comparator and bounds recall at values printed with an interval.")
sub("The run on unaltered text was added after the results were seen, on a referee's finding.",
    "The run on unaltered text was added after the first results were seen (post hoc).")
a = text.index("**Analysis.**"); b = text.index("**Revision and retest.**")
text = text[:a] + (
 f"**Analysis.** Proportions in the text have Wilson 95% intervals, which treat values as independent. Because an abstract can hold several values (mean {pr['first_totals']['n']/first['primary']['abstracts']:.2f}), differences and the rows of Table 1 and Table A1 use intervals from resampling abstracts (2,000 draws); the table intervals were added after the main analysis (post hoc). The paired comparison used the exact McNemar test, which also ignores clustering. Table 6 lists which comparisons were planned and which are post hoc; there is no adjustment for multiplicity.\n\n") + text[b:]
a = text.index("**Revision and retest.**"); b = text.index("**Amendments.**")
text = text[:a] + (
 "**Revision and retest.** After the first results we wrote and hashed a retest plan, and then revised the extractor. The abstracts and misses of the first evaluation served as development data. The revision made the extractor read a plain \"difference\" without the word \"mean\", read bracketed abbreviations such as \"[HR]\", keep minus signs, and stop cutting a number to fit a unit. It was made by the author with an AI assistant in two commits (the plan had named one), the later ending at d91b22d. On the development data, recovery rose from 449 to 570 of 855, which is not evidence of improvement. "
 "The test set used the same query, exclusions and reference rule, with entry dates 1 January 2015 to 31 December 2021. Its abstracts were not read before the single run of each version. Downloading of the test records had begun before the second commit was written (130 of 553 downloaded files were on disk then), and file times cannot show that none of these was opened. "
 "The primary retest outcome was the difference in exact recall, revised minus old, with abstracts resampled 2,000 times; improvement would be claimed only if the interval lay above zero. One amendment, made before scoring, added the expression on unaltered text. The run and analysis scripts were hashed before the test set was complete.\n\n") + text[b:]

# ---- results: denominators (F4) and clustered intervals (F5)
sub("The reference had 855 values in 628 abstracts.",
    f"The reference had 855 values in 628 abstracts. Of the {d1['eligible_analyses']:,} eligible registry analyses, {d1['reference_values']} ({100*d1['reference_values']/d1['eligible_analyses']:.1f}%) had a matching printed value; the other {d1['eligible_without_reference_value']:,} had none (or repeated a value already counted), for example because the abstract did not print that analysis or printed it without an interval beside the estimate. All recall figures below are conditional on a value being printed with an interval and say nothing about those {d1['eligible_without_reference_value']:,} analyses.")
t = pr["first_totals"]
sub("The extractor recovered 449/855 (52.5%); 95% CI 49.2 to 55.8.", f"The extractor recovered 449/855 (52.5%); 95% CI 49.2 to 55.8 (by resampling abstracts {ci1(t['extractor_cluster95'])}).")
sub("The regular expression recovered 618/855 (72.3%); 95% CI 69.2 to 75.2.", f"The regular expression recovered 618/855 (72.3%); 95% CI 69.2 to 75.2 (by resampling abstracts {ci1(t['expression_cluster95'])}).")

a = text.index("Table 1. Recovery by registry measure type"); b = text.index("The gap was largest")
old_t1 = text[a:b]
type_col = {}
for line in old_t1.split("\n"):
    c = [x.strip() for x in line.split("|")[1:-1]]
    if len(c) == 5 and c[1].isdigit(): type_col[c[0]] = c[4]
names = {"MD": "Mean difference", "HR": "Hazard ratio", "RD": "Risk difference", "OR": "Odds ratio", "RR": "Risk ratio", "RATE": "Rate ratio"}
rows = ["Table 1. Recovery by registry measure type; 95% intervals (%) from resampling abstracts.", "",
        "| Measure | Reference values | Extractor | Regular expression | Correct type among recovered (every copy) |", "|---|---|---|---|---|"]
for k, nm in names.items():
    r = pr["table1_by_class"][k]; n = r["n"]
    rows.append(f"| {nm} | {n} | {pct(r['extractor']['k'], n).replace(')', '')}; {ci0(r['extractor']['cluster95'])}) | {pct(r['expression']['k'], n).replace(')', '')}; {ci0(r['expression']['cluster95'])}) | {type_col[nm]} |")
text = text[:a] + "\n".join(rows) + "\n\n" + text[b:]

# ---- results: retest paragraph, overlap table (F8), table renumbering
a = text.index("No abstract was in both sets."); b = text.index("Table 3. Retest on 2015 to 2021 abstracts.")
text = text[:a] + ("No abstract was in both sets. 185 trials with a test value also appear somewhere in the development records, which contain every record of the first search, not only those with a reference value; Table 4 repeats the comparison without them (post hoc).\n\n") + text[b:]
text = text.replace("Table 4. Retest recovery by measure type (post hoc).", "Table 5. Retest recovery by measure type (post hoc).")
c = lambda k, m: f"{pct(m['recall'][k], m['n'])[:-1]}; {ci1(m['recall_cluster95'][k])})"
dfm = lambda m, k: f"{sd(m['diffs'][k]['diff'])} ({sd(m['diffs'][k]['cluster95'][0])} to {sd(m['diffs'][k]['cluster95'][1])})"
t4 = [f"Table 4. Retest with all test values and without trials found in the development records (post hoc); recall (%; 95% interval from resampling abstracts) and differences in points (95% CI).", "",
      f"| | All test values (n = {allr['n']:,}) | Without development trials (n = {ov['n']}; {ov['trials_removed']} trials removed) |", "|---|---|---|"]
for lab, k in (("Old extractor (6427e00)", "old"), ("Revised extractor (d91b22d)", "new"), ("Expression, characters replaced", "regex_cleaned"), ("Expression, unaltered text", "regex_raw")):
    t4.append(f"| {lab} | {c(k, allr)} | {c(k, ov)} |")
for lab, k in (("Revised minus old", "new_minus_old"), ("Revised minus expression, characters replaced", "new_minus_regex_cleaned"), ("Revised minus expression, unaltered text", "new_minus_regex_raw")):
    t4.append(f"| {lab} | {dfm(allr, k)} | {dfm(ov, k)} |")
sub("Table 3. Retest on 2015 to 2021 abstracts.", "\n".join(t4) + "\n\nThe gain of the revision, and its ranking against both forms of the expression, are the same with and without the development trials.\n\nTable 3. Retest on 2015 to 2021 abstracts.")
text = text.replace("Table 4. Retest with", "Table 4. Retest with")

# ---- table 3 note (F2)
dd = pr["retest_distinct"]
sub("Uncorrected, the counts of distinct values were 5, 2, 19 and 19.",
    f"Uncorrected, the counts of distinct values were {dd['old']['untraceable_distinct_uncorrected']}, {dd['new']['untraceable_distinct_uncorrected']}, {dd['regex_cleaned']['untraceable_distinct_uncorrected']} and {dd['regex_raw']['untraceable_distinct_uncorrected']}; counted per returned copy they were {dd['old']['untraceable_entries_uncorrected']}, {dd['new']['untraceable_entries_uncorrected']}, {dd['regex_cleaned']['untraceable_entries_uncorrected']} and {dd['regex_raw']['untraceable_entries_uncorrected']} (the expression returned one untraceable value twice in each form). A distinct value is one (abstract, estimate, lower limit, upper limit) combination; the columns of Table 3 count distinct values, while the figures {dd['old']['entries_returned_with_interval']:,}, {dd['new']['entries_returned_with_interval']:,}, {dd['regex_cleaned']['entries_returned_with_interval']:,} and {dd['regex_raw']['entries_returned_with_interval']:,} in the saved results count every returned copy.")
sub("**Measure type and duplicates (post hoc, after review).**", "**Measure type and duplicates (post hoc).**")

# ---- status table (F10), placed before the human check
status = [("Extractor exact recall, first evaluation", "Primary, pre-specified"),
 ("Extractor against the expression with characters replaced, first evaluation", "Pre-specified secondary"),
 ("Measure class, reversed, wrong-limit, not-returned and untraceable shares; Table 2; strata (Table 1, Table A1)", "Pre-specified secondary, descriptive"),
 ("Records indexed after the frozen commit", "Pre-specified subset (Amendment 1), descriptive"),
 ("Expression on unaltered text, first evaluation; ratio against difference split; either-method union; output volume; wrong-value detail", "Post hoc"),
 ("Intervals from resampling abstracts for Table 1 and Table A1", "Post hoc"),
 ("Revised against old extractor, retest", "Primary, pre-specified"),
 ("Revised against the expression (both forms), share of returned values in the reference, untraceable values, measure class, retest", "Pre-specified secondary (unaltered-text arm added by amendment before scoring)"),
 ("Retest by measure type (Table 5); duplicates and strict measure type; values added and dropped; retest without development trials (Table 4)", "Post hoc")]
st = ["Table 6. Status of the comparisons. Two outcomes were primary; no adjustment was made for multiplicity, and P values for post hoc rows are descriptive only.", "", "| Comparison | Status |", "|---|---|"] + [f"| {x} | {y} |" for x, y in status]
sub("**Human check.**", "\n".join(st) + "\n\n**Human check.**")

# ---- discussion and limitations (F4, F5, F10; class labels)
sub("A frozen rule-based extractor recovered about half of the effect estimates that abstracts printed and the registry confirmed.",
    "A frozen rule-based extractor recovered about half of the effect estimates that abstracts printed with an interval and the registry confirmed.")
sub("and it produced less output to sift. It also returned wrong point estimates.",
    "and in the first evaluation it returned fewer values with intervals than the expression (833 against 1,601), although the revised version returned 1,240 values in the retest, 73 of them extra copies. It also returned wrong point estimates.")
sub("That rule and the comparator were written by the same author and share this assumption, which favours the comparator.",
    "That rule and the comparator were written by the same author and share this assumption, which favours the comparator and bounds recall at values printed with an interval; analyses whose values are not printed that way are not in the denominator. Wilson intervals and McNemar tests in the text ignore clustering of values within abstracts (the table intervals and the intervals for differences resample abstracts).")
sub("The registry's measure type, used as the standard for type, is itself sometimes wrong.",
    "The registry's measure type, used as the standard for type, is itself sometimes wrong. The first evaluation's comparison with the unaltered-text expression, the post hoc subsets and the measure-type analyses of the retest were chosen after results were seen (Table 6).\n\nOpen items that need a person, not further analysis (class H in our triage): a check of reference and extracted values by a person, which has not been done for any value (80 items prepared for the first evaluation); independent adjudication of a random sample of retest reference values; the owner's statements of authors, affiliations, funding, repository and responsibility for AI use; public release of the revised extractor, without which the second half cannot be replicated by others; naming an independent handling editor; and a rerun of the full pipeline from the raw data on a clean checkout by the owner, which the withheld abstract text prevents anyone else from doing. Structural limits that cannot be removed (class X): none found; the developer-evaluated tool, same-author comparator and AI-assisted revision and test can be mitigated by these items but not removed.")
sub("will be withheld. Run with Python 3.13.", "and the local working copy of the extractor will be withheld; the revised extractor will be released from its own repository. Run with Python 3.13. Checks that every number in this text matches the saved results are in code/verify_numbers.py; the reference check is in code/check_references.py and its log in results/reference_resolution_log.json.")

# ---- references (F6)
sub("Barnett AG, Wren JD. Examination of CIs in health and medical journals from 1976 to 2019: an observational study. BMJ Open. 2019;9(11):e032506. doi:10.1136/bmjopen-2019-032506. PMID 31753893.",
    "Barnett AG, Wren JD. Examination of CIs in health and medical journals from 1976 to 2019: an observational study. BMJ Open. 2019;9(11):e032506. doi:10.1136/bmjopen-2019-032506. PMID 31753893.\n"
    "6. Jonnalagadda SR, Goyal P, Huffman MD. Automating data extraction in systematic reviews: a systematic review. Syst Rev. 2015;4:78. doi:10.1186/s13643-015-0066-7. PMID 26073888.\n"
    "7. Gartlehner G, Kahwati L, Hilscher R, Thomas I, Kugley S, Crotty K, et al. Data extraction for evidence synthesis using a large language model: a proof-of-concept study. Res Synth Methods. 2024;15(4):576-589. doi:10.1002/jrsm.1710. PMID 38432227.\n"
    "8. Bossuyt PM, Reitsma JB, Bruns DE, Gatsonis CA, Glasziou PP, Irwig L, et al. STARD 2015: an updated list of essential items for reporting diagnostic accuracy studies. BMJ. 2015;351:h5527. doi:10.1136/bmj.h5527. PMID 26511519.")

# ---- appendix: A1 with clustered intervals (F5) and A2 STARD (F1)
a = text.index("Table A1. Recovery by abstract structure"); b = text.index("Recovery by rule-detected disease profile")
S, O = pr["tableA1_structured"], pr["tableA1_orientation"]
def cell(r, k):
    n = r["n"]
    return f"{r[k]['k']}" + ("" if n < 10 else f" ({ci0(r[k]['cluster95'])})") 
A1 = ["Table A1. Recovery by abstract structure and by orientation of the printed value; recovered values (95% interval in %, from resampling abstracts; not given for fewer than 10 values).", "",
      "| Stratum | Values | Extractor | Expression |", "|---|---|---|---|"]
for lab, r in (("Unstructured abstract", S["False"]), ("Structured abstract", S["True"]), ("Registry orientation", O["as_posted"]), ("Sign reversed", O["negated"])):
    A1.append(f"| {lab} | {r['n']} | {cell(r, 'extractor')} | {cell(r, 'expression')} |")
text = text[:a] + "\n".join(A1) + "\n\n" + text[b:]
stard = [
("1", "Identified as a study of accuracy (recall)", "Title, Abstract"), ("2", "Structured summary", "Abstract"),
("3", "Background; intended use of the index test", "Introduction"), ("4", "Objectives and hypotheses", "Introduction; no hypothesis beyond the planned primary outcomes (Table 6)"),
("5", "Planned before index test and reference standard performed?", "Methods: plan hashed before the run; retrospective use of published abstracts"),
("6", "Eligibility criteria", "Methods: Records, Reference"), ("7", "How eligible records were identified", "Methods: Records (PubMed query)"),
("8", "Where and when identified", "Methods: Records (dates, download date)"), ("9", "Consecutive, random or convenience series", "All records matching the query with posted results; not sampled"),
("10a", "Index test in replicable detail", "Software (commit); comparator expression in the Appendix"), ("10b", "Reference standard in replicable detail", "Methods: Reference; PROTOCOL.md section 3"),
("11", "Rationale for the reference standard", "Methods: Reference (registry analysis printed in the abstract); limits in Limitations"),
("12a", "Cut-offs or result categories of the index test", "Not applicable: exact match of three numbers, no threshold"), ("12b", "Cut-offs of the reference standard", "Not applicable"),
("13a", "Index test readers blind to the reference standard", "Automated; the extractor never saw registry values; the revision saw development misses (Methods)"),
("13b", "Reference assessors blind to the index test", "Reference built and hashed before the run (FREEZE.json; retest TESTDATA.sha256)"),
("14", "Methods for accuracy and comparisons", "Methods: Analysis; Table 6"), ("15", "Handling of indeterminate results", "Wrong limits and reversed values are separate outcomes (Results)"),
("16", "Handling of missing data", "A crash counts as nothing returned (none occurred); abstracts without any effect reported"),
("17", "Analyses of variability, planned or exploratory", "Table 1, Table 2, Table A1, Table 5; status in Table 6"), ("18", "Sample size", "No calculation; stop rule of 100 reference values in the protocol; 855 and 1,030 obtained"),
("19", "Flow diagram", "Flow given in text (Results), no figure"), ("20", "Characteristics of the units", "Structure and orientation in Table A1; disease profile in results/results.json"),
("21a", "Severity of the target condition", "Not applicable"), ("21b", "Alternative diagnoses", "Not applicable"), ("22", "Interval between tests", "Not applicable"),
("23", "Cross tabulation of index and reference", "Discordant pairs with McNemar tests (Results); Table 4"), ("24", "Estimates with precision", "Results; Table 1, Table 4"),
("25", "Adverse events", "Not applicable"), ("26", "Limitations", "Limitations"), ("27", "Implications", "Discussion"),
("28", "Registration", "Not registered (Methods)"), ("29", "Where the protocol can be accessed", "PROTOCOL.md and amendments with hashes; [OWNER TO CONFIRM: repository]"),
("30", "Funding", "[OWNER TO CONFIRM]")]
A2 = ["\nTable A2. STARD 2015 items [8], adapted: index test = extractor (and comparator expression); reference standard = value printed in the abstract and confirmed by a posted registry analysis; unit = reference value.", "", "| Item | Content | Where addressed |", "|---|---|---|"] + [f"| {i} | {c} | {w} |" for i, c, w in stard]
text = text.rstrip("\n") + "\n" + "\n".join(A2) + "\n"
(ROOT / "manuscript.md").write_text(text, encoding="utf-8", newline="\n")
print(len(text.split()), len(text[text.index("**Background.**"):text.index("## Introduction")].split()))
