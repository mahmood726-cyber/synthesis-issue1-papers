"""Tests on synthetic data only.  python -m pytest -q code/test_code.py"""
import json
import math
import subprocess
from collections import Counter
from pathlib import Path

import numpy as np
import pytest

import analyse as A
import extract as E
import rules as R

RSCRIPT = Path("C:/Program Files/R/R-4.6.0/bin/Rscript.exe")


# ------------------------------------------------------------ conversions and edge cases
def test_se_to_sd():
    assert R.to_sd(2.0, 25, "Standard Error") == 10.0
    assert R.to_sd(10.0, 25, "Standard Deviation") == 10.0


@pytest.mark.parametrize("spread,n,kind", [(0.0, 20, "Standard Deviation"), (-1.0, 20, "Standard Deviation"),
                                           (None, 20, "Standard Deviation"), (1.0, 1, "Standard Error"),
                                           (1.0, 20, "95% Confidence Interval"), (float("nan"), 20, "Standard Deviation")])
def test_unusable_dispersion(spread, n, kind):
    assert R.to_sd(spread, n, kind) is None


def row(**kw):
    base = dict(kind="main", nct="N", sponsor="s", area="a", family="f", drugs=[], vtype="final", nt=50, np=50,
                mt=10.0, mp=10.0, st=2.0, sp=2.0, se=False, ratio_unit=True, bounded=False, matched_by_label=True,
                placebo_word=True)
    base.update(kw)
    return base


def test_effect_sizes():
    y, v = A.ln_cvr(row(mt=20.0, st=4.0))  # same CV in both arms
    assert abs(y) < 1e-12
    assert v == pytest.approx(2 * (0.2 ** 2 / 50 + 1 / 98))
    y, v = A.ln_vr(row(st=4.0, mt=-3.0, mp=0.0))  # defined for zero and negative means
    assert y == pytest.approx(math.log(2))
    assert v == pytest.approx(2 / 98)


@pytest.mark.parametrize("mt,mp", [(0.0, 5.0), (-2.0, 5.0), (5.0, -0.1)])
def test_cv_ratio_refuses_non_positive_means(mt, mp):
    with pytest.raises(AssertionError):
        A.ln_cvr(row(mt=mt, mp=mp))
    assert E.stratum(row(mt=mt, mp=mp)) == "final, no CV"
    assert E.stratum(row(mt=mt, mp=mp, vtype="change")) == "change"


def test_value_type():
    assert R.value_type("HbA1c", "Change at week 12", "%", "", "") == "change"
    assert R.value_type("Change in HbA1c", "Baseline", "%", "", "") == "change"  # row dropped earlier by BASELINE_ROW
    for row_title in ("Baseline", "Mean baseline LSAS total", "Knee Flexion - Baseline"):
        assert R.baseline_row(row_title)
    for row_title in ("Baseline change to week 4", "Week 12", "Baseline to Week 8", "Change from baseline", ""):
        assert not R.baseline_row(row_title)
    assert R.value_type("HAM-D total", "Week 8", "units on a scale", "Change from baseline to week 8", "") == "change"
    assert R.value_type("HAM-D total", "Week 8", "units on a scale", "Baseline and week 8", "") == "final"


def test_text_exclusions():
    ex = R.outcome_excluded
    assert ex("Percentage of Participants With Response", "percentage of participants", "", "")
    assert ex("Number of Exacerbations", "exacerbations", "", "")
    assert ex("Numbers of Drinking Days", "days", "", "") and ex("Inflammatory Lesion Counts", "lesions", "", "")
    assert ex("Rate of Change in FVC", "L/year", "", "") is None and ex("CD4 count", "cells/uL", "", "") is None
    assert ex("Cmax of Drug", "ng/mL", "", "")
    assert ex("Pain score", "score", "", "Least squares mean from a mixed model")
    assert ex("Percent change in LDL cholesterol", "percent change", "", "") is None
    assert ex("Percentage of time in range", "percentage of time", "", "") is None


ARMS = [{"label": "Drug 5 mg", "type": "EXPERIMENTAL"}, {"label": "Drug 10 mg", "type": "EXPERIMENTAL"},
        {"label": "Naproxen", "type": "ACTIVE_COMPARATOR"}, {"label": "Placebo", "type": "PLACEBO_COMPARATOR"}]


def groups(*titles):
    return [{"id": f"g{i}", "title": t} for i, t in enumerate(titles)]


def roles(gs, arms=ARMS, iv=()):
    return [r for r, _ in R.classify_groups(gs, arms, list(iv)).values()]


