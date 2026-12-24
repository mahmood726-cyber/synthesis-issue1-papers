"""Step 6: draw the human-check sample with the fixed seeds and write the sheet (PROTOCOL.md section 7)."""
import gzip
import json
import platform
import random
import sys
from bisect import bisect_right
from itertools import accumulate

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

from common import LOCAL, RESULTS, ROOT, iter_studies, write_json
from rules import ALL_RULES, TIER_A, pick_denoms

QUESTION = {
    "R1": "Is the lower limit of the interval above the upper limit (beyond rounding)?",
    "R2": "Is the estimate outside its own confidence interval (beyond rounding)?",
    "R3": "Is a ratio (estimate or limit) below zero?",
    "R4": "Is the p-value below 0 or above 1?",
    "R5": "Is the estimate clearly off the centre of its interval on the log scale (by more than 10% of the half-width)?",
    "R6": "Do the p-value and the 95% interval point to opposite conclusions about no effect?",
    "C1": "Is the number of participants affected larger than the number at risk in this group?",
    "C2": "Is this outcome category count larger than the number analysed in this group?",
    "C3": "Is this baseline category count larger than the denominator of this group?",
    "C4": "Did more participants complete than started, for this group and period?",
    "C5": "Do completed plus not completed differ from started, for this group and period?",
    "C6": "Were more participants analysed (all groups summed) than started the first period?",
    "C7": "Is the baseline total larger than the number who started the first period?",
}
STANDARD_A = "Strict: confirm only if the values shown cannot all be true."
STANDARD_B = "Confirm only if the values conflict and the record gives no explanation."


def draw_flags(trials):
    by_rule = {r: [] for r in ALL_RULES}
    for t in trials:
        for f in t["flags"]:
            by_rule[f["rule"]].append((t["nct"], f["key"], f["unit"]))
    chosen = []
    for rule in ALL_RULES:
        pool = sorted(by_rule[rule], key=lambda x: (x[0], x[1]))
        k = min(10 if rule in TIER_A else 8, len(pool))
        for nct, key, unit in random.Random(f"20261216-{rule}").sample(pool, k):
            chosen.append({"rule": rule, "nct": nct, "key": key, "unit": unit, "control": False})
    return chosen


def draw_controls(trials, k=20):
    order = sorted((t for t in trials if t["controls"]), key=lambda t: t["nct"])
    ends = list(accumulate(len(t["controls"]) for t in order))
    total = ends[-1] if ends else 0
    q = random.Random("20261216-control-question")
    out = []
    for i in random.Random("20261216-control").sample(range(total), min(k, total)):
        j = bisect_right(ends, i)
        u, rules = order[j]["controls"][i - (ends[j - 1] if j else 0)]
        out.append({"rule": q.choice(rules), "nct": order[j]["nct"], "key": u[1:], "unit": u[0], "control": True})
    return out, total


def txt(label, value):
    return f"{label}: {value}" if value not in (None, "", []) else None


def join(parts):
    return "\n".join(p for p in parts if p)


