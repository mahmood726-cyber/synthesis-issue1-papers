"""For each 'generic lacks' label: where (which SPL section code/title) does the reference box text appear in the generic label?
Usage: python adjudication_locate.py ../adjudication/material.json ../adjudication/locate.json
Output has no drug names (codes and set ids only)."""
import difflib, json, re, sys
import xml.etree.ElementTree as ET
import splxml as X

NS = X.NS
mat = json.load(open(sys.argv[1], encoding="utf-8"))
norm = lambda t: re.sub(r"[^a-z0-9 ]+", " ", t.lower()).split()
out = []
for g in mat:
    if g["code"][0] != "A":
        continue
    ref = " ".join(norm(g["ref_openfda_box"])[:60])
    for l in g["labels"]:
        root = ET.fromstring(X.current_xml(l["set_id"]))
        best = (0, None, None)
        for sec in root.iter(NS + "section"):
            code = sec.find(NS + "code")
            own = " ".join(" ".join(t for t in sec.itertext()).split())
            text = " ".join(norm(own))
            if not text:
                continue
            m = difflib.SequenceMatcher(None, ref, text, autojunk=False).find_longest_match(0, len(ref), 0, len(text))
            frac = m.size / max(1, len(ref))
            if frac > best[0]:
                title = sec.find(NS + "title")
                best = (round(frac, 2), code.get("code") if code is not None else None,
                        " ".join("".join(title.itertext()).split())[:60] if title is not None else None)
        out.append({"code": g["code"], "set_id": l["set_id"], "effective": l["effective"],
                    "ref_text_longest_match_fraction": best[0], "in_section_code": best[1], "in_section_title": best[2]})
json.dump(out, open(sys.argv[2], "w"), indent=1)
for o in out:
    print(o["code"], o["set_id"][:8], o["effective"], o["ref_text_longest_match_fraction"], o["in_section_code"], o["in_section_title"])
