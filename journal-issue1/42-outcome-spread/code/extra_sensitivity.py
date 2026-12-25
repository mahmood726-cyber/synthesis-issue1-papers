"""Post hoc sensitivity analyses added 25 December 2026 (see DEVIATIONS.md, section 4). Does not change any frozen file.

  python code/extra_sensitivity.py   writes results/extra_sensitivity.json

1. Last eligible primary outcome per trial instead of the first (latest revised rules; same patches as extract_v3).
2. Trimmed pooling: the 5% of trials at each end of the log ratio removed (planned and latest revised extraction).
"""
import inspect
import json
import math
import sys
import textwrap
from collections import Counter
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyse
import extract
import extract_v3  # noqa: F401  applies the deviation 1 and 2 patches to extract
import extract_v2 as v2

ROOT = Path(__file__).resolve().parents[1]
MARK = "if eligible and main is None:"


def last_outcome_trial():
    src = textwrap.dedent(inspect.getsource(extract.trial))
    assert src.count(MARK) == 1, "extract.trial changed: marker not found once"
    ns = dict(extract.__dict__)
    exec(src.replace(MARK, "if eligible:").replace("def trial(", "def trial_last("), ns)
    return ns["trial_last"]


def reclass(r):
    if r["vtype"] == "final" and r["mt"] < 0 and r["mp"] < 0:
        r["vtype"] = "change"
    return r


def slim(d):
    return None if d is None else {k: d[k] for k in ("trials", "sponsors", "ratio", "low", "high", "verdict")}


def primary(pairs):
    main = [r for r in pairs if r["kind"] == "main"]
    cv = [r for r in main if r["vtype"] == "final" and r["ratio_unit"] and r["mt"] > 0 and r["mp"] > 0]
    ch = [r for r in main if r["vtype"] == "change"]
    return {"CV ratio, final values": (cv, analyse.ln_cvr), "variability ratio, change from baseline": (ch, analyse.ln_vr)}


def trimmed(rows, effect, share=0.05):
    ys = sorted(effect(r)[0] for r in rows)
    k = int(len(ys) * share)
    lo, hi = ys[k], ys[len(ys) - 1 - k]
    return [r for r in rows if lo <= effect(r)[0] <= hi]


def main():
    analyse.require_freeze()
    trial_last = last_outcome_trial()
    first, last = [], []
    n_changed = 0
    for s in extract.studies():
        m1, _ = v2.trial(s, Counter())
        m2, _ = trial_last(s, Counter())
        m2 = reclass(m2) if m2 else m2
        if m1:
            first.append(m1)
        if m2:
            last.append(m2)
    f_idx = {r["nct"]: r["outcome_index"] for r in first}
    differs = sum(1 for r in last if f_idx.get(r["nct"]) != r["outcome_index"])
    out = {"last_outcome": {"eligible_first": len(first), "eligible_last": len(last), "trials_with_different_outcome": differs}}
    for name, (rows, eff) in primary(last).items():
        out["last_outcome"][name] = slim(analyse.pooled(rows, eff))
    # check that the "first" reconstruction reproduces the saved revised result
    saved = json.loads((ROOT / "results/results_v3.json").read_text(encoding="utf-8"))["primary"]
    for name, (rows, eff) in primary(first).items():
        got = analyse.pooled(rows, eff)
        assert abs(got["ratio"] - saved[name]["ratio"]) < 1e-9, "first-outcome rebuild does not match results_v3.json"
    out["first_outcome_rebuild_matches_results_v3"] = True
    for label, file in (("planned", "pairs.json"), ("revised", "pairs_v3.json")):
        pairs = json.loads((ROOT / "data" / file).read_text(encoding="utf-8"))
        out["trimmed_" + label] = {}
        for name, (rows, eff) in primary(pairs).items():
            t = trimmed(rows, eff)
            out["trimmed_" + label][name] = {"removed": len(rows) - len(t), **slim(analyse.pooled(t, eff))}
    (ROOT / "results" / "extra_sensitivity.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
