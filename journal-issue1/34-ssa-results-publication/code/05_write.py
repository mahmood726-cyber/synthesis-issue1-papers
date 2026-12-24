"""Render templates/*.md from results/results.json, draw the figures and build the docx files."""
import json, pathlib, re
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
import docx
from docx.shared import Inches, Pt
ROOT = pathlib.Path(__file__).resolve().parent.parent
TEMPLATES = ["manuscript.md", "supplement.md"]
# Kaplan-Meier "number at risk": no submission by that month AND still followed then; not every trial without a submission
AT_RISK_HEADING = "Number still at risk"
GROUPS = ["Industry", "US federal", "Other government", "Academic and other", "All"]
OUTS = [("P", "Submitted within 36 months (primary)"), ("S1", "Submitted within 12 months"), ("S3", "Linked article within 36 months*"), ("S4", "Neither at 36 months*")]
# Numbers typed by hand in the templates: protocol constants, design values and literature values only.
LITERALS = set("""9 19 34 52 16 31 1 2 3 4 5 7 8 10 12 16.5 17 18 20 6 11 14 15 21 22 27835 45620 45.3 59.3 68.1 11.0 24 25 30 36 40 48 49 50 60 95 100 165 200 231 605 891 1469 2008 2010 2015 2016 2017 2020 2021 2022 2025 2026
34.2 41073 62.7 65.5 71.8 72 104 243 544 3026 10000 20261216 20261217 0.10 0.40 0.5 18.2 8.1 17.2 21.2 64.5 81.6 13.4 40.9 1,000 000""".split())

def f1(x): return f"{x:.1f}"
def pc(c): return f"{c['pct']:.1f}% ({c['lo']:.1f} to {c['hi']:.1f})"
def nx(c): return f"{c['x']}/{c['n']}"
def rd(c, key="std_rd"):
    if c.get(key) is None: return "not estimable"
    ci = f" ({c['lo']:.1f} to {c['hi']:.1f})" if key == "std_rd" and "lo" in c else ""
    return f"{c[key]:.1f}{ci}"
def md(header, rows):
    return "\n".join(["| " + " | ".join(header) + " |", "|" + "---|" * len(header)] + ["| " + " | ".join(str(v) for v in r) + " |" for r in rows])