def test_group_roles():
    assert roles(groups("Placebo", "Drug 5 mg", "Drug 10 mg", "Naproxen")) == ["placebo", "experimental",
                                                                               "experimental", "active"]
    assert roles(groups("Placebo matching Drug 5 mg", "Drug + Placebo")) == ["placebo", None]
    add = [{"label": "A", "type": "EXPERIMENTAL"}, {"label": "B", "type": "PLACEBO_COMPARATOR"}]
    assert roles(groups("Placebo + Pioglitazone", "Linagliptin + Pioglitazone"), add) == ["placebo", "experimental"]
    assert roles(groups("Boost", "Control"), [{"label": "Boost", "type": "EXPERIMENTAL"},
                                              {"label": "Placebo", "type": "PLACEBO_COMPARATOR"}]) == ["experimental", "placebo"]
    assert roles(groups("Total", "Open-label Drug 5 mg", "All Placebo")) == [None, None, None]


def test_inert_wording_and_skipped_groups():
    usual = [{"label": "Telehealth", "type": "EXPERIMENTAL"}, {"label": "Usual Care", "type": "PLACEBO_COMPARATOR"}]
    assert not R.has_inert_wording(usual, "Usual Care")
    usual[1]["interventionNames"] = ["Drug: Normal saline"]
    assert R.has_inert_wording(usual, "Usual Care")
    assert not R.has_inert_wording(usual, "Usual Care", R.PLACEBO_WORD)
    for title in ("Drug + Placebo (Baseline)", "Arm D. Placebo [Part I]; Drug 40 mg [Part II]", "Placebo then Drug"):
        assert R.SKIP_GROUP.search(title)
    for title in ("Placebo/Morphine", "Placebo + Glyburide", "Placebo (Double-Blind)"):
        assert not R.SKIP_GROUP.search(title)


def test_multi_arm_choice():
    assert R.choose_treatment([(30, "Drug 5 mg", "a"), (40, "Drug 1 mg", "b")])[2] == "b"  # most analysed
    assert R.choose_treatment([(40, "Drug 5 mg", "a"), (40, "Drug 10 mg", "b")])[2] == "b"  # tie: highest dose
    assert R.choose_treatment([(40, "Drug 500 mcg", "a"), (40, "Drug 1 g", "b"), (40, "Drug 2 mg", "c")])[2] == "b"
    assert R.choose_treatment([(40, "Drug A", "a"), (40, "Drug 10 mg", "b")])[2] == "a"  # not comparable: first
    assert R.choose_treatment([(40, "Drug 10 mg", "a"), (40, "Drug 10 mg qd", "b")])[2] == "a"


def test_greek_mu_dose():
    assert R.dose("Drug 50 \u03bcg") == R.dose("Drug 50 \u00b5g") == ("mg", 0.05)


def test_row_choice():
    assert R.pick_row([("Week 4", 1), ("Week 12", 2), ("Week 8", 3)])[1] == 2
    assert R.pick_row([("Systolic", 1), ("Week 12", 2)])[1] == 1


def study(measure, model="PARALLEL", title="A trial"):
    return {"protocolSection": {
        "identificationModule": {"nctId": "NCT0", "briefTitle": title},
        "designModule": {"studyType": "INTERVENTIONAL", "designInfo": {"allocation": "RANDOMIZED", "interventionModel": model}},
        "armsInterventionsModule": {"armGroups": ARMS}},
        "resultsSection": {"outcomeMeasuresModule": {"outcomeMeasures": [measure]}}}


MEASURE = {"type": "PRIMARY", "title": "Body weight", "paramType": "MEAN", "dispersionType": "Standard Error",
           "unitOfMeasure": "kg", "groups": groups("Placebo", "Drug 5 mg", "Drug 10 mg"),
           "denoms": [{"units": "Participants", "counts": [{"groupId": "g0", "value": "25"}, {"groupId": "g1", "value": "16"},
                                                          {"groupId": "g2", "value": "16"}]}],
           "classes": [{"categories": [{"measurements": [{"groupId": "g0", "value": "80", "spread": "2"},
                                                         {"groupId": "g1", "value": "78", "spread": "1"},
                                                         {"groupId": "g2", "value": "76", "spread": "3"}]}]}]}


def test_end_to_end_extraction():
    main, _ = E.trial(study(MEASURE), Counter())
    assert (main["treatment_group"], main["nt"], main["st"], main["np"], main["sp"]) == ("Drug 10 mg", 16, 12.0, 25, 10.0)
    assert main["vtype"] == "final" and main["matched_by_label"] and main["se"]
    for bad in (study(MEASURE, model="CROSSOVER"), study(MEASURE, title="A cluster-randomised trial"),
                study(MEASURE, title="A cross-over trial")):
        assert E.trial(bad, Counter())[0] is None
    small = json.loads(json.dumps(MEASURE))
    small["denoms"][0]["counts"][0]["value"] = "9"
    assert E.trial(study(small), Counter())[0] is None


