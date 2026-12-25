"""Check every number in manuscript.md against the per-trial file and saved results.

1. Recounts from local/trials.jsonl.gz without using build_manuscript.py or run_rules.py.
2. Requires each sentence fragment and table row that carries a result, verbatim.
3. Sweeps what is left: any other number must be a listed constant.
4. Once the human check is done, recomputes the human-based results from the two sheets without using score.py
   and requires them in results/human_results.json and in the text.
Exit code 1 on any mismatch.

    python -B code/verify_numbers.py [built_dir human_results.json sheet1.xlsx sheet2.xlsx]   (arguments for testing)
"""
import gzip
import hashlib
import json
import re
import sys

from pathlib import Path

from common import COMPANION, HUMAN, LOCAL, RESULTS, ROOT, iter_studies, nct_of, read_json

ARG = sys.argv[1:]
OUT = Path(ARG[0]) if ARG else ROOT
HJSON = Path(ARG[1]) if ARG else RESULTS / "human_results.json"
SHEETS = ARG[2:4] if ARG else [HUMAN / "check_sheet_checker1.xlsx", HUMAN / "check_sheet_checker2.xlsx"]
man = (OUT / "manuscript.md").read_text(encoding="utf-8")
sup = (OUT / "supplement.md").read_text(encoding="utf-8")
H = read_json(HJSON) if HJSON.exists() else None
DONE = bool(H) and H["status"] == "COMPLETE"
problems, checked = [], 0


def expect(ok, what):
    global checked
    checked += 1
    if not ok:
        problems.append(what)


def c(x):
    return f"{x:,}"


def p(k, n):
    return f"{100 * k / n:.1f}"


def kp(k, n):
    return f"{k:,} ({100 * k / n:.1f})"


with gzip.open(LOCAL / "trials.jsonl.gz", "rt", encoding="utf-8") as fh:
    T = [json.loads(line) for line in fh]
N = len(T)
R, S, key = read_json(RESULTS / "results_code.json"), read_json(RESULTS / "sample_summary.json"), None
key = read_json(LOCAL / "sample_key.json")
snap = read_json(COMPANION / "results" / "snapshot.json")
expect(N == len({t["nct"] for t in T}) == snap["totalCount"] == R["n_records"], "trial count")


def use(t):
    return t["a"] or t["b"]


def count(f, rows=T):
    return sum(bool(f(t)) for t in rows)


strata = {"A": count(lambda t: t["a"]), "B": count(lambda t: t["b"] and not t["a"]), "N": count(lambda t: not use(t))}
expect(strata == R["strata"] == key["strata_n"], "strata")
expect(all(t["stratum"] == ("A" if t["a"] else "B" if t["b"] else "N") for t in T), "stratum labels")
for nct, item in key["items"].items():
    expect(next(t["stratum"] for t in T if t["nct"] == nct) == item["stratum"], "key stratum")
expect(S["n_trials"] == len(key["items"]) == 105 and S["per_checker"] == {"1": 60, "2": 60} and S["shared"] == 15,
       "sample sizes")
usable = count(use)
both = count(lambda t: t["a"] and t["b"])
comp = count(lambda t: t["comparator"])
anyp = count(lambda t: t["n_primary_usable"] > 0)
np_, npu = sum(t["n_primary"] for t in T), sum(t["n_primary_usable"] for t in T)


def measure(m):
    rows = [t for t in T if t["measure"] == m]
    return count(use, rows), len(rows)


def variant(k):
    if k == "crossover_removed":
        rows = [t for t in T if not t["crossover"]]
        return count(use, rows), len(rows)
    if k == "phase_3_and_4_only":
        rows = [t for t in T if "PHASE3" in t["phases"] or "PHASE4" in t["phases"]]
        return count(use, rows), len(rows)
    return count(lambda t: t["variants"][k]), N


cov = read_json(COMPANION / "results" / "results.json")["coverage"]
stamp = (RESULTS / "frozen_hashes.txt").read_text().split()[2][11:19]
def prec(q, n=35):
    """Half-width (points) of the protocol interval with n judged per stratum, strata shares from the recount."""
    return 100 * 1.96 * sum((strata[h] / N) ** 2 * q * (1 - q) / n for h in "ABN") ** 0.5