def context(R):
    C, O, ch = {}, R["outcomes"], R["characteristics"]
    def key(g): return {"Industry": "ind", "US federal": "fed", "Other government": "gov", "Academic and other": "aca", "All": "all"}[g]
    for g in GROUPS:
        k = key(g); C[f"n_{k}"] = str(O[g]["n"]); C[f"us_{k}"] = f1(ch[g]["us"]["pct"])
        for o, _ in OUTS:
            c = O[g][o]; C[f"{o}_{k}"] = pc(c); C[f"{o}_{k}_x"] = str(c["x"]); C[f"{o}_{k}_pct"] = f1(c["pct"])
    P = R["primary"]
    C.update(std_rd=f1(P["std_rd"]), std_lo=f1(P["lo"]), std_hi=f1(P["hi"]), crude_rd=f1(P["crude_rd"]), sponsors_primary=str(P["sponsors"]))
    for lab, k in (("US site", "us"), ("no US site", "nous")):
        s = P["strata"][lab]; C[f"rd_{k}"] = f1(s["rd"]); C[f"ind_{k}"] = f"{nx(s['industry'])}, {f1(s['industry']['pct'])}%"; C[f"aca_{k}"] = f"{nx(s['academic'])}, {f1(s['academic']['pct'])}%"
    for o in ("S1", "S3", "S4"):
        c = R["secondary_contrasts"][o]; C[f"rd_{o}"] = rd(c); C[f"crude_{o}"] = f1(c["crude_rd"])
    for k, v in R["flow"].items(): C[f"flow_{k}"] = str(v)
    C["eligible"] = str(R["eligible"]); C["snapshot"] = R["snapshot"]["dataTimestamp"]; C["api"] = R["snapshot"]["apiVersion"]; C["fetched"] = R["fetched_utc"][:10]
    for k, v in R["linkage"].items(): C[f"link_{k}"] = str(v)
    for k in ("ever_posted", "posted_after_36", "unposted_annotation"): C[k] = str(R[k])
    C["ever_posted_pct"] = f1(100 * R["ever_posted"] / R["eligible"])
    C["reg_n"] = str(R["regression"]["n"]); C["reg_events"] = str(R["regression"]["events"]); C["reg_sponsors"] = str(R["regression"]["sponsors"])
    for name, term in (("rr_ind", "Sponsor: Industry"), ("rr_fed", "Sponsor: US federal"), ("rr_gov", "Sponsor: Other government"), ("rr_us", "US site")):
        t = R["regression"]["terms"][term]; C[name] = f"{t['rr']:.2f} (95% CI {t['lo']:.2f} to {t['hi']:.2f})"
    for g in GROUPS[:-1]:
        k = key(g); m = R["km"][g]
        for t in ("12", "36", "60"): C[f"km{t}_{k}"] = f1(m["at"][t]["pct"])
        C[f"kmmed_{k}"] = "not reached" if m["median_months"] is None else f1(m["median_months"]) + " months"
    C["km_negative"] = str(sum(m["negative_times_set_to_zero"] for m in R["km"].values()))
    for name, sub in (("pre", "Completion before 2017-01-18"), ("post", "Completion from 2017-01-18")):
        s = R["subgroups"][sub]; C[f"{name}_rd"] = rd(s["contrast"])
        for g in ("Industry", "Academic and other", "All"): C[f"{name}_{key(g)}"] = f1(s["outcomes"][g]["P"]["pct"])
    C["outside_ind"] = f1(ch["Industry"]["outside"]["pct"])
    sd = R["sensitivity"]["Sudan added"]
    C["sudan_n"] = str(R["flow"]["retrieved_sudan_only"]); C["sudan_rd"] = rd(sd["contrast"])
    C["fda_rd"] = rd(R["subgroups"]["FDA-regulated: yes"]["contrast"])
    for name, sub in (("only", "Sites only in sub-Saharan Africa"), ("also", "Sites also elsewhere")):
        s = R["subgroups"][sub]; C[f"{name}_rd"] = rd(s["contrast"]); C[f"{name}_n"] = str(s["outcomes"]["All"]["n"])
        for g in ("Industry", "Academic and other", "All"): C[f"{name}_{key(g)}"] = f1(s["outcomes"][g]["P"]["pct"])
    rds = [v["contrast"]["std_rd"] for v in R["sensitivity"].values()]
    C["sens_min"], C["sens_max"] = f1(min(rds)), f1(max(rds))
    C["sens_table"] = md(["Analysis", "Trials", "Primary outcome, all trials (%)", "Standardised difference, points (95% CI)"],
        [["Main analysis", O["All"]["n"], f1(O["All"]["P"]["pct"]), rd(P)]] + [[k.replace("Unposted submissions counted as posted", "Unposted submissions also counted"), v["outcomes"]["All"]["n"], f1(v["outcomes"]["All"]["P"]["pct"]), rd(v["contrast"])] for k, v in R["sensitivity"].items()])
    C["sens_unposted_changed"] = str(R["sensitivity"]["Unposted submissions counted as posted"]["trials_changed"])
    def row(label, f): return [label] + [f(ch[g]) for g in GROUPS]
    def cnt(k): return lambda c: f"{c[k]['x']} ({c[k]['pct']:.1f})"
    C["table1"] = md(["Characteristic"] + [g if g != "All" else "All trials" for g in GROUPS], [row("Trials, n", lambda c: c["n"]), row("Lead sponsors, n", lambda c: c["sponsors"]),
        row("Any US site, n (%)", cnt("us")), row("Any site outside sub-Saharan Africa, n (%)", cnt("outside")), row("More than one sub-Saharan country, n (%)", cnt("multi_ssa")),
        row("Randomised, n (%)", cnt("rand")), row("Terminated, n (%)", cnt("terminated")), row("Completion from 2017-01-18, n (%)", cnt("after_rule")),
        row("Median completion year", lambda c: f"{c['year_median']:.0f}"), row("Enrolment, median (quartiles)", lambda c: f"{c['enrol_median']:.0f} ({c['enrol_q1']:.0f} to {c['enrol_q3']:.0f})"),
        row("FDA-regulated: yes, n (%)", cnt("fda_yes")), row("FDA-regulated: no, n (%)", cnt("fda_no")), row("FDA-regulated: not recorded, n (%)", cnt("fda_nr"))])
    pub = R["correction"]["status"] != "pending"
    C["_pub"] = pub
    outs = OUTS if pub else OUTS[:2]  # publication measures are not reported until the human linkage check is done
    B = R["clustered"]
    bi = lambda v: f"{v['lo']:.1f} to {v['hi']:.1f}"
    # US federal: 10 sponsors, two of them holding most trials, so no interval is offered for that group
    cell = lambda g, o: f"{O[g][o]['x']}; {f1(O[g][o]['pct'])}%" if g == "US federal" else f"{O[g][o]['x']}; {pc(O[g][o])}"
    rows2 = [["Trials, n"] + [O[g]["n"] for g in GROUPS], ["Lead sponsors, n"] + [ch[g]["sponsors"] for g in GROUPS]]
    for o, lab in outs:
        rows2.append([lab] + [cell(g, o) for g in GROUPS])
        if o in ("P", "S1"):
            rows2.append(["The same, sponsor-bootstrap 95% CI (post hoc)"] + ["not informative" if g == "US federal" else "not estimable (no events)" if not O[g][o]["x"] else bi(B[g][o]) for g in GROUPS])
    C["table2"] = md(["Outcome, % (95% CI)"] + [g if g != "All" else "All trials" for g in GROUPS], rows2)
    for g in GROUPS:
        C[f"P_{key(g)}_boot"] = bi(B[g]["P"])
    F = R["us_federal"]
    C.update(fed_sponsors=str(F["sponsors"]), fed_top_two=str(sum(v["trials"] for v in F["top_two"])), fed_trials=str(F["trials"]),
             fed_split=" and ".join(f"{v['posted']} of {v['trials']}" for v in F["top_two"]))
    C["table4"] = md(["Subgroup", "Industry, submitted/trials (%)", "Academic and other, submitted/trials (%)", "Difference, points (95% CI)"],
        [[k, f"{nx(v['outcomes']['Industry']['P'])} ({f1(v['outcomes']['Industry']['P']['pct'])})" if v['outcomes']['Industry']['P'] else "0/0",
          f"{nx(v['outcomes']['Academic and other']['P'])} ({f1(v['outcomes']['Academic and other']['P']['pct'])})" if v['outcomes']['Academic and other']['P'] else "0/0", rd(v["contrast"])] for k, v in R["subgroups"].items()])
    C["sub_all_table"] = md(["Subgroup", "Trials"] + [lab for _, lab in outs], [[k, v["outcomes"]["All"]["n"]] + [f1(v["outcomes"]["All"][o]["pct"]) if v["outcomes"]["All"][o] else "" for o, _ in outs] for k, v in R["subgroups"].items()])
    AF = R["africa_only"]
    for name, reg in (("reg_table", R["regression"]), ("reg_table_outside", R["regression_outside"]), ("reg_table_africa", AF["regression"])):
        C[name] = md(["Term", "Trials with term", "Submitted", "Risk ratio (95% CI)"],
            [[k, "" if "(per " in k else v["n"], "" if "(per " in k else v["events"],
              f"{v['rr']:.2f} (interval not informative)" if k == "Sponsor: US federal" else f"{v['rr']:.2f} ({v['lo']:.2f} to {v['hi']:.2f})"] for k, v in reg["terms"].items()])
    for name, reg in (("rr_ind_outside", R["regression_outside"]), ("rr_ind_africa", AF["regression"])):
        t = reg["terms"]["Sponsor: Industry"]; C[name] = f"{t['rr']:.2f} (95% CI {t['lo']:.2f} to {t['hi']:.2f})"
    C.update(af_reg_n=str(AF["regression"]["n"]), af_reg_events=str(AF["regression"]["events"]), af_reg_sponsors=str(AF["regression"]["sponsors"]))
    C["phase_table"] = md(["Phase"] + GROUPS, [[p] + [f"{ch[g]['phase'][p]['x']} ({ch[g]['phase'][p]['pct']:.1f})" for g in GROUPS] for p in ch["All"]["phase"]])
    def km_cell(g, m, t):
        v = m["at"][t]
        if v["pct"] == 0: return "no events"
        if g == "US federal": return f1(v["pct"])
        b = R["clustered"][g]["km"][t]
        return f"{f1(v['pct'])} ({f1(v['lo'])} to {f1(v['hi'])}); {f1(b['lo'])} to {f1(b['hi'])}"
    C["km_table"] = md(["Sponsor group", "Trials", "Submissions", "12 months, % (95% CI); sponsor-bootstrap CI", "36 months", "60 months", "Median"],
        [[g, m["n"], m["events"]] + [km_cell(g, m, t) for t in ("12", "36", "60")] + [C[f"kmmed_{key(g)}"]] for g, m in R["km"].items()])
    ph = R["posthoc"]; a5 = ph["all_five_out"]
    C.update(top5_trials=str(ph["trials_of_top_five"]), top5_rd=rd(a5["contrast"]), top5_n=str(a5["trials"]), top5_one_min=f1(ph["one_at_a_time_min"]),
             top5_one_max=f1(ph["one_at_a_time_max"]), top5_ind=f1(a5["outcomes"]["Industry"]["P"]["pct"]))
    C["sens_table"] += f"\n| Post hoc: five largest industry sponsors left out | {a5['trials']} | {f1(a5['outcomes']['All']['P']['pct'])} | {rd(a5['contrast'])} |"
    C["only_rd_point"] = f1(R["subgroups"]["Sites only in sub-Saharan Africa"]["contrast"]["std_rd"])
    C["rr_ind_point"] = f"{R['regression']['terms']['Sponsor: Industry']['rr']:.2f}"
    C["crude_ratio"] = f1(R["crude_ratio"])
    for g in GROUPS: C[f"na_{key(g)}"] = f1(ch[g]["phase"]["NA"]["pct"])
    cm = R["case_mix"]
    PD = R["by_posting_date"]
    C.update(pd_P_all=f1(PD["All"]["P"]["pct"]), pd_S1_all=f1(PD["All"]["S1"]["pct"]))
    for g in ("Industry", "Academic and other"):
        C[f"pd_P_{key(g)}"], C[f"pd_S1_{key(g)}"] = f1(PD[g]["P"]["pct"]), f1(PD[g]["S1"]["pct"])
    C["posting_table"] = md(["Outcome"] + [g if g != "All" else "All trials" for g in GROUPS],
        [[lab] + [f"{PD[g][o]['x']}; {f1(PD[g][o]['pct'])}%" if g == "US federal" else f"{PD[g][o]['x']}; {pc(PD[g][o])}" for g in GROUPS] for o, lab in (("P", "Publicly posted within 36 months"), ("S1", "Publicly posted within 12 months"))])
    for k, v in cm.items():
        C[f"{k}_rd"], C[f"{k}_lo"], C[f"{k}_hi"] = f1(v["rd"]), f1(v["lo"]), f1(v["hi"])
    whole = [v["rd"] for k, v in cm.items() if k not in ("in_na", "no_na")]  # adjustments of the whole cohort
    C["cm_min"], C["cm_max"] = f1(min(whole)), f1(max(whole))
    for g in ("Industry", "Academic and other"):
        k = key(g); C[f"year_{k}"] = f"{ch[g]['year_median']:.0f}"; C[f"sw_{k}"] = f1(R["sponsor_weighted"][g]["pct"])
        for kind, v in AF["by_phase"][g].items(): C[f"af_{k}_{kind}"] = f"{v['x']} of {v['n']} ({f1(v['pct'])}%)"
    adj = AF["adjusted"]
    for k, v in adj.items(): C[f"af_{k}"] = f"{f1(v['rd'])} (95% CI {f1(v['lo'])} to {f1(v['hi'])})"
    assert abs(adj["crude"]["rd"] - R["subgroups"]["Sites only in sub-Saharan Africa"]["contrast"]["std_rd"]) < 1e-9 and AF["us_site"] == 0
    W, E = R["weighting"], R["africa_extra"]
    iv = lambda v: f"{f1(v['rd'])} (95% CI {f1(v['lo'])} to {f1(v['hi'])})"
    drug, nap, byp = E["within"]["drug"], E["within"]["na"], E["within"]["drug_by_phase"]
    assert drug["lo"] > 0 and drug["lo"] < 3 and nap["lo"] < 0 < nap["hi"] and byp["lo"] < 0 < byp["hi"], "the text describes these three intervals"
    C["af_drug_big_out"] = iv(E["drug_largest_left_out"])
    C.update(af_drug=iv(drug), af_nap=iv(nap), af_drug_phase=iv(byp), af_nap_ind=str(nap["industry_trials"]))
    for name, v in (("af_drug", drug), ("af_nap", nap), ("af_drug_phase", byp)):
        C[f"{name}_pt"], C[f"{name}_ci"] = f1(v["rd"]), f"{f1(v['lo'])} to {f1(v['hi'])}"
    w3 = lambda k: (cm[k] if k in cm else adj[k[7:]], W[k]["industry"], W[k]["academic"])
    p, i, a = w3("africa_phase")
    C["af_phase_w"] = f"{iv(p)} with the pooled mix, {iv(i)} with the industry mix and {iv(a)} with the academic and other mix"
    C["af_pooled_aca"] = f"{100 * adj['crude']['academic_trials'] / (adj['crude']['academic_trials'] + adj['crude']['industry_trials']):.0f}"
    C.update(big_trials=str(E["largest"]["trials"]), big_posted=str(E["largest"]["posted"]), big_out=iv(E["largest"]["left_out"]),
             five_trials=str(E["five_left_out"]["trials_of_five"]), five_out=iv(E["five_left_out"]),
             af_ind_posted=str(R["subgroups"]["Sites only in sub-Saharan Africa"]["outcomes"]["Industry"]["P"]["x"]),
             af_sw_ind=f1(E["sponsor_weighted"]["Industry"]["pct"]), af_sw_aca=f1(E["sponsor_weighted"]["Academic and other"]["pct"]))
    C["af_n_ind"], C["af_n_aca"] = str(adj["crude"]["industry_trials"]), str(adj["crude"]["academic_trials"])
    C["cm_min_int"], C["cm_max_int"] = f"{min(whole):.0f}", f"{max(whole):.0f}"
    cell = lambda v: f"{f1(v['rd'])} ({f1(v['lo'])} to {f1(v['hi'])})"
    W, X = R["weighting"], R["africa_extra"]["within"]
    rows3 = [[v["label"], v["industry_trials"], v["academic_trials"], cell(v), cell(W[k]["industry"]), cell(W[k]["academic"])] for k, v in cm.items()]
    keys3 = list(cm)
    only_label = "Sites only in sub-Saharan Africa: "
    for k, v in AF["adjusted"].items():
        rows3.append([only_label + v["label"], v["industry_trials"], v["academic_trials"], cell(v)] + (["-", "-"] if k == "crude" else [cell(W["africa_" + k][to]) for to in ("industry", "academic")]))
        keys3.append("africa_" + k)
    for k, label in (("drug", "only trials with a drug-development phase, not adjusted"), ("na", "only trials with phase not applicable, not adjusted"),
                     ("drug_by_phase", "only trials with a drug-development phase, standardised for phase level")):
        v = X[k]
        rows3.append([only_label + label, v["industry_trials"], v["academic_trials"], cell(v)] + ([cell(W["africa_drug_by_phase"][to]) for to in ("industry", "academic")] if k == "drug_by_phase" else ["-", "-"]))
        keys3.append("africa_within_" + k)
    head3 = ["Standardised for, or restricted to", "Industry trials", "Academic and other trials", "Pooled mix", "Industry mix", "Academic and other mix"]
    # main text keeps the primary row, the US-site + outside-region + phase row, and the region-only block; the full table goes to supplement S9a
    MAIN3 = ("us", "us_out_phase", "africa_crude", "africa_phase", "africa_within_drug", "africa_within_na", "africa_within_drug_by_phase")
    assert all(k in keys3 for k in MAIN3), "Table 3 main-text keys must exist"
    C["case_table"] = md(head3, [r for k, r in zip(keys3, rows3) if k in MAIN3])
    C["case_table_full"] = md(head3, rows3)
    C["t3_rows"] = str(len(rows3)); C["t3_main_rows"] = str(len(MAIN3))
    C["t3_intervals"] = str(sum(str(c).count(" to ") for r in rows3 for c in r[3:]))
    adjusted = [k for k in cm if k not in ("us", "in_na", "no_na")]
    for to, name in (("industry", "wi"), ("academic", "wa")):
        vals = [W[k][to]["rd"] for k in adjusted]
        C[f"{name}_min"], C[f"{name}_max"] = f1(min(vals)), f1(max(vals))
    C["wa_null"] = f"{sum(W[k]['academic']['lo'] < 0 < W[k]['academic']['hi'] for k in adjusted)} of these {len(adjusted)}"
    every = [v["rd"] for k, v in cm.items() if k not in ("in_na", "no_na")] + [W[k][to]["rd"] for k in ["us"] + adjusted for to in ("industry", "academic")]
    C["all_min"], C["all_max"] = f"{min(every):.0f}", f"{max(every):.0f}"
    C["us_w_ind"], C["us_w_aca"] = f1(W["us"]["industry"]["rd"]), f1(W["us"]["academic"]["rd"])
    C["yp_ind"] = str(cm["us_out_phase_year"]["industry_trials"])
    E = R["excluded_status"]; C["x_snapshot"] = E["snapshot"]["dataTimestamp"]; C["x_fetched"] = E["fetched_utc"][:10]
    C["x_total"] = str(E["eligible_otherwise"])
    for name, status in (("unk", "UNKNOWN"), ("anr", "ACTIVE_NOT_RECRUITING"), ("susp", "SUSPENDED")):
        v = E["by_status"][status]
        C[f"x_{name}"] = str(v["All"]["n"]); C[f"x_{name}_posted"] = str(v["All"]["posted36"])
        C[f"x_{name}_ind"], C[f"x_{name}_aca"] = str(v["Industry"]["n"]), str(v["Academic and other"]["n"])
        parts = [(g, v[g]["n"]) for g in ("Academic and other", "Other government", "Industry", "US federal") if v[g]["n"]]
        assert sum(n for _, n in parts) == v["All"]["n"]
        C[f"x_{name}_groups"] = ", ".join(f"{n} {g if g == 'US federal' else g.lower()}" for g, n in parts)
    assert E["eligible_otherwise"] == sum(v["All"]["n"] for v in E["by_status"].values())
    for name, k in (("xa", "unknown_active_actual"), ("xb", "unknown_active_any")):
        v = E[k]; C[f"{name}_added"] = str(v["added"]); C[f"{name}_rd"] = rd(v["contrast"])
        for g in ("Industry", "Academic and other", "All"): C[f"{name}_{key(g)}"] = f1(v["outcomes"][g]["pct"])
    xa = f1(E["unknown_active_actual"]["outcomes"]["All"]["pct"])
    C["xa_overall"] = f"left the overall proportion unchanged at {xa}%" if xa == f1(O["All"]["P"]["pct"]) else f"changed the overall proportion to {xa}%"
    X = R["interaction"]; a, b = X["all"], X["largest_left_out"]
    big = R["africa_extra"]["drug_largest_left_out"]
    assert abs(a["drug"] - R["africa_extra"]["within"]["drug"]["rd"]) < 1e-9 and abs(a["na"] - R["africa_extra"]["within"]["na"]["rd"]) < 1e-9
    assert abs(b["drug"] - big["rd"]) < 1e-9
    assert a["lo"] > 0 and b["lo"] < 0 < b["hi"] and big["lo"] < 0 < big["hi"], "the text describes these intervals"
    for name, v in (("ix", a), ("ix_out", b), ("af_big", big)):
        C[f"{name}_pt"], C[f"{name}_ci"] = f1(v["rd"]), f"{f1(v['lo'])} to {f1(v['hi'])}"
    pre = R["subgroups"]["Sites only in sub-Saharan Africa"]["contrast"]
    C["only_rd_ci"] = f"{f1(pre['lo'])} to {f1(pre['hi'])}"
    C["excluded_table"] = md(["Status"] + GROUPS,
        [[k.replace("_", " ").capitalize()] + [f"{v[g]['n']} ({v[g]['posted36']})" for g in GROUPS] for k, v in E["by_status"].items()])
    C["excluded_variants"] = md(["Added to the cohort", "Trials", "Industry (%)", "Academic and other (%)", "All (%)", "Standardised difference, points (95% CI)"],
        [[lab, E[k]["trials"]] + [f1(E[k]["outcomes"][g]["pct"]) for g in ("Industry", "Academic and other", "All")] + [rd(E[k]["contrast"])]
         for lab, k in (("Unknown or active, date actual", "unknown_active_actual"), ("Unknown or active, any date", "unknown_active_any"), ("All other statuses, any date", "all_any"))])
    Q = R["completeness"]
    C.update(fu_median=f"{Q['follow_up_months_median']:.0f}", fu_min=f"{Q['follow_up_months_min']:.0f}", miss_enrol=str(Q["enrolment_missing"]),
             miss_fda=str(Q["fda_not_recorded"]), month_only=str(Q["completion_month_only"]))
    L = R["sponsor_country"]
    C["_country"] = L["status"] == "done"
    if C["_country"]:
        G = L["groups"]; cats = [("loc_ssa", "sub-Saharan Africa"), ("loc_out", "outside sub-Saharan Africa"), ("loc_unc", "unclear")]
        for k, c in cats:
            v = G[c]; C[f"{k}_trials"], C[f"{k}_sponsors"] = str(v["trials"]), str(v["sponsors"])
            C[f"{k}_pct"] = f1(v["P"]["pct"]) if v["trials"] else "0"
        C["loc_changed"], C["loc_rows"] = str(L["changed_from_draft"]), str(L["rows"])
        C["loc_table"] = md(["Location of lead sponsor", "Sponsors", "Trials", "Submitted within 36 months, n; % (95% CI)", "Sponsor-bootstrap 95% CI", "Submitted within 12 months, %"],
            [[c.capitalize() if c == "unclear" else c, G[c]["sponsors"], G[c]["trials"]] + ([f"{G[c]['P']['x']}; {pc(G[c]['P'])}", bi(G[c]["P_boot"]), f1(G[c]["S1"]["pct"])] if G[c]["trials"] else ["", "", ""]) for _, c in cats])
    corr = R["correction"]
    if pub:
        a = corr["scenarios"]["unsure as not found"]; g = a["groups"]
        span = lambda v: f"{f1(v['pct'])}% (95% interval {f1(v['lo'])} to {f1(v['hi'])})"
        C["corr_abstract"] = f"After a human check of a sample of the record linkage, the corrected share with neither submitted results nor an article was {span(g['All'])}."
        C["corr_status"] = f"In the human check, false links were {nx(a['false_link'])}; missed articles {nx(a['missed']['Industry'])} (industry) and {nx(a['missed']['Non-industry'])} (non-industry)."
        head = ["Group", "Neither, corrected % (95% interval)", "If no article was missed (upper)", "If no link was false (lower)"]
        C["corr_table"] = "\n\n".join(f"Scenario: {s}.\n\n" + md(head, [[k, f"{f1(v['pct'])} ({f1(v['lo'])} to {f1(v['hi'])})", f1(v["no_missed_articles"]), f1(v["no_false_links"])]
            for k, v in x["groups"].items()]) for s, x in corr["scenarios"].items())
        C["corr_main"] = "**Table 5. Neither submitted results nor an article at 36 months, corrected for linkage error (unsure counted as not found).**\n\n" + md(head,
            [[k, f"{f1(v['pct'])} ({f1(v['lo'])} to {f1(v['hi'])})", f1(v["no_missed_articles"]), f1(v["no_false_links"])] for k, v in g.items()])
    refs = json.loads((ROOT / "references_resolved.json").read_text(encoding="utf-8"))
    return C, refs

