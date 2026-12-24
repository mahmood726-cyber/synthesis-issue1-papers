"""Post hoc, added 23 December 2026 (review point F2). Not pre-specified. Descriptive only.
usage: python code/posthoc_23dec.py -> results/posthoc_23dec.json
Reads only committed inputs: results/trials_main.tsv and data/records_main.json.gz. No download."""
import collections as C, csv, gzip, json, pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
rows = list(csv.DictReader(open(ROOT / "results" / "trials_main.tsv", encoding="utf-8"), delimiter="\t"))
recs = json.load(gzip.open(ROOT / "data" / "records_main.json.gz", "rt", encoding="utf-8"))
mesh = {r["pmid"]: set(r["mesh"]) for r in recs}
SEXAGE = {"Female", "Male", "Humans", "Adult", "Young Adult", "Middle Aged", "Aged", "Aged, 80 and over", "Adolescent",
          "Child", "Child, Preschool", "Infant", "Infant, Newborn", "Animals"}
out = {"note": "Post hoc, descriptive. Headings other than check tags among automated reports of male-only trials."}
sel = [r for r in rows if r["method"] == "Automated" and "male" in r["domains"].split(",")]
flag = [r for r in sel if "male" in r["missing"].split(",")]
ok = [r for r in sel if "male" not in r["missing"].split(",")]
def top(rs):
    c = C.Counter(h for r in rs for h in mesh[r["pmid"]] - SEXAGE)
    return [[h, n] for h, n in sorted(c.items(), key=lambda x: (-x[1], x[0]))[:12]]
GU = {"Prostatic Neoplasms", "Prostatic Hyperplasia", "Prostate", "Erectile Dysfunction", "Testosterone", "Hypogonadism",
      "Infertility, Male", "Prostate-Specific Antigen", "Androgen Antagonists", "Testicular Neoplasms", "Urogenital Neoplasms"}
def gu(rs):
    k = sum(bool(mesh[r["pmid"]] & GU) for r in rs)
    return {"k": k, "n": len(rs)}
out["flagged_male_only_automated"] = {"n": len(flag), "top_headings": top(flag), "with_prostate_or_andrology_heading": gu(flag)}
out["unflagged_male_only_automated"] = {"n": len(ok), "top_headings": top(ok), "with_prostate_or_andrology_heading": gu(ok)}
out["prostate_or_andrology_list"] = sorted(GU)
(ROOT / "results" / "posthoc_23dec.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out, indent=1))
