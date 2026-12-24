"""The owner's release check: 100 rows (seed 4, AMENDMENT_2.md), no trial-outcome pair that was read before. Refuses to overwrite a sheet."""
import random, sys

from openpyxl import Workbook
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation

from common import RESULTS, ROOT, load, read_csv, records, write_csv
from rules import listed_n

OUT = ROOT / "human_check" / "release_check.xlsx"
NAMES = {"SBP": "Systolic blood pressure", "DBP": "Diastolic blood pressure", "LDL": "LDL cholesterol",
         "HBA1C": "HbA1c", "WALK": "Six-minute walk distance"}
TYPES = {"value": "Value at a time point", "change": "Change from baseline", "percent change": "Percent change from baseline",
         "baseline": "Baseline value"}
SOURCE = {"SD": "SD as posted", "SE of mean": "Worked out from a posted standard error (SE x square root of n)",
          "SE of least squares mean": "Worked out from a posted standard error of a model mean (SE x square root of n)"}
INSTRUCTIONS = """Release check: is the extracted standard deviation (SD) table right?
Time: about 1.5 to 2 minutes a row, at most 3.5 hours in all. Please do not stop early: the rule needs all 100 rows.

For each row on the sheet 'Rows':
1. Click the link. The trial opens on ClinicalTrials.gov; go to the 'Results' part.
2. Find the table named in 'Where to look' (outcome measure or baseline measure), and the row named in 'Row'.
3. Check these five things against the website:
   a. Outcome: is the number about the outcome in column D (not a different measure, or a highest or lowest reading)?
   b. Value type: value at a time point, change from baseline, percent change, or baseline?
   c. Unit: is the registry's unit the one shown, and does it fit the table unit? (LDL in mmol/L is multiplied by 38.67;
      HbA1c in mmol/mol is divided by 10.929; feet are multiplied by 0.3048.)
   d. SD: do the group figures in 'Figures used' match the website? The program does the combining of groups;
      you do not need to redo it. If a single group, the SD shown should equal the website's (after any unit change).
   e. n: is the total number of participants in column L right for THIS row and time point? Each person counts once:
      in a crossover trial or a factorial design, adding the groups can count people twice.
      Left out on purpose: groups with fewer than 10 participants, 'total', 'before' or 'baseline' groups, and group
      SDs outside the plausible range. A group listed under 'Figures used' may be one of these.
4. Choose Yes in 'All five correct?' only if all five are right. Otherwise choose No and say which in 'What is wrong'.
   If you cannot tell from the website, choose No and write 'cannot tell'.
5. The website may have changed since 16 December 2026. If so, use the 'History of changes' tab to see the
   version of that date, or choose No and write 'record changed'.

Secondary columns (P to U): after columns M to O, also say whether the follow-up band, the blood pressure setting
and the list of populations are right. 'Cannot tell' is allowed there. These answers are reported separately and
do NOT change the answer in column M or the release rule.

Do not change columns A to L, P, R or T. Do not ask an AI to fill in the answers.
When finished, save the file under the same name and add your name and the date below.
The sheet 'Result' counts the answers. The table is released as a planning resource only if at least 95 rows are Yes.

Checked by:
Date:"""
HEAD = ["Row no.", "Trial", "Link", "Outcome", "Value type", "Where to look", "Row", "Registry unit -> table unit",
        "How the SD was obtained", "Figures used (group: number; posted value and spread)", "SD extracted", "n extracted",
        "All five correct?", "What is wrong", "Note", "Follow-up band (secondary)", "Follow-up right?",
        "Blood pressure setting (secondary)", "Setting right?", "Populations listed (secondary)", "Populations right?"]


def figures(row, record):
    res = record["resultsSection"]
    kind, i = row["measure"].split()
    if kind == "outcome":
        m = res["outcomeMeasuresModule"]["outcomeMeasures"][int(i)]
        groups, module_denoms = m.get("groups", []), []
    else:
        base = res["baselineCharacteristicsModule"]
        m, groups, module_denoms = base["measures"][int(i)], base.get("groups", []), base.get("denoms", [])
    names = {g["id"]: g.get("title", g["id"]) for g in groups}
    for cls in reversed(m.get("classes", [])):  # the last matching row, as in the extraction
        for cat in reversed(cls.get("categories", [])):
            if " ".join(x for x in (cls.get("title"), cat.get("title")) if x) != row["row"]:
                continue
            denoms = cls.get("denoms") or m.get("denoms") or module_denoms
            ns = {c["groupId"]: c.get("value") for d in denoms if d.get("units", "").lower() == "participants" for c in d["counts"]}
            meas = cat.get("measurements", [])
            written = None if cls.get("denoms") else listed_n(row["row"], [x.get("spread") for x in meas])
            if written:
                ns = {x.get("groupId"): n for x, n in zip(meas, written)}
            kind_of_spread = m.get("dispersionType", "")
            return m.get("title", ""), "\n".join(
                f"{names.get(x.get('groupId'), x.get('groupId'))}: n={ns.get(x.get('groupId'))}; "
                f"{x.get('value')} ({kind_of_spread} {x.get('spread')})" for x in meas)
    raise KeyError(f"row not found: {row['nct']} {row['measure']} {row['row']!r}")


