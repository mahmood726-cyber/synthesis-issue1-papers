"""Verdicts of the third round, written after reading each sampled row against the saved record.
Usage: python code/record_check.py dev|holdout. Reads results/verdicts_<which>.json; refuses to overwrite."""
import sys
from collections import Counter

from common import RESULTS, load, write_csv

FILES = {"dev": ("dev_check3_sample.json", "dev_check3.csv"), "holdout": ("holdout_sample.json", "holdout.csv")}


def main():
    sample_name, out_name = FILES[sys.argv[1]]
    if (RESULTS / out_name).exists():
        sys.exit(out_name + " exists; not overwritten")
    v = load(RESULTS / f"verdicts_{sys.argv[1]}.json")
    wrong = {int(k): x for k, x in v["wrong"].items()}
    secondary = {name: {int(k): x for k, x in v[name].items()} for name in ("follow_up", "setting", "population")}
    out = []
    for i, r in enumerate(load(RESULTS / sample_name), 1):
        fault, note = wrong.get(i, ("", ""))
        out.append({"row": i, "nct": r["nct"], "outcome": r["outcome"], "value_type": r["vtype"], "source": r["source"],
                    "setting": r["setting"], "follow_up": r["follow_up"], "sd": round(r["sd"], 3), "unit": r["unit"], "n": r["n"],
                    "correct": 0 if i in wrong else 1, "fault": fault, "note": note,
                    "follow_up_ok": 0 if i in secondary["follow_up"] else 1, "setting_ok": 0 if i in secondary["setting"] else 1,
                    "population_ok": 0 if i in secondary["population"] else 1,
                    "secondary_note": "; ".join(d[i] for d in secondary.values() if i in d)})
    write_csv(RESULTS / out_name, out)
    print("correct", sum(o["correct"] for o in out), "of", len(out))
    print(Counter(f for o in out if o["fault"] for f in o["fault"].split(";")))


if __name__ == "__main__":
    main()
