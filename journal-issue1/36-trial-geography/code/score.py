"""Apply the stop rules of protocol section 7 to the completed sheets. UNSURE is counted against the cohort
(DEVIATIONS.md D4). Refuses to score a sheet with a blank or unrecognised answer. Computes no outcome."""
import csv, pathlib, sys
from openpyxl import load_workbook

DIR = pathlib.Path(sys.argv[1]) if len(sys.argv) > 1 else pathlib.Path(__file__).resolve().parent.parent / "human_checks"


def read(name, n):
    out = {}
    for row in load_workbook(DIR / name, read_only=True).active.iter_rows(min_row=2, values_only=True):
        answer = str(row[5] or "").strip().upper()
        if answer not in ("YES", "NO", "UNSURE"):
            raise SystemExit(f"{name}: item {row[0]} has no valid answer")
        out[row[0]] = answer
    if len(out) != n:
        raise SystemExit(f"{name}: expected {n} items, found {len(out)}")
    return out


def main():
    period = {r["item"]: r["period"] for r in csv.DictReader(open(DIR / "KEY_do_not_open_until_judged.csv", encoding="utf-8"))}
    a, m = read("1_precision_sheet.xlsx", 100), read("2_missed_trials_sheet.xlsx", 60)
    prec = {}
    for p in ("P1", "P2"):
        ans = [v for k, v in a.items() if period[k] == p]
        prec[p] = 100 * ans.count("YES") / len(ans)
        print(f"precision {p}: {ans.count('YES')}/{len(ans)} = {prec[p]:.0f}% (UNSURE {ans.count('UNSURE')})")
        miss = [v for k, v in m.items() if period[k] == p]
        print(f"missed    {p}: {len(miss) - miss.count('NO')}/{len(miss)} (of which UNSURE {miss.count('UNSURE')})")
    missed = 100 * sum(v != "NO" for v in m.values()) / len(m)
    print(f"missed overall: {missed:.0f}%")
    stop = min(prec.values()) < 85 or abs(prec["P1"] - prec["P2"]) > 10
    print("STOP: precision rule failed" if stop else "precision rule passed")
    print("REVISE COHORT: missed above 20%" if missed > 20 else "missed-trial rule passed")


if __name__ == "__main__":
    main()
