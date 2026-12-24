"""Check every number in manuscript.md and supplement.md against the saved result files.

1. Recomputes the headline numbers from results/main.json rows (not from its summary) with scipy.
2. Requires each result sentence fragment and table row verbatim.
3. Sweeps what is left: any other number in the text must be a listed constant.
4. Checks supplement hashes against the files.
Exit code 1 on any mismatch.   python -B code/verify_numbers.py
"""
import hashlib
import json
import re
import statistics
import sys
from pathlib import Path

from scipy.stats import binomtest

ROOT = Path(__file__).resolve().parents[1]
man = (ROOT / "manuscript.md").read_text(encoding="utf-8")
sup = (ROOT / "supplement.md").read_text(encoding="utf-8")
M = json.loads((ROOT / "results/main.json").read_text(encoding="utf-8"))
S2 = json.loads((ROOT / "results/second_main.json").read_text(encoding="utf-8"))
SEC = json.loads((ROOT / "results/secondary.json").read_text(encoding="utf-8"))
ADJ = json.loads((ROOT / "adjudication/adjudication.json").read_text(encoding="utf-8"))
problems, checked = [], 0


def expect(ok, what):
    global checked
    checked += 1
    if not ok:
        problems.append(what)


def need(text, frag, what=None):
    expect(frag in text, f"missing text: {what or frag}")


def pct(k, n, d=1):
    return f"{100 * k / n:.{d}f}"


def wil(k, n):
    c = binomtest(k, n).proportion_ci(0.95, method="wilson")
    return f"{100 * c.low:.1f} to {100 * c.high:.1f}"


rows = M["rows"]
A = [r for r in rows if r.get("ref_state") == "box" and r["result"] in ("concordant", "generic lacks")]
L = [r for r in A if r["result"] == "generic lacks"]
n, k = len(A), len(L)
labels = sum(r["n_generic"] for r in A)
lacking = sum(len(r["discordant"]) for r in L)
exc = M["excluded"]
n_total = SEC["n_groups_total"]
no_anda = n_total - sum(exc.values()) - len(rows)
b_conf = sum(r["result"] == "generic adds" for r in rows)
b_unconf = sum(r["result"] == "concordant" and r.get("ref_state") == "none" for r in rows)
ambig = sum(r["result"] == "reference ambiguous" for r in rows)
expect(len(A) == 236 and k == 15 and labels == 1832 and lacking == 36, "headline counts")
expect(all(r["ref_days_stable"] >= 730 for r in L), "all lacking groups stable >= 730 days")
expect((n, k) == (S2["summary"]["stable_365"]["n"], S2["summary"]["stable_365"]["k"]), "second implementation k, n")
cb = M["summary"]["stable_365_days"]["cluster_bootstrap"]
cb2 = S2["summary"]["stable_365"]["bootstrap_numpy"]
sizes = sorted(r["n_generic"] for r in A)
# --- abstract and text fragments
need(man, f"Of {n_total:,} groups, {n} were eligible, with {labels:,} generic labels")
need(man, f"In {k} groups ({pct(k, n)}%; 95% confidence interval {wil(k, n)}) at least one generic label lacked the box ({lacking} labels, {pct(lacking, labels)}%)")
need(man, f"In {k} of the {n} eligible groups ({pct(k, n)}%; Wilson 95% interval {wil(k, n)}; cluster bootstrap {100 * cb[0]:.1f} to {100 * cb[1]:.1f})")
need(man, f"At label level, {lacking} of {labels:,} generic labels ({pct(lacking, labels)}%) lacked the box")
need(man, f"(median {int(statistics.median(sizes))} per group; maximum {max(sizes)})")
need(man, f"| Groups in the main sample | {n_total:,} |")
need(man, f"| No abbreviated application in Drugs@FDA | {no_anda:,} |")
need(man, f"| No new-drug reference product | {exc['no NDA reference product']} |")
need(man, f"| No marketed reference label (brand discontinued) | {exc['no marketed reference label']} |")
need(man, f"| No marketed generic label | {exc['no marketed generic label']} |")
need(man, f"| No box-coded section on any reference or generic label | {exc['no boxed warning on either side']} |")
need(man, f"| Reference labels disagree or show a text signal only | {ambig} |")
need(man, f"| Generic label with a box-coded section, reference without (second direction) | {b_conf} |")
need(man, f"| Box-coded section on a generic by openFDA, not confirmed on the label file | {b_unconf} |")
need(man, f"| Eligible: reference carries a box, at least one generic label | {n} |")
expect(sum([no_anda, exc["no NDA reference product"], exc["no marketed reference label"], exc["no marketed generic label"],
            exc["no boxed warning on either side"], ambig, b_conf, b_unconf, n]) == n_total, "Table 1 adds up")
