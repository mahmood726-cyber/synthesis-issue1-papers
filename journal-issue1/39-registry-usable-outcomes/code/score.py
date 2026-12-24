"""Step 7: the primary estimate and the human-based results (PROTOCOL.md section 7).

    python code/score.py [sheet_of_checker_1.xlsx sheet_of_checker_2.xlsx]
"""
import math
import sys
from pathlib import Path

from openpyxl import load_workbook
from scipy.stats import beta

from common import LOCAL, RESULTS, read_json, write_json
from make_sheets import HEADERS, Q1, Q2, Q3, sheet_path

Z, MIN_JUDGED, MARK = 1.96, 25, 0.90
CODE_USABLE = ("A", "B")


def choice(value, allowed, where):
    if value is None or not str(value).strip():
        return None
    s = " ".join(str(value).split()).lower()
    for a in allowed:
        if a.lower() == s:
            return a
    raise ValueError(f"{where}: {value!r} is not one of {allowed}")


def read_sheet(path, order):
    """{nct: {'q1','q2','q3'}} for the rows reached. Stops on any edit or gap that would bias the sample."""
    ws = load_workbook(path, data_only=True)["Answers"]
    if [ws.cell(1, i).value for i in range(1, len(HEADERS) + 1)] != HEADERS:
        raise ValueError(f"{path}: header row changed")
    out, ended = {}, None
    if ws.cell(len(order) + 2, 2).value:
        raise ValueError(f"{path}: rows were added")
    for n, nct in enumerate(order, 1):
        row = n + 1
        if ws.cell(row, 1).value != n or ws.cell(row, 2).value != nct:
            raise ValueError(f"{path}: row {row} was moved or changed")
        where = f"{Path(path).name} trial {n}"
        q1 = choice(ws.cell(row, 5).value, Q1, where)
        q2 = choice(ws.cell(row, 6).value, Q2, where)
        q3 = choice(ws.cell(row, 7).value, Q3, where)
        if q1 is None:
            if q2 or q3:
                raise ValueError(f"{where}: Q2 or Q3 filled but Q1 blank")
            ended = ended or n
            continue
        if ended:
            raise ValueError(f"{where}: answered after a blank at trial {ended}; answer in order, no gaps")
        if q1 == "Yes" and (q2 is None or q3 is None):
            raise ValueError(f"{where}: Q1 is Yes, so Q2 and Q3 are needed")
        out[nct] = {"q1": q1, "q2": q2, "q3": q3}
    return out


def estimate(counts, weights):
    """counts: {stratum: (x, n)}. Weighted share with the protocol's interval, or None if a stratum is empty."""
    if any(counts[h][1] == 0 and weights[h] > 0 for h in counts):
        return None
    used = [h for h in counts if weights[h] > 0]
    p = sum(weights[h] * counts[h][0] / counts[h][1] for h in used)
    var = 0.0
    for h in used:
        x, n = counts[h]
        q = (x + 1) / (n + 2)
        var += weights[h] ** 2 * q * (1 - q) / n
    half = Z * math.sqrt(var)
    return {"p": p, "low": max(0.0, p - half), "high": min(1.0, p + half)}


def exact(x, n):
    """Clopper-Pearson 95% interval."""
    if n == 0:
        return None
    lo = 0.0 if x == 0 else float(beta.ppf(0.025, x, n - x + 1))
    hi = 1.0 if x == n else float(beta.ppf(0.975, x + 1, n - x))
    return {"x": x, "n": n, "p": x / n, "low": lo, "high": hi}


def verdicts(key, sheets, other=False):
    """{nct: answer} entering the estimate; other=True uses the second checker for shared trials."""
    out = {}
    for nct, item in key["items"].items():
        who = item["enters"]
        if other and len(item["checkers"]) == 2:
            who = "2" if who == "1" else "1"
        if nct in sheets[who]:
            out[nct] = sheets[who][nct]
    return out


def tally(key, got, test):
    return {h: (sum(test(got[n]) for n, i in key["items"].items() if i["stratum"] == h and n in got),
                sum(1 for n, i in key["items"].items() if i["stratum"] == h and n in got)) for h in "ABN"}


def score(key, sheets):
    if any(not sheets[c] for c in "12"):
        return {"status": "PENDING: a sheet has no answers"}
    total = sum(key["strata_n"].values())
    W = {h: key["strata_n"][h] / total for h in "ABN"}
    got = verdicts(key, sheets)

    def yes(a):
        return a["q1"] == "Yes"

    counts = tally(key, got, yes)
    main = estimate(counts, W)
    if main is None:
        return {"status": "PENDING: a stratum has no judged trial", "judged": {h: counts[h][1] for h in "ABN"}}
    both = [n for n, i in key["items"].items()
            if len(i["checkers"]) == 2 and n in sheets["1"] and n in sheets["2"]]
    confirmed = sum(W[h] * counts[h][0] / counts[h][1] for h in CODE_USABLE if counts[h][1])
    code_share = sum(W[h] for h in CODE_USABLE)
    sens = confirmed / main["p"] if main["p"] else None
    ppv = confirmed / code_share if code_share else None
    out = {
        "status": "COMPLETE",
        "provisional": any(counts[h][1] < MIN_JUDGED for h in "ABN"),
        "weights": W, "strata_population": key["strata_n"],
        "counts": {h: {"usable": counts[h][0], "judged": counts[h][1]} for h in "ABN"},
        "primary": main,
        "code_accuracy": {h: exact(*counts[h]) for h in "ABN"},
        "code_weighted_sensitivity": sens, "code_weighted_predictive_value": ppv,
        "code_breakdowns_reliable": bool(sens is not None and ppv is not None and sens >= MARK and ppv >= MARK),
        "agreement": {"agree": sum(sheets["1"][n]["q1"] == sheets["2"][n]["q1"] for n in both),
                      "shared_judged_by_both": len(both)},
        "usable_with_clear_control": estimate(tally(key, got, lambda a: yes(a) and a["q3"] == "Yes"), W),
        "sensitivity_cannot_decide_as_usable": estimate(tally(key, got, lambda a: a["q1"] != "No"), W),
        "sensitivity_other_checker": estimate(tally(key, verdicts(key, sheets, other=True), yes), W),
        "cannot_decide": sum(a["q1"] == "Cannot decide" for a in got.values()),
        "how_usable": {k: sum(a["q2"] == k for a in got.values() if yes(a)) for k in Q2},
    }
    lo, hi = main["low"], main["high"]
    out["reading"] = ("interval includes 82%: does not differ detectably" if lo <= 0.82 <= hi
                      else "interval above 82%" if lo > 0.82 else "interval below 82%")
    out["upper_limit_below_50"] = hi < 0.5
    return out


def main(argv):
    paths = argv or [sheet_path("1"), sheet_path("2")]
    key = read_json(LOCAL / "sample_key.json")
    sheets = {c: read_sheet(p, key["order"][c]) for c, p in zip("12", paths)}
    out = score(key, sheets)
    write_json(RESULTS / "human_results.json", out)
    print(out["status"])
    if out["status"] == "COMPLETE":
        m = out["primary"]
        print(f"usable {100 * m['p']:.1f}% (95% interval {100 * m['low']:.1f} to {100 * m['high']:.1f})"
              + ("  PROVISIONAL" if out["provisional"] else ""))


if __name__ == "__main__":
    main(sys.argv[1:])
