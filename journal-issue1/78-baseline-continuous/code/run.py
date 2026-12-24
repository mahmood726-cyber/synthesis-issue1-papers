"""Study 78 orchestration.

  python code/run.py build  --aact DIR --aact-tables DIR [--split pilot|main]   (stage 1, local data only)
  python code/run.py design                      (pilot split: expected counts only; chooses the margin; no observed p printed)
  python code/run.py pilot                       (pilot split: controls, synthetic null, pipeline checks)
  python code/run.py main                        (ONCE, after PROTOCOL.sha256 verifies; main split; needs data/measures_main.jsonl)
Aggregates go to pilot/ and results/. Per-measure rows stay in data/ (git-ignored) and are never published.
"""
import argparse
import hashlib
import json
import pathlib
import sys

import numpy as np

HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import analyse as A  # noqa: E402
import common as C  # noqa: E402

PHI_DESIGN = 3.0          # pessimistic dispersion assumed for the margin rule (correlated measures per trial); not estimated from any outcome
SIM_REPS = 400
REPLICATE_TO_MAIN = 4     # main split is ~4x the pilot split (8 of 10 buckets vs 2 of 10)
TRUE_RATIOS = (1.0, 1.05, 1.1, 1.2, 1.3, 1.5, 2.0)
NULL_SEED = 78


def sha(path):
    return hashlib.sha256(pathlib.Path(path).read_bytes()).hexdigest()


def verify_frozen():
    lst = ROOT / "PROTOCOL.sha256"
    if not lst.exists():
        raise SystemExit("PROTOCOL.sha256 missing: protocol is not frozen; refusing to run the main sample")
    bad = []
    for line in lst.read_text(encoding="utf-8").splitlines():
        if not line.strip():
            continue
        h, name = line.split(None, 1)
        name = name.strip().lstrip("*")
        if sha(ROOT / name) != h:
            bad.append(name)
    if bad:
        raise SystemExit("frozen file(s) changed, refusing to run the main sample: " + ", ".join(bad))


def write_json(path, obj):
    pathlib.Path(path).parent.mkdir(parents=True, exist_ok=True)
    pathlib.Path(path).write_text(json.dumps(obj, indent=1, sort_keys=True, default=float) + "\n", encoding="utf-8")


def rows_for(split, path):
    rows = [r for r in A.load_rows(path) if r["split"] == split and A.stratum_of(r)]
    if split == "pilot" and any(r["split"] != "pilot" for r in rows):
        raise SystemExit("main-split rows found in a pilot run")
    return rows


def by_stratum(rows):
    return {s: [r for r in rows if s in A.stratum_of(r)] for s in ("main", "pos", "neg")}


def synthetic_null_rows(rows, seed=NULL_SEED):
    """Replace each measure by one drawn from its own null: common true mean, common SD (the pooled reported SD),
    sample means and SDs drawn from their sampling distributions, then rounded to the decimals of the original
    report. Pipeline control for the whole chain (rounding included): O/E must be ~1."""
    out = []
    for i, r in enumerate(rows):
        rng = np.random.default_rng([seed, i])
        n1, n2 = r["n"]
        s1, s2 = r["sd"]
        sp = float(np.sqrt(((n1 - 1) * s1 ** 2 + (n2 - 1) * s2 ** 2) / (n1 + n2 - 2)))
        mu = (n1 * r["m"][0] + n2 * r["m"][1]) / (n1 + n2)
        m = [rng.normal(mu, sp / np.sqrt(n)) for n in (n1, n2)]
        sd = [sp * np.sqrt(rng.chisquare(n - 1) / (n - 1)) for n in (n1, n2)]
        q = dict(r)
        q["m"] = [round(float(m[k]), r["dm"][k]) for k in (0, 1)]
        q["sd"] = [max(round(float(sd[k]), r["dsd"][k]), 10.0 ** -r["dsd"][k]) for k in (0, 1)]
        out.append(q)
    return out


