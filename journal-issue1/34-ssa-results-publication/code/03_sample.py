"""Draw the human linkage-check sample (PROTOCOL.md section 7 as changed by AMENDMENT_1.md) and write two workbooks.
Answer cells are written empty; nothing here fills them. No sponsor group or study result is written to the workbooks."""
import json, random, re, time, urllib.parse, urllib.request
import openpyxl
from openpyxl.styles import Alignment, Font, PatternFill
from openpyxl.worksheet.datavalidation import DataValidation
from outcomes import build
from trials import add_months, ROOT
OUT = ROOT / "linkage_check"
SEED = 20261216
PARTS = {1: "Part1_linkage_check.xlsx", 2: "Part2_linkage_check.xlsx"}
A_ANS = ["ANSWER (yes / no / unsure)", "PMID of the article that convinced you", "minutes", "notes"]
B_ANS = ["ANSWER (found / not found / unsure)", "PMID or DOI", "publication date", "minutes", "notes"]

def draw(trials):
    """Precision: 40 trials from those with a link and no posted results within 36 months.
    Recall: trials with neither; 18 industry and 34 non-industry. Part 1 takes 9 of each, Part 2 the rest; shuffled within part."""
    ts = sorted((t for t in trials if t["in_ssa"]), key=lambda t: t["nct"])
    rng = random.Random(SEED)
    precision = rng.sample([t for t in ts if t["S3"] and not t["P"]], 40)
    s4 = [t for t in ts if t["S4"]]
    ind = rng.sample([t for t in s4 if t["group"] == "Industry"], 18)
    non = rng.sample([t for t in s4 if t["group"] != "Industry"], 34)
    first, second = ind[:9] + non[:9], ind[9:] + non[9:]
    rng.shuffle(first); rng.shuffle(second)
    return precision, first, second

def safe(s):
    s = " ".join(str(s).split())
    return "'" + s if s[:1] in ("=", "+", "-", "@") else s

def pubmed_hits(query):
    url = "https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?" + urllib.parse.urlencode({"db": "pubmed", "retmode": "json", "retmax": 0, "term": query, "tool": "registry-research-client"})
    for k in range(6):
        time.sleep(0.5 + 3 * k)
        try:
            return int(json.load(urllib.request.urlopen(urllib.request.Request(url, headers={"User-Agent": "registry-research-client"}), timeout=60))["esearchresult"]["count"])
        except Exception:
            if k == 5: raise

def pubmed_link(t):
    """A starting search: the narrowest of a fixed list of queries that returns at least one record. Cached so rebuilds are identical."""
    cache_file = OUT / "pubmed_queries.json"
    cache = json.loads(cache_file.read_text(encoding="utf-8")) if cache_file.exists() else {}
    if t["nct"] not in cache:
        words = lambda x, n: "(" + " ".join(re.sub(r"[^\w\s-]", " ", x).split()[:n]) + ")"
        iv = [words(x, 6) for x in t["interventions"][:1]]; cond = t["conditions"][:1]
        place = ["(" + " OR ".join(f'"{c}"' for c in t["countries"][:8]) + ")"] if t["countries"] else []
        cd = [words(x, 6) for x in cond]; short = [words(x, 2) for x in cond]; title = [words(t["title"], 3)]
        for parts in (iv + cd + place, cd + place, iv + place, short + place, cd, title, place):
            q = " AND ".join(p for p in parts if p != "()")
            if q and pubmed_hits(q): break
        cache[t["nct"]] = q
        cache_file.write_text(json.dumps(cache, indent=1, ensure_ascii=False), encoding="utf-8")
    return "https://pubmed.ncbi.nlm.nih.gov/?" + urllib.parse.urlencode({"term": cache[t["nct"]]})

def scholar_link(t):
    return "https://scholar.google.com/scholar?" + urllib.parse.urlencode({"q": " ".join(t["title"].split())})

def sheet(wb, name, header, rows, widths, answers=(), choices=None):
    ws = wb.create_sheet(name)
    ws.append(header)
    for r in rows:
        ws.append([v[0] if isinstance(v, tuple) else v for v in r])
        for c, v in enumerate(r, 1):
            if isinstance(v, tuple):
                cell = ws.cell(ws.max_row, c); cell.hyperlink = v[1]; cell.style = "Hyperlink"
    for row in ws.iter_rows():
        for cell in row: cell.alignment = Alignment(wrap_text=True, vertical="top")
    for i, w in enumerate(widths):
        ws.column_dimensions[openpyxl.utils.get_column_letter(i + 1)].width = w
    for c, h in enumerate(header, 1):
        ws.cell(1, c).font = Font(bold=True)
        if h in answers:
            ws.cell(1, c).fill = PatternFill("solid", fgColor="FFE699")
            for r in range(2, ws.max_row + 1): ws.cell(r, c).fill = PatternFill("solid", fgColor="FFF9E6")
    ws.freeze_panes = "C2"
    if choices:
        col = openpyxl.utils.get_column_letter(header.index(answers[0]) + 1)
        dv = DataValidation(type="list", formula1=f'"{choices}"', allow_blank=True, showErrorMessage=True, error="Choose one of: " + choices)
        ws.add_data_validation(dv); dv.add(f"{col}2:{col}{ws.max_row}")
    return ws

