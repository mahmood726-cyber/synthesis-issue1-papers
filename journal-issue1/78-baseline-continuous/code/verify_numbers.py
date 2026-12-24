"""Check that the numbers in manuscript.md (abstract, text, tables) equal values computed from results/*.json.
Usage: python code/verify_numbers.py     (exit 1 on any mismatch; prints a coverage report for the abstract)
Each check formats a result value and requires that exact string to appear in the named manuscript part."""
import json, pathlib, re, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
R = json.load(open(ROOT / "results/results.json")); P = json.load(open(ROOT / "results/posthoc.json"))
X = json.load(open(ROOT / "results/counts_extra.json")); SA = json.load(open(ROOT / "results/second_agreement.json"))
S2 = json.load(open(ROOT / "results/second_results.json"))
T = (ROOT / "manuscript.md").read_text(encoding="utf-8")
ab0 = T.index("## Abstract"); ab1 = T.index("## Background"); AB = T[ab0:ab1]
m, pos, neg, syn = R["main"], R["pos"], R["neg"], R["synthetic_null_main"]
bt = lambda s, k: s["by_threshold"][k]
sub = m["subgroups"]
fails, ok, verified_strings = [], 0, set()


def c(label, value, fmt, part=None):
    global ok
    s = fmt(value) if callable(fmt) else fmt.format(value)
    hay = AB if part == "abstract" else T
    if s in hay:
        ok += 1; verified_strings.add(s)
    else:
        fails.append(f"{label}: expected '{s}' (from results) not found in {'abstract' if part == 'abstract' else 'text'}")


