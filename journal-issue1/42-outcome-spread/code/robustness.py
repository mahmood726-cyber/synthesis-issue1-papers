"""Post hoc robustness analyses added after the independent review of 22-23 December 2026 (not in the protocol).

  python code/robustness.py            writes results/robustness.json
  python code/robustness.py --quick    few replicates, for testing only (writes results/robustness_quick.json)

Uses the same model as analyse.py. Reads data/pairs.json (planned extraction) and data/pairs_v3.json (latest revised
extraction) and the AI-check table results/ai_check_v3.md. It never opens the human-check files.
Nothing here changes any earlier result file.
"""
import json
import math
import random
import re
import sys
from pathlib import Path

import numpy as np
from scipy import stats

sys.path.insert(0, str(Path(__file__).resolve().parent))
import analyse as A
import posthoc as P

ROOT = Path(__file__).resolve().parents[1]
SEED = "n4-2026-12-robust-23dec"


# ------------------------------------------------------------------ small helpers
def exact_ci(x, n, level=0.95):
    """Clopper-Pearson interval (alpha/2 quantiles of the beta distribution)."""
    a = 1 - level
    lo = 0.0 if x == 0 else float(stats.beta.ppf(a / 2, x, n - x + 1))
    hi = 1.0 if x == n else float(stats.beta.ppf(1 - a / 2, x + 1, n - x))
    return lo, hi


def slim(d):
    if d is None:
        return None
    return {k: d[k] for k in ("trials", "sponsors", "ratio", "low", "high", "df", "verdict")}


def verdict_at(lo, hi, low, high):
    if lo >= low and hi <= high:
        return "no material change"
    if hi < low or lo > high:
        return "material"
    return "inconclusive"


def parse_ai_check(path):
    rows = []
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r"\|\s*(\d+)\s*\|\s*(NCT\d{8})\s*\|\s*(\w+)\s*\|\s*(\d+)\s*\|[^|]*\|[^|]*\|\s*(\w+)\s*\|\s*(\*\*)?(ok|wrong|doubtful)(\*\*)?\s*\|\s*(.*?)\s*\|$", line)
        if m:
            rows.append({"row": int(m[1]), "nct": m[2], "role": m[3], "n": int(m[4]), "type": m[5],
                         "verdict": m[7], "reason": m[9]})
    return rows


def sets(pairs):
    main = [r for r in pairs if r["kind"] == "main"]
    final = [r for r in main if r["vtype"] == "final" and r["ratio_unit"] and r["mt"] > 0 and r["mp"] > 0]
    change = [r for r in main if r["vtype"] == "change"]
    return final, change


def swap(r):
    return dict(r, nt=r["np"], mt=r["mp"], st=r["sp"], np=r["nt"], mp=r["mt"], sp=r["st"])


def pct(x, q):
    return float(np.percentile(x, q))


# ------------------------------------------------------------------ 1. AI-flagged rows and exact CI
def audit_block(rows):
    n = len(rows)
    wrong = [r for r in rows if r["verdict"] == "wrong"]
    doubt = [r for r in rows if r["verdict"] == "doubtful"]
    assert n == 80, n
    arguable = {11, 40, 45}  # named in results/ai_check_v3.md as the three most arguable calls
    out = {"rows": n, "wrong": len(wrong), "doubtful": len(doubt), "ok": n - len(wrong) - len(doubt),
           "wrong_excluding_arguable": len([r for r in wrong if r["row"] not in arguable]),
           "arguable_rows": sorted(arguable), "limit_wrong_rows": 4, "limit_rate": 4 / 80}
    for label, x in (("wrong", len(wrong)), ("wrong_excluding_arguable", out["wrong_excluding_arguable"]),
                     ("wrong_or_doubtful", len(wrong) + len(doubt))):
        lo, hi = exact_ci(x, n)
        out[f"rate_{label}"] = {"x": x, "n": n, "rate": x / n, "ci_low": lo, "ci_high": hi}
    out["p_value_rate_above_5pct_wrong"] = float(stats.binomtest(len(wrong), n, 0.05, alternative="greater").pvalue)
    out["p_value_rate_above_5pct_wrong_excluding_arguable"] = float(
        stats.binomtest(out["wrong_excluding_arguable"], n, 0.05, alternative="greater").pvalue)
    out["flagged"] = [dict(r, arguable=r["row"] in arguable) for r in rows if r["verdict"] != "ok"]
    return out


