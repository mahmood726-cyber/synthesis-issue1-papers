"""Join the two returned sheets by item number (AMENDMENT_2; rules fixed in AMENDMENT_3), then analyse.

    python code/join_sheets.py FIRST_HALF_SHEET SECOND_HALF_SHEET [--third THIRD_SHEET]

A sheet may be .xlsx or .csv, and may hold all rows or only the checker's own. Columns are found by name.
Rules, fixed before any verdict:
- checker 1 is assigned items 1-57 and checker 2 items 58-113;
- an item number twice in one sheet, an unknown item number, a verdict other than 1-4, or a record link
  that differs from the master sheet stops the join;
- an assigned item with no verdict is a gap: nothing is analysed until it is filled;
- a verdict entered outside the checker's own half is not used; it is counted and listed.
Writes results/join_report.json, verdicts_joined.json, verdicts_third.json, results/results_a1.json and, with --third, results/agreement_a3.json.
"""
import argparse
import csv
import gzip
import json
from pathlib import Path

from openpyxl import load_workbook

from agreement import agreement
from analysis_a1 import analyse
from common import LOCAL, RESULTS, ROOT, write_json

MASTER = ROOT / "human_check" / "human_check_sheet_A1.xlsx"
HALVES = ((1, 57), (58, 113))


def rows_of(path):
    path = Path(path)
    if path.suffix.lower() == ".csv":
        data = path.read_bytes()
        try:
            text = data.decode("utf-8-sig")
        except UnicodeDecodeError:
            text = data.decode("cp1252")
        return list(csv.reader(text.splitlines(keepends=True)))
    wb = load_workbook(path, read_only=True)
    ws = wb["check"] if "check" in wb.sheetnames else wb.worksheets[0]
    rows = [list(r) for r in ws.iter_rows(values_only=True)]
    wb.close()
    return rows


def master_links(master=MASTER):
    rows = rows_of(master)
    return {int(r[0]): r[1] for r in rows[1:]}


def read_sheet(path, links):
    """{item: verdict or None} for every row of one returned sheet."""
    rows = rows_of(path)
    head = [str(h or "").strip().lower() for h in rows[0]]
    col = {}
    for name, start in (("item", "item"), ("link", "record link"), ("verdict", "verdict")):
        hits = [i for i, h in enumerate(head) if h.startswith(start)]
        if len(hits) != 1:
            raise ValueError(f"{Path(path).name}: column '{start}' found {len(hits)} times")
        col[name] = hits[0]
    out = {}
    for r in rows[1:]:
        r = list(r) + [None] * (len(head) - len(r))
        if all(x in (None, "") for x in r):
            continue
        raw, v = r[col["item"]], r[col["verdict"]]
        try:
            item = float(raw)
        except (TypeError, ValueError):
            raise ValueError(f"{Path(path).name}: row with item number {raw!r}")
        if item != int(item) or int(item) not in links:
            raise ValueError(f"{Path(path).name}: unknown item number {raw!r}")
        item = int(item)
        if item in out:
            raise ValueError(f"{Path(path).name}: item {item} appears twice")
        if str(r[col["link"]] or "").strip() != links[item]:
            raise ValueError(f"{Path(path).name}: item {item}: record link differs from the master sheet (rows moved?)")
        if v is None or str(v).strip() == "":
            out[item] = None
            continue
        try:
            num = float(str(v).strip())
        except ValueError:
            raise ValueError(f"{Path(path).name}: item {item}: verdict {v!r}")
        if num not in (1, 2, 3, 4):
            raise ValueError(f"{Path(path).name}: item {item}: verdict {v!r}")
        out[item] = int(num)
    return out


def join(first, second, links):
    """Returns (verdicts from the assigned checker only, report)."""
    verdicts, gaps, outside = {}, [], []
    sheets = (first, second)
    for h, (lo, hi) in enumerate(HALVES):
        for item in sorted(i for i in links if lo <= i <= hi):
            v = sheets[h].get(item)
            if v is None:
                gaps.append(item)
            else:
                verdicts[item] = v
    for h, (lo, hi) in enumerate(HALVES):
        for item, v in sorted(sheets[h].items()):
            if v is not None and not lo <= item <= hi:
                outside.append({"checker": h + 1, "item": item, "verdict": v, "assigned_verdict": verdicts.get(item)})
    return verdicts, {"items": len(links), "joined": len(verdicts), "gaps": gaps, "outside_own_half": outside,
                      "outside_own_half_disagreeing": sum(o["verdict"] != o["assigned_verdict"] for o in outside)}


def run(first_path, second_path, third_path=None, out=RESULTS):
    if Path(first_path).resolve() == Path(second_path).resolve():
        raise ValueError("the two sheets are the same file")
    links = master_links()
    verdicts, report = join(read_sheet(first_path, links), read_sheet(second_path, links), links)
    with gzip.open(LOCAL / "trials.jsonl.gz", "rt", encoding="utf-8") as fh:
        trials = [json.loads(line) for line in fh]
    key = json.loads((LOCAL / "answer_key_a1.json").read_text(encoding="utf-8"))
    out = Path(out)
    write_json(out / "join_report.json", report)
    write_json(out / "verdicts_joined.json", {str(k): v for k, v in verdicts.items()})  # item numbers only
    for stale in ("agreement_a3.json", "verdicts_third.json"):
        (out / stale).unlink(missing_ok=True)
    write_json(out / "results_a1.json", analyse(trials, key, verdicts))
    if third_path is not None:
        third_items = json.loads((LOCAL / "answer_key_a3.json").read_text(encoding="utf-8"))
        third = read_sheet(third_path, links)
        write_json(out / "verdicts_third.json", {str(k): v for k, v in third.items() if v is not None})
        write_json(out / "agreement_a3.json", agreement(trials, key, verdicts, third_items, third))
    return report


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("first", help="sheet of the checker assigned items 1-57")
    ap.add_argument("second", help="sheet of the checker assigned items 58-113")
    ap.add_argument("--third", help="sheet of the third checker")
    a = ap.parse_args()
    report = run(a.first, a.second, a.third)
    print(json.dumps(report, indent=1))
    if report["gaps"]:
        print("PENDING: fill the gaps, then run again")


if __name__ == "__main__":
    main()