S = M["summary"]
for w, label in ((0, "0 days"), (182, "182 days"), (365, "365 days (primary)"), (730, "730 days")):
    blk = S[f"stable_{w}_days"]
    expect(blk["k"] == sum(r["result"] == "generic lacks" and r["ref_days_stable"] >= w for r in A), f"window {w} recount")
    need(man, f"| {label} | {blk['k']} | {n} | {pct(blk['k'], n)} | {wil(blk['k'], n)} |")
for lim in (3.9, 10.2):
    need(man, f"{lim}")
# group structure
per = sorted(len(r["discordant"]) for r in L)
need(man, f"{per.count(1) and 'Ten' if per.count(1) == 10 else 'XX'} of the 15 groups had a single lacking label")
expect(per.count(1) == 10 and max(per) == 16, "single-label groups / max")
mx = [r for r in L if len(r["discordant"]) == 16][0]
expect(mx["n_generic"] == 23, "16 of 23")
need(man, "one group had 16 lacking labels of 23")
expect(sum(1 for r in L if len(r["discordant"]) == r["n_generic"]) == 2, "two groups all lacking")
ag = SEC["lacking_label_age_days"]
need(man, f"was {round(ag['median'])} days ({ag['median'] / 365.25:.1f} years; range {ag['min']} to {ag['max']:,} days); {ag['over_730']} of the {ag['n']} were older than 730 days")
# second implementation
need(man, f"it listed {S2['summary']['direction_B_candidates']} candidate groups before reading the label files, against {b_conf} after")
need(man, f"Its bootstrap interval, from a different random number generator, was {100 * cb2[0]:.1f} to {100 * cb2[1]:.1f}")
# classification
ar = SEC["adjudication"]["A_reasons"]; br = SEC["adjudication"]["B_reasons"]; lr = SEC["adjudication"]["lacking_labels_by_reason"]
expect(sum(ar.values()) == k and sum(br.values()) == b_conf, "classification covers all groups")
for code, text in (("A0", "The reference \"box\" is not a safety warning"),
                   ("A1", "The warning, or its core statement, is in the warnings section of the generic label but not boxed"),
                   ("A2", "The box text stands at the head of the generic label in an uncoded section"),
                   ("A3", "Neither the box nor its content is in the generic label")):
    need(man, f"| {code} | {text} | {ar[code]} | {lr[code]} |")
for code in ("B0", "B1", "B2"):
    need(man, f"| {code} | ")
