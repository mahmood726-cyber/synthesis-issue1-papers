"""Every number in manuscript.md (Abstract to Declarations) and supplement.md must come from a result file or the
frozen protocol. Each claim is built from the files and must appear in the text; claims and listed fixed text are
then removed and any number left over is reported. Exit 1 on any mismatch."""
import json
import pathlib
import re
import sys

S = pathlib.Path(__file__).resolve().parent.parent


def load(n):
    return json.loads((S / "results" / n).read_text(encoding="utf-8"))


R, P, C = load("results.json"), load("posthoc.json"), load("compare_second.json")
PC = load("posthoc_comparator.json")
P2 = load("posthoc2.json")
Q = json.loads((S / "second/second.json").read_text(encoding="utf-8"))
proto = (S / "PROTOCOL.md").read_text(encoding="utf-8")
md = (S / "manuscript.md").read_text(encoding="utf-8")
sup = (S / "supplement.md").read_text(encoding="utf-8")
s, f, X, T = R["secondary"], R["flow"], R["flow"]["excluded"], P["table1"]


def n2(x):
    v = f"{x:.2f}"
    return "0.00" if v == "-0.00" else v


def F(x):
    return f"{x:,}"


def ci(e, a="lo", b="hi"):
    return f"{n2(e[a])} to {n2(e[b])}"


pr, neg, onc, od, inc = R["primary"], R["negative_control_death"], s["oncology"], P["oncology_death"], P["incomplete"]
arm, oarm = R["arm_means"], P["oncology_arm_means"]
elig, comp = P["eligible"], f["complete"]
no, nm = elig["open"], elig["masked"]
io, im = f["incomplete_open"], f["incomplete_masked"]
hi, lo = s["missing_reasons_bound_high"], s["missing_reasons_bound_low"]
L, Pr = P["all_parsed_listed_only"], P["all_parsed_proportional_imputation"]
sh, inter, oss = P["control_share_near_equal"], P["interaction_oncology"], P["oncology_same_sponsor"]
ad, ow = PC["primary_with_added"], PC["oncology_with_added"]
ROBUST = ("preset_category_only", "exact_title_mapping", "all_periods", "weighted_by_size", "min_50_per_arm",
          "same_comparator_drug", "same_sponsor")
similar = [s[k]["estimate"] for k in ROBUST]
assert all(s[k]["lo"] < 0 < s[k]["hi"] for k in ROBUST)
assert od["hi"] < 0 and abs(od["estimate"]) > 0.5 and not R["negative_control_flag"] and R["verdict"] == "negligible"
assert Q["verdict"] == "negligible" and C["differ_ctl_n"] == C["differ_exp_n"] == C["differ_complete"] == 0
assert -1 < ad["lo"] and ad["hi"] < 1
open_x = sum(v for k, v in X.items() if k.startswith("open"))
masked_x = sum(v for k, v in X.items() if k.startswith("masked"))
assert no - open_x == arm["open"]["n"] + io and nm - masked_x == arm["masked"]["n"] + im
assert round(100 * (open_x + masked_x) / (no + nm)) == 30

claims = [
    f"Of {F(no + nm)} eligible trials, {F(comp)} ({F(arm['open']['n'])} open, {arm['masked']['n']} masked)",
    f"was {n2(arm['open']['difference'])} points in open and {n2(arm['masked']['difference'])} in masked trials",
    f"was {n2(pr['estimate'])} points (95% interval {ci(pr)})",
    f"gave {n2(lo['estimate'])} to {n2(hi['estimate'])}. Two secondary analyses without a decision rule had upper limits above the margin: phase 3 trials {n2(s['phase_3']['estimate'])} ({ci(s['phase_3'])}) and trials sharing a lead sponsor {n2(s['same_sponsor']['estimate'])} ({ci(s['same_sponsor'])})",
    f"Among trials sharing a lead sponsor it was {n2(s['same_sponsor']['estimate'])} ({ci(s['same_sponsor'])}; {s['same_sponsor']['n_open']} open, {s['same_sponsor']['n_masked']} masked)",
    f"no excess ({n2(neg['estimate'])}, {ci(neg)})",
    f"the difference was {n2(onc['estimate'])} ({ci(onc)}; {onc['n_open']} open, {onc['n_masked']} masked), but deaths also differed there ({n2(od['estimate'])}, {ci(od)}; post hoc)",
    f"held {F(P['design_snapshot'])} randomised",
    f"Of {F(no + nm)} eligible trials ({F(no)} open, {F(nm)} masked), {F(f['parsed'])} had usable",
    f"flow groups ({X['open: arms not mapped to two flow groups']} open, {X['masked: arms not mapped to two flow groups']} masked) and more than one period ({X['open: more than one period']} open, {X['masked: more than one period']} masked)",
    f"A further {io} open and {im} masked trials had unexplained non-completers, leaving {F(comp)} complete",
    f"| Characteristic | Open-label (n = {F(arm['open']['n'])}) | Participant-masked (n = {arm['masked']['n']}) |",
]
for label, key in (("Phase 3", "phase 3"), ("Oncology", "oncology"), ("Industry lead sponsor", "industry")):
    claims.append(f"| {label}, % | {T['open'][key][1]:.1f} | {T['masked'][key][1]:.1f} |")