F = [
    f"The snapshot held {c(N)} trials, all with a primary outcome.",
    f"{p(strata['A'], N)}% of trials had a usable posted analysis, a further {p(strata['B'], N)}% had usable arm "
    f"results only, and {p(strata['N'], N)}% had neither",
    f"code file was recorded at {stamp} UTC",
    f"All {len(snap['pages'])} stored files",
    f"snapshot held {c(N)} randomised trials with posted results.",
    f"{c(strata['A'])} ({p(strata['A'], N)}%) fell in stratum A, {c(strata['B'])} ({p(strata['B'], N)}%) in stratum B "
    f"and {c(strata['N'])} ({p(strata['N'], N)}%) in stratum N",
    f"Together, {c(usable)} ({p(usable, N)}%) had",
    f"Route A applied to {c(strata['A'])} trials, of which {c(both)} also had route B",
    f"(n = {c(N)})",
    f"It was {p(*measure('COUNT_OF_PARTICIPANTS'))}% for counts of participants, {p(*measure('MEAN'))}% for means and "
    f"{p(*measure('LEAST_SQUARES_MEAN'))}% for least-squares means, and {p(*measure('MEDIAN'))}% for medians",
    f"None of the {c(measure('NOT_GIVEN')[1])} outcomes with no measure type was usable",
    f"for {c(comp)} trials: {p(comp, N)}% of all trials and {p(comp, usable)}% of those",
    f"in {c(anyp)} trials ({p(anyp, N)}%)",
    f"Of all {c(np_)} primary outcomes, {c(npu)} ({p(npu, np_)}%)",
    f"one row ({p(*variant('one_row'))}%)",
    f"quartiles or range ({p(*variant('medians_allowed'))}%)",
    f"{p(strata['B'], N)}% of trials had usable arm results only, with no usable posted analysis",
    f"a comparator was identified from arm labels and types in only {p(comp, N)}% of trials",
    f"as wide as plus or minus {prec(0.5):.1f} percentage points ({prec(1 / 37):.1f} if every stratum is all usable or all not usable; the protocol had expected about 4 to 8)",
    f"we knew from it that {p(cov['n_primary_with_analysis'], cov['n_primary'])}% of primary outcomes",
    f"| Main rules | {c(N)} | {kp(usable, N)} |",
]
expect(measure("NOT_GIVEN")[0] == 0, "no usable outcome without measure type")
expect(np_ == cov["n_primary"], "primary outcomes agree with the companion study")
ra = lambda rows: count(lambda t: t["a"], rows)
labels = {"MEAN": "Mean", "NUMBER": "Number (percentage and other)", "COUNT_OF_PARTICIPANTS": "Count of participants",
          "MEDIAN": "Median", "LEAST_SQUARES_MEAN": "Least-squares mean", "NOT_GIVEN": "No measure type",
          "GEOMETRIC_MEAN": "Geometric mean", "COUNT_OF_UNITS": "Count of units",
          "GEOMETRIC_LEAST_SQUARES_MEAN": "Geometric least-squares mean", "LOG_MEAN": "Log mean"}
expect({t["measure"] for t in T} == set(labels), "measure types")
for m, lab in labels.items():
    rows = [t for t in T if t["measure"] == m]
    n = len(rows)
    F.append(f"| {lab} | {c(n)} | {kp(count(use, rows), n)} | {kp(ra(rows), n)} | {kp(count(lambda t: t['b'], rows), n)} |")


def char(label, f):
    rows = [t for t in T if f(t)]
    F.append(f"| {label} | {c(len(rows))} | {kp(count(use, rows), len(rows))} | {kp(ra(rows), len(rows))} |")
    return len(rows)