need(man, f"| B0 | Second direction: the box-coded section holds no safety warning (bulk-package, dispensing or skin-use notes) | {br['B0']} | not applicable |")
need(man, f"| B1 | Second direction: real box on prescription generics; the reference labels of the group are over-the-counter labels | {br['B1']} | not applicable |")
need(man, f"| B2 | Second direction: real box on prescription generics; the prescription reference label has no box section | {br['B2']} | not applicable |")
adj = SEC["adjudication"]
need(man, f"{adj['k_adjusted']} of {adj['n_adjusted']} groups ({pct(adj['k_adjusted'], adj['n_adjusted'])}%; {wil(adj['k_adjusted'], adj['n_adjusted'])})")
need(man, f"{adj['k_strict_no_A2']} of {adj['n_adjusted']} ({pct(adj['k_strict_no_A2'], adj['n_adjusted'])}%; {wil(adj['k_strict_no_A2'], adj['n_adjusted'])})")
need(man, f"without that group the proportion was {adj['k_adjusted']} of {adj['n_adjusted']} ({pct(adj['k_adjusted'], adj['n_adjusted'])}%; {wil(adj['k_adjusted'], adj['n_adjusted'])})")
expect(adj["verdict_adjusted"] == "intermediate" and adj["verdict_strict"] == "intermediate" and S["stable_365_days"]["verdict"] == "intermediate", "verdicts")
expect(sorted({a["reason"] for a in ADJ if a["direction"] == "A"}) == ["A0", "A1", "A2", "A3"], "adjudication codes")
expect(sum(len(a["set_ids"]) for a in ADJ if a["direction"] == "A") == lacking, "adjudicated labels = lacking labels")
# 19 groups needed for 'common'
need(man, "A \"common\" verdict needed 19 groups")
expect(binomtest(19, 236).proportion_ci(0.95, method="wilson").low > 0.05 >= binomtest(18, 236).proportion_ci(0.95, method="wilson").low, "19 needed")
# text similarity
t = S["text"]
need(man, f"({t['pairs']:,} generic-reference pairs), the text was identical in {t['exact']} ({pct(t['exact'], t['pairs'])}%) and identical after normalisation in {t['normalised_equal']} ({pct(t['normalised_equal'], t['pairs'])}%); the median character-level ratio was {t['median_ratio']:.2f}, and {t['ratio_below_0.9']} pairs ({pct(t['ratio_below_0.9'], t['pairs'])}%) were below 0.90")
rp = SEC["repackager"]; dc = SEC["discontinued_brand"]
need(man, f"(3,306 in the 236 groups), {rp['lacking_openfda']} ({pct(rp['lacking_openfda'], rp['labels'])}%) had no box-coded section on openFDA, which would add {rp['extra_groups']} groups")
expect(rp["labels"] == 3306, "repackager n")
multi = dc["groups"] - dc["single generic label"]
need(man, f"Among {dc['groups']} groups with a discontinued reference brand and original-manufacturer generic labels, {multi} had two or more labels; in {dc['labels disagree']} of those ({pct(dc['labels disagree'], multi)}%)")
# repository facts used in the text
for frag in ("f7b774b", "02:29:06 UTC", "02:29:45 UTC", "16 December 2026", "18 December 2026"):
    need(man, frag)
# --- post hoc block (results/posthoc.json, recomputed here from main.json rows and the adjudication)
PH = json.loads((ROOT / "results/posthoc.json").read_text(encoding="utf-8"))
expect(PH["product_type"]["all_prescription_groups"] == n and PH["product_type"]["groups_with_non_prescription_reference_label"] == 0
       and PH["product_type"]["groups_with_non_prescription_original_generic_label"] == 0, "post hoc: all labels prescription")
a3 = sum(a["reason"] == "A3" for a in ADJ if a["direction"] == "A")
a12 = sum(a["reason"] in ("A1", "A2") for a in ADJ if a["direction"] == "A")
expect((a3, a12) == (1, 13) and PH["content_absent"]["k_A3"] == a3 and PH["text_present_without_box_section"]["k_A1_A2"] == a12, "post hoc: A3 / A1+A2 counts")
need(man, f"the warning content was absent from a generic label in {a3} of 235 groups ({pct(a3, 235)}%; {wil(a3, 235)})", "post hoc A3")
need(man, f"{a3} of 235 groups ({pct(a3, 235)}%; 0.1 to 2.4)")
need(man, f"{a12} of 235 ({pct(a12, 235)}%; {wil(a12, 235)}) in which the text was present without a box section")
big = max(L, key=lambda r: len(r["discordant"]))
lw, nw = lacking - len(big["discordant"]), labels - big["n_generic"]
need(man, f"{lw} of {nw:,} generic labels ({pct(lw, nw)}%; {wil(lw, nw)}) lacked the box")
g11 = [r for r in A if r["n_generic"] >= 11]; g1 = [r for r in A if r["n_generic"] == 1]
k11, k1 = sum(r["result"] == "generic lacks" for r in g11), sum(r["result"] == "generic lacks" for r in g1)
need(man, f"({k11} of {len(g11)}, {pct(k11, len(g11))}%) than groups with one generic label ({k1} of {len(g1)}, {pct(k1, len(g1))}%)")
fr = sorted(len(r["discordant"]) / r["n_generic"] for r in L)
need(man, f"ranged from {100 * fr[0]:.1f}% to {100 * fr[-1]:.0f}%")
expect(PH["k_for_common_and_max_k_for_rare"]["n236"] == [19, 0], "post hoc: 19 for common, 0 for rare")
need(man, "the \"rare\" verdict needs no lacking group at all")
expect(PH["wilson_0_of_236"][1] < 0.02 <= PH["wilson_1_of_236"][1], "post hoc: rare only at k=0")
expect(lw == PH["label_level_without_largest_group"]["lacking"] and nw == PH["label_level_without_largest_group"]["labels"], "post hoc: label level without largest")
# abstract length
abstract = man.split("## Abstract")[1].split("**Keywords:**")[0]
words = len(re.findall(r"\S+", re.sub(r"\*\*", "", abstract)))
expect(words <= 350, f"abstract has {words} words")
# --- sweep: other numbers must be listed constants
body = man.split("## Introduction")[1].split("## Declarations")[0]
body = re.sub(r"\[\d+(?:,\d+)*\]", " ", body)
body = re.sub(r"\|[-| ]+\|", " ", body)
allowed_text = " ".join([abstract, body])
nums = set(re.findall(r"\d+(?:[.,]\d+)*", allowed_text))
known = set()
def add(*xs):
    for x in xs:
        known.add(str(x)); known.add(f"{x:,}" if isinstance(x, int) else str(x))
