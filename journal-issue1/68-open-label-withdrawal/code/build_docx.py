"""Rebuild manuscript.docx and supplement.docx from the markdown (adapted from study 37)."""
import pathlib, re
from docx import Document
from docx.shared import Pt, Inches

ROOT = pathlib.Path(__file__).resolve().parent.parent


def runs(par, text):
    for i, part in enumerate(re.split(r"\*\*", text)):
        par.add_run(part.replace("`", "")).bold = bool(i % 2)


def build(name):
    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"; doc.styles["Normal"].font.size = Pt(11)
    for s in doc.sections:
        s.left_margin = s.right_margin = Inches(0.9)
    table = []

    def flush():
        if table:
            cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in table if not set(r.replace("|", "")) <= set("-: ")]
            t = doc.add_table(rows=len(cells), cols=len(cells[0]), style="Light Grid Accent 1")
            for i, row in enumerate(cells):
                for j, c in enumerate(row):
                    par = t.cell(i, j).paragraphs[0]
                    runs(par, c)
                    for r in par.runs:
                        r.font.size = Pt(9)
            table.clear()

    for line in (ROOT / f"{name}.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("|"):
            table.append(line); continue
        flush()
        img = re.match(r"!\[(.*)\]\((.+\.png)\)$", line)
        if img:
            doc.add_picture(str(ROOT / img.group(2)), width=Inches(6.3))
            doc.inline_shapes[-1]._inline.docPr.set("descr", img.group(1))
            continue
        h = re.match(r"(#+) (.*)", line)
        if h:
            doc.add_heading(h.group(2), level=len(h.group(1)) - 1)
        elif line.startswith("- "):
            runs(doc.add_paragraph(style="List Bullet"), line[2:])
        elif line.strip():
            runs(doc.add_paragraph(), line)
    flush()
    doc.save(ROOT / f"{name}.docx")
    print("built", name + ".docx")


build("manuscript")
build("supplement")