N = lambda v: f"{v:,.0f}"; D2 = lambda v: f"{v:.2f}"; D1 = lambda v: f"{v:.1f}"
# sample
c("measures", m["measures"], N, "abstract"); c("trials", m["trials"], N, "abstract")
c("candidate trials", X["trials_candidate"], N); c("total-row drops", X["n_inconsistent_with_total_mean"], N)
c("total-row checked", X["n_verified_by_total_row"], N); c("measures built main split", X["measures_written"], N)
c("pos measures", pos["body"]["trials"], N); 
# tail
c("gross O", bt(m, "0.0001")["O"], N, "abstract"); c("tail trials", P["tail_trials"], N, "abstract")
c("gross E", bt(m, "0.0001")["E"], D2, "abstract")
d = m["tail"]["delta"] * 1000; c("excess per 1000", d, D1, "abstract")
c("excess lo", m["tail"]["lo"] * 1000, D1, "abstract"); c("excess hi", m["tail"]["hi"] * 1000, D1, "abstract")
c("tail trial share 0.5%", P["tail_trials"] / m["trials"] * 100, lambda v: f"{v:.1f}%", "abstract")
for k, v in P["tail_trials_by_number_of_tail_measures"].items(): c(f"trials with {k} gross", v, N)
for k, v in P["tail_p_below"].items(): c(f"p<{k}", v, N)
for f, v in P["tail_remaining_if_n_overstated_by_fraction"].items(): c(f"n overstated {f}", v, N)
c("n overstated 30% (abstract)", P["tail_remaining_if_n_overstated_by_fraction"]["0.3"], N, "abstract")
# body
b = m["body"]; c("body O", b["O"], N, "abstract"); c("body E", b["E"], lambda v: f"{v:,.1f}", "abstract")
c("body ratio", b["ratio"], D2, "abstract"); c("body lo", b["lo"], D2, "abstract"); c("body hi", b["hi"], D2, "abstract")
# controls
c("pos gross O", bt(pos, "0.0001")["O"], N, "abstract"); c("pos gross E", bt(pos, "0.0001")["E"], D2, "abstract")
c("pos body ratio", pos["body"]["ratio"], D2)
c("neg gross O", bt(neg, "0.0001")["O"], N, "abstract"); c("neg gross E", bt(neg, "0.0001")["E"], D2)
c("neg body ratio", neg["body"]["ratio"], D2); c("neg body lo", neg["body"]["lo"], D2); c("neg body hi", neg["body"]["hi"], D2)
c("syn gross O", bt(syn, "0.0001")["O"], N, "abstract"); c("syn body ratio", syn["body"]["ratio"], D2)
# sponsor, p>=0.95
c("non-industry per 1000", sub["tail_rate_non_industry_lead"]["delta"] * 1000, D1)
c("industry per 1000", sub["tail_rate_industry_lead"]["delta"] * 1000, D1)
c("industry O", bt(m, "0.0001")["O"] and sub["tail_rate_industry_lead"]["O"], N); c("non-industry O", sub["tail_rate_non_industry_lead"]["O"], N)
c("p>=0.95 O", P["p_ge_0.95"]["O"], N); c("p>=0.95 E", P["p_ge_0.95"]["E"], N)
c("rounding-sensitive O", sub["tail_rate_rounding_sensitive"]["O"], N); c("rounding-insens O", sub["tail_rate_rounding_insensitive"]["O"], N)
c("rounding-sensitive per 1000", sub["tail_rate_rounding_sensitive"]["delta"] * 1000, D1)
c("industry body ratio", sub["body_ratio_industry_lead"]["ratio"], D2); c("non-industry body ratio", sub["body_ratio_non_industry_lead"]["ratio"], D2)
c("ratio over synthetic", P["body_ratio_over_synthetic_null_ratio"], D2)
sg = m["signatures"]
c("2+ family O", sg["concordance_2plus_families_p_lt_0.01"]["O"], N); c("2+ family E", sg["concordance_2plus_families_p_lt_0.01"]["E"], D2)
c("isolated", sg["isolated_tail"]["isolated"], N); c("tail in multi-measure trials", sg["isolated_tail"]["tail_measures_in_multi_measure_trials"], N)
c("ratio of ratios", sg["exclusion_body_contrast_differs_vs_equal"]["ratio_of_ratios"], D2)
ks = m["uniformity_descriptive"]["trial_level_ks"]
c("KS lt 0.01 share", ks["share_ks_p_lt_0.01"] * 100, lambda v: f"{v:.1f}%"); c("KS gt 0.95 share", ks["share_ks_p_gt_0.95"] * 100, lambda v: f"{v:.1f}%")
# second program (agreement section must quote what the files say)
sm = S2["strata"]["main"]
c("second main O", sm["tail"]["O"], N); c("second main body ratio", sm["body"]["ratio"], D2)
c("second main measures", sm["tail"]["measures"], N); c("second pos gross O", S2["strata"]["positive_control"]["tail"]["O"], N)
c("second pos measures", S2["strata"]["positive_control"]["tail"]["measures"], N)
# Table 4 (agreement) rows: "O / E" strings for both programs
sp, sn = S2["strata"]["positive_control"], S2["strata"]["negative_control"]
c("T4 first main gross", f"{bt(m,'0.0001')['O']:.0f} / {bt(m,'0.0001')['E']:.2f}", "{}")
c("T4 second main gross", f"{sm['tail']['O']:.0f} / {sm['tail']['E']:.2f}", "{}")
c("T4 first main body", f"{b['O']:.0f} / {b['E']:.1f}", "{}"); c("T4 second main body", f"{sm['body']['O']:.0f} / {sm['body']['E']:.1f}", "{}")
c("T4 second pos gross", f"{sp['tail']['O']:.0f} / {sp['tail']['E']:.2f}", "{}"); c("T4 second pos ratio", sp["body"]["ratio"], D2)
c("T4 second neg ratio", sn["body"]["ratio"], D2); c("T4 second neg measures", sn["tail"]["measures"], N)
c("T4 second syn tail", f"{S2['synthetic_null']['pooled']['tail_O']:.0f} / {S2['synthetic_null']['pooled']['tail_E']:.2f}", "{}")
c("T4 second syn body ratio", S2["synthetic_null"]["pooled"]["body_ratio"], D2)
c("second stage1 kept measures", json.load(open(ROOT / "results/second_stage1.json"))["kept_measures"], N)
c("second stage1 kept trials", json.load(open(ROOT / "results/second_stage1.json"))["kept_trials"], N)
c("T4 second thresholds", " / ".join(str(S2["main_thresholds"][k]["observed"]) for k in ["p<0.000001", "p<0.001", "p<0.01", "p<0.05"]), "{}")
c("T4 first thresholds", " / ".join(f"{m['by_threshold'][k]['O']:.0f}" for k in ["1e-06", "0.001", "0.01", "0.05"]), "{}")
# post hoc 22 Dec: rounding-stratified calibration, cluster-robust sponsor test, second-program diagnosis
H2 = json.load(open(ROOT / "results/posthoc2.json")); DG = json.load(open(ROOT / "results/second_diagnosis.json"))
hs = H2["strata"]
c("sim all expected", hs["all"]["gross_expected_simulated_with_SD_rounding"], D2); c("sim all no SD rounding", hs["all"]["gross_expected_simulated_SD_unrounded"], D2)
c("insens observed", hs["rounding_insensitive (round_ratio <= 0.1)"]["gross_observed"], N)
c("insens sim", hs["rounding_insensitive (round_ratio <= 0.1)"]["gross_expected_simulated_with_SD_rounding"], D2)
c("sens observed", hs["rounding_sensitive (round_ratio > 0.1)"]["gross_observed"], N)
c("sens sim", hs["rounding_sensitive (round_ratio > 0.1)"]["gross_expected_simulated_with_SD_rounding"], D2)
c("sens mc se", hs["rounding_sensitive (round_ratio > 0.1)"]["mc_se_of_simulated_expected"], D2)
c("sens draws reaching observed", H2["simulated_P_count_rounding_sensitive_ge_observed"], lambda v: "none" if v == 0 else "SOME")
c("sens smallSD O", hs["rounding_sensitive AND smaller SD < 30 units"]["gross_observed"], N)
c("sens smallSD sim", hs["rounding_sensitive AND smaller SD < 30 units"]["gross_expected_simulated_with_SD_rounding"], D2)
c("sens smallSD n", hs["rounding_sensitive AND smaller SD < 30 units"]["measures"], N)
c("sens bigSD O", hs["rounding_sensitive AND smaller SD >= 30 units"]["gross_observed"], N)
c("sens bigSD sim", hs["rounding_sensitive AND smaller SD >= 30 units"]["gross_expected_simulated_with_SD_rounding"], D2)
c("sens bigSD n", hs["rounding_sensitive AND smaller SD >= 30 units"]["measures"], N)
ib = H2["industry_vs_non_industry"]; bt_, bs_ = ib["by_trial"], ib["by_lead_sponsor_name"]
c("sponsor diff", bt_["difference_non_industry_minus_industry_per_1000"], D1)
c("sponsor diff lo", bt_["ci95_normal_per_1000"][0], D1); c("sponsor diff hi", bt_["ci95_normal_per_1000"][1], D1)
c("z trial", bt_["z"], D2); c("z sponsor", bs_["z"], D2)
c("p trial", bt_["p_normal"], lambda v: f"{v:.4f}".rstrip("0") if v >= 0.0001 else f"{v:.5f}"); 
c("p sponsor", bs_["p_normal"], lambda v: f"{v:.3f}".lstrip("0") if False else f"{v:.3f}")
c("perm trial", ib["permutation_by_trial"]["p_two_sided"], lambda v: f"{v:.4f}"); c("perm sponsor", ib["permutation_by_lead_sponsor_name"]["p_two_sided"], lambda v: f"{v:.4f}")
c("industry trials", bt_["clusters_industry"], N); c("other trials", bt_["clusters_non_industry"], N)
c("industry sponsors", bs_["clusters_industry"], N); c("other sponsors", bs_["clusters_non_industry"], N)
fo, so = DG["first_only_by_stratum_and_second_program_reason"], DG["second_only_by_stratum_and_first_program_reason"]
c("first only", DG["first_only_measures"], N); c("second only", DG["second_only_measures"], N); c("in both", DG["measures_in_both"], N)
gt = lambda d, k: d[k]["measures"] if k in d else 0
c("title rule main", gt(fo, "main|group-title rule (B: age/years/stage/<,> words)"), N); c("title rule pos", gt(fo, "pos|group-title rule (B: age/years/stage/<,> words)"), N)
c("title rule total", gt(fo, "main|group-title rule (B: age/years/stage/<,> words)") + gt(fo, "pos|group-title rule (B: age/years/stage/<,> words)"), N)
c("clx first-only", gt(fo, "main|cluster/crossover regex") + gt(fo, "pos|cluster/crossover regex"), N)
c("clx second-only", gt(so, "main|A:cluster_text"), N)
c("strat first-only", gt(fo, "main|stratification wording (B windows/text differ)") + gt(fo, "pos|stratification wording (B windows/text differ)"), N)
c("strat second-only", gt(so, "main|A:stratified_on_this_variable") + gt(so, "pos|A:stratified_on_this_variable"), N)
c("total tolerance", gt(fo, "main|total-row mean tolerance"), N)
c("dups", gt(fo, "main|duplicate rule") + gt(so, "main|A:duplicate_measure_in_trial"), N)
c("pos gross title rule", fo["pos|group-title rule (B: age/years/stage/<,> words)"]["gross_p<1e-4"], N)
sr = DG["sensitivity_first_program_rows"]["first_program_minus_trials_failing_second_program_group_title_rule"]
c("sens main measures", sr["main"]["measures"], N); c("sens main O", sr["main"]["gross_O"], N); c("sens main E", sr["main"]["gross_E"], D2)
c("sens main delta", sr["main"]["excess_per_1000"], D1); c("sens main lo", sr["main"]["excess_lo_per_1000"], D1); c("sens main hi", sr["main"]["excess_hi_per_1000"], D1)
c("sens body ratio", sr["main"]["body_ratio"], D2); c("sens pos measures", sr["pos"]["measures"], N); c("sens pos O", sr["pos"]["gross_O"], N)
c("sens pos E", sr["pos"]["gross_E"], D2)
for nm in ("main", "pos", "neg"):  # verdicts unchanged in the rerun
    for k in ("tail", "body"):
        base = R[nm][k + "_verdict"] if nm != "neg" else R["neg"][k + "_verdict"]
        if sr[nm][k + "_verdict"] != base: fails.append(f"sensitivity verdict changed: {nm} {k}")
        else: ok += 1
