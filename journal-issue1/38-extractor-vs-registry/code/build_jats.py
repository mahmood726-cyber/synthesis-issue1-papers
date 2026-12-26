"""manuscript.md -> jats/article.xml (JATS 1.3 Journal Publishing), plus jats/validation.txt and jats/fidelity.txt with --check.
Adapted from study 39's build_jats.py (itself from study 33). Paper 38 has no figures and no supplement file.
ISSN 0000-0000, the article number and the publication date are PLACEHOLDERS for a preview, not facts; journal title,
publisher, authors, licence are [OWNER TO CONFIRM].

    python -B code/build_jats.py [--check <pmc-tools folder>]
"""
import re
import sys
from collections import Counter
from pathlib import Path
from xml.sax.saxutils import escape

PAPER = Path(__file__).resolve().parent.parent
OUT = PAPER / "jats"
md = (PAPER / "manuscript.md").read_text(encoding="utf-8")


def inline(text):
    t = escape(text.replace("`", ""))
    t = re.sub(r"\*\*(.+?)\*\*", r"<bold>\1</bold>", t)
    return re.sub(r"\[(\d+(?:, \d+)*)\]", lambda m: "[" + ", ".join(
        f'<xref ref-type="bibr" rid="r{n}">{n}</xref>' for n in m.group(1).split(", ")) + "]", t)


sections = re.split(r"^## ", md, flags=re.M)
head = [x for x in sections[0].split("\n") if x.strip()]
title = head[0].lstrip("# ")
authors_line = head[1]
status = re.sub(r"^\*\*Article type:\*\*\s*", "", head[2]).strip()
keywords = re.sub(r"^\*\*Keywords:\*\*\s*", "", head[3]).strip().rstrip(".")
S = {x.split("\n", 1)[0].strip(): x.split("\n", 1)[1] for x in sections[1:]}

asec = [f"<sec><title>{a}</title><p>{inline(b)}</p></sec>"
        for a, b in re.findall(r"^\*\*(\w+)\.\*\* (.+)$", S["Abstract"], flags=re.M)]
kwd = "".join(f"<kwd>{escape(k.strip())}</kwd>" for k in keywords.split(";"))


def table(rows, number, caption):
    cells = [[c.strip() for c in r.strip("|").split("|")] for r in rows if not re.fullmatch(r"[|\-: ]+", r)]
    h = "".join(f"<th>{inline(c)}</th>" for c in cells[0])
    b = "".join("<tr>" + "".join(f"<td>{inline(c)}</td>" for c in r) + "</tr>" for r in cells[1:])
    return (f'<table-wrap id="t{number}" position="float"><label>Table {number}</label><caption><p>{inline(caption)}'
            f"</p></caption><table><thead><tr>{h}</tr></thead><tbody>{b}</tbody></table></table-wrap>")


def blocks(text):
    out, rows, caption, code = [], [], None, None
    for line in text.split("\n") + [""]:
        if code is not None:
            if line.startswith("```"):
                out.append("<preformat>" + escape("\n".join(code)) + "</preformat>")
                code = None
            else:
                code.append(line)
            continue
        if line.startswith("```"):
            code = []
            continue
        if line.startswith("|"):
            rows.append(line)
            continue
        if rows:
            out.append(table(rows, *caption))
            rows, caption = [], None
        if not line.strip():
            continue
        tab = re.match(r"\*\*Table (A?\d+)\.\*\* (.*)$", line)
        if tab:
            caption = tab.groups()
        else:
            out.append(f"<p>{inline(line)}</p>")
    return "".join(out)


body = "".join(f'<sec id="s{i}"><title>{n}</title>{blocks(S[n])}</sec>'
               for i, n in enumerate(("Introduction", "Methods", "Results", "Discussion"), 1))
D = {}
for line in S["Declarations"].split("\n"):
    for k, v in re.findall(r"\*\*(.+?)\.\*\* (.+?)(?=\s{2}\*\*|$)", line):
        D[k] = v.strip()
