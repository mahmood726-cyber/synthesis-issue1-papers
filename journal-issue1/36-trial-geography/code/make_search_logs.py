"""Blank log sheets for the literature-search parts (DEVIATIONS.md D7). No samples, no results. Refuses to overwrite."""
from openpyxl import Workbook
from openpyxl.styles import Alignment, Font
from openpyxl.worksheet.datavalidation import DataValidation
import pathlib

OUT = pathlib.Path(__file__).resolve().parent.parent / "human_checks"
FOUR = ["A: company money? (YES/NO/UNSURE)", "B: heart or blood-vessel trials? (YES/NO/UNSURE)",
        "C: which countries or income groups? (YES/NO/UNSURE)", "D: compares time periods? (YES/NO/UNSURE)"]
PAPER = ["Where found (search number, or known paper)", "First author and year", "Title", "DOI or web link"] + FOUR + [
    "How much I read (title/abstract/full text/cannot open)", "Sentence or table that shows it (copy it)", "Note"]
RUN = ["Search number", "Exact words typed", "Date", "Number of results shown", "How many results I looked at", "Note"]


def sheet(wb, name, headers, rows=()):
    ws = wb.create_sheet(name)
    ws.append(headers)
    for r in rows:
        ws.append(r)
    for n, h in enumerate(headers, 1):
        col = ws.cell(1, n).column_letter
        ws.column_dimensions[col].width = 24
        ws[f"{col}1"].font = Font(bold=True)
        if h in FOUR:
            dv = DataValidation(type="list", formula1='"YES,NO,UNSURE"', allow_blank=True, showErrorMessage=True)
            ws.add_data_validation(dv)
            dv.add(f"{col}2:{col}200")
    for row in ws.iter_rows(max_row=60, max_col=len(headers)):
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "A2"


def finish_row():
    return [["Your initials", ""], ["Date", ""], ["Time taken (minutes)", ""],
            ["Did you finish every step? If not, where did you stop?", ""],
            ["Did you use any AI tool? (it should be NO)", ""], ["Anything that went wrong", ""]]


def make(name, parts):
    path = OUT / name
    if path.exists():
        raise SystemExit(f"{name} exists; not overwriting")
    wb = Workbook()
    wb.remove(wb.active)
    for p in parts:
        sheet(wb, *p)
    sheet(wb, "Finish", ["Question", "Your answer"], finish_row())
    wb.save(path)


GS = ['cardiovascular trials globalization "low- and middle-income countries" industry-sponsored trend',
      "geographic distribution of industry-funded cardiovascular clinical trials over time",
      "ClinicalTrials.gov cardiovascular trial sites by country income group 2012 2024",
      "cardiovascular clinical trials burden of disease mismatch DALYs sites trend industry",
      "offshoring globalisation enrolment heart failure OR hypertension OR stroke trials by region over time"]
KNOWN = [("Atal 2018, J Clin Epidemiol", "10.1016/j.jclinepi.2018.01.006"), ("Baudry 2025, Eur J Heart Fail", "10.1002/ejhf.3707"),
         ("Awan 2022, Ann Intern Med", "10.7326/M22-1857"), ("Viergever 2013, Bull World Health Organ", "10.2471/BLT.12.114454"),
         ("Marshall 2021, BMJ Glob Health", "10.1136/bmjgh-2020-004145")]

make("3_search_log_google_scholar.xlsx", [("Searches", RUN, [[i, s] for i, s in enumerate(GS, 1)]), ("Papers", PAPER)])
make("4_known_papers_log.xlsx", [
    ("Known papers", PAPER, [["known paper", k, "", d] for k, d in KNOWN]),
    ("Cited by searches", ["Known paper", "Words typed", "Date", "Number of results shown", "How many results I looked at", "Note"],
     [[k, "cardiovascular trend"] for k, _ in KNOWN]),
    ("Papers from Cited by", PAPER)])
make("5_embase_log.xlsx", [("Searches", RUN), ("Papers", PAPER)])
