"""Every number in the manuscript must come from a result file or the frozen protocol.
1) builds each claim from results/*.json|csv and requires it in the text; 2) removes them and the listed fixed
text, then reports any number left over in Abstract to Conclusion. Exit 1 on any mismatch."""
import collections, csv, json, math, pathlib, re, sys

S = pathlib.Path(__file__).resolve().parent.parent
R = S / "results"
md = (S / "manuscript.md").read_text(encoding="utf-8")
P = json.loads((R / "primary.json").read_text()); C = json.loads((R / "recomputed.json").read_text())
proto = (S / "PROTOCOL.md").read_text(encoding="utf-8")
rows = list(csv.DictReader(open(R / "records.csv", encoding="utf-8")))
f, F = P["flow"], lambda x: f"{x:,}"
pct = lambda x: f"{100 * x:.1f}"
ci = lambda c: f"{pct(c[0])} to {pct(c[1])}"


def wilson(k, n):
    z = 1.959963984540054; p = k / n; d = 1 + z * z / n
    m = (p + z * z / (2 * n)) / d; h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [m - h, m + h]


k, n = sum(r["state"] == "old" for r in rows), len(rows)
assert (k, n) == (P["k_old"], P["n"]) and all(C["matches_primary_json"].values())
x = P["secondary_pmc_abstract"]
g = lambda a, b: x.get(f"pubmed_{a}__pmc_{b}", 0)
old_pmc = sum(g("old", b) for b in ("new", "old", "both", "none"))
un = P["secondary_notice_does_not_name_abstract"]
big, rest = C["posthoc_largest_journal_articles"], C["posthoc_without_largest_journal"]
pre = C["posthoc_notice_before_2022"]
unloc = f["abstract_both"] + f["abstract_none"]
named = unloc + f["located"]

# F1: 891 = frame records that are on the development/validation lists; primary.json holds the list size (2,800)
_fr = set((S / "data" / "main_frame_pmcids.txt").read_text().split())
_lists = [set((S / "pilot" / nm).read_text().split()) for nm in ("pilot_pmcids.txt", "validation_pmcids.txt", "fullframe_pmcids.txt")]
_used = set().union(*_lists)
assert len(_fr & _used) == C["frame_excluded_as_development"] == len(_fr) - f["fetched"] == 891
assert f["excluded_development_or_validation"] == len(_used) == 2800
_A, _C, _B = (len(_fr & u) for u in _lists)  # pilot set A, validation set C, full-frame set B
assert (_A, _C, _B) == (300, 500, 91)
supp = (S / "supplement.md").read_text(encoding="utf-8")
assert f"but only {len(_fr & _used)} of them ({_A} in set A, {_C} in set C and {_B} in set B) lie in the main frame of {F(len(_fr))}" in supp
assert f"5,253 less 891 is 4,362" in supp and f"holds {F(len(_used))}" in supp
claims = [
    f"Among the {old_pmc} articles with the old value in PubMed and a PubMed Central abstract, the PubMed Central copy showed only the new value in {g('old','new')} ({pct(g('old','new') / old_pmc)}%)",
    f"It showed only the old value in {g('old','old')} ({pct(g('old','old') / old_pmc)}%)",
    f"Of {F(C['frame_screened'])} records screened, {n} articles from {C['journals']} journals",
    f"old value in {k} PubMed abstracts ({pct(k / n)}%; 95% CI {ci(P['ci_journal_bootstrap'])})",
    f"located a value in {P['negative_control_located']} of {n}",
    f"Among the {old_pmc} of these {k} with a PubMed Central abstract, that copy showed the new value only in {g('old','new')}, the old value only in {g('old','old')}, both in {g('old','both')} and neither in {g('old','none')}",
    f"most articles ({big}), the proportion was {rest[0]} of {rest[1]}",
    f"frame was {F(C['frame'])} PubMed Central",
    f"| Records in the frame | {F(C['frame'])} |",
    f"| Excluded as used in development or validation | {C['frame_excluded_as_development']} |",
    f"| Screened | {F(f['fetched'])} |",
    f"| Not typed as a correction | {f['not_a_correction']} |",
    f"| Less than 365 days old or undated | {f['too_recent_or_undated']} |",
    f"| No old and new number pair read | {F(f['no_old_new_number_pair'])} |",
    f"| Notice without a PubMed identifier | {f['no_notice_pmid']} |",
    f"| Notices with a number pair | {C['notices_with_pair_and_pmid']} |",
    f"| Not linked to exactly one article | {f['not_linked_to_one_article']} |",
    f"| Article without a PubMed abstract | {f['no_pubmed_abstract']} |",
    f"| Notices placing a pair in the abstract | {named} |",
    f"| Both values located in the abstract | {f['abstract_both']} |",
    f"| Neither value located | {f['abstract_none']} |",
    f"| Articles in the primary analysis | {n} |",
    f"old value only in {k} of {n} articles ({pct(k / n)}%; journal bootstrap 95% CI {ci(P['ci_journal_bootstrap'])}; Wilson {ci(wilson(k, n))}), and the new value only in {n - k}",
    f"not whether it reads notices and abstracts correctly",
    f"access was {C['posthoc_median_years_notice_to_access']:.1f} years",
    f"came from {C['journals']} journals, and one journal contributed {big}.",
    f"before 2022 it was {pre[0]} of {pre[1]} ({pct(pre[0] / pre[1])}%)",
    f"all {unloc} articles with both or neither value as not showing the old value gives {k} of {named} ({pct(k / named)}%)",
    f"shown in {un[0]} of {un[1]} articles ({pct(un[0] / un[1])}%; Wilson {ci(un[2])})",
    f"({sum(x.values())} articles with both)",
    f"| Old only | {g('old','new')} | {g('old','old')} | {g('old','both')} | {g('old','none')} |",
    f"| New only | {g('new','new')} | {g('new','old')} | {g('new','both')} | {g('new','none')} |",
]
for key, label in (("integer", "Integer"), ("other_decimal", "Other decimal"), ("percentage", "Percentage"),
                   ("effect_estimate", "Effect estimate"), ("p_value", "P value")):
    a, b, w = P["by_number_type"][key]
    claims.append(f"| {label} | {a}/{b} | {pct(a / b)} ({ci(wilson(a, b))}) |")