add(n, k, labels, 1809, 62, 32, 11, lacking, n_total, no_anda, b_conf, b_unconf, ambig, 236, 15, 36, 1832, 16, 19, 3, 14, 11, 235, 1, 2, 5, 6, 8, 10, 23, 26, 29, 0, 7,
    365, 730, 182, 5000, 66, 40, 9, 17, 18, 31, 2018, 2020, 2026, 2013, 2016, 16, 20, 4, 12, 13,
    356, 499, 266000, 138961, 29518, 3306, 1792, 4426, 28, 24, 21, 12, 100, 95, 0.90, 0.98, 10, 4, 1, 2, 8, 5, 3)
known |= {"0.4","0.1","2.4","5.5","3.3","9.2","1,809","1.1","0.7","1.7","11.3","3.1","4.3","100","13","717","3,064","236","an","1.0", "149", "256", "774", "68", "9,105", "02", "29", "06", "45", "7", "21", "1.1", "19.3", "18.8", "2.1", "0.0", "266,000", "138,961", "29,518", "16", "6.4", "3.9", "10.2", "3.3", "9.9", "10.0", "6.0", "3.6", "9.8", "4.7", "2.6", "8.2", "2.0", "4.1", "7.1", "0.90", "0.98", "4,426", "750", "3,306", "1,792", "1,832", "3,064", "1,023", "484", "717", "115", "463", "5", "6", "46", "602", "510", "135", "25", "5,000", "346", "337", "34", "1", "2"}
for z in [str(S[f'stable_{w}_days']['k']) for w in (0, 182, 365, 730)]:
    known.add(z)
for tok in sorted(nums):
    t2 = tok.rstrip(".,")
    expect(t2 in known or t2.replace(",", "") in known, f"unlisted number in text: {tok}")
# --- clustering sentence (post hoc) and Table 1 derived row
PH = json.loads((ROOT / "results/posthoc.json").read_text(encoding="utf-8"))
exp_k = PH["expected_discordant_groups_if_labels_lacked_independently_at_label_rate"]
need(man, f"about {round(exp_k)} groups would be expected to have at least one lacking label, against {k} observed")
need(man, f"label-level rate of {pct(lacking, labels)}%")
expect(no_anda == n_total - sum(exc.values()) - len(rows) and no_anda > 0, "Table 1 derived row (no abbreviated application) recomputation")
need(man, "is not stored in the `excluded` block of `results/main.json`")
for n_ref in ("(not peer reviewed), 23 November 2026", "(not peer reviewed), 10 December 2026", "Zenodo preprint (not peer reviewed)"):
    need(man.split("## References")[1], n_ref)
# --- hashes in the supplement
for m in re.finditer(r"\| `([^`]+)` \| ([0-9a-f]{16}) \|", sup):
    expect(hashlib.sha256((ROOT / m.group(1)).read_bytes()).hexdigest()[:16] == m.group(2), f"hash {m.group(1)}")
print(f"{checked} checks, {len(problems)} mismatches")
for p in problems:
    print("  MISMATCH:", p)
sys.exit(1 if problems else 0)
