"""Step 6a: the two check sheets. The code's stratum and results are never written to them."""
import sys

from openpyxl import Workbook
from openpyxl.cell.cell import ILLEGAL_CHARACTERS_RE
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.utils import get_column_letter
from openpyxl.worksheet.datavalidation import DataValidation

from common import HUMAN, LOCAL, iter_studies, nct_of, read_json
from rules import path, primary_outcomes

HEADERS = ["No.", "Trial", "Saved record (click)", "Live record (click)", "Q1 Usable?",
           "Q2 How? (only if Q1 = Yes)", "Q3 Control clear? (only if Q1 = Yes)", "Note (optional)"]
Q1 = ("Yes", "No", "Cannot decide")
Q2 = ("Posted analysis", "Arm results", "Both")
Q3 = ("Yes", "No")
BOLD = Font(bold=True)
HEAD = PatternFill("solid", fgColor="1F3864")
SUB = PatternFill("solid", fgColor="D9E2F3")
INPUT = PatternFill("solid", fgColor="FFF2CC")
THIN = Side(style="thin", color="BFBFBF")
BOX = Border(left=THIN, right=THIN, top=THIN, bottom=THIN)
WRAP = Alignment(wrap_text=True, vertical="top")
FIRST_W, COL_W = 34, 24


def put(ws, row, col, value, font=None, fill=None, border=False):
    """Write text as text: nothing from a record can become a formula."""
    cell = ws.cell(row, col)
    if value is not None:
        cell.value = ILLEGAL_CHARACTERS_RE.sub("", str(value))[:32000]
        cell.data_type = "s"
    cell.alignment = WRAP
    if font:
        cell.font = font
    if fill:
        cell.fill = fill
    if border:
        cell.border = BOX
    return cell