assert len(P["by_number_type"]) == 5
claims += [f"| {y} | {a}/{b} |" for y, (a, b, _) in sorted(P["by_notice_year"].items())]

# facts from the frozen protocol (each must be in PROTOCOL.md)
for token in ("5,253", "220", "150", "22 of 25", "3 of 25", "5,000", "seed 61", "20%", "10%", "150-320"):
    assert token in proto, token
two = list(csv.DictReader(open(R / "second_implementation.csv", encoding="utf-8")))
first = {r["notice_pmcid"]: r for r in rows}
assert len(two) == n and set(first) == {r["notice_pmcid"] for r in two}
st = collections.Counter(r["state2"] for r in two)
answered = [r for r in two if r["state2"] in ("old", "new")]
same = sum(r["state2"] == first[r["notice_pmcid"]]["state"] for r in answered)
num = lambda v: float(v.replace(",", "").rstrip("%")) if v else None
pairs = sum((num(r["old2"]), num(r["new2"])) == (num(first[r["notice_pmcid"]]["old"]), num(first[r["notice_pmcid"]]["new"])) for r in two)  # commas ignored; signs kept
assert same == len(answered)
H = json.loads((R / "posthoc_17dec.json").read_text()); A50 = json.loads((R / "ai_reading_50.json").read_text())
J = json.loads((R / "second_implementation.json").read_text())
classed = len(two) - st["no_pair"]
T = J["table_records_by_second"]; adj = J["adjudication_counts"]
size = H["size_old_shown"]; says, shown = H["old_shown_notices_saying_corrected"]
mark = H["corrected_mark"]
years = sorted(P["by_notice_year"])
assert size["articles"] == shown == k and classed == sum(st.values()) - st["no_pair"]
# size of change, recomputed here from records.csv
rel = [abs(num(r["new"]) - num(r["old"])) / abs(num(r["old"])) for r in rows if r["state"] == "old" and num(r["old"])]
assert (len(rel), sum(x < 0.05 for x in rel), sum(x >= 0.2 for x in rel)) == (size["with_nonzero_old"], size["under_5_percent"], size["at_least_20_percent"])
claims += [
    f"notices were dated {years[0]} to {years[-1]}",
    f"classified {classed} of the {n} and agreed with the first on {same} ({pct(same / classed)}%)",
    f"among {size['with_nonzero_old']} of these changes, {size['under_5_percent']} were under 5% of the old value and {size['at_least_20_percent']} were 20% or more",
    f"dated from {years[0]} to {years[-1]}",
    f"reading of a random {A50['drawn']} of the {n} articles",
    f"reading of {A50['drawn']} articles found further labels",
    f"classified {classed} of the {n} articles (old {st['old']}, new {st['new']}, both values {st['both']}, neither {st['none']}) and read no number pair for the other {st['no_pair']}. It agreed with the first on {same} of the {classed} ({pct(same / classed)}%). In the {classed - same} that differed, it found both values in {T['old']['both']} articles that the first program called old and in {T['new']['both']} that the first called new, and neither value in {T['old']['none']} that the first called old",
    f"Among the {len(answered)} that it also classed as old or new, the old value was shown in {st['old']} ({pct(st['old'] / len(answered))}%); it did not reproduce the first program's count of {k} in {n}",
    f"same number pair in {pairs} of the {n}",
    f"judged the {sum(adj.values())} articles where the programs differed in number pair or answer: the first program was right in {adj['records']}, the second in {adj['second']}, both in {adj['both']}, and the judgement was mixed in {adj['mixed']}",
    f"In {g('old','old')} of the {old_pmc} articles with the old value in PubMed",
    f"In {g('new','old')} articles PubMed showed the new value",
    f"at least {says} of the {shown} notices",
    f"Among {size['with_nonzero_old']} articles showing the old value and with a non-zero old value, the median difference between old and new values was {size['median_percent']:.1f}% of the old value; {size['under_5_percent']} differed by under 5% and {size['at_least_20_percent']} by 20% or more",
    f"appeared in {mark['new']} of the {n - k} PubMed abstracts that showed the new value and in {mark['old']} of the {k} that showed the old value",
    f"random {A50['drawn']} of the {n} articles, a separate AI reviewer (not a person) judged about {A50['judged_labels_about']} to be labels",
    f"Without the {A50['judged_labels_about']}, the old value was shown in {A50['old_without_labels']} of {A50['n_without_labels']} ({pct(A50['old_without_labels'] / A50['n_without_labels'])}%)",
    f"That journal showed the old value in {k - rest[0]} of {big} ({pct((k - rest[0]) / big)}%), against {rest[0]} of {rest[1]} ({pct(rest[0] / rest[1])}%) in all other journals",
    f"{F(C['frame'])} records in the frame; {C['frame_excluded_as_development']} used in development or validation are removed, leaving {F(f['fetched'])} screened. {C['notices_with_pair_and_pmid']} notices have an old and new number pair, {named} place a pair in the abstract, and {n} articles enter the primary analysis. Of these, the PubMed abstract shows the old value only in {k} and the new value only in {n - k}",
    f"abstracts of the {n} articles",
    f"| Notice has no pair that it places in the abstract ({C['notices_with_pair_and_pmid']} less {f['not_linked_to_one_article'] + f['no_pubmed_abstract']} less {named}) | {C['notices_with_pair_and_pmid'] - f['not_linked_to_one_article'] - f['no_pubmed_abstract'] - named} |",
    f"did not confirm the old value for {k - st['old']} of the {k} articles (no pair read in {sum(1 for r in two if r['state2'] == 'no_pair' and first[r['notice_pmcid']]['state'] == 'old')}, both values in {T['old']['both']}, neither in {T['old']['none']}); counting all {k - st['old']} as not showing the old value leaves {st['old']} of {n} ({pct(st['old'] / n)}%)",
    f"still leaves a majority ({pct(st['old'] / n)}%)",
]
assert all(r["state2"] == "old" for r in two if first[r["notice_pmcid"]]["state"] == "old" and r["state2"] == "old")
assert sum(1 for r in two if r["state2"] == "old" and first[r["notice_pmcid"]]["state"] != "old") == 0  # second-program old is a subset of first-program old
fixed = ["The 20% threshold was set in the protocol before any main-run data were seen", "2000 to 2025", "at least 365 days old", "17 December 2026", "lower 95% limit", "exceeded 20%", "over one third of online articles (9 of 24)",
         "for ten years", "tag v1.0, commit c134087", "published from 2000 to 2025", "six tokens", "at least two context words (one if there was only one)",
         "half identical", "one-to-one", "95% percentile", "(5,000 draws)", "upper limit was below 10%", "below 150 articles", "60 articles (30 per machine answer)",
         "dated before 2022", "github.com/mahmood726-cyber/synthesis-correction-abstract-protocol", "UTF-8", "(22 of 25 cases", "(3 of those 25)", "Table 1", "Table 2", "Table 3", "Table 4", "Wilson 95% CI", "95% CI",
         "73% of 768 corrected articles", "100 errata to randomised trials", "about 5% mattered", "18 COVID-19 treatment studies with errata, 17 had",
         "Figure 1", "Amendment 1", "1 or 2 more", "the frame began in 2000", "figure1.png"]

