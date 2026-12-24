from pathlib import Path
p = Path("code/build.py"); s = p.read_text(encoding="utf-8")
def sub(a, b):
    global s
    assert s.count(a) == 1, a[:60]; s = s.replace(a, b)
sub("""AND ("2026/07/16"[edat] : "2026/12/15"[edat]) AND hasabstract'""", """AND hasabstract'
SOFTWARE = Path("C:/Projects/rct-extractor-v2")
MONTHS = [(y, m) for y in range(2022, 2027) for m in range(1, 13)]""")
a = s.index('    found = json.loads'); b = s.index('    records = []')
s = s[:a] + '''    ids, post = [], set()
    for y, m in MONTHS:
        last = 15 if (y, m) == (2026, 12) else calendar.monthrange(y, m)[1]
        spans = [(1, last, False)]
        if (y, m) == (2026, 7):
            spans = [(1, 15, False), (16, last, True)]
        for first, end, after in spans:
            term = f'{TERM} AND ("{y}/{m:02d}/{first:02d}"[edat] : "{y}/{m:02d}/{end:02d}"[edat])'
            found = json.loads(get(E + "esearch.fcgi?" + urllib.parse.urlencode(
                {"db": "pubmed", "term": term, "retmode": "json", "retmax": 9999})))["esearchresult"]
            assert len(found["idlist"]) == int(found["count"]), "search truncated"
            ids += found["idlist"]
            if after or (y, m) > (2026, 7):
                post.update(found["idlist"])
            time.sleep(1.0)
    ids = list(dict.fromkeys(ids))
''' + s[b:]
sub('''            records.append({"pmid": art.findtext(".//MedlineCitation/PMID"), "ncts": ncts,''', '''            pmid = art.findtext(".//MedlineCitation/PMID")
            pmc = art.findtext('.//PubmedData/ArticleIdList/ArticleId[@IdType="pmc"]')
            records.append({"pmid": pmid, "pmcid": pmc, "after_freeze": pmid in post, "ncts": ncts,''')
a = s.index('    seen_nct, seen_num = set(), set()'); b = s.index('    keep = []\n')
s = s[:a] + '''    seen_nct, seen_num, seen_pmc = set(), set(), set()
    for f in SOFTWARE.rglob("*"):
        if f.is_file() and not {".git", "__pycache__"} & set(f.parts):
            t = f.name + " " + f.read_bytes().decode("utf-8", "ignore")
            seen_nct.update(re.findall(r"NCT\\d{8}", t))
            seen_pmc.update(re.findall(r"PMC\\d{5,9}", t))
            seen_num.update(re.findall(r"(?<![\\d.])\\d{7,9}(?![\\d.])", t))
''' + s[b:]
sub('''if r["pmid"] in seen_num or set(r["ncts"]) & seen_nct:''', '''if r["pmid"] in seen_num or r["pmcid"] in seen_pmc or set(r["ncts"]) & seen_nct:''')
sub('''"class": cls,''', '''"class": cls, "after_freeze": r["after_freeze"],''')
sub("import gzip, hashlib,", "import calendar, gzip, hashlib,")
p.write_text(s, encoding="utf-8")