# ------------------------------------------------------------ model
def simulate(seed, J=40, mu=0.05, ts=0.01, tt=0.02):
    rng = np.random.default_rng(seed)
    y, v, c = [], [], []
    for j in range(J):
        u = rng.normal(0, math.sqrt(ts))
        for _ in range(rng.integers(1, 9)):
            vi = rng.uniform(0.005, 0.05)
            y.append(mu + u + rng.normal(0, math.sqrt(tt + vi)))
            v.append(vi)
            c.append(f"s{j:03d}")
    return y, v, c


def test_sherman_morrison_matches_dense():
    y, v, c = simulate(1, J=8)
    data = A.arrange(np.array(y), np.array(v), c, np.ones((len(y), 1)))
    ts, tt = 0.013, 0.021
    V = np.diag(np.array(v) + tt) + ts * np.equal.outer(np.array(c), np.array(c))
    W, one, yy = np.linalg.inv(V), np.ones(len(y)), np.array(y)
    M = 1 / (one @ W @ one)
    b = M * (one @ W @ yy)
    dense = np.linalg.slogdet(V)[1] + math.log(1 / M) + (yy - b) @ W @ (yy - b)
    beta, _, m2 = A.gls(data, ts, tt)
    assert beta[0] == pytest.approx(b) and m2 == pytest.approx(dense)


def test_balanced_clusters_df_and_coverage():
    J = 12
    f = A.fit(np.random.default_rng(3).normal(size=J), np.full(J, 0.5), [str(i) for i in range(J)])
    assert f["df"][0] == pytest.approx(J - 1)
    hits = 0
    for seed in range(200):
        y, v, c = simulate(100 + seed, J=25)
        r = A.fit(y, v, c)
        half = A.stats.t.ppf(0.975, r["df"][0]) * r["se"][0]
        hits += abs(r["beta"][0] - 0.05) <= half
    assert 0.90 <= hits / 200 <= 0.99


def test_regression_recovers_slope():
    rng = np.random.default_rng(5)
    rows = []
    for i in range(600):
        lm = rng.normal(0, 0.3)
        sp = 2.0
        st = sp * math.exp(0.5 * lm + rng.normal(0, 0.05))
        rows.append(row(sponsor=f"s{i % 40}", mt=10 * math.exp(lm), mp=10.0, st=st, sp=sp))
    out = A.regression(rows)
    assert out["slope_on_ln_mean_ratio"]["estimate"] == pytest.approx(0.5, abs=0.05)


def test_verdict():
    assert A.verdict(0.95, 1.05) == "no material change"
    assert A.verdict(1.11, 1.3) == "material"
    assert A.verdict(0.7, 0.89) == "material"
    assert A.verdict(0.88, 1.02) == "inconclusive"


def synthetic_pairs():
    rng = np.random.default_rng(11)
    out = []
    for i in range(400):
        vtype = "change" if i % 2 else "final"
        nt, np_ = int(rng.integers(10, 200)), int(rng.integers(10, 200))
        mt, mp = float(rng.uniform(5, 50)), float(rng.uniform(5, 50))
        sp = float(rng.uniform(1, 10))
        out.append(row(nct=f"NCT{i:08d}", sponsor=f"s{int(rng.zipf(1.6)) % 60}", vtype=vtype, nt=nt, np=np_, mt=mt, mp=mp,
                       st=sp * math.exp(rng.normal(0.02, 0.25)), sp=sp, outcome_index=0, outcome_title="x", unit="u", row="",
                       treatment_group="t", placebo_group="p", area="a" if i % 3 else "b", drugs=["d"] if i % 5 == 0 else []))
    return out


def test_full_analysis_runs():
    out = A.analyse(synthetic_pairs())
    for r in out["primary"].values():
        assert r["low"] < r["ratio"] < r["high"] and r["pi_low"] < r["low"]


@pytest.mark.skipif(not RSCRIPT.exists(), reason="R not installed at the expected path")
def test_second_implementation_agrees(tmp_path):
    pairs = synthetic_pairs()
    (tmp_path / "pairs.json").write_text(json.dumps(pairs), encoding="utf-8")
    subprocess.run([str(RSCRIPT), str(Path(__file__).with_name("check.R")), str(tmp_path / "pairs.json"),
                    str(tmp_path / "check.json")], check=True, capture_output=True, timeout=300)
    theirs = json.loads((tmp_path / "check.json").read_text(encoding="utf-8"))
    ours = A.analyse(pairs)["primary"]
    for name, r in theirs.items():
        assert r["trials"] == ours[name]["trials"]
        for key in ("ratio", "low", "high"):
            assert r[key] == pytest.approx(ours[name][key], abs=2e-4)
