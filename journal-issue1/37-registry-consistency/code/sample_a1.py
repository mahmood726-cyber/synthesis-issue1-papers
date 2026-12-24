"""AMENDMENT_1: trial-level sample for the human check, with fixed seeds. Writes a new sheet.

Tier A: one flag in every flagged trial. Tier B: up to 8 flagged trials per rule, one flag in each.
Controls: the same draw as before (sample.draw_controls). The frozen sample.py is not changed.
"""
import gzip
import json
import platform
import random
import sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

from common import LOCAL, RESULTS, ROOT, iter_studies, write_json
from rules import ALL_RULES, TIER_A, TIER_B
from sample import QUESTION, STANDARD_A, STANDARD_B, describe, draw_controls

SHEET = ROOT / "human_check" / "human_check_sheet_A1.xlsx"


def flags_by_rule(trials):
    out = {r: {} for r in ALL_RULES}
    for t in trials:
        for f in t["flags"]:
            out[f["rule"]].setdefault(t["nct"], []).append((f["key"], f["unit"]))
    return out


def draw_flags(trials):
    by_rule = flags_by_rule(trials)
    chosen = []
    for rule in ALL_RULES:
        ncts = sorted(by_rule[rule])
        if rule in TIER_B:
            ncts = random.Random(f"20261216-A1-{rule}").sample(ncts, min(8, len(ncts)))
        for nct in ncts:
            key, unit = random.Random(f"20261216-A1-{rule}-{nct}").choice(sorted(by_rule[rule][nct]))
            chosen.append({"rule": rule, "nct": nct, "key": key, "unit": unit, "control": False})
    return chosen


def write_sheet(items, records, path):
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
            if isinstance(c.value, str):
                c.data_type = "s"  # never a formula
        ws.cell(n + 1, 2).hyperlink = row[1]
        ws.cell(n + 1, 2).style = "Hyperlink"
        for c in ws[n + 1]:
            c.alignment = Alignment(wrap_text=True, vertical="top")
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
    wb.save(path)
    return key


def main():
    if SHEET.exists() and "--overwrite" not in sys.argv:
        sys.exit("sheet exists; it may hold verdicts")
    with gzip.open(LOCAL / "trials.jsonl.gz", "rt", encoding="utf-8") as fh:
        trials = [json.loads(line) for line in fh]
    flagged = draw_flags(trials)
    controls, pool = draw_controls(trials)
    items = flagged + controls
    random.Random(20261217).shuffle(items)
    want = {i["nct"] for i in items}
    records = {}
    for s in iter_studies():
        nct = s["protocolSection"]["identificationModule"]["nctId"]
        if nct in want:
            records[nct] = s
    write_json(LOCAL / "answer_key_a1.json", write_sheet(items, records, SHEET))
    counts = {r: sum(1 for i in flagged if i["rule"] == r) for r in ALL_RULES}
    n_a = sum(counts[r] for r in TIER_A)
    write_json(RESULTS / "sample_summary_a1.json",
               {"python": platform.python_version(), "n_items": len(items), "n_tierA_items": n_a,
                "n_tierB_items": len(flagged) - n_a, "n_controls": len(controls), "control_pool": pool,
                "sampled_per_rule": counts})
    print(len(items), "Tier A", n_a, "Tier B", len(flagged) - n_a, "controls", len(controls), counts)


if __name__ == "__main__":
    main()