def height(ws, row, texts_widths):
    lines = 1
    for text, width in texts_widths:
        s = str(text or "")
        lines = max(lines, sum(len(part) // max(int(width * 1.05), 1) + 1 for part in s.split("\n")))
    ws.row_dimensions[row].height = min(15 * lines + 1, 405)


class Records:
    def __init__(self, ws):
        self.ws, self.row, self.max_col = ws, 1, 6

    def line(self, label, value, merge=5):
        put(self.ws, self.row, 1, label, BOLD)
        put(self.ws, self.row, 2, value)
        self.ws.merge_cells(start_row=self.row, start_column=2, end_row=self.row, end_column=1 + merge)
        height(self.ws, self.row, [(label, FIRST_W), (value, COL_W * merge)])
        self.row += 1

    def table_row(self, cells, header=False):
        for i, c in enumerate(cells, 1):
            put(self.ws, self.row, i, c, BOLD if header or i == 1 else None, SUB if header else None, border=True)
        height(self.ws, self.row, [(c, FIRST_W if i == 0 else COL_W) for i, c in enumerate(cells)])
        self.max_col = max(self.max_col, len(cells))
        self.row += 1

    def title(self, text):
        for i in range(1, 7):
            put(self.ws, self.row, i, None, fill=HEAD)
        put(self.ws, self.row, 1, text, Font(bold=True, color="FFFFFF", size=13), HEAD)
        self.row += 1

    def section(self, text):
        put(self.ws, self.row, 1, text, Font(bold=True, size=12))
        self.row += 1


def cell_text(m):
    if m is None:
        return ""
    bits = []
    if m.get("value") is not None:
        bits.append(str(m["value"]))
    if m.get("spread") is not None:
        bits.append(f"spread {m['spread']}")
    if m.get("lowerLimit") is not None or m.get("upperLimit") is not None:
        bits.append(f"limits {m.get('lowerLimit', '?')} to {m.get('upperLimit', '?')}")
    if m.get("comment"):
        bits.append(f"comment: {m['comment']}")
    return "; ".join(bits)


ANALYSIS_FIELDS = (
    ("Estimate type", "paramType"), ("Estimate", "paramValue"), ("Dispersion type", "dispersionType"),
    ("Dispersion value", "dispersionValue"), ("CI level (%)", "ciPctValue"), ("CI sides", "ciNumSides"),
    ("CI lower limit", "ciLowerLimit"), ("CI upper limit", "ciUpperLimit"),
    ("Upper limit comment", "ciUpperLimitComment"), ("Lower limit comment", "ciLowerLimitComment"),
    ("p-value", "pValue"), ("p-value comment", "pValueComment"), ("Method", "statisticalMethod"),
    ("Method comment", "statisticalComment"), ("Estimate comment", "estimateComment"),
    ("Hypothesis type", "nonInferiorityType"), ("Other analysis description", "otherAnalysisDescription"),
    ("Group description", "groupDescription"))


def write_record(rec, s, number, answer_row):
    ws = rec.ws
    start = rec.row
    rec.title(f"Trial {number} of the list ({nct_of(s)})")
    back = put(ws, rec.row, 1, f"Back to Answers, trial {number}", Font(color="0563C1", underline="single"))
    back.hyperlink = f"#Answers!E{answer_row}"
    rec.row += 1
    rec.line("Design model", path(s, "protocolSection", "designModule", "designInfo", "interventionModel") or "not given")
    rec.section("Arms (from the protocol part of the record)")
    rec.table_row(["Arm label", "Arm type"], header=True)
    for a in path(s, "protocolSection", "armsInterventionsModule", "armGroups") or []:
        rec.table_row([a.get("label"), a.get("type") or "not given"])
    o = primary_outcomes(s)[0]
    rec.section("First listed primary outcome, as posted")
    for label, k in (("Title", "title"), ("Time frame", "timeFrame"), ("Unit of measure", "unitOfMeasure"),
                     ("Units analysed (if stated)", "typeUnitsAnalyzed"), ("Measure type", "paramType"),
                     ("Dispersion type", "dispersionType"), ("Reporting status", "reportingStatus")):
        if o.get(k) is not None:
            rec.line(label, o[k])
    groups = o.get("groups") or []
    ids = [g.get("id") for g in groups]
    title = {g.get("id"): g.get("title") for g in groups}
    rec.section("Results by group")
    rec.table_row(["Row"] + [g.get("title") for g in groups], header=True)
    for d in o.get("denoms") or []:
        counts = {c.get("groupId"): c.get("value") for c in d.get("counts") or []}
        rec.table_row([f"Number analysed ({d.get('units')})"] + [counts.get(i) for i in ids])
    for cl in o.get("classes") or []:
        for d in cl.get("denoms") or []:
            counts = {c.get("groupId"): c.get("value") for c in d.get("counts") or []}
            label = f"Number analysed ({d.get('units')}), row {cl.get('title') or ''}".rstrip()
            rec.table_row([label] + [counts.get(i) for i in ids])
        for cat in cl.get("categories") or []:
            ms = {m.get("groupId"): m for m in cat.get("measurements") or []}
            label = " / ".join(x for x in (cl.get("title"), cat.get("title")) if x) or "Value"
            rec.table_row([label] + [cell_text(ms.get(i)) for i in ids])
    if not o.get("classes"):
        rec.table_row(["(no values posted)"])
    rec.section("Statistical analyses posted for this outcome")
    analyses = o.get("analyses") or []
    if not analyses:
        rec.line("Analyses", "No statistical analysis posted.")
    for i, a in enumerate(analyses, 1):
        rec.table_row([f"Analysis {i}"], header=True)
        rec.line("Groups compared", " | ".join(str(title.get(g, g)) for g in a.get("groupIds") or []) or "not stated")
        for label, k in ANALYSIS_FIELDS:
            if a.get(k) is not None:
                rec.line(label, a[k])
    rec.row += 2
    return start


def build(records, order, checker, out):
    """records: {nct: study}; order: NCT numbers in the order this checker judges them."""
    wb = Workbook()
    ans = wb.active
    ans.title = "Answers"
    for i, (h, w) in enumerate(zip(HEADERS, (6, 15, 20, 20, 16, 22, 24, 50)), 1):
        put(ans, 1, i, h, BOLD, SUB, border=True)
        ans.column_dimensions[get_column_letter(i)].width = w
    ans.freeze_panes = "E2"
    ws = wb.create_sheet("Records")
    rec = Records(ws)
    link = Font(color="0563C1", underline="single")
    for n, nct in enumerate(order, 1):
        row = n + 1
        start = write_record(rec, records[nct], n, row)
        ans.cell(row, 1, n).border = BOX
        put(ans, row, 2, nct, border=True)
        put(ans, row, 3, "Open saved record", link, border=True).hyperlink = f"#Records!A{start}"
        put(ans, row, 4, "Open live record", link, border=True).hyperlink = (
            f"https://clinicaltrials.gov/study/{nct}?tab=results")
        for col in (5, 6, 7, 8):
            put(ans, row, col, None, fill=INPUT, border=True)
    for col, choices in (("E", Q1), ("F", Q2), ("G", Q3)):
        dv = DataValidation(type="list", formula1='"' + ",".join(choices) + '"', allow_blank=True,
                            showErrorMessage=True, errorTitle="Not an option", error="Pick from the list.")
        ans.add_data_validation(dv)
        dv.add(f"{col}2:{col}{len(order) + 1}")
    ws.column_dimensions["A"].width = FIRST_W
    for i in range(2, rec.max_col + 1):
        ws.column_dimensions[get_column_letter(i)].width = COL_W
    wb.properties.creator = "study 39"
    wb.properties.title = f"Check sheet, checker {checker}"
    out.parent.mkdir(parents=True, exist_ok=True)
    wb.save(out)


def sheet_path(checker):
    return HUMAN / f"check_sheet_checker{checker}.xlsx"


def main():
    if any(sheet_path(c).exists() for c in "12") and "--overwrite" not in sys.argv:
        sys.exit("sheets exist; they may hold verdicts")
    key = read_json(LOCAL / "sample_key.json")
    want = set(key["items"])
    records = {nct_of(s): s for s in iter_studies() if nct_of(s) in want}
    for c in "12":
        build(records, key["order"][c], c, sheet_path(c))
        print(sheet_path(c).name, len(key["order"][c]), "trials")


if __name__ == "__main__":
    main()
