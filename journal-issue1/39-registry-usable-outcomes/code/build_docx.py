"""Rebuild the .docx files from markdown (headings, paragraphs, lists, tables, images with alt text)."""
import re

from docx import Document
from docx.shared import Inches, Pt

from common import HUMAN, ROOT


def runs(par, text):
    for i, part in enumerate(re.split(r"\*\*", text)):
        par.add_run(part.replace("`", "")).bold = bool(i % 2)


def build(src):
    doc = Document()
    doc.styles["Normal"].font.name = "Calibri"
    doc.styles["Normal"].font.size = Pt(11)
    for s in doc.sections:
        s.left_margin = s.right_margin = Inches(0.9)
    table = []

    def flush():
        if table:
            rows = [r for r in table if not set(r.replace("|", "")) <= set("-: ")]
            cells = [[x.strip() for x in r.strip().strip("|").split("|")] for r in rows]
            t = doc.add_table(rows=len(cells), cols=len(cells[0]), style="Light Grid Accent 1")
            for i, row in enumerate(cells):
                for j, x in enumerate(row):
                    t.cell(i, j).text = ""
                    runs(t.cell(i, j).paragraphs[0], x)
                    for r in t.cell(i, j).paragraphs[0].runs:
                        r.font.size = Pt(9)
            table.clear()

    for line in src.read_text(encoding="utf-8").splitlines():
        if line.startswith("|"):
            table.append(line)
            continue
        flush()
        h = re.match(r"(#+) (.*)", line)
        img = re.match(r'!\[(.*?)\]\((\S+) "(.*)"\)$', line)
        if h:
            doc.add_heading(h.group(2), level=len(h.group(1)) - 1)
        elif img:
            pic = doc.add_picture(str(src.parent / img.group(2)), width=Inches(6.4))
            pic._inline.docPr.set("descr", img.group(3))
            pic._inline.docPr.set("title", img.group(1))
        elif line.startswith("- "):
            runs(doc.add_paragraph(style="List Bullet"), line[2:])
        elif line.strip():
            runs(doc.add_paragraph(), line)
    flush()
    out = src.with_suffix(".docx")
    doc.save(out)
    print("built", out.name)


if __name__ == "__main__":
    for f in (ROOT / "manuscript.md", ROOT / "supplement.md", HUMAN / "INSTRUCTIONS.md"):
        build(f)
