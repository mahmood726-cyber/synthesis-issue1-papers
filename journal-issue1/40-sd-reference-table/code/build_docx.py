"""Rebuild manuscript.docx and supplement.docx from the markdown (headings, paragraphs, lists, tables)."""
import re

from docx import Document
from docx.shared import Pt, Inches

from common import ROOT


def runs(par, text):
    for i, part in enumerate(re.split(r"\*\*", text)):
        par.add_run(part.replace("`", "")).bold = bool(i % 2)


def build(name):
    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(11)
    for s in doc.sections:
        s.left_margin = s.right_margin = Inches(0.9)
    table = []

    def flush():
        if table:
            rows = [r for r in table if not set(r.replace("|", "")) <= set("-: ")]
            cells = [[c.strip() for c in r.strip().strip("|").split("|")] for r in rows]
            t = doc.add_table(rows=len(cells), cols=len(cells[0]), style="Light Grid Accent 1")
            for i, row in enumerate(cells):
                for j, c in enumerate(row):
                    t.cell(i, j).text = ""
                    runs(t.cell(i, j).paragraphs[0], c)
                    for r in t.cell(i, j).paragraphs[0].runs:
                        r.font.size = Pt(9)
            table.clear()

    for line in (ROOT / f"{name}.md").read_text(encoding="utf-8").splitlines():
        if line.startswith("|"):
            table.append(line)
            continue
        flush()
        h = re.match(r"(#+) (.*)", line)
        if h:
            doc.add_heading(h.group(2), level=len(h.group(1)) - 1)
        elif re.match(r"!\[(.*)\]\((.+)\)$", line):
            alt, path = re.match(r"!\[(.*)\]\((.+)\)$", line).groups()
            doc.add_picture(str(ROOT / path), width=Inches(6.0))
            doc.inline_shapes[-1]._inline.docPr.set("descr", alt)  # alt text
        elif line.startswith("- "):
            runs(doc.add_paragraph(style="List Bullet"), line[2:])
        elif line.strip():
            runs(doc.add_paragraph(), line)  # numbered references keep their typed numbers
    flush()
    doc.save(ROOT / f"{name}.docx")
    print("built", name + ".docx")


if __name__ == "__main__":
    build("manuscript")
    build("supplement")