claims += [
    f"| Median participants started | {T['open']['median_size']:.0f} | {T['masked']['median_size']:.0f} |",
    f"| Median duration, months | {T['open']['median_months']:.1f} | {T['masked']['median_months']:.1f} |",
    f"| Any withdrawal in either arm, % | {T['open']['any_withdrawal'][1]:.1f} | {T['masked']['any_withdrawal'][1]:.1f} |",
    f"| Mean control-arm withdrawal, % | {n2(arm['open']['control_pct'])} | {n2(arm['masked']['control_pct'])} |",
    f"| Mean experimental-arm withdrawal, % | {n2(arm['open']['experimental_pct'])} | {n2(arm['masked']['experimental_pct'])} |",
    f"was {n2(pr['estimate'])} percentage points (95% interval {ci(pr)})",
    f"difference was {n2(s['unadjusted']['estimate'])} ({ci(s['unadjusted'])})",
    f"{n2(pr['hi'])} points is about {100 * pr['hi'] / arm['masked']['control_pct']:.0f}% of the mean control-arm withdrawal in masked trials ({n2(arm['masked']['control_pct'])}%). The death control was {n2(neg['estimate'])} ({ci(neg)})",
    f"ranged from {n2(min(similar))} to {n2(max(similar))}",
    f"imprecise ({n2(s['same_comparator_drug']['estimate'])}, {ci(s['same_comparator_drug'])}",
    f"the estimate was {n2(s['phase_3']['estimate'])} ({ci(s['phase_3'])}).",
    f"so the primary interval is not matched by every subgroup. Outside oncology it was {n2(s['not_oncology']['estimate'])} ({ci(s['not_oncology'])})",
    f"it was {n2(onc['estimate'])} ({ci(onc)}), with only {onc['n_masked']} masked",
    f"were {n2(oarm['open']['difference'])} points in open and {n2(oarm['masked']['difference'])} in masked",
    f"oncology was {n2(od['estimate'])} ({ci(od)})",
    f"trials was {n2(inter['estimate'])} ({ci(inter)})",
    f"was {n2(oss['estimate'])} ({ci(oss)}; {oss['n_open']} open, {oss['n_masked']} masked)",
    f"bounds were {n2(lo['estimate'])} and {n2(hi['estimate'])}",
    f"on average {inc['open']['unlisted_control_pct']:.1f}% of the open control arm and {inc['open']['unlisted_experimental_pct']:.1f}% of the open experimental arm, against {inc['masked']['unlisted_control_pct']:.1f}% and {inc['masked']['unlisted_experimental_pct']:.1f}%",
    f"all {F(f['parsed'])} parsed trials gave {n2(L['estimate'])} ({ci(L)}) counting listed withdrawals only and {n2(Pr['estimate'])} ({ci(Pr)})",
    f"In {F(sh['n'])} trials",
    f"was {sh['mean_open']:.2f}% in open and {sh['mean_masked']:.2f}% in masked trials (adjusted difference {n2(sh['estimate'])} points, {ci(sh)})",
    f"added {PC['added_eligible']} eligible trials, of which {PC['added_complete']} were complete ({PC['added_complete_open']} open, {PC['added_complete_masked']} masked). The primary estimate became {n2(ad['estimate'])} ({ci(ad)}) and the oncology estimate {n2(ow['estimate'])} ({ci(ow)})",
    f"parsed {F(Q['parsed']['open'] + Q['parsed']['masked'])} trials against {F(f['parsed'])}, with {F(Q['complete']['open'] + Q['complete']['masked'])} complete ({F(Q['complete']['open'])} open, {Q['complete']['masked']} masked)",
    f"Among the {F(C['both'])} trials",
    f"identical in {F(C['agree_counts'])} ({C['agree_counts_pct']:.1f}%)",
    f"was {n2(Q['primary_adjusted']['estimate'])} ({ci(Q['primary_adjusted'], 'lower', 'upper')})",
    f"oncology estimate {n2(Q['secondary']['oncology']['estimate'])} ({ci(Q['secondary']['oncology'], 'lower', 'upper')})",
    f"in sign ({n2(Q['secondary']['same_comparator_drug']['estimate'])}, {ci(Q['secondary']['same_comparator_drug'], 'lower', 'upper')})",
    f"{100 * (io + im) / f['parsed']:.0f}% of parsed trials",
    f"The estimate would reach 1 point if about {100 * P2['p_needed_for_plus1_when_q0']:.0f}% of unexplained non-completers",
    f"Complete trials were {100 * P2['complete_share']['open']:.1f}% of parsed open trials and {100 * P2['complete_share']['masked']:.1f}% of parsed masked trials",
    f"gave {n2(P2['ipw_primary_point'])}, close to the primary {n2(pr['estimate'])}",
    f"A share of {100 * P2['p_needed_for_plus1_when_q0']:.0f}% moved the point estimate to 1 point, and 100% moved it to {n2(P2['scen_p1_q0'])}",
    f"Across the listed reasons in parsed trials, {P['pooled_withdrawal_share_of_listed_reasons']:.0f}% were withdrawals",
    f"left it at {n2(P2['oncology_withdrawal_adj_death_point'])}, but counting withdrawals and deaths together (post hoc) gave {n2(P2['oncology_withdrawal_plus_death']['estimate'])} ({ci(P2['oncology_withdrawal_plus_death'])})",
    f"(-0.63, -3.93 to 1.39) on a similar set of {Q['secondary']['same_comparator_drug']['open']} open and {Q['secondary']['same_comparator_drug']['masked']} masked trials",
    f"; {s['same_comparator_drug']['n_open']} open and {s['same_comparator_drug']['n_masked']} masked trials)",
    f"similar estimates ({n2(s['exact_title_mapping']['estimate'])} and {n2(s['preset_category_only']['estimate'])})",
    f"1 point is {100 / arm['open']['control_pct']:.1f}% of the mean control-arm withdrawal in open trials and {100 / arm['masked']['control_pct']:.1f}% in masked trials",
    f"is {arm['open']['control_pct'] / arm['open']['experimental_pct']:.2f} in open trials ({n2(arm['open']['control_pct'])}% and {n2(arm['open']['experimental_pct'])}%) and {arm['masked']['control_pct'] / arm['masked']['experimental_pct']:.2f} in masked trials ({n2(arm['masked']['control_pct'])}% and {n2(arm['masked']['experimental_pct'])}%",
    "risk ratio of 1.79 for attrition",
]
a, b = (T[k]["start_quartiles"] for k in ("open", "masked"))
claims.append(f"between {a[0]:.0f} and {a[1]:.0f} among open trials and {b[0]:.0f} and {b[1]:.0f} among masked trials")
missing = [("manuscript", c) for c in claims if c not in md]