groups = [
    [char(lab, lambda t, v=v: "/".join(t["phases"]) == v) for v, lab in
     (("EARLY_PHASE1", "Early phase 1"), ("PHASE1", "Phase 1"), ("PHASE1/PHASE2", "Phase 1/2"), ("PHASE2", "Phase 2"),
      ("PHASE2/PHASE3", "Phase 2/3"), ("PHASE3", "Phase 3"), ("PHASE4", "Phase 4"), ("NA", "Not applicable"),
      ("", "Not given"))],
    [char(lab, lambda t, v=v: t["sponsor"] == v) for v, lab in
     (("INDUSTRY", "Industry"), ("OTHER", "Other"), ("NIH", "NIH"), ("FED", "US federal"), ("NETWORK", "Network"),
      ("OTHER_GOV", "Other government"), ("INDIV", "Individual"), ("UNKNOWN", "Unknown"))],
    [char(lab, lambda t, lo=lo, hi=hi: t["year"] is not None and lo <= t["year"] <= hi) for lab, lo, hi in
     (("to 2012", 0, 2012), ("2013-2016", 2013, 2016), ("2017-2019", 2017, 2019), ("2020 on", 2020, 9999))],
    [char(lab, lambda t, v=v: t["design"] == v) for v, lab in
     (("PARALLEL", "Parallel"), ("CROSSOVER", "Crossover"), ("FACTORIAL", "Factorial"), ("SEQUENTIAL", "Sequential"),
      ("SINGLE_GROUP", "Single group"), ("NOT_GIVEN", "Not given"))],
]
for g in groups:
    expect(sum(g) == N, "a characteristic does not add to all trials")
for k, lab in (("one_row", "One row only (one class, at most two categories)"), ("no_percentage", "No percentage rule"),
               ("no_least_squares", "No least-squares means"),
               ("medians_allowed", "Medians with quartiles or range allowed"),
               ("exact_p_allowed", "Estimate with exact p-value allowed"),
               ("unknown_types_allowed", "Unknown analysis types allowed"),
               ("crossover_removed", "Crossover trials removed"), ("phase_3_and_4_only", "Phase 3 and 4 trials only (including phase 2/3)")):
    k_, n_ = variant(k)
    F.append(f"| {lab} | {c(n_)} | {kp(k_, n_)} |")
moves = {k: variant(k)[0] / variant(k)[1] - usable / N for k in
         ("one_row", "no_percentage", "no_least_squares", "medians_allowed", "exact_p_allowed", "unknown_types_allowed")}
expect(min(moves, key=moves.get) == "one_row" and max(moves, key=moves.get) == "medians_allowed", "largest changes")
# statements added on 17 December 2026 (recounted from the raw files)
import re as _re
import rules


def _word(x):
    s = str(x or "").lower()
    if _re.search(r"\bratios?\b", s) or "relative risk" in s or "gmr" in s or s.strip() in ("hr", "or", "rr"):
        return "ratio"
    return "difference" if "diff" in s else "unknown"


old_type, not_posted, no_status, moved = rules.analysis_type, 0, 0, 0
by_nct = {t["nct"]: t["stratum"] for t in T}
rules.analysis_type = _word
for s in iter_studies():
    first = rules.primary_outcomes(s)[0]
    not_posted += first.get("reportingStatus") == "NOT_POSTED"
    no_status += not first.get("reportingStatus")
    a, b = rules.outcome_routes(first, rules.is_crossover(s))
    moved += rules.stratum(bool(a), bool(b)) != by_nct[nct_of(s)]
rules.analysis_type = old_type
ph = [count(lambda t, v=v: "/".join(t["phases"]) == v) for v in ("PHASE3", "PHASE4", "PHASE2/PHASE3")]
expect(sum(ph) == variant("phase_3_and_4_only")[1], "phase 3 and 4 parts add up")
F += [f"{c(ph[0])} in phase 3, {c(ph[1])} in phase 4 and {c(ph[2])} in phase 2/3, {c(sum(ph))} in all",
      f"marked as not yet posted in {c(not_posted)} of {c(N)} trials ({c(no_status)} records gave no reporting status)",
      f"would change the stratum of {moved} of {c(N)} trials"]

if not DONE:
    F.append("Awaiting the human check")