def instructions(wb, part, lines):
    ws = wb.active; ws.title = "Instructions"
    ws.column_dimensions["A"].width = 115
    for line in lines:
        ws.append([line.lstrip("#").strip() if line.startswith("#") else line])
        cell = ws.cell(ws.max_row, 1); cell.alignment = Alignment(wrap_text=True, vertical="top")
        if line.startswith("#"): cell.font = Font(bold=True, size=13)

from instructions_text import INTRO, EXAMPLE_A, A_TEXT, EXAMPLE_B, B_TEXT, END

def base(t):
    return [(t["nct"], "https://clinicaltrials.gov/study/" + t["nct"]), safe(t["title"]), safe("; ".join(t["conditions"])), safe("; ".join(dict.fromkeys(t["interventions"])))]

def b_rows(ts, start):
    return [[i, *base(t), safe("; ".join(t["countries"])), safe("; ".join(t["officials"])), t["pcd"].isoformat(), add_months(t["pcd"], 36).isoformat(),
             ("PubMed search", pubmed_link(t)), ("Google Scholar search", scholar_link(t))] + [None] * len(B_ANS) for i, t in enumerate(ts, start)]

def filled(path):
    wb = openpyxl.load_workbook(path, read_only=True)
    for ws in wb:
        rows = ws.iter_rows(values_only=True)
        head = list(next(rows, []))
        cols = [i for i, h in enumerate(head) if h in A_ANS + B_ANS]
        if cols and any(len(r) > i and str(r[i] or "").strip() for r in rows for i in cols): return True
    return False

def main():
    for name in PARTS.values():
        if (OUT / name).exists() and filled(OUT / name): raise SystemExit(f"{name} has entries; not overwriting")
    _, trials, _, arts = build()
    precision, first, second = draw(trials)
    bhead = ["row", "trial number", "title", "conditions", "interventions", "countries", "investigators", "window from", "window to", "PubMed search", "Google Scholar search"] + B_ANS
    bwidth = [6, 14, 45, 22, 26, 18, 20, 12, 12, 14, 16, 20, 18, 14, 8, 30]
    for part, name in PARTS.items():
        wb = openpyxl.Workbook()
        rows_text = "rows 1 to 18, about 55 minutes" if part == 1 else "rows 19 to 52, about 1 hour 40 minutes"
        head = [f"# Checking trial results: Part {part} of 2 (about 2 hours, including reading)",
                "Part 1 and Part 2 are separate files. One person or two people may do them. Each file is complete on its own."]
        blocks = ([A_TEXT, EXAMPLE_A] if part == 1 else []) + [B_TEXT.replace("ROWS", rows_text), EXAMPLE_B]
        body = "\n".join(blocks).split("\n")
        instructions(wb, part, head + INTRO.split("\n") + body + END.split("\n"))
        if part == 1:
            sheet(wb, "A_trials", ["trial row", "trial number", "title", "conditions", "interventions", "articles listed"] + A_ANS,
                  [[i, *base(t), len(t["cands"])] + [None] * len(A_ANS) for i, t in enumerate(precision, 1)],
                  [8, 14, 55, 25, 30, 9, 20, 18, 8, 35], answers=A_ANS, choices="yes,no,unsure")
            sheet(wb, "A_articles", ["trial row", "PMID", "article title", "journal", "date"],
                  [[i, (p, f"https://pubmed.ncbi.nlm.nih.gov/{p}/"), safe(arts[p]["title"]), safe(arts[p]["journal"]), arts[p]["date"].isoformat()]
                   for i, t in enumerate(precision, 1) for p in t["cands"]], [8, 11, 90, 35, 12])
        ts, start = (first, 1) if part == 1 else (second, 19)
        sheet(wb, "B_search", bhead, b_rows(ts, start), bwidth, answers=B_ANS, choices="found,not found,unsure")
        wb.save(OUT / name)
    n = [len(t["cands"]) for t in precision]
    print("precision articles", sum(n), "max", max(n), "| recall", len(first), len(second))

if __name__ == "__main__":
    main()