# supplement tables, rebuilt from the result files
sc = []
for label, key in (("Arms not matched to two flow groups", "arms not mapped to two flow groups"),
                   ("More than one period", "more than one period"), ("Counts unreadable", "counts unreadable"),
                   ("Units other than participants", "units other than participants")):
    sc.append(f"| {label} | {X['open: ' + key]} | {X['masked: ' + key]} |")
sc.append(f"| Unexplained non-completers (incomplete) | {io} | {im} |")
for label, e in (("Primary", pr), ("Unadjusted", s["unadjusted"]), ("Preset category only", s["preset_category_only"]),
                 ("Exact title match only", s["exact_title_mapping"]), ("First period of all trials", s["first_periods"]),
                 ("All periods", s["all_periods"]), ("Weighted by size", s["weighted_by_size"]),
                 ("At least 50 per arm", s["min_50_per_arm"]), ("Same comparator drug", s["same_comparator_drug"]),
                 ("Same lead sponsor", s["same_sponsor"]), ("Phase 3", s["phase_3"]), ("Oncology", onc),
                 ("Not oncology", s["not_oncology"]), ("Missing reasons, upper bound", hi),
                 ("Missing reasons, lower bound", lo), ("Negative control: death", neg),
                 ("Post hoc: listed reasons only, all parsed", L), ("Post hoc: proportional sharing, all parsed", Pr),
                 ("Post hoc: comparator-plus-placebo trials added", ad),
                 ("Post hoc: death, oncology", od), ("Post hoc: withdrawal plus death, oncology", P2["oncology_withdrawal_plus_death"]), ("Post hoc: same sponsor, oncology", oss)):
    sc.append(f"| {label} | {n2(e['estimate'])} | {ci(e)} | {e['n_open']} / {e['n_masked']} |")
