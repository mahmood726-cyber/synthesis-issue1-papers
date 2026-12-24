"""Location of the academic and other lead sponsors: an AI draft that a person must verify.
`python code/sponsor_country.py` makes sponsor_country/sponsor_location_check.xlsx once (never overwrites).
read() returns the person's answers; until every row is answered nothing is analysed and nothing reaches the paper."""
import collections, pathlib
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
from trials import load, ROOT

FOLDER = ROOT / "sponsor_country"
SHEET = FOLDER / "sponsor_location_check.xlsx"
SSA_, OUT_, UNC = "sub-Saharan Africa", "outside sub-Saharan Africa", "unclear"
CATEGORIES = [SSA_, OUT_, UNC]
ANSWER = "YOUR ANSWER"

# The AI draft, by position in the alphabetical list of the 485 sponsor names. Every name not listed here was drafted "outside".
DRAFT_SSA = """7 12 13 16 19 23 30 31 34 38 44 45 56 60 62 64 65 66 67 68 70 74 90 93 116 123 146 157 159 162 166 172 187 188 189 192 195 196 197
199 200 201 202 210 211 212 213 215 216 224 231 232 236 237 244 245 248 249 250 259 260 262 266 268 269 271 284 304 305 311 319 323 325 328 330 342
346 350 368 372 375 376 388 391 392 396 406 413 414 417 420 422 424 425 427 432 437 445 448 452 458 459 460 461 462 463 479 480 484 485"""
DRAFT_PERSON = """8 9 15 20 24 25 26 28 29 32 39 46 53 69 86 87 89 91 94 95 96 97 103 108 111 117 118 121 130 137 148 154 158 178 179 180 181 194 204
217 218 219 220 239 258 267 274 280 281 285 286 287 288 289 290 291 292 302 306 307 308 312 315 316 320 322 332 335 336 337 338 360 364 369 467 469 476 477"""
DRAFT_UNSURE = "18 21 22 57 61 81 112 131 277 293 314 334"
NAMES_EXPECTED = 485

def sponsors():
    _, trials, _ = load()
    by = collections.defaultdict(list)
    for t in trials:
        if t["in_ssa"] and t["group"] == "Academic and other": by[t["sponsor"]].append(t)
    return dict(sorted(by.items()))

def make():
    if SHEET.exists(): raise SystemExit("the sheet exists; not overwriting")
    by = sponsors()
    assert len(by) == NAMES_EXPECTED, "the sponsor list changed: the draft positions no longer apply"
    ssa, person, unsure = ({int(v) for v in s.split()} for s in (DRAFT_SSA, DRAFT_PERSON, DRAFT_UNSURE))
    assert not (ssa & person or ssa & unsure or person & unsure)
    rows = []
    for i, (name, ts) in enumerate(by.items(), 1):
        draft = SSA_ if i in ssa else UNC if i in person or i in unsure else OUT_
        note = "a person's name: look for an organisation on the record" if i in person else "name does not settle it" if i in unsure else ""
        countries = collections.Counter(c for t in ts for c in t["countries"])
        hint = ", ".join(c for c, _ in countries.most_common(4)) + (" and others" if len(countries) > 4 else "")
        rows.append((draft, name, len(ts), hint, "https://clinicaltrials.gov/study/" + min(t["nct"] for t in ts), note))
    order = {UNC: 0, SSA_: 1, OUT_: 2}  # the hardest rows first
    rows.sort(key=lambda r: (order[r[0]], r[1].lower()))
    wb = openpyxl.Workbook(); ws = wb.active; ws.title = "sponsors"
    ws.append(["row", "lead sponsor", "trials", "countries of the trial sites (hint only)", "one registry record", "AI draft (unverified)", "AI note", ANSWER, "your comment"])
    for n, (draft, name, k, hint, url, note) in enumerate(rows, 1):
        ws.append([n, name, k, hint, url, draft, note, None, None])
        ws.cell(n + 1, 2).data_type = "s"; ws.cell(n + 1, 5).hyperlink = url
        ws.cell(n + 1, 8).fill = PatternFill("solid", fgColor="FFF2CC")
    for col, width in zip("ABCDEFGHI", (5, 62, 6, 38, 44, 26, 34, 28, 30)): ws.column_dimensions[col].width = width
    for c in ws[1]: c.font = Font(bold=True); c.alignment = Alignment(wrap_text=True, vertical="top")
    ws.freeze_panes = "C2"
    dv = DataValidation(type="list", formula1='"agree,' + ",".join(CATEGORIES) + '"', allow_blank=True)
    ws.add_data_validation(dv); dv.add(f"H2:H{len(rows) + 1}")
    FOLDER.mkdir(exist_ok=True); wb.save(SHEET)
    print(len(rows), "rows;", collections.Counter(r[0] for r in rows))

def read(path=SHEET):
    """{'status': 'pending', ...} until every row is answered, then the verified location of each sponsor name."""
    ws = openpyxl.load_workbook(path, read_only=True)["sponsors"]
    rows = ws.iter_rows(values_only=True); head = list(next(rows))
    out, filled, changed, total = {}, 0, 0, 0
    for r in rows:
        v = dict(zip(head, r))
        if not v.get("lead sponsor"): continue
        total += 1
        a = str(v[ANSWER] or "").strip().lower()
        if a == "agree": a = v["AI draft (unverified)"].lower()
        match = [c for c in CATEGORIES if c.lower() == a]
        if not match: continue
        filled += 1; changed += match[0] != v["AI draft (unverified)"]
        out[str(v["lead sponsor"])] = match[0]
    if filled < total or total != NAMES_EXPECTED: return {"status": "pending", "filled": filled, "rows": total}
    return {"status": "done", "rows": total, "changed_from_draft": changed, "location": out}

if __name__ == "__main__":
    make()
