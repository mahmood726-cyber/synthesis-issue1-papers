"""Descriptive additions to analyse.py (not frozen; see DEVIATIONS.md). Reads results/flags.csv and results/pubyear.json."""
import csv, json, pathlib
from analyse import SIGNALS, verdict

ROOT = pathlib.Path(__file__).resolve().parent.parent
BINS = [(0, 2009), (2010, 2014), (2015, 2019), (2020, 2025), (2026, 3000)]


def unmarked(rows):
    return sum(r["any"] == "False" for r in rows)


def clopper_upper(x, n, alpha=0.05):
    from scipy.stats import beta
    return 1.0 if x >= n else float(beta.ppf(1 - alpha / 2, x + 1, n - x))


def compute(rows, years):
    A = [r for r in rows if r["arm"] == "A" and r["status"] == "ok"]
    B = [r for r in rows if r["arm"] == "B" and r["status"] == "ok"]
    out = {}
    is_notice = lambda r: any(k in r["root_type"].lower() for k in ("retract", "withdr"))
    An = [r for r in A if not is_notice(r)]
    out["A_excluding_root_type_notices"] = dict(excluded=len(A) - len(An), analysed=len(An), no_signal=unmarked(An),
                                                p=unmarked(An) / len(An) if An else None)
    out["A_root_type_notices"] = len(A) - len(An)
    # by-part view: files whose only signals are outside title/abstract/body
    out["A_no_text_pipeline_signal_and_marked"] = sum(r["text_pipeline"] == "False" and r["any"] == "True" for r in A)
    out["A_no_text_pipeline_signal_share"] = sum(r["text_pipeline"] == "False" for r in A) / len(A) if A else None
    # Arm B split by the PMC metadata flag
    for lab, val in (("B_json_retracted_true", "True"), ("B_json_retracted_other", None)):
        g = [r for r in B if (r["is_retracted_json"] == "True") == (val == "True")]
        out[lab] = dict(analysed=len(g), no_signal=unmarked(g), share=unmarked(g) / len(g) if g else None)
    out["B_no_signal_and_json_not_true"] = sum(r["any"] == "False" and r["is_retracted_json"] != "True" for r in B)
    out["B_no_signal_but_json_true"] = sum(r["any"] == "False" and r["is_retracted_json"] == "True" for r in B)
    out["B_signal_but_json_not_true"] = sum(r["any"] == "True" and r["is_retracted_json"] != "True" for r in B)
    out["B_any_signal_but_json_true"] = sum(r["any"] == "True" and r["is_retracted_json"] == "True" for r in B)
    # Arm A: signal present vs json flag
    out["A_json_true_no_signal"] = sum(r["is_retracted_json"] == "True" and r["any"] == "False" for r in A)
    out["A_no_signal_json_not_true"] = sum(r["is_retracted_json"] != "True" and r["any"] == "False" for r in A)
    # Upper 95% Clopper-Pearson limit for the census proportion, as an aid for the 1% boundary only
    out["A_cp_upper_if_sampled"] = clopper_upper(unmarked(A), len(A)) if A else None
    # by year
    ytab = []
    for lo, hi in BINS:
        g = [r for r in A if years.get(r["pmid"], "").isdigit() and lo <= int(years[r["pmid"]]) <= hi]
        ytab.append(dict(bin=f"{lo}-{hi}", analysed=len(g), no_signal=unmarked(g),
                         link=sum(r["link"] == "True" for r in g),
                         p=unmarked(g) / len(g) if g else None))
    out["A_by_year"] = ytab
    out["A_year_missing"] = sum(not years.get(r["pmid"], "").isdigit() for r in A)
    # files with no signal in A: licence and root type tallies
    out["A_no_signal_root_types"] = {}
    for r in A:
        if r["any"] == "False":
            out["A_no_signal_root_types"][r["root_type"]] = out["A_no_signal_root_types"].get(r["root_type"], 0) + 1
    # signal combinations in A
    combo = {}
    for r in A:
        k = "+".join(s for s in SIGNALS if r[s] == "True") or "none"
        combo[k] = combo.get(k, 0) + 1
    out["A_signal_combinations"] = dict(sorted(combo.items(), key=lambda kv: -kv[1]))
    # files that would be unmarked if the second parser's view of signals 1-3 replaced the primary parser's
    # (needs re-parsing, so only the cheap bound is stored here: disagreeing files marked by title only)
    out["A_marked_by_title_only"] = sum(r["title"] == "True" and not any(r[k] == "True" for k in SIGNALS if k != "title") for r in A)
    out["A_marked_by_title_only_and_second_disagrees"] = sum(
        r["title"] == "True" and not any(r[k] == "True" for k in SIGNALS if k != "title") and r["second_agrees"] != "True" for r in A)
    out["A_second_parser_disagreements"] = sum(r["second_agrees"] != "True" for r in A)
    out["B_second_parser_disagreements"] = sum(r["second_agrees"] != "True" for r in B)
    return out


def main():
    with open(ROOT / "results" / "flags.csv", encoding="utf-8") as f:
        rows = list(csv.DictReader(f))
    years = json.loads((ROOT / "results" / "pubyear.json").read_text(encoding="utf-8"))
    out = compute(rows, years)
    (ROOT / "results" / "summary2.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