# post hoc 3: normality / skewness sensitivity
P3 = json.load(open(ROOT / "results/posthoc3.json")); S3 = P3["strata"]
h3 = T[T.index("### Normality and skewness sensitivity"):T.index("### Industry against other sponsors")]
def c3(label, value, fmt):
    global ok
    s_ = fmt(value) if callable(fmt) else fmt.format(value)
    if s_ in h3: ok += 1
    else: fails.append(f"posthoc3 {label}: expected '{s_}' not found in the skewness section")
c3("all measures", S3["all"]["measures"], N); c3("obs all", S3["all"]["gross_observed_pooled_t"], N)
c3("CV<0.5 measures", S3["CV < 0.5"]["measures"], N); c3("CV<0.5 obs", S3["CV < 0.5"]["gross_observed_pooled_t"], N)
c3("CV<0.5 frozen E", S3["CV < 0.5"]["gross_expected_frozen_normal"], D2)
c3("CV mid measures", S3["CV 0.5 to < 1"]["measures"], N); c3("CV mid obs", S3["CV 0.5 to < 1"]["gross_observed_pooled_t"], N)
c3("CV mid E", S3["CV 0.5 to < 1"]["gross_expected_frozen_normal"], D2)
c3("CV>=1 measures", S3["CV >= 1"]["measures"], N); c3("CV>=1 obs", S3["CV >= 1"]["gross_observed_pooled_t"], N)
c3("welch gross", S3["all"]["gross_observed_welch"], N); c3("welch and pooled", P3["welch_vs_pooled_both_gross"], N)
c3("gamma E all", S3["all"]["gross_expected_gamma_null_simulated"], D2); c3("gamma mc", S3["all"]["mc_se_gamma"], D2)
c3("gamma E CV<0.5", S3["CV < 0.5"]["gross_expected_gamma_null_simulated"], D2); c3("reps", P3["reps"], N)
c3("ncap", P3["n_cap_raw_simulation"], N)
# Table 2 rows
t2 = T[T.index("**Table 2."):T.index("**Figure 1.")]
rows = re.findall(r"^\| (Main \(randomised\)|Positive control|Negative control|Synthetic null) \|(.*)$", t2, re.M)
if len(rows) != 4: fails.append(f"Table 2: found {len(rows)} stratum rows, expected 4")
for name, rest in rows:
    cells = [x.strip() for x in rest.split("|")]
    s = {"Main (randomised)": m, "Positive control": pos, "Negative control": neg, "Synthetic null": syn}[name]
    exp = [f"{bt(s, '0.0001')['O']:.0f}", D2(bt(s, "0.0001")["E"]), f"{s['body']['O']:.0f}", f"{s['body']['E']:.1f}"]
    got = [cells[0], cells[1], cells[4], cells[5]]
    if got != exp: fails.append(f"Table 2 {name}: {got} vs {exp}")
    else: ok += 1