else:
    from openpyxl import load_workbook
    from scipy.stats import beta

    ans = {}
    for who, path in zip("12", SHEETS):
        ws = load_workbook(path, data_only=True)["Answers"]
        ans[who] = {r[1]: (str(r[4]).strip().lower(), str(r[5] or "").strip().lower(),
                           str(r[6] or "").strip().lower())
                    for r in ws.iter_rows(min_row=2, values_only=True) if r[1] and r[4] and str(r[4]).strip()}
    W = {h: strata[h] / N for h in "ABN"}
    items = key["items"]

    def entering(swap=False):
        for nct, i in items.items():
            who = i["enters"]
            if swap and len(i["checkers"]) == 2:
                who = "2" if who == "1" else "1"
            if nct in ans[who]:
                yield nct, i["stratum"], ans[who][nct]

    def weighted(test, swap=False):
        x, n = dict.fromkeys("ABN", 0), dict.fromkeys("ABN", 0)
        for _, h, a in entering(swap):
            n[h] += 1
            x[h] += test(a)
        est = sum(W[h] * x[h] / n[h] for h in "ABN")
        var = sum(W[h] ** 2 * (x[h] + 1) / (n[h] + 2) * (1 - (x[h] + 1) / (n[h] + 2)) / n[h] for h in "ABN")
        half = 1.96 * var ** 0.5
        return (est, max(0, est - half), min(1, est + half)), x, n

    def yes(a):
        return a[0] == "yes"

    def pc(v):
        return f"{100 * v:.1f}"

    def ci(t):
        return f"{pc(t[0])}% (95% interval {pc(t[1])} to {pc(t[2])})"

    def same(name, mine):
        theirs = (H[name]["p"], H[name]["low"], H[name]["high"])
        expect(all(abs(a - b) < 1e-9 for a, b in zip(mine, theirs)), "human_results " + name)

    main, x, n = weighted(yes)
    ctl = weighted(lambda a: yes(a) and a[2] == "yes")[0]
    cd = weighted(lambda a: a[0] != "no")[0]
    oth = weighted(yes, True)[0]
    same("primary", main)
    same("usable_with_clear_control", ctl)
    same("sensitivity_cannot_decide_as_usable", cd)
    same("sensitivity_other_checker", oth)
    expect(H["counts"] == {h: {"usable": x[h], "judged": n[h]} for h in "ABN"}, "human_results counts")
    expect(H["provisional"] == (min(n.values()) < 25), "provisional flag")
    conf = W["A"] * x["A"] / n["A"] + W["B"] * x["B"] / n["B"]
    sens, ppv = (conf / main[0] if main[0] else None), conf / (W["A"] + W["B"])
    good = sens is not None and sens >= 0.9 and ppv >= 0.9
    expect(H["code_breakdowns_reliable"] == good, "reliability flag")
    shared = [k for k, i in items.items() if len(i["checkers"]) == 2 and k in ans["1"] and k in ans["2"]]
    agree = sum(ans["1"][k][0] == ans["2"][k][0] for k in shared)
    how = [sum(a[1] == v for _, _, a in entering() if yes(a)) for v in ("posted analysis", "arm results", "both")]
    cannot = sum(a[0] == "cannot decide" for _, _, a in entering())
    acc = {}
    for h in "ABN":
        lo = 0 if x[h] == 0 else beta.ppf(0.025, x[h], n[h] - x[h] + 1)
        hi = 1 if x[h] == n[h] else beta.ppf(0.975, x[h] + 1, n[h] - x[h])
        acc[h] = f"{x[h]} of {n[h]} ({pc(x[h] / n[h])}%, exact 95% interval {pc(lo)} to {pc(hi)})"
    F += [
        f"**Primary outcome: {ci(main)} of trials were judged usable.**",
        f"The weighted estimate was {ci(main)}.",
        f"We estimate that {ci(main)} of randomised trials",
        f"Of the 105 sampled trials, {sum(n.values())} had a verdict that entered the estimate.",
        f"confirmed for {acc['A']} in stratum A and {acc['B']} in stratum B; in stratum N, {acc['N']} were judged",
        f"sensitivity was {'not defined' if sens is None else format(sens, '.3f')} and its weighted predictive value "
        f"{ppv:.3f}.",
        f"Of the {sum(x.values())} judged trials found usable (unweighted), {how[0]} were usable by a posted analysis "
        f"only, {how[1]} by arm results only and {how[2]} by both.",
        f"usable with a clear control group was {ci(ctl)}.",
        f"as usable ({cannot} trials), the estimate was {ci(cd)}; using the other checker for shared trials, {ci(oth)}.",
        f"agreed on {agree} of the {len(shared)} shared trials that both reached.",
        f"rests on {sum(n.values())} sampled trials judged by two people.",
    ]
    where = "includes" if main[1] <= 0.82 <= main[2] else "lies above" if main[1] > 0.82 else "lies below"
    expect(man.count(f"The interval {where} 82%") == 3, "reading of 82% in abstract, results and discussion")
    expect("Awaiting the human check" not in man and "not yet checked" not in man, "pending wording left in text")