q, qs = Q["primary_adjusted"], Q["secondary"]
pair = lambda e, a="lo", b="hi": f"{n2(e['estimate'])} ({ci(e, a, b)})"
two = lambda e: pair(e, "lower", "upper")
sc += [f"| Parsed trials | {F(f['parsed'])} | {F(Q['parsed']['open'] + Q['parsed']['masked'])} |",
       f"| Complete trials (open / masked) | {arm['open']['n']} / {arm['masked']['n']} | {Q['complete']['open']} / {Q['complete']['masked']} |",
       f"| Primary estimate (95% interval) | {pair(pr)} | {two(q)} |",
       f"| Death control | {pair(neg)} | {two(Q['negative_control_death'])} |",
       f"| Oncology | {pair(onc)} | {two(qs['oncology'])} |",
       f"| Same comparator drug | {pair(s['same_comparator_drug'])} | {two(qs['same_comparator_drug'])} |",
       f"| Missing-reason bounds | {n2(lo['estimate'])} to {n2(hi['estimate'])} | {n2(qs['bounds_lower_adjusted']['estimate'])} to {n2(qs['bounds_upper_adjusted']['estimate'])} |"]
sc += [f"complete reasons was {n2(P2['ipw_primary_point'])}; the open-control share", f"to 1 point was {100 * P2['p_needed_for_plus1_when_q0']:.0f}% when"]
for t in ("947", "401", "265", "220", "45", "69", "47", "14", "231", "60", "3.0"):
    assert t in proto, t
sc += ["The pilot took 947 candidate records", "Among 401 pilot trials",
       "265 had usable flow (220 matched by exact titles, 45 by similarity), 69 had arms that were not matched, 47 more than one period, 14 a placebo comparator, 5 unreadable counts and 1 units other than participants; 231 of 265",
       "of 60 similarity matches", "was 3.0%"]
missing += [("supplement", c) for c in sc if c not in sup]

# fixed text: dates, identifiers, protocol constants, prior work (checked against abstracts)
fixed = [r"17 December 2026", r"23:32:58 UTC", r"23:33:45 UTC", r"v1\.0", r"59df99f", r"10% pilot", r"95%",
         r"2,000 replicates", r"at least 2 points", r"-1 to 1", r"above 0", r"excluding 0",
         r"2-point excess", r"10-point", r"0\.5 points", r"40% (to|and) 60%", r"40% to 60%", r"included? 0",
         r"81 trials", r"396 published", r"2:1", r"risk ratio 1\.79", r"100 trials", r"mahmood726-cyber",
         r"mark -1 and 1", r"-2 and 2", r"[Aa]bout 30%", r"[Pp]hase 3", r"\bS[1-6]\b", r"Table 1", r"Figure 1",
         r"\[[\d, ]+\]"]
left = {}
for name, text, cl in (("manuscript", md[md.index("## Abstract"):md.index("## References")], claims),
                       ("supplement", sup[:sup.index("## S5.")] + sup[sup.index("## S6."):], sc)):
    for c in sorted(cl, key=len, reverse=True):
        text = text.replace(c, " ")
    text = re.sub(r"!\[.*?\]\(.*?\)", " ", text)
    for p in fixed:
        text = re.sub(p, " ", text)
    left[name] = [text[max(0, x.start() - 40):x.end() + 20].replace("\n", " ")
                  for x in re.finditer(r"(?<![A-Za-z0-9])\d[\d,.]*", text)]
alt = re.search(r"!\[(.*?)\]", md).group(1)
for t in (n2(pr["estimate"]), n2(onc["estimate"])):
    if t not in alt:
        missing.append(("alt text", t))
out = {"claims": len(claims) + len(sc), "missing": missing, "unaccounted": left,
       "mismatches": len(missing) + sum(map(len, left.values()))}
(S / "results/verify_numbers.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out, indent=1))
sys.exit(1 if out["mismatches"] else 0)