def cmd_design(a):
    rows = A.compute(rows_for("pilot", a.measures))
    out = {"split": "pilot", "note": "expected counts only; observed p values are not read in this function"}
    strata = by_stratum(rows)
    tb = None
    for s, rs in strata.items():
        d = A.design_only(rs)
        out[s] = {"measures": d["measures"], "trials": d["trials"], "E_body": d["E_body"], "E_tail_p<1e-4": d["E_tail"]}
        if s == "main":
            tb = d["trial_E_body"]
    e_main = np.tile(tb, REPLICATE_TO_MAIN)
    out["expected_main_E_body_approx"] = float(e_main.sum())
    out["expected_main_measures_approx"] = out["main"]["measures"] * REPLICATE_TO_MAIN

    def p_consistent(m):
        return C.simulate_verdicts(e_main, 1.0, m, PHI_DESIGN, SIM_REPS, 78)["consistent with chance"]

    margin = C.choose_margin(p_consistent)
    out["body_margin_rule"] = (f"smallest candidate in (1.05,1.10,1.15,1.20,1.25,1.30,1.40,1.50) with P(consistent|true ratio 1, "
                               f"dispersion {PHI_DESIGN}) >= 0.90, simulated with {SIM_REPS} reps on expected body counts")
    out["body_margin"] = margin
    out["tail_margin_per_measure"] = C.TAIL_MARGIN
    pw = {}
    for phi in (1.0, 2.0, 3.0):
        for tr in TRUE_RATIOS:
            pw[f"body phi={phi} true={tr}"] = C.simulate_verdicts(e_main, tr, margin, phi, SIM_REPS, 79)
    out["power_body"] = pw
    n_main = out["expected_main_measures_approx"]
    et = out["main"]["E_tail_p<1e-4"] * REPLICATE_TO_MAIN
    from scipy.stats import poisson
    pt = {}
    for rate in (0.0, 0.0005, 0.001, 0.002, 0.003, 0.005):
        lam = et + rate * n_main
        v = {"excess": 0.0, "consistent with chance": 0.0, "inconclusive": 0.0}
        for o in range(0, int(lam + 12 * np.sqrt(lam + 1)) + 20):
            pr = poisson.pmf(o, lam)
            m_ = max(o, 1)
            ci = C.rate_ci(np.ones(o) if o else [0.0], np.full(m_, et / m_), n_main)
            v[C.verdict_rate(ci)] += pr
        pt[f"tail true excess rate={rate}"] = v
    out["power_tail_poisson"] = pt
    write_json(ROOT / "pilot" / "design.json", out)
    print(json.dumps({k: v for k, v in out.items() if not k.startswith("power")}, indent=1))


def run_strata(rows, margin):
    strata = by_stratum(rows)
    out = {"margins": margin}
    for s, rs in strata.items():
        out[s] = A.summarise(rs, margin)
    out["synthetic_null_main"] = A.summarise(A.compute(synthetic_null_rows(strata["main"])), margin, full=True)
    out["controls"] = {
        "positive_control_tail": out["pos"].get("tail_verdict"), "positive_control_body": out["pos"].get("body_verdict"),
        "negative_control_tail": out["neg"].get("tail_verdict"), "negative_control_body": out["neg"].get("body_verdict"),
        "synthetic_null_tail": out["synthetic_null_main"].get("tail_verdict"),
        "synthetic_null_body": out["synthetic_null_main"].get("body_verdict"),
    }
    return out


def _brief(out):
    for s in ("pos", "neg", "main", "synthetic_null_main"):
        t, b_ = out[s]["tail"], out[s]["body"]
        print(s, out[s]["measures"], "measures", "TAIL O", t["O"], "E", round(t["E"], 2), "delta", round(t["delta"], 5),
              out[s].get("tail_verdict"), "| BODY O", b_["O"], "E", round(b_["E"], 1), "ratio", round(b_["ratio"], 3),
              round(b_["lo"], 3), round(b_["hi"], 3), out[s].get("body_verdict"))


def cmd_pilot(a):
    d = json.loads((ROOT / "pilot" / "design.json").read_text(encoding="utf-8"))
    margin = {"body": d["body_margin"], "tail": d["tail_margin_per_measure"]}
    rows = A.compute(rows_for("pilot", a.measures))
    out = {"split": "pilot"}
    out.update(run_strata(rows, margin))
    write_json(ROOT / "pilot" / "pilot_results.json", out)
    _brief(out)


def cmd_main(a):
    verify_frozen()
    d = json.loads((ROOT / "pilot" / "design.json").read_text(encoding="utf-8"))
    margin = {"body": d["body_margin"], "tail": d["tail_margin_per_measure"]}
    rows = A.compute(rows_for("main", a.measures_main))
    out = {"split": "main"}
    out.update(run_strata(rows, margin))
    write_json(ROOT / "results" / "results.json", out)
    _brief(out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("stage", choices=["build", "design", "pilot", "main"])
    ap.add_argument("--aact", default=None)
    ap.add_argument("--aact-tables", default=None)
    ap.add_argument("--split", default="pilot", choices=["pilot", "main"])
    ap.add_argument("--measures", default=str(ROOT / "data" / "measures.jsonl"))
    ap.add_argument("--measures-main", default=str(ROOT / "data" / "measures_main.jsonl"))
    a = ap.parse_args()
    if a.stage == "build":
        import build
        out = a.measures if a.split == "pilot" else a.measures_main
        print(json.dumps(build.build(a.aact, out, a.aact_tables, a.split), indent=1))
    elif a.stage == "design":
        cmd_design(a)
    elif a.stage == "pilot":
        cmd_pilot(a)
    else:
        cmd_main(a)
