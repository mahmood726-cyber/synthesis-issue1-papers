"""Build a blinded reading sheet for the 15 discordant groups (first direction).
Reads adjudication/material.json and adjudication/locate.json (committed). Does NOT print the AI reason codes
(A0-A3) so a person reads the pairs without them. Writes adjudication/discordant_pairs_sheet.md.
   python -B code/discordant_sheet.py
"""
import io, json, sys
from pathlib import Path
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
ROOT = Path(__file__).resolve().parents[1]
mat = json.loads((ROOT / "adjudication/material.json").read_text(encoding="utf-8"))
loc = json.loads((ROOT / "adjudication/locate.json").read_text(encoding="utf-8"))
A = sorted((x for x in mat if x["code"].startswith("A")), key=lambda x: int(x["code"][1:]))
assert len(A) == 15, len(A)
by_set = {}
for x in loc:
    by_set.setdefault((x["code"], x["set_id"]), x)
out = ["# Reading sheet: 15 groups in which a generic label lacked the box (study 66)", "",
       "Purpose: a person checks the one-AI-reader classification of these 15 groups. Open each generic label on DailyMed by its set id",
       "(https://dailymed.nlm.nih.gov/dailymed/lookup.cfm?setid=SETID) and compare it with the reference box text below.",
       "The AI reason codes are not shown. Do not open `adjudication/adjudication.json` until the sheet is filled in.",
       "The reference text is the openFDA boxed-warning field, cut at 1,500 characters. The 'search aid' lines come from a program that looked for the reference text in the generic label; they are hints, not answers.",
       "", "For each group answer (1) Is the reference text a safety warning (Y/N)? (2) In the generic label, the box text is: "
       "[a] in the warnings section but not boxed / [b] at the head of the label in an uncoded section / [c] absent (core statement not found) / [d] other (write). "
       "(3) Note.", ""]
for i, g in enumerate(A, 1):
    ref = " ".join((g.get("ref_openfda_box") or "").split())
    out += [f"## Pair {i:02d} (code {g['code']})", "", f"Reference box text (openFDA): {ref[:1500] or '[empty]'}", ""]
    for lab in g["labels"][:5]:
        h = by_set.get((g["code"], lab["set_id"]))
        aid = (f"found in section '{h['in_section_title']}' (code {h['in_section_code']}), longest matching share {h['ref_text_longest_match_fraction']}"
               if h else "no match recorded by the search aid")
        out.append(f"- Generic label set id {lab['set_id']}, effective {lab['effective']}; search aid: {aid}.")
    if len(g["labels"]) > 5:
        out.append(f"- ... and {len(g['labels']) - 5} more lacking labels in this group (read at least the first one).")
    out += ["", "Answers: (1) ___  (2) ___  (3) ____________________", ""]
(ROOT / "adjudication/discordant_pairs_sheet.md").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")
print("wrote", len(A), "pairs")