for f in F:
    expect(f in man, "not found: " + f)

# comparison study figures, from its abstract (PMID 27899150)
expect(2823 - 1400 == 1423 and 1400 + 929 == 2329 and f"{100 * 2329 / 2823:.1f}" == "82.5", "2015 arithmetic")

# sweep: numbers outside the checked fragments, table rows and alt text
CONSTANTS = set("""0 1 2 3 4 5 6 15 16 19 25 35 50 60 80 82 82.5 90 95 97.5 99 100 105 1.96 0.90 2012 2013 2015 2016 2017 2019 2020 2026
2,823 1,400 929 1,423 2,329 32.7""".split())
body = man.split("## References")[0]
body = re.sub(r'(?m)^!\[.*$', " ", body)
for f in sorted(F, key=len, reverse=True):
    body = body.replace(f, " ")
body = re.sub(r"https?://[^\s)]+|\[[\d, ]+\]|`[^`]*`|version 2\.0\.5|tag v1\.0|2026-12-15T10:00:05|19:34:44 UTC|SHA-256|"
              r"Claude Sonnet 5\.5|Figure \d|Table \d|Tables \d|sections 3 and 4|\b2-hour\b|\bq = \(x \+ 1\)/\(n \+ 2\)",
              " ", body)
left = [t.rstrip(",") for t in re.findall(r"\d[\d,]*(?:\.\d+)?", body)]
left = [t for t in left if t not in CONSTANTS]
expect(not left, f"untraced numbers {left}")

# alt text must carry the same figures
alts = re.findall(r'(?m)^!\[.*?\]\((figures/figure\d\.png) "(.+)"\)$', man)
expect(len(alts) == 3 and all((OUT / a).exists() for a, _ in alts), "three figures with alt text")
if len(alts) == 3:
    for k in ("one_row", "medians_allowed", "crossover_removed"):
        expect(f"{p(*variant(k))}%" in alts[2][1], "alt text figure 3 " + k)
    expect(all(f"{p(v, N)}%" in alts[0][1] for v in (strata["B"], strata["N"], both)), "alt text figure 1")
    expect(all(f"{p(*measure(m))}%" in alts[1][1] for m in ("MEAN", "MEDIAN", "LEAST_SQUARES_MEAN")), "alt text 2")

abstract = man.split("## Abstract")[1].split("## Introduction")[0]
words = len(re.findall(r"\S+", abstract.replace("**", "")))
expect(words <= 350, f"abstract {words} words")
refs = read_json(RESULTS / "reference_check.json")
expect(len(refs) == 10 and all(r["ok"] for r in refs), "references")
listed = re.findall(r"(?m)^\d+\. .*doi:(\S+)$", man)
expect(listed == [r["doi"] for r in refs], "reference list changed since it was checked")
cited = {int(x) for g in re.findall(r"\[([\d, ]+)\]", man.split("## References")[0]) for x in g.split(",")}
expect(cited == set(range(1, 11)), f"citations {sorted(cited)}")
expect(not re.search(r"NCT\d{8}|[A-Z]:\\", man + sup), "trial identifier or local path")
frozen = [l.split() for l in (RESULTS / "frozen_hashes.txt").read_text().splitlines()[1:] if l]
for h, rel in frozen:
    data = (ROOT / rel).read_bytes()
    if rel == "DEVIATIONS.md":  # later entries are allowed; the frozen text must survive as its start
        data = data.split(b"\n## D.")[0]
    expect(hashlib.sha256(data).hexdigest() == h, "changed since freeze: " + rel)
    expect(f"- {rel}: {h}" in sup, "supplement hash " + rel)
expect(hashlib.sha256((ROOT / "PROTOCOL.md").read_bytes()).hexdigest()
       == (ROOT / "PROTOCOL.sha256").read_text().split()[0], "protocol hash")

print(f"checks {checked}, abstract words {words} (counted as whitespace-separated tokens of the Abstract block, ** markers removed, section labels included), mismatches {len(problems)}")
for x in problems:
    print(" -", x)
sys.exit(1 if problems else 0)
