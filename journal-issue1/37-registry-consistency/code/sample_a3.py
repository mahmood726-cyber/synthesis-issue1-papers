"""AMENDMENT_3: draw 30 of the flagged items for a third, independent checker.

Flagged items only (controls left out), both tiers together, stratified by the two halves of Amendment 2
(items 1-57 and 58-113), allocated in proportion to the flagged items in each half (largest remainder).
Rows are copied cell for cell from the first checkers' blank sheet, which is opened read-only in effect:
it is never saved. The third sheet holds no rule identifier and no flag or control marker.
"""
import json
import platform
import random
import sys
from copy import copy

from openpyxl import load_workbook
from openpyxl.worksheet.datavalidation import DataValidation

from common import LOCAL, RESULTS, ROOT, write_json
from rules import TIER_A

MASTER = ROOT / "human_check" / "human_check_sheet_A1.xlsx"
SHEET3 = ROOT / "human_check" / "human_check_sheet_A3_third.xlsx"
HALVES = ((1, 57), (58, 113))
N_THIRD = 30
SEED = "20261216-A3-half{}"


def draw(key, n=N_THIRD):
    """key: the Amendment 1 answer key. Returns {half number: sorted item numbers}."""
    pools = {h: sorted(i["item"] for i in key if not i["control"] and lo <= i["item"] <= hi)
             for h, (lo, hi) in enumerate(HALVES, 1)}
    total = sum(map(len, pools.values()))
    alloc = {h: n * len(p) // total for h, p in pools.items()}
    order = sorted(pools, key=lambda h: (-(n * len(pools[h]) % total), h))
    for h in order[:n - sum(alloc.values())]:
        alloc[h] += 1
    return {h: sorted(random.Random(SEED.format(h)).sample(pools[h], alloc[h])) for h in pools}


def write_sheet(items, master=MASTER, path=SHEET3):
    """Keep the header and the listed item rows of the master sheet; delete every other row."""
    wb = load_workbook(master)
    ws = wb["check"]
    last = ws.max_row
    if any(ws.cell(r, c).value not in (None, "") for r in range(2, last + 1) for c in range(8, 13)):
        raise ValueError("the master sheet has entries; it must be blank")
    rows = {int(ws.cell(r, 1).value): r for r in range(2, last + 1)}
    keep = [[(ws.cell(rows[i], c).value, ws.cell(rows[i], c).data_type, copy(ws.cell(rows[i], c)._style),
              ws.cell(rows[i], c).hyperlink.target if ws.cell(rows[i], c).hyperlink else None)
             for c in range(1, 13)] for i in sorted(items)]
    for r in range(2, last + 1):
        for c in range(1, 13):
            ws.cell(r, c).hyperlink = None
    ws.delete_rows(2, last - 1)
    for n, row in enumerate(keep, 2):
        for c, (value, kind, style, link) in enumerate(row, 1):
            cell = ws.cell(n, c)
            cell.value = value
            if isinstance(value, str):
                cell.data_type = kind
            if link:
                cell.hyperlink = link
            cell._style = style
    ws.data_validations.dataValidation = []
    dv = DataValidation(type="whole", operator="between", formula1="1", formula2="4", showErrorMessage=True)
    ws.add_data_validation(dv)
    dv.add(f"H2:H{len(keep) + 1}")
    wb.save(path)


def main():
    if SHEET3.exists() and "--overwrite" not in sys.argv:
        sys.exit("third sheet exists; it may hold verdicts")
    key = json.loads((LOCAL / "answer_key_a1.json").read_text(encoding="utf-8"))
    by_half = draw(key)
    items = sorted(by_half[1] + by_half[2])
    write_sheet(items)
    write_json(LOCAL / "answer_key_a3.json", items)
    tier = {i["item"]: "A" if i["rule"] in TIER_A else "B" for i in key if not i["control"]}
    write_json(RESULTS / "sample_summary_a3.json", {
        "python": platform.python_version(), "n_items": len(items), "n_flagged_pool": len(tier),
        "pool_half1": sum(1 for i in tier if i <= 57), "pool_half2": sum(1 for i in tier if i > 57),
        "n_half1": len(by_half[1]), "n_half2": len(by_half[2]),
        "n_tierA": sum(tier[i] == "A" for i in items), "n_tierB": sum(tier[i] == "B" for i in items)})
    print((RESULTS / "sample_summary_a3.json").read_text())


if __name__ == "__main__":
    main()