refs = []
for n, text in re.findall(r"^(\d+)\. (.+)$", S["References"], flags=re.M):
    t = escape(text)
    t = re.sub(r"doi:(10\.\d+/\S+?)(\.?)(?=\s|$)", r'doi:<pub-id pub-id-type="doi">\1</pub-id>\2', t)
    t = re.sub(r"PMID (\d+)", r'PMID <pub-id pub-id-type="pmid">\1</pub-id>', t)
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
<article-id pub-id-type="publisher-id">paper-38</article-id>
<article-categories><subj-group subj-group-type="heading"><subject>Original research</subject></subj-group></article-categories>
<title-group><article-title>{inline(title)}</article-title></title-group>
<contrib-group><contrib contrib-type="author"><collab>{escape(authors_line)}</collab></contrib></contrib-group>
<author-notes><fn fn-type="coi-statement"><p><bold>Competing interests:</bold> {inline(D["Competing interests"])}</p></fn></author-notes>
<pub-date date-type="pub" publication-format="electronic" iso-8601-date="2026-12-25"><day>25</day><month>12</month><year>2026</year></pub-date>
<pub-date date-type="collection" publication-format="electronic"><year>2026</year></pub-date>
<volume>1</volume><issue>1</issue><elocation-id>PREVIEW-38</elocation-id>
<permissions><copyright-statement>© 2026 [OWNER TO CONFIRM: authors]</copyright-statement><copyright-year>2026</copyright-year><copyright-holder>[OWNER TO CONFIRM: authors]</copyright-holder>
<license license-type="open-access" xlink:href="{licence}"><ali:license_ref>{licence}</ali:license_ref><license-p>[OWNER TO CONFIRM: licence]. Proposed: <ext-link ext-link-type="uri" xlink:href="{licence}">{licence}</ext-link>.</license-p></license></permissions>
<abstract>{"".join(asec)}</abstract>
<kwd-group kwd-group-type="author">{kwd}</kwd-group>
<funding-group><funding-statement>{inline(D["Funding"])}</funding-statement></funding-group>
</article-meta>
<notes><p><bold>Article type:</bold> {inline(status)}</p></notes>
</front>
<body>{body}</body>
<back>
<sec sec-type="data-availability" id="das"><title>Data and code availability</title><p>{inline(D["Data and code"])}</p></sec>
<sec id="ethics"><title>Ethics</title><p>{inline(D["Ethics"])}</p></sec>
<sec id="ai"><title>Use of AI</title><p>{inline(D["Use of AI"])}</p></sec>
<app-group><app id="app1"><title>Appendix</title>{blocks(S["Appendix"])}</app></app-group>
<ref-list><title>References</title>{"".join(refs)}</ref-list>
</back>
</article>
'''
OUT.mkdir(exist_ok=True)
(OUT / "article.xml").write_text(xml, encoding="utf-8", newline="\n")
print("jats/article.xml written;", len(refs), "references,", xml.count("<table-wrap "), "tables")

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
    src = md[md.index("## Abstract"):]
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

    # fidelity: counts manuscript / JATS
    root = tree.getroot()
    cnt = lambda a, b: f"{a}/{b}" + ("" if a == b else " MISMATCH")
    m_head = len(re.findall(r"^## ", md, flags=re.M))
    m_tab = len(re.findall(r"^\*\*Table A?\d+\.\*\*", md, flags=re.M))
    m_rows = sum(1 for l in md.split("\n") if l.startswith("|") and not re.fullmatch(r"[|\-: ]+", l))
    m_hdr_rows = len(re.findall(r"^\*\*Table A?\d+\.\*\*", md, flags=re.M))
    j_tab = len(root.xpath("//table-wrap"))
    j_rows = len(root.xpath("//table-wrap//tr"))
    m_refs = len(re.findall(r"^\d+\. ", S["References"], flags=re.M))
    j_refs = len(root.xpath("//ref"))
    m_cited = {n for g in re.findall(r"\[(\d+(?:, \d+)*)\]", md[:md.index("## References")] + md[md.index("## Appendix"):]) for n in g.split(", ")}
    j_cited = {x for x in root.xpath("//xref[@ref-type='bibr']/@rid")}
    m_cit_ok = {f"r{n}" for n in m_cited if int(n) <= m_refs}
    m_marks = len(re.findall(r"\[OWNER TO (?:CONFIRM|COMPLETE)", md))
    j_marks = len(re.findall(r"\[OWNER TO (?:CONFIRM|COMPLETE)", plain))
    fid = ["Counts are manuscript/JATS.",
           f"38-extractor-vs-registry: top-level sections {m_head} in manuscript (Abstract..Appendix); tables {cnt(m_tab, j_tab)}; "
           f"table rows incl. header {cnt(m_rows, j_rows)}; references {cnt(m_refs, j_refs)}; "
           f"cited reference ids {cnt(len(m_cit_ok), len(j_cited))}; OWNER markers {m_marks}/{j_marks} (JATS higher: journal, publisher, copyright and licence placeholders)"]
    ok = m_tab == j_tab and m_rows == j_rows and m_refs == j_refs and m_cit_ok == j_cited and j_marks >= m_marks
    fid.append("OK" if ok else "CHECK")
    (OUT / "fidelity.txt").write_text("\n".join(fid) + "\n", encoding="utf-8")
    print("\n".join(fid))
    sys.exit(0 if valid and control and not found["error"] and not found["warning"] and not missing and ok else 1)