def reference_list(body, refs):
    """[@pmid-or-doi] markers become numbers in order of first citation."""
    by = {(r["pmid"] or r["doi"]): r for r in refs}
    order = []
    def num(m):
        ids = [i.strip().lstrip("@") for i in m.group(1).split(";")]
        for i in ids:
            assert i in by, i
            if i not in order: order.append(i)
        return "[" + ",".join(str(order.index(i) + 1) for i in ids) + "]"
    body = re.sub(r"\[(@[^\]]+)\]", num, body)
    lines = []
    for n, i in enumerate(order, 1):
        r = by[i]; au = ", ".join(r["authors"][:6]) + (", et al" if len(r["authors"]) > 6 else "")
        vol = (r["volume"] or "") + (f"({r['issue']})" if r["issue"] else "") + (f":{r['pages']}" if r["pages"] else "")
        lines.append(f"{n}. {au}. {r['title'].rstrip('.')}. {r['journal']}. {r['year']};{vol}." + (f" PMID {r['pmid']}." if r["pmid"] else "") + (f" doi:{r['doi']}" if r["doi"] else ""))
    return body, "\n".join(lines)

def render(R):
    C, refs = context(R)
    out = {}
    for name in TEMPLATES:
        body = (ROOT / "templates" / name).read_text(encoding="utf-8")
        for tag, keep in (("pub", C["_pub"]), ("nopub", not C["_pub"]), ("country", C["_country"]), ("nocountry", not C["_country"])):
            body = re.sub(r"\{\{#%s\}\}(.*?)\{\{/%s\}\}" % (tag, tag), lambda m: m.group(1) if keep else "", body, flags=re.S)
        body = re.sub(r"\{\{(\w+)\}\}", lambda m: C[m.group(1)], body)
        body, listed = reference_list(body, refs)
        out[name] = body.replace("REFERENCE_LIST", listed)
    return out

