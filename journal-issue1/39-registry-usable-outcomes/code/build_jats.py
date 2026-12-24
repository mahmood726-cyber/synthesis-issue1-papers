"""manuscript.md -> jats/article.xml (JATS 1.3 Journal Publishing). With --check <folder holding NLM's DTD and PMC
Style Checker> the XML is validated and compared with the manuscript.
Adapted from study 33's 13_build_jats.py. ISSN 0000-0000, the article number and the publication date are
PLACEHOLDERS for a preview, not facts; the journal title and publisher are [OWNER TO CONFIRM].

    python -B code/build_jats.py [--check <pmc-tools folder>]
"""
import re
import shutil
import sys
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape

from PIL import Image

PAPER = Path(__file__).resolve().parent.parent
OUT = PAPER / "jats"
md = (PAPER / "manuscript.md").read_text(encoding="utf-8")
IMAGE = r'^!\[(.*?)\]\((figures/(figure\d)\.png) "(.+)"\)$'


def inline(text):
    t = escape(text.replace("`", ""))
    t = re.sub(r"\*\*(.+?)\*\*", r"<bold>\1</bold>", t)
    return re.sub(r"\[(\d+(?:, \d+)*)\]", lambda m: "[" + ", ".join(
        f'<xref ref-type="bibr" rid="r{n}">{n}</xref>' for n in m.group(1).split(", ")) + "]", t)


sections = re.split(r"^## ", md, flags=re.M)
head = [x for x in sections[0].split("\n") if x.strip()]
title, status, authors = head[0].lstrip("# "), head[1].strip("*"), head[2].removeprefix("Authors: ")
S = {x.split("\n", 1)[0].strip(): x.split("\n", 1)[1] for x in sections[1:]}

abstract, keywords = S["Abstract"].split("**Keywords:**")
asec = [f"<sec><title>{a}</title><p>{inline(b)}</p></sec>"
        for a, b in re.findall(r"^\*\*(\w+)\.\*\* (.+)$", abstract, flags=re.M)]
kwd = "".join(f"<kwd>{escape(k.strip())}</kwd>" for k in keywords.strip().split(";"))


def table(rows, number, caption):
    cells = [[c.strip() for c in r.strip("|").split("|")] for r in rows if not re.fullmatch(r"[|\-: ]+", r)]
    h = "".join(f"<th>{inline(c)}</th>" for c in cells[0])
    b = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in cells[1:])
    return (f'<table-wrap id="t{number}" position="float"><label>Table {number}</label><caption><p>{inline(caption)}'
            f"</p></caption><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></table-wrap>")


def blocks(text):
    out, rows, caption, figure = [], [], None, None
    for line in text.split("\n") + [""]:
        if line.startswith("|"):
            rows.append(line)
            continue
        if rows:
            out.append(table(rows, *caption))
            rows, caption = [], None
        if not line.strip():
            continue
        image, tab = re.match(IMAGE, line), re.match(r"\*\*Table (\d+)\. (.*)\*\*$", line)
        if image:
            figure = image
        elif tab:
            caption = tab.groups()
        elif figure and re.match(r"Figure \d+\. ", line):
            number, legend = re.match(r"Figure (\d+)\. (.*)", line).groups()
            name = figure.group(3)
            out.append(f'<fig id="f{number}" position="float"><label>Figure {number}</label><caption><p>'
                       f"{inline(legend)}</p></caption><alt-text>{escape(figure.group(4))}</alt-text>"
                       f'<graphic xlink:href="{name}.tif"/></fig>')
            figure = None
        else:
            out.append(f"<p>{inline(line)}</p>")
    return "".join(out)


def sec(name, sid):
    parts = re.split(r"^### ", S[name], flags=re.M)
    x = f'<sec id="{sid}"><title>{name}</title>{blocks(parts[0])}'
    for i, p in enumerate(parts[1:], 1):
        heading, rest = p.split("\n", 1)
        x += f'<sec id="{sid}-{i}"><title>{inline(heading)}</title>{blocks(rest)}</sec>'
    return x + "</sec>"


body = "".join(sec(n, f"s{i}") for i, n in enumerate(("Introduction", "Methods", "Results", "Discussion"), 1))
D = dict(re.findall(r"^\*\*(.+?)\.\*\* (.+)$", S["Declarations"], flags=re.M))

refs = []
for n, text in re.findall(r"^(\d+)\. (.+)$", S["References"], flags=re.M):
    t = escape(text)
    t = re.sub(r"doi:(10\.\d+/\S+?)(\.?)(?=\s|$)", r'doi:<pub-id pub-id-type="doi">\1</pub-id>\2', t)
    t = re.sub(r"PMID: (\d+)", r'PMID: <pub-id pub-id-type="pmid">\1</pub-id>', t)
    refs.append(f'<ref id="r{n}"><label>{n}</label><mixed-citation publication-type="journal">{t}</mixed-citation></ref>')

