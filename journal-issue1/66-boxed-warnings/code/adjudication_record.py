"""Record the adjudication of the 'generic lacks' (A17-A31) and 'generic adds' (B01-B16) groups, by reason code only.
Codes were assigned by reading the reference box text and the generic label text (adjudication_prep.py and
adjudication_locate.py produce the material; the label text itself is not kept in the release).
Writes adjudication/adjudication.json: group code, reason code, and the SPL set ids. No drug names.

Direction A (generic lacks; reference carries a box on DailyMed):
  A0  reference section is not a safety warning (it is a pointer to the doctor): the group is not an eligible
      boxed-warning group; corrected out of numerator and denominator.
  A1  the warning, or its core statement, appears in the generic label in WARNINGS / WARNINGS AND PRECAUTIONS
      (or the generic's own text still cites a 'Boxed Warning') but not as a boxed warning.
  A2  the box text sits at the head of the generic label in an uncoded (unclassified) section, so it may be
      shown as a box on screen but is not coded as one.
  A3  neither the box nor its content is in the generic label.
Direction B (generic carries a box-coded section; reference does not):
  B0  the section is not a safety warning (pharmacy bulk package, dispensing note, topical-use note).
  B1  real boxed warning on prescription generics; the reference labels of the group are over-the-counter labels.
  B2  real boxed warning on prescription generics; the prescription reference label carries no box section.
"""
import json
import sys
from pathlib import Path

A = {"A17": "A1", "A18": "A1", "A19": "A1", "A20": "A1", "A21": "A1", "A22": "A1", "A23": "A2", "A24": "A1",
     "A25": "A3", "A26": "A1", "A27": "A1", "A28": "A0", "A29": "A2", "A30": "A2", "A31": "A1"}
B = {"B01": "B0", "B02": "B0", "B03": "B2", "B04": "B0", "B05": "B0", "B06": "B1", "B07": "B1", "B08": "B1",
     "B09": "B0", "B10": "B1", "B11": "B2", "B12": "B1", "B13": "B2", "B14": "B0", "B15": "B0", "B16": "B0"}
here = Path(__file__).resolve().parents[1] / "adjudication"
mat = json.loads((here / "material.json").read_text(encoding="utf-8"))
assert {g["code"] for g in mat} == set(A) | set(B), "codes do not match the material"
out = [{"group": g["code"], "direction": g["code"][0], "reason": {**A, **B}[g["code"]],
        "set_ids": [x["set_id"] for x in g["labels"]], "effective": [x["effective"] for x in g["labels"]]}
       for g in mat]
(here / "adjudication.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(len(out), "groups recorded")