# ------------------------------------------------------------------ 2. bounded contamination
def contamination(pairs, flagged_wrong, flagged_all, rng, draws, rates):
    final, change = sets(pairs)
    out = {}
    for label, rows, eff in (("CV ratio, final values", final, A.ln_cvr), ("SD ratio, changes", change, A.ln_vr)):
        block = {"all": slim(A.pooled(rows, eff))}
        for tag, ids in (("removed: 9 rows judged wrong", flagged_wrong), ("removed: 9 wrong and 12 doubtful", flagged_all)):
            kept = [r for r in rows if r["nct"] not in ids]
            block[tag] = dict(slim(A.pooled(kept, eff)), removed=len(rows) - len(kept))
        # random removal at the observed rate and at the upper exact limit (assumes the sample is representative)
        for rate in rates:
            est, lows, highs, same = [], [], [], 0
            for _ in range(draws):
                keep = rng.sample(rows, round(len(rows) * (1 - rate)))
                p = A.pooled(keep, eff)
                est.append(p["ratio"]); lows.append(p["low"]); highs.append(p["high"])
                same += p["verdict"] == block["all"]["verdict"]
            block[f"random removal of {rate:.1%}"] = {
                "draws": draws, "ratio_2.5": pct(est, 2.5), "ratio_97.5": pct(est, 97.5),
                "lowest_ci_low": min(lows), "highest_ci_high": max(highs), "share_same_verdict": same / draws}
            # worst case: drop the trials with the most extreme effects, from either end
            ys = sorted(rows, key=lambda r: eff(r)[0])
            k = round(len(rows) * rate)
            for side, kept in (("highest effects removed", ys[: len(ys) - k]), ("lowest effects removed", ys[k:])):
                block[f"worst case, {rate:.1%}, {side}"] = slim(A.pooled(kept, eff))
        out[label] = block
    return out


# ------------------------------------------------------------------ 3. null simulations for subsets and pipeline control
def smd_sim(r, st, sp):
    s = math.sqrt(((r["nt"] - 1) * st ** 2 + (r["np"] - 1) * sp ** 2) / (r["nt"] + r["np"] - 2))
    return abs(r["mt"] - r["mp"]) / s


def null_block(pairs, rng, nprng, reps):
    final, change = sets(pairs)
    out = {"replicates": reps}
    # (a) pipeline negative control: swap arm labels at random within every trial of the full primary samples
    ctrl = {}
    for label, rows, eff in (("CV ratio, final values", final, A.ln_cvr), ("SD ratio, changes", change, A.ln_vr)):
        est, rej, mat = [], 0, 0
        for _ in range(reps):
            sw = [swap(r) if rng.random() < 0.5 else r for r in rows]
            p = A.pooled(sw, eff)
            est.append(math.log(p["ratio"]))
            rej += not (p["low"] <= 1 <= p["high"])
            mat += p["verdict"] == "material"
        ctrl[label] = {"mean_log_ratio": float(np.mean(est)), "sd_log_ratio": float(np.std(est, ddof=1)),
                       "ratio_2.5": math.exp(pct(est, 2.5)), "ratio_97.5": math.exp(pct(est, 97.5)),
                       "share_ci_excludes_1": rej / reps, "share_material": mat / reps}
    out["label_swap_full_sample"] = ctrl
    # (b) the post hoc subsets under two nulls
    subsets = {}
    for k in (0.5, 0.8):
        sel = [r for r in change if P.smd(r) > k]
        obs = A.pooled(sel, A.ln_vr)
        # label swap with the same selection rule (selection uses |difference| so it is label-invariant)
        sw_est = []
        for _ in range(reps):
            s = [swap(r) if rng.random() < 0.5 else r for r in sel]
            sw_est.append(A.pooled(s, A.ln_vr)["ratio"])
        # equal true SD in both arms: simulate sample SDs from chi-square, keep observed means and sizes, select on the
        # simulated standardised difference
        eq_est, eq_n = [], []
        for _ in range(reps):
            s = []
            for r in change:
                sig = math.sqrt(((r["nt"] - 1) * r["st"] ** 2 + (r["np"] - 1) * r["sp"] ** 2) / (r["nt"] + r["np"] - 2))
                st = sig * math.sqrt(nprng.chisquare(r["nt"] - 1) / (r["nt"] - 1))
                sp = sig * math.sqrt(nprng.chisquare(r["np"] - 1) / (r["np"] - 1))
                if smd_sim(r, st, sp) > k:
                    s.append(dict(r, st=st, sp=sp))
            p = A.pooled(s, A.ln_vr)
            if p:
                eq_est.append(p["ratio"]); eq_n.append(p["trials"])
        # what the mean-SD link in the same trials predicts (regression on the log mean ratio, same-sign trials)
        reg = A.regression(change)
        same = [r for r in sel if r["mt"] * r["mp"] > 0]
        pred = math.exp(reg["intercept"]["estimate"] + reg["slope_on_ln_mean_ratio"]["estimate"]
                        * float(np.mean([math.log(r["mt"] / r["mp"]) for r in same])))
        subsets[f"change SD ratio, standardised difference above {k}"] = {
            "observed": slim(obs),
            "label_swap_null": {"ratio_2.5": pct(sw_est, 2.5), "median": pct(sw_est, 50), "ratio_97.5": pct(sw_est, 97.5),
                                "share_at_or_above_observed": float(np.mean(np.array(sw_est) >= obs["ratio"]))},
            "equal_true_sd_null": {"ratio_2.5": pct(eq_est, 2.5), "median": pct(eq_est, 50), "ratio_97.5": pct(eq_est, 97.5),
                                   "share_at_or_above_observed": float(np.mean(np.array(eq_est) >= obs["ratio"])),
                                   "mean_trials_selected": float(np.mean(eq_n))},
            "predicted_from_mean_sd_link": {"ratio": pred, "same_sign_trials_in_subset": len(same)}}
    out["subsets"] = subsets
    return out