def figures(R):
    (ROOT / "figures").mkdir(exist_ok=True)
    groups = GROUPS[:-1]; marks = ["o", "s", "^", "D"]
    fig = flow_figure(R); fig.savefig(ROOT / "figures/figure1.png", dpi=300); plt.close(fig)
    fig, ax = plt.subplots(figsize=(7, 3.6))
    for j, (o, lab) in enumerate((("P", "Submitted within 36 months"), ("S1", "Submitted within 12 months"))):
        for i, g in enumerate(groups):
            c = R["outcomes"][g][o]; y = i + (j - .5) * .3
            b = R["clustered"][g][o]
            xerr = None if g == "US federal" else [[max(0, c["pct"] - b["lo"])], [max(0, b["hi"] - c["pct"])]]
            ax.errorbar(c["pct"], y, xerr=xerr, fmt=marks[j], color=["#1b4f72", "#b9770e"][j], capsize=3, label=lab if i == 0 else None)
    ax.set_yticks(range(len(groups)), groups); ax.invert_yaxis(); ax.set_xlim(0, 100); ax.set_xlabel("Trials with results submitted to the registry (%), sponsor-bootstrap 95% CI")
    ax.legend(frameon=False); fig.tight_layout(); fig.savefig(ROOT / "figures/figure2.png", dpi=300); plt.close(fig)
    fig = km_figure(R); fig.savefig(ROOT / "figures/figure3.png", dpi=300); plt.close(fig)