# 22 Dec referee items: rounding-insensitive half, gross overlap of the two programs, positive-control counts, abstract length
GO = json.load(open(ROOT / "results/gross_overlap.json"))
ri, rs = sub["tail_rate_rounding_insensitive"], sub["tail_rate_rounding_sensitive"]
c("insens delta", ri["delta"] * 1000, D1, "abstract"); c("insens lo", ri["lo"] * 1000, D1, "abstract"); c("insens hi", ri["hi"] * 1000, D1, "abstract")
c("sens delta", rs["delta"] * 1000, D1, "abstract"); c("sens lo", rs["lo"] * 1000, D1, "abstract"); c("sens hi", rs["hi"] * 1000, D1, "abstract")
if not (ri["lo"] * 1000 < 1.0 < ri["hi"] * 1000): fails.append("insensitive interval no longer includes margin 1")
c("overlap second gross", GO["second_gross"], N, "abstract"); c("overlap shared gross", GO["shared_gross"], N, "abstract")
if GO["first_gross"] != bt(m, "0.0001")["O"]: fails.append("gross_overlap first_gross != results main gross")
c("overlap shared measures", GO["shared_measures"], N); c("overlap first only", GO["first_measures"] - GO["shared_measures"], N)
c("overlap second only", GO["second_measures"] - GO["shared_measures"], N)
c("pos frozen n", pos["tail"]["tables"], N)
c("pos frozen gross", bt(pos, "0.0001")["O"], N, "abstract"); c("pos second gross", S2["strata"]["positive_control"]["tail"]["O"], N, "abstract")
c("pos second n", S2["strata"]["positive_control"]["tail"]["measures"], N)
c("pos rerun gross", sr["pos"]["gross_O"], N); c("pos rerun measures", sr["pos"]["measures"], N)
nwords = len(AB[:AB.index("**Keywords")].replace("## Abstract", "").split())
if nwords > 350: fails.append(f"abstract has {nwords} words by whitespace split (limit 350)")
print("abstract words (whitespace split):", nwords)
# coverage of abstract numbers
body = re.sub(r"\*\*[A-Za-z ]+\.\*\*", "", AB)
tokens = set(re.findall(r"\d[\d,]*\.?\d*%?", body))
uncovered = sorted(t for t in tokens if t.rstrip(".,") not in {v.rstrip('%') for v in verified_strings} | {v for v in verified_strings})
print(f"{ok} checks passed, {len(fails)} failed")
for f in fails: print("MISMATCH:", f)
print("Abstract numeric tokens not covered by a check (design constants/dates, review by hand):", uncovered)
sys.exit(1 if fails else 0)