# ------------------------------------------------------------------ 4. narrower margin and near-zero share
def margins(res):
    out = {}
    blocks = {"primary": res["primary"]}
    for k, v in res["sensitivity"].items():
        blocks[f"sensitivity, {k}"] = v
    for bname, block in blocks.items():
        for name, d in block.items():
            if d:
                out[f"{bname}: {name}"] = {"ratio": d["ratio"], "low": d["low"], "high": d["high"],
                                           "verdict_0.90_1.10": verdict_at(d["low"], d["high"], 0.90, 1.10),
                                           "verdict_0.95_1.05": verdict_at(d["low"], d["high"], 0.95, 1.05)}
    return out


def near_zero(pairs):
    _, change = sets(pairs)
    same = [r for r in change if r["mt"] * r["mp"] > 0]
    keep = [r for r in same if abs(r["mt"]) > 0.5 * r["st"] and abs(r["mp"]) > 0.5 * r["sp"]]
    return {"change_trials": len(change), "same_direction": len(same), "same_direction_both_above_half_sd": len(keep),
            "share_of_same_direction_not_above_half_sd": 1 - len(keep) / len(same),
            "share_of_all_change_trials_not_in_that_subset": 1 - len(keep) / len(change)}


def main():
    quick = "--quick" in sys.argv
    reps, draws = (3, 3) if quick else (200, 100)
    rng, nprng = random.Random(SEED), np.random.default_rng(20261223)
    ai = parse_ai_check(ROOT / "results" / "ai_check_v3.md")
    pl = json.loads((ROOT / "data" / "pairs.json").read_text(encoding="utf-8"))
    v3 = json.loads((ROOT / "data" / "pairs_v3.json").read_text(encoding="utf-8"))
    res = json.loads((ROOT / "results" / "results.json").read_text(encoding="utf-8"))
    res3 = json.loads((ROOT / "results" / "results_v3.json").read_text(encoding="utf-8"))
    audit = audit_block(ai)
    in_v3 = {r["nct"] for r in v3 if r["kind"] == "main"}
    wrong = {r["nct"] for r in ai if r["verdict"] == "wrong"}
    flagged = {r["nct"] for r in ai if r["verdict"] != "ok"}
    assert wrong <= in_v3, "AI-check NCT not in pairs_v3: " + str(wrong - in_v3)
    hi = audit["rate_wrong"]["ci_high"]
    out = {"audit": audit, "software": {"numpy": np.__version__, "seed": SEED},
           "contamination_v3": contamination(v3, wrong, flagged, rng, draws, [audit["rate_wrong"]["rate"], round(hi, 3)]),
           "null_planned": null_block(pl, rng, nprng, reps),
           "margins_planned": margins(res), "margins_revised": margins(res3),
           "near_zero_planned": near_zero(pl), "near_zero_revised": near_zero(v3),
           "cortes_sd_ratio": {"variance_ratio": [0.89, 0.81, 0.97], "sd_ratio": [math.sqrt(x) for x in (0.89, 0.81, 0.97)]}}
    name = "robustness_quick.json" if quick else "robustness.json"
    (ROOT / "results" / name).write_text(json.dumps(out, indent=1, default=float), encoding="utf-8")
    print("written", name)


if __name__ == "__main__":
    main()