def km_figure(R):
    groups = GROUPS[:-1]
    curves = json.loads((ROOT / "results/km_curves.json").read_text())
    fig, (ax, tab) = plt.subplots(2, 1, figsize=(7, 5.6), gridspec_kw={"height_ratios": [4, 1.2]})
    for g, ls, col in zip(groups, ["-", "--", "-.", ":"], ["#1b4f72", "#b9770e", "#1e8449", "#000000"]):
        ax.step([p[0] for p in curves[g]], [100 * p[1] for p in curves[g]], where="post", linestyle=ls, color=col, label=g)
    ax.axvline(36, color="grey", lw=.8); ax.set_xlim(0, 96); ax.set_ylim(0, 100); ax.set_xticks(range(0, 97, 12))
    ax.set_xlabel("Months from primary completion"); ax.set_ylabel("Cumulative percentage with results submitted")
    ax.legend(frameon=False)
    fig.tight_layout(); fig.subplots_adjust(left=.22)
    tab.set_xlim(ax.get_xlim()); tab.set_ylim(len(groups) - .5, -1.2); tab.axis("off")
    tab.text(-.26, -.9, AT_RISK_HEADING, transform=tab.get_yaxis_transform(), fontsize=8, fontweight="bold")
    for i, g in enumerate(groups):
        tab.text(-.26, i, g, transform=tab.get_yaxis_transform(), fontsize=8, va="center")
        for t in range(0, 97, 12): tab.text(t, i, str(R["km"][g]["at_risk"][str(t)]), ha="center", va="center", fontsize=8)
    return fig