body = md[md.index("## Abstract"):md.index("## Declarations")]
missing = [c for c in claims if c not in body]
left = body
for c in sorted(claims + fixed, key=len, reverse=True):
    left = left.replace(c, " ")
left = re.sub(r"\[\d+(?:,\d+)*\]", " ", left)
stray = re.findall(r"(?<![A-Za-z])\d+(?:[.,]\d+)*", left)
words = len(md[md.index("## Abstract"):md.index("**Keywords")].split()) - 2  # whitespace count, bold labels included, "##" and "Abstract" heading tokens excluded
for m in re.finditer(r"(?<![A-Za-z])\d+(?:[.,]\d+)*", left):
    if "-v" in sys.argv: print(repr(left[max(0, m.start() - 60):m.end() + 30]))
report = {"claims_checked": len(claims), "missing": missing, "unexplained_numbers": stray, "abstract_words": words,
          "mismatches": len(missing) + len(stray) + (words > 350)}
(R / "verify_numbers.json").write_text(json.dumps(report, indent=1), encoding="utf-8")
print(json.dumps(report, indent=1))
for y, (a, b, _) in P["by_notice_year"].items():
    assert (a, b) == (sum(r["state"] == "old" for r in rows if r["notice_date"][:4] == y), sum(r["notice_date"][:4] == y for r in rows)), y
sys.exit(1 if report["mismatches"] else 0)
