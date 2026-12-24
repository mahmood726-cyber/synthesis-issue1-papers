"""Build manuscript.docx from manuscript.md (headings, paragraphs with **bold**/`code`, pipe tables, code blocks).
No content is rewritten. Usage: python code/build_docx.py"""
import re, sys
from pathlib import Path
from docx import Document
from docx.shared import Pt
ROOT = Path(__file__).resolve().parents[1]
lines = (ROOT / "manuscript.md").read_text(encoding="utf-8").split("\n")
doc = Document()
doc.styles["Normal"].font.name = "Calibri"; doc.styles["Normal"].font.size = Pt(11)
def runs(par, text, mono=False):
    for part in re.split(r"(\*\*[^*]+\*\*|`[^`]+`)", text):
        if not part: continue
        if part.startswith("**"): r = par.add_run(part[2:-2]); r.bold = True
        elif part.startswith("`"): r = par.add_run(part[1:-1]); r.font.name = "Consolas"
        else: r = par.add_run(part)
        if mono: r.font.name = "Consolas"; r.font.size = Pt(8)
i = 0; tables = 0
while i < len(lines):
    ln = lines[i]
    if not ln.strip(): i += 1; continue
    if ln.startswith("```"):
        body = []; i += 1
        while not lines[i].startswith("```"): body.append(lines[i]); i += 1
        i += 1; runs(doc.add_paragraph(), "\n".join(body), mono=True); continue
    m = re.match(r"(#{1,3})\s+(.*)", ln)
    if m: doc.add_heading(m[2], level=len(m[1]) - (0 if len(m[1]) > 1 else 0)); i += 1; continue
    if ln.startswith("|") and i + 1 < len(lines) and re.match(r"^\|[\s:|-]+\|?\s*$", lines[i + 1]):
        rows = []
        while i < len(lines) and lines[i].startswith("|"):
            if not re.match(r"^\|[\s:|-]+\|?\s*$", lines[i]): rows.append([c.strip() for c in lines[i].strip().strip("|").split("|")])
            i += 1
        t = doc.add_table(rows=len(rows), cols=len(rows[0])); t.style = "Table Grid"; tables += 1
        for r, row in enumerate(rows):
            for c, val in enumerate(row):
                cell = t.cell(r, c); cell.text = ""; runs(cell.paragraphs[0], val)
                for run in cell.paragraphs[0].runs:
                    run.font.size = Pt(9); run.bold = run.bold or r == 0
        doc.add_paragraph(); continue
    runs(doc.add_paragraph(), ln); i += 1
out = ROOT / "manuscript.docx"; doc.save(out)
print(f"wrote {out.name}: {len(doc.paragraphs)} paragraphs, {tables} tables")