def flow_figure(R):
    f, n = R["flow"], R["characteristics"]
    fig, ax = plt.subplots(figsize=(7, 4)); ax.set_xlim(0, 10); ax.set_ylim(0, 10); ax.axis("off")
    def box(x, y, text): ax.text(x, y, text, ha="center", va="center", fontsize=8.5, bbox=dict(boxstyle="square,pad=0.6", fc="white", ec="black"))
    def arrow(a, b): ax.annotate("", xy=b, xytext=a, arrowprops=dict(arrowstyle="->", lw=.8))
    box(3.5, 9, f"Records returned by the country searches\nwith a sub-Saharan site: {f['retrieved']}")
    box(7.6, 6.9, f"Excluded\nCompletion date not actual: {f['excluded_pcd_not_actual']}\nZero enrolment: {f['excluded_zero_enrolment']}")
    box(3.5, 5, f"Eligible trials analysed: {R['eligible']}")
    arrow((3.5, 8.3), (3.5, 5.6)); arrow((3.5, 6.9), (5.4, 6.9))
    for x, g, lab in ((1.2, "Industry", "Industry"), (3.7, "US federal", "US federal"), (6.2, "Other government", "Other\ngovernment"), (8.7, "Academic and other", "Academic\nand other")):
        box(x, 1.7, f"{lab}\n{n[g]['n']}"); arrow((3.5, 4.5), (x, 2.6))
    fig.tight_layout()
    return fig