def describe(study, item):
    """(location, values, texts) from the saved record. No sponsor name."""
    res = study["resultsSection"]
    oi, mi, group, sub = item["key"]
    rule = item["rule"]
    outs = (res.get("outcomeMeasuresModule") or {}).get("outcomeMeasures") or []
    base = res.get("baselineCharacteristicsModule") or {}
    flow = res.get("participantFlowModule") or {}

    def titles(groups):
        return {g.get("id"): g.get("title") for g in groups or []}

    def started_lines():
        names = titles(flow.get("groups"))
        per = flow["periods"][0]
        for ms in per["milestones"]:
            if ms["type"] == "STARTED":
                return [f"STARTED, first period '{per.get('title')}', {names.get(a.get('groupId'))}: {a.get('numSubjects')}"
                        for a in ms["achievements"]]
        return []

    if item["unit"] == "analysis":
        o = outs[oi]
        a = o["analyses"][mi]
        names = titles(o.get("groups"))
        loc = f"Results > Outcome Measures > outcome no. {oi + 1} (primary), statistical analysis no. {mi + 1}"
        values = join([
            txt("Estimate type", a.get("paramType")), txt("Estimate", a.get("paramValue")),
            txt("CI level (%)", a.get("ciPctValue")), txt("CI sides", a.get("ciNumSides")),
            txt("Lower limit", a.get("ciLowerLimit")), txt("Upper limit", a.get("ciUpperLimit")),
            txt("p-value", a.get("pValue")), txt("Dispersion", a.get("dispersionType")),
            txt("Dispersion value", a.get("dispersionValue"))])
        texts = join([
            txt("Outcome", o.get("title")), txt("Unit of measure", o.get("unitOfMeasure")),
            txt("Groups compared", "; ".join(str(names.get(g)) for g in a.get("groupIds") or [])),
            txt("Method", a.get("statisticalMethod")),
            txt("Hypothesis type", a.get("nonInferiorityType")),
            txt("Tested non-inferiority", a.get("testedNonInferiority")),
            txt("Analysis comment", a.get("statisticalComment")),
            txt("p-value comment", a.get("pValueComment")),
            txt("Estimate comment", a.get("estimateComment")),
            txt("Non-inferiority comment", a.get("nonInferiorityComment")),
            txt("Lower limit comment", a.get("ciLowerLimitComment")),
            txt("Upper limit comment", a.get("ciUpperLimitComment"))])
    elif item["unit"] == "ae_group":
        ae = res["adverseEventsModule"]
        g = ae["eventGroups"][mi]
        pre, label = [("deaths", "All-cause mortality"), ("serious", "Serious adverse events"),
                      ("other", "Other adverse events")][sub]
        loc = f"Results > Adverse Events, group '{g.get('title')}', {label}"
        values = join([txt("Number affected", g.get(pre + "NumAffected")),
                       txt("Number at risk", g.get(pre + "NumAtRisk"))])
        texts = join([txt("Time frame", ae.get("timeFrame")),
                      txt("Mortality comment", ae.get("allCauseMortalityComment")),
                      txt("Group description", g.get("description"))])
    elif item["unit"] == "category":
        ci, gi = divmod(sub, 1000)
        if rule == "C2":
            m = outs[oi]
            own = m.get("denoms")
            names = titles(m.get("groups"))
            loc = f"Results > Outcome Measures > outcome no. {oi + 1} (primary)"
        else:
            m = base["measures"][mi]
            own = m.get("denoms") or base.get("denoms")
            names = titles(base.get("groups"))
            loc = f"Results > Baseline Characteristics > measure no. {mi + 1}"
        cl = m["classes"][ci]
        cat = cl["categories"][gi]
        value = next(x.get("value") for x in cat["measurements"] if x.get("groupId") == group)
        den = pick_denoms(cl.get("denoms") or own)
        values = join([txt("Category count", value),
                       txt("Denominator (participants)", den.get(group)),
                       txt("Denominator taken from", "this row" if cl.get("denoms") else "the measure")])
        texts = join([txt("Measure", m.get("title")), txt("Row", cl.get("title")),
                      txt("Category", cat.get("title")), txt("Group", names.get(group)),
                      txt("Unit of measure", m.get("unitOfMeasure")),
                      txt("Description", m.get("description")),
                      txt("Population", m.get("populationDescription"))])
    elif item["unit"] == "flow_group":
        per = flow["periods"][mi]
        names = titles(flow.get("groups"))
        loc = f"Results > Participant Flow, period '{per.get('title')}', group '{names.get(group)}'"
        lines, comments = [], []
        for ms in per["milestones"]:
            if ms["type"] in ("STARTED", "COMPLETED", "NOT COMPLETED"):
                comments.append(txt(ms["type"] + " comment", ms.get("comment")))
                for a in ms["achievements"]:
                    if (a.get("groupId") or "") == group:
                        lines.append(txt(ms["type"], a.get("numSubjects")))
                        comments.append(txt(ms["type"] + " group comment", a.get("comment")))
        values = join(lines)
        texts = join(comments + [txt("Pre-assignment details", flow.get("preAssignmentDetails")),
                                 txt("Recruitment details", flow.get("recruitmentDetails"))])
    else:  # C6 outcome, C7 trial
        if rule == "C6":
            o = outs[oi]
            names = titles(o.get("groups"))
            den = pick_denoms(o.get("denoms"))
            loc = f"Results > Outcome Measures > outcome no. {oi + 1} (primary), and Participant Flow"
            lines = [f"Analysed, {names.get(g)}: {n}" for g, n in den.items()]
            texts = join([txt("Outcome", o.get("title")), txt("Analysis population", o.get("populationDescription"))])
        else:
            names = titles(base.get("groups"))
            den = pick_denoms(base.get("denoms"))
            loc = "Results > Baseline Characteristics, and Participant Flow"
            lines = [f"Baseline participants, {names.get(g)}: {n}" for g, n in den.items()]
            texts = join([txt("Baseline population", base.get("populationDescription"))])
        values = join(lines + started_lines())
        texts = join([texts, txt("Pre-assignment details", flow.get("preAssignmentDetails")),
                      txt("Recruitment details", flow.get("recruitmentDetails"))])
    return loc, values, texts