licence = "https://creativecommons.org/licenses/by/4.0/"
xml = f'''<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE article PUBLIC "-//NLM//DTD JATS (Z39.96) Journal Publishing DTD v1.3 20210610//EN" "https://jats.nlm.nih.gov/publishing/1.3/JATS-journalpublishing1-3.dtd">
<!-- PREVIEW. ISSN, article number and publication date are placeholders, not facts. -->
<article xmlns:xlink="http://www.w3.org/1999/xlink" xmlns:ali="http://www.niso.org/schemas/ali/1.0/" article-type="research-article" dtd-version="1.3" xml:lang="en">
<front>
<journal-meta><journal-id journal-id-type="publisher-id">preview</journal-id>
<journal-title-group><journal-title>[OWNER TO CONFIRM: journal title]</journal-title></journal-title-group>
<issn publication-format="electronic">0000-0000</issn>
<publisher><publisher-name>[OWNER TO CONFIRM: publisher]</publisher-name></publisher></journal-meta>
<article-meta>
<article-id pub-id-type="publisher-id">paper-39</article-id>
<article-categories><subj-group subj-group-type="heading"><subject>Original research</subject></subj-group></article-categories>
<title-group><article-title>{inline(title)}</article-title></title-group>
<contrib-group><contrib contrib-type="author"><collab>{escape(authors)}</collab></contrib></contrib-group>
<author-notes><fn fn-type="coi-statement"><p><bold>Competing interests:</bold> {inline(D["Competing interests"])}</p></fn></author-notes>
<pub-date date-type="pub" publication-format="electronic" iso-8601-date="2026-12-17"><day>17</day><month>12</month><year>2026</year></pub-date>
<pub-date date-type="collection" publication-format="electronic"><year>2026</year></pub-date>
<volume>1</volume><issue>1</issue><elocation-id>PREVIEW-39</elocation-id>
<permissions><copyright-statement>© 2026 [OWNER TO CONFIRM: authors]</copyright-statement><copyright-year>2026</copyright-year><copyright-holder>[OWNER TO CONFIRM: authors]</copyright-holder>
<license license-type="open-access" xlink:href="{licence}"><ali:license_ref>{licence}</ali:license_ref><license-p>[OWNER TO CONFIRM: licence]. Proposed: <ext-link ext-link-type="uri" xlink:href="{licence}">{licence}</ext-link>.</license-p></license></permissions>
<abstract>{"".join(asec)}</abstract>
<kwd-group kwd-group-type="author">{kwd}</kwd-group>
<funding-group><funding-statement>{inline(D["Funding"])}</funding-statement></funding-group>
</article-meta>
<notes><p><bold>Status:</bold> {inline(status)}</p></notes>
</front>
<body>{body}</body>
<back>
<sec sec-type="data-availability" id="das"><title>Data and code availability</title><p>{inline(D["Data and code availability"])}</p></sec>
<sec id="ethics"><title>Ethics</title><p>{inline(D["Ethics"])}</p></sec>
<sec id="ai"><title>Use of AI</title><p>{inline(D["Use of AI"])}</p></sec>
<app-group><app id="app1"><title>Supplementary material</title><supplementary-material id="sm1" xlink:href="supplement.docx"><label>Supplement</label><caption><p>STROBE items, deviations and interpretations, and file hashes.</p></caption></supplementary-material></app></app-group>
<ref-list><title>References</title>{"".join(refs)}</ref-list>
</back>
</article>
'''
OUT.mkdir(exist_ok=True)
(OUT / "article.xml").write_text(xml, encoding="utf-8", newline="\n")
figs = [m.group(3) for m in re.finditer(IMAGE, md, flags=re.M)]
for name in figs:
    Image.open(PAPER / "figures" / f"{name}.png").convert("RGB").save(OUT / f"{name}.tif", compression="tiff_lzw",
                                                                     dpi=(300, 300))
shutil.copy(PAPER / "supplement.docx", OUT / "supplement.docx")
print("jats/article.xml written;", len(refs), "references,", xml.count("<table-wrap "), "tables,", len(figs), "figures")

if "--check" in sys.argv:
    from lxml import etree

    tools = Path(sys.argv[sys.argv.index("--check") + 1]).resolve()
    dtd_file = next(tools.rglob("JATS-journalpublishing1-3.dtd"))
    path = str(OUT / "article.xml")
    dtd = etree.DTD(str(dtd_file))
    tree = etree.parse(path, etree.XMLParser(load_dtd=False, no_network=True))
    valid = dtd.validate(tree)
    text = re.sub(r'(<!DOCTYPE article PUBLIC "[^"]*") "[^"]*"', lambda m: f'{m.group(1)} "{dtd_file.as_uri()}"', xml)
    style = etree.XSLT(etree.parse(str(next(tools.rglob("nlm-stylechecker.xsl")))))

    def run(t):
        doc = etree.fromstring(t.encode("utf-8"), etree.XMLParser(load_dtd=True, no_network=True)).getroottree()
        return style(doc, style=etree.XSLT.strparam("article")).getroot()

    res = run(text)
    found = {k: [" ".join("".join(e.xpath(".//text()[not(ancestor::tlink)]")).split()) for e in res.iter(k)]
             for k in ("error", "warning")}
    control = len(list(run(re.sub(r"<(?:issn|elocation-id)[ >][^<]*</(?:issn|elocation-id)>", "", text)).iter("error")))
    num = lambda t: Counter(re.findall(r"\d+(?:[.,]\d+)*", t))
    plain = " ".join(tree.getroot().xpath("//text()"))
    src = re.sub(IMAGE, lambda m: m.group(4), md[md.index("## Abstract"):], flags=re.M)
    src = re.sub(r"^\d+\. ", "", src, flags=re.M)
    missing = num(src) - num(plain)
    report = [f"DTD {'valid' if valid else 'INVALID'}",
              f"PMC Style Checker ran: {next(res.iter('article'), None) is not None}; errors {len(found['error'])}, "
              f"warnings {len(found['warning'])}",
              f"negative control (ISSN and article number removed): {control} errors",
              f"numbers in the manuscript missing from the XML: {dict(missing)}"]
    report += [f"  DTD: {e.message[:200]}" for e in list(dtd.error_log)[:10]]
    report += [f"  {k}: {m[:300]}" for k in found for m in found[k]]
    (OUT / "validation.txt").write_text("\n".join(report) + "\n", encoding="utf-8")
    print("\n".join(report))
    sys.exit(0 if valid and control and not found["error"] and not found["warning"] and not missing else 1)
