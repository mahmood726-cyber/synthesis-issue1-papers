"""Draw the two human-check samples (protocol section 6, seed 20261217) and write blind sheets with empty
judgement fields. Periods are mixed; NCT ids, sponsor, dates and location fields are kept out of the sheets."""
import csv, random
from openpyxl import Workbook
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
import build_cohort as b

SEED = 20261217
OUT = b.ROOT / "human_checks"


def draw(frame, n, rng):
    picked = []
    for per in ("P1", "P2"):
        ids = sorted(r["nct_id"] for r in frame if r["period"] == per)
        picked += [(i, per) for i in rng.sample(ids, n)]
    rng.shuffle(picked)
    return picked


def texts(study):
    p = study["protocolSection"]
    idm = p["identificationModule"]
    title = idm.get("briefTitle", "")
    official = idm.get("officialTitle", "")
    if official and official != title:
        title += "\n\nFull title: " + official
    cond = "\n".join(p.get("conditionsModule", {}).get("conditions", []))
    intr = "\n".join(f"{i.get('type', '').replace('_', ' ').lower()}: {i.get('name', '')}"
                     for i in p.get("armsInterventionsModule", {}).get("interventions", []))
    return [title, cond, intr, p.get("descriptionModule", {}).get("briefSummary", "")]


def sheet(path, prefix, question, picked, base):
    wb = Workbook()
    ws = wb.active
    ws.title = "Check"
    ws.append(["Item", "Title", "Conditions", "Interventions", "Summary", question + " (YES / NO / UNSURE)", "Note (optional)"])
    for k, (i, _) in enumerate(picked, 1):
        ws.append([f"{prefix}{k:03d}"] + [ILLEGAL_CHARACTERS_RE.sub("", t) for t in texts(base[i])] + ["", ""])
    for row in ws.iter_rows():
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
            if isinstance(c.value, str):
                c.data_type = "s"  # never let registry text run as a formula
    for c in ws[1]:
        c.font = Font(bold=True)
    for col, w in zip("ABCDEFG", (8, 40, 24, 30, 90, 22, 30)):
        ws.column_dimensions[col].width = w
    dv = DataValidation(type="list", formula1='"YES,NO,UNSURE"', allow_blank=True, showErrorMessage=True)
    ws.add_data_validation(dv)
    dv.add(f"F2:F{len(picked) + 1}")
    for n in range(2, len(picked) + 2):
        ws.cell(n, 6).fill = PatternFill("solid", fgColor="FFF2CC")
    ws.freeze_panes = "B2"
    wb.save(path)


def main():
    OUT.mkdir(exist_ok=True)
    sheets = [OUT / "1_precision_sheet.xlsx", OUT / "2_missed_trials_sheet.xlsx"]
    if any(s.exists() for s in sheets):
        raise SystemExit("sheets already exist; not overwriting (they may hold judgements)")
    _, studies = b.load_snapshot()
    base = {b.nct(s): s for s in studies["base"]}
    rng = random.Random(SEED)
    plan = (("A", "included.csv", 50, "Is the trial about preventing or treating a disease in ICD-10 I00-I99?"),
            ("B", "excluded_frame.csv", 30, "Should this trial have been included?"))
    key = []
    for path, (prefix, frame, n, q) in zip(sheets, plan):
        rows = list(csv.DictReader(open(b.OUT / frame, encoding="utf-8")))
        picked = draw(rows, n, rng)
        sheet(path, prefix, q, picked, base)
        key += [(f"{prefix}{k:03d}", i, per) for k, (i, per) in enumerate(picked, 1)]
    with open(OUT / "KEY_do_not_open_until_judged.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh)
        w.writerow(["item", "nct_id", "period"])
        w.writerows(key)
    print(len(key), "items written")


if __name__ == "__main__":
    main()
