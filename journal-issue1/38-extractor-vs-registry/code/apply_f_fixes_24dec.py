"""One-off, idempotent edits for REVIEW_fresh_23dec_second.md F-items (24 Dec 2026)."""
import re, pathlib
p = pathlib.Path(__file__).resolve().parents[1] / "manuscript.md"
s = p.read_text(encoding="utf-8")
def rep(old, new):
    global s
    if old in s: s = s.replace(old, new, 1); print("applied:", old[:50])
    else: print("skip:", old[:50])
# 1 wording
rep("Risk differences were seldom given the correct type.", "Risk differences were never given the correct type (0 of 33 recovered).")
# abstract methods jargon + conclusion
rep("against one regular expression, applied to dash-cleaned text (planned) and unaltered text (post hoc)", "against a simple pattern-matching comparator, run on dash-cleaned text (planned) and unaltered text (post hoc)")
if "No person has" not in s[:s.find("## Introduction")]: rep("they are not a measure of overall accuracy.", "they are not a measure of overall accuracy. No person has yet checked any reference value.")
# 2 table A1 percentages
rep("| Unstructured abstract | 64 | 33 (38 to 65) | 47 (61 to 85) |", "| Unstructured abstract | 64 | 33/64 (51.6%; 38 to 65) | 47/64 (73.4%; 61 to 85) |")
rep("| Structured abstract | 791 | 416 (48 to 57) | 571 (68 to 76) |", "| Structured abstract | 791 | 416/791 (52.6%; 48 to 57) | 571/791 (72.2%; 68 to 76) |")
rep("| Registry orientation | 853 | 449 (49 to 57) | 616 (69 to 76) |", "| Registry orientation | 853 | 449/853 (52.6%; 49 to 57) | 616/853 (72.2%; 69 to 76) |")
rep("| Sign reversed | 2 | 0 | 2 |", "| Sign reversed | 2 | 0/2 (not given) | 2/2 (not given) |")
rep("recovered values (95% interval in %, from resampling abstracts; not given for fewer than 10 values).", "recovered values, with percentage and 95% interval (%) from resampling abstracts; intervals not given for fewer than 10 values.")
# 3 authorship statement once
rep("It was written by the study's author. [OWNER TO CONFIRM] ", "Who wrote it and who is responsible for it is stated once, under Declarations. ")
# 4 retest equivalent of excluded denominator
rep("48 repeated values were counted once). The reference had 1,030 values in 766 abstracts.", "48 repeated values were counted once). The reference had 1,030 values in 766 abstracts; the other 4,793 of the 5,823 eligible registry analyses had no matching printed value.")
# 5 timing
rep(", on what appears to be the same clock.", ". File times are local and commit times are UTC, and the offset between them was not recorded, so no ordering at the level of minutes is claimed.")
# file name in prose
rep("(record in data/novelty_pubmed.txt)", "(the search record is kept with the study files)")
# 6 triage paragraph removed (moved to CHECKS.md)
i = s.find("Open items that need a person, not further analysis (class H")
if i >= 0:
    j = s.find("\n\n## Declarations", i); s = s[:i].rstrip("\n") + s[j:]; print("applied: removed triage paragraph")
# 6 citation order: Intro cites 1,2,3,6,7,4,5 -> renumber old 6->4, 7->5, 4->6, 5->7
if "[3], and a systematic" not in s and "found that reports covered few data elements and that no unified framework existed [6]" in s:
    m = {"4":"6","5":"7","6":"4","7":"5"}
    head, rest = s.split("## References",1); refs, tail = rest.split("## Appendix",1)
    intro_a, intro_b = head.split("## Introduction",1)
    intro_b = intro_b.replace("existed [6]","existed [4]").replace("ten trial reports [7]","ten trial reports [5]").replace("[4,5]","[6,7]")
    lines = refs.split("\n"); entries={}
    for ln in lines:
        mm = re.match(r"^(\d+)\. (.*)$", ln)
        if mm: entries[mm.group(1)] = mm.group(2)
    new = {m.get(k,k): v for k,v in entries.items()}
    refs = "\n\n" + "\n".join(f"{k}. {new[k]}" for k in sorted(new,key=int)) + "\n\n"
    s = intro_a + "## Introduction" + intro_b + "## References" + refs + "## Appendix" + tail; print("applied: renumbered references")
p.write_text(s, encoding="utf-8", newline="\n")