def main():
    if (ROOT / "human_check" / "human_check_sheet.xlsx").exists() and "--overwrite" not in sys.argv:
        sys.exit("sheet exists; it may hold verdicts")
    with gzip.open(LOCAL / "trials.jsonl.gz", "rt", encoding="utf-8") as fh:
        trials = [json.loads(line) for line in fh]
    flagged = draw_flags(trials)
    controls, pool = draw_controls(trials)
    items = flagged + controls
    random.Random(20261217).shuffle(items)
    want = {i["nct"] for i in items}
    records = {s["protocolSection"]["identificationModule"]["nctId"]: s for s in iter_studies()
               if s["protocolSection"]["identificationModule"]["nctId"] in want}

    head = ["item", "record link", "where to look", "question", "standard", "values in the saved record",
            "labels, method and comment texts", "VERDICT (1-4)", "values match live record (Y/N)",
            "record changed since snapshot (Y/N)", "note", "minutes"]
    wb = Workbook()
    ws = wb.active
    ws.title = "check"
    ws.append(head)
    key = []
    for n, it in enumerate(items, 1):
        loc, values, texts = describe(records[it["nct"]], it)
        row = [n, f"https://clinicaltrials.gov/study/{it['nct']}?tab=results", loc, QUESTION[it["rule"]],
               STANDARD_A if it["rule"] in TIER_A else STANDARD_B, values, texts[:30000]]
        ws.append(row + [None] * 5)
        for c in ws[n + 1]:
            c.alignment = Alignment(wrap_text=True, vertical="top")
            if isinstance(c.value, str):
                c.data_type = "s"  # never a formula
        ws.cell(n + 1, 2).hyperlink = row[1]
        ws.cell(n + 1, 2).style = "Hyperlink"
        ws.cell(n + 1, 2).alignment = Alignment(wrap_text=True, vertical="top")
        key.append({"item": n, **it})
    for col, width in zip("ABCDEFGHIJKL", (6, 30, 28, 36, 24, 40, 80, 14, 14, 14, 30, 9)):
        ws.column_dimensions[col].width = width
    for c in ws[1]:
        c.font = Font(bold=True)
        c.alignment = Alignment(wrap_text=True, vertical="top")
    for r in range(2, len(items) + 2):
        ws.cell(r, 8).fill = PatternFill("solid", fgColor="FFF2CC")
    dv = DataValidation(type="whole", operator="between", formula1="1", formula2="4", showErrorMessage=True)
    ws.add_data_validation(dv)
    dv.add(f"H2:H{len(items) + 1}")
    ws.freeze_panes = "B2"
    (ROOT / "human_check").mkdir(exist_ok=True)
    wb.save(ROOT / "human_check" / "human_check_sheet.xlsx")
    write_json(LOCAL / "answer_key.json", key)
    counts = {r: sum(1 for i in flagged if i["rule"] == r) for r in ALL_RULES}
    write_json(RESULTS / "sample_summary.json",
               {"python": platform.python_version(), "n_items": len(items), "n_flagged_items": len(flagged),
                "n_controls": len(controls), "control_pool": pool, "sampled_per_rule": counts})
    print(len(items), counts, "control pool", pool)


if __name__ == "__main__":
    main()
