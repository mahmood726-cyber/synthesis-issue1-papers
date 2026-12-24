"""Verdicts of the second development check, written after reading each sampled row against the saved record."""
from common import RESULTS, load, write_csv

# row: (faults in the five release items, note)
WRONG = {
    12: ("value type", "changes (time frame says change from baseline) classed as values"),
    15: ("value type", "changes (time frame says change from baseline) classed as values"),
    19: ("n;SD", "row title lists (n=208; n=196); the list was not read and measure denominators were used"),
    23: ("outcome;n;SD", "weight-adjusted dose-response slope taken as a change; a combined A+B column counted as a third arm"),
    34: ("value type", "differences between end of treatment and baseline classed as values"),
    37: ("outcome", "VLDL cholesterol taken as LDL cholesterol"),
    47: ("n", "crossover: the same participants counted in both periods"),
    57: ("value type", "changes (time frame says change from baseline) classed as values"),
    60: ("n", "crossover: the same participants counted in three periods"),
    64: ("outcome", "triglycerides row taken as LDL cholesterol"),
    74: ("value type", "changes between two visits (title says variation between) classed as values"),
    80: ("n", "factorial design: overlapping groups summed"),
    82: ("n", "within-participant comparison counted as two arms"),
}
# secondary: not part of the release rule
FOLLOW_UP = {2: "baseline at week 8, end at week 16", 6: "title says week 24; time frame runs to week 52",
             58: "time frame in hours, classed unclear", 71: "window of 30 days to one year, classed 27 to 52 weeks"}
SETTING = {60: "description says 24-hour ambulatory monitoring; classed other or unstated"}
POPULATION = {18: "diabetic nephropathy not listed under chronic kidney disease", 49: "participants had diabetes; condition list does not say so",
              52: "CKD written as an abbreviation; not listed under chronic kidney disease"}


def main():
    out = []
    for i, r in enumerate(load(RESULTS / "dev_check2_sample.json"), 1):
        fault, note = WRONG.get(i, ("", ""))
        out.append({"row": i, "nct": r["nct"], "outcome": r["outcome"], "value_type": r["vtype"], "source": r["source"],
                    "setting": r["setting"], "follow_up": r["follow_up"], "sd": round(r["sd"], 3), "unit": r["unit"], "n": r["n"],
                    "correct": 0 if i in WRONG else 1, "fault": fault, "note": note,
                    "follow_up_ok": 0 if i in FOLLOW_UP else 1, "setting_ok": 0 if i in SETTING else 1,
                    "population_ok": 0 if i in POPULATION else 1,
                    "secondary_note": "; ".join(d[i] for d in (FOLLOW_UP, SETTING, POPULATION) if i in d)})
    write_csv(RESULTS / "dev_check2.csv", out)
    print("correct", sum(o["correct"] for o in out), "of", len(out))


if __name__ == "__main__":
    main()
