from pathlib import Path
def sub(path, a, b):
    p = Path(path); s = p.read_text(encoding="utf-8")
    assert s.count(a) == 1, (path, a[:50]); p.write_text(s.replace(a, b), encoding="utf-8")
sub("code/build.py", 'SOFTWARE = Path("C:/Projects/rct-extractor-v2")', 'SOFTWARE = os.environ.get("RCT_SOFTWARE", "")  # the software folder scanned for exclusions')
sub("code/build.py", "import calendar, gzip, hashlib, html, json, re, time,", "import calendar, gzip, hashlib, html, json, os, re, time,")
sub("code/build.py", "    RAW.mkdir(parents=True, exist_ok=True)\n", '    assert SOFTWARE and Path(SOFTWARE).is_dir(), "set RCT_SOFTWARE to the software folder"\n    RAW.mkdir(parents=True, exist_ok=True)\n')
sub("code/build.py", "for f in SOFTWARE.rglob(", "for f in Path(SOFTWARE).rglob(")
sub("code/lib.py", "All three numbers of an effect occur in the abstract (sign ignored for 'decreased by' phrasing: not allowed).",
    "All three numbers of an effect occur in the abstract, sign included.")
with open("AMENDMENT_1.md", "a", encoding="utf-8", newline="\n") as f:
    f.write("\n**Added the same day, also before any extraction:** the software does not always give an effect an endpoint label. In the human check, the endpoint is judged only where a label is given; the share of effects without one is reported.\n\n**Code change with no effect on results:** the folder scanned for exclusions is now read from the RCT_SOFTWARE environment variable.\n")