def to_docx(text, path):
    d = docx.Document()
    d.styles["Normal"].font.size = Pt(10.5)
    def para(s, style=None):
        p = d.add_paragraph(style=style)
        for i, part in enumerate(re.split(r"\*\*(.+?)\*\*", s)):
            if part: p.add_run(part).bold = bool(i % 2)
    lines = text.split("\n"); i = 0
    while i < len(lines):
        s = lines[i]
        if s.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                if not set(lines[i]) <= set("|-: "): rows.append([c.strip() for c in lines[i].strip("|").split("|")])
                i += 1
            t = d.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Light Grid Accent 1"
            for r, row in enumerate(rows):
                for c, v in enumerate(row):
                    t.cell(r, c).text = v
                    for run in t.cell(r, c).paragraphs[0].runs: run.font.size = Pt(8)
            continue
        image = re.match(r"!\[(.*)\]\((.*)\)", s)
        if image:
            shape = d.add_picture(str(ROOT / image.group(2)), width=Inches(6.2))
            shape._inline.docPr.set("descr", image.group(1))
        elif s.startswith("#"):
            n = len(s) - len(s.lstrip("#")); d.add_heading(s.lstrip("# "), n - 1)
        elif s.startswith("- "): para(s[2:], "List Bullet")
        elif s.strip(): para(s)
        i += 1
    d.save(path)

def main():
    R = json.loads((ROOT / "results/results.json").read_text(encoding="utf-8"))
    figures(R)
    for name, text in render(R).items():
        (ROOT / name).write_text(text, encoding="utf-8")
        to_docx(text, ROOT / name.replace(".md", ".docx"))
    abstract = (ROOT / "manuscript.md").read_text(encoding="utf-8").split("## Abstract")[1].split("\n## ")[0]
    print("abstract words", len(re.sub(r"[*#]", "", abstract).split()))

if __name__ == "__main__":
    main()
