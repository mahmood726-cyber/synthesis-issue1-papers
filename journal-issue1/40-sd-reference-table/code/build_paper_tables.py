"""Writes supplement.md from supplement_text.md, filling the tables from results/table.csv."""
from common import RESULTS, ROOT, read_csv

NAMES = {"SBP": "Systolic BP", "DBP": "Diastolic BP", "LDL": "LDL cholesterol", "HBA1C": "HbA1c", "WALK": "Six-minute walk"}


def table(rows):
    out = ["| Outcome | Population | Value type | Setting | Follow-up | Unit | Trials | P10 | Q1 | Median | Q3 | P90 |",
           "|---|---|---|---|---|---|---|---|---|---|---|---|"]
    for r in rows:
        out.append("| " + " | ".join([NAMES[r["outcome"]], r["population"], r["value_type"], r["setting"] or "-", r["follow_up"], r["unit"],
                                      r["trials"]] + [f"{float(r[c]):.2f}" for c in ("p10", "q1", "median", "q3", "p90")]) + " |")
    return "\n".join(out)


def main():
    full = read_csv(RESULTS / "table.csv")
    text = (ROOT / "supplement_text.md").read_text(encoding="utf-8")
    for tag, source in (("<<TABLE_S1>>", "SD"), ("<<TABLE_S2>>", "SE of mean"), ("<<TABLE_S3>>", "SE of least squares mean")):
        text = text.replace(tag, table([r for r in full if r["source"] == source]))
    (ROOT / "supplement.md").write_text(text, encoding="utf-8")
    print("wrote supplement.md")


if __name__ == "__main__":
    main()