def main():
    if OUT.exists():
        sys.exit(f"{OUT.name} exists; not overwritten")
    rows = load(ROOT / "data" / "rows.json")
    seen = {(r["nct"], r["outcome"]) for name in ("v0/dev_check_sample.json", "dev_check2_sample.json") for r in load(RESULTS / name)}
    seen |= {(r["nct"], r["outcome"]) for name in ("v1/release_sample.csv", "read_while_revising.csv") for r in read_csv(RESULTS / name)}
    pool = [r for r in rows if r["populations"] and (r["nct"], r["outcome"]) not in seen]
    sample = random.Random(4).sample(pool, 100)
    study = records({r["nct"] for r in sample})

    wb = Workbook()
    ws = wb.active
    ws.title = "Instructions"
    ws.column_dimensions["A"].width = 120
    for i, line in enumerate(INSTRUCTIONS.splitlines(), 1):
        c = ws.cell(i, 1, line)
        c.alignment = Alignment(wrap_text=True, vertical="top")
        if i == 1:
            c.font = Font(bold=True, size=13)
    sh = wb.create_sheet("Rows")
    sh.append(HEAD)
    log = []
    for n, r in enumerate(sample, 1):
        title, fig = figures(r, study[r["nct"]])
        where = ("Baseline measure: " if r["measure"].startswith("baseline") else "Outcome measure: ") + title
        sh.append([n, r["nct"], "open record", NAMES[r["outcome"]], TYPES[r["vtype"]], where,
                   r["row"] or "(the table has a single row)", f"{r['registry_unit']} -> {r['unit']}", SOURCE[r["source"]], fig,
                   round(r["sd"], 3), r["n"], None, None, None,
                   r["follow_up"], None, r["setting"] or "not applicable", None, "; ".join(r["populations"]), None])
        link = sh.cell(n + 1, 3)
        link.hyperlink = f"https://clinicaltrials.gov/study/{r['nct']}?tab=results"
        link.style = "Hyperlink"
        log.append({"row": n, "nct": r["nct"], "outcome": r["outcome"], "vtype": r["vtype"], "source": r["source"],
                    "setting": r["setting"], "follow_up": r["follow_up"], "sd": round(r["sd"], 3), "unit": r["unit"], "n": r["n"]})
    for col, width in zip("ABCDEFGHIJKLMNOPQRSTU", (7, 13, 12, 18, 16, 40, 26, 22, 22, 55, 10, 9, 14, 30, 20, 18, 12, 18, 12, 26, 14)):
        sh.column_dimensions[col].width = width
    for row in sh.iter_rows():
        for c in row:
            c.alignment = Alignment(wrap_text=True, vertical="top")
    for c in sh[1]:
        c.font = Font(bold=True)
    for row in sh.iter_rows(min_row=2, min_col=13, max_col=15):
        for c in row:
            c.fill = PatternFill("solid", fgColor="FFF2CC")
    dv = DataValidation(type="list", formula1='"Yes,No"', allow_blank=True)
    sh.add_data_validation(dv)
    dv.add("M2:M101")
    side = DataValidation(type="list", formula1='"Yes,No,Cannot tell"', allow_blank=True)
    sh.add_data_validation(side)
    for col in "QSU":
        side.add(f"{col}2:{col}101")
    for row in sh.iter_rows(min_row=2):
        for c in (row[16], row[18], row[20]):
            c.fill = PatternFill("solid", fgColor="DDEBF7")
    sh.freeze_panes = "D2"
    res = wb.create_sheet("Result")
    for line in (["Rows answered", '=COUNTA(Rows!M2:M101)'], ["Yes", '=COUNTIF(Rows!M2:M101,"Yes")'],
                 ["No", '=COUNTIF(Rows!M2:M101,"No")'],
                 ["Decision", '=IF(B1<100,"not finished",IF(B2>=95,"release rule met","release rule NOT met"))']):
        res.append(line)
    for name, col in (("Follow-up: No", "Q"), ("Setting: No", "S"), ("Populations: No", "U")):
        res.append([name + " (secondary)", f'=COUNTIF(Rows!{col}2:{col}101,"No")'])
    res.column_dimensions["A"].width = 20
    res.column_dimensions["B"].width = 28
    OUT.parent.mkdir(exist_ok=True)
    wb.save(OUT)
    write_csv(RESULTS / "release_sample.csv", log)
    print("wrote", OUT.name, len(sample), "rows from a pool of", len(pool))


if __name__ == "__main__":
    main()
