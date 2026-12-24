from pathlib import Path
def sub(path, a, b):
    p = Path(path); s = p.read_text(encoding="utf-8")
    assert s.count(a) == 1, (path, a[:50]); p.write_text(s.replace(a, b), encoding="utf-8")
sub("code/lib.py", "if cls not in RATIO and max(places(x) for x in trip) < 1:", "if cls not in RATIO and min(places(x) for x in trip) < 1:")
sub("code/score.py", 'out.append({"pmid": r["pmid"], "class": cls, "after_freeze": r["after_freeze"], **hit})',
    'out.append({"pmid": r["pmid"], "nct": r["ncts"][0], "class": cls, "after_freeze": r["after_freeze"],\n                                "registry": [str(v) for v in vals], **hit})')
sub("code/freeze.py", '"AMENDMENT_1.md",', '"AMENDMENT_1.md", "AMENDMENT_2.md",')
with open("code/test_lib.py", "a", encoding="utf-8", newline="\n") as f:
    f.write('''

def test_difference_needs_decimals_in_all_three():
    assert find_printed("95% CI; groups 1.5, 1 and 2", "MD", D("-1.49"), D("-1.85"), D("-1.12")) is None
''')
