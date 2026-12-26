"""Pilot on trials OUTSIDE the primary sample only. Writes aggregate counts, no identifiers."""
import collections
import json
import pathlib
import sys

import common as C

RP = "AREA[DesignAllocation]RANDOMIZED AND AREA[DesignInterventionModel]PARALLEL"


def outside_primary(s, stratum):
    """True only if the study cannot enter the primary sample and belongs to this stratum."""
    reason = C.exclusion(s)
    if stratum == "three_plus_arms":
        arms = s.get("protocolSection", {}).get("armsInterventionsModule", {}).get("armGroups") or []
        return reason is None and len(arms) >= 3
    want = {"non_randomised": "not_randomised", "crossover": "not_parallel",
            "cluster": "cluster", "stratified_by_sex": "stratified_by_sex"}[stratum]
    return reason == want


STRATA = {
    "three_plus_arms": (RP, None),
    "non_randomised": ("AREA[DesignAllocation]NON_RANDOMIZED AND AREA[DesignInterventionModel]PARALLEL", None),
    "crossover": ("AREA[DesignAllocation]RANDOMIZED AND AREA[DesignInterventionModel]CROSSOVER", None),
    "cluster": (RP, "cluster"),
    "stratified_by_sex": (RP, "stratified AND (sex OR gender)"),
}


def summarise(name):
    adv, term = STRATA[name]
    c = collections.Counter()
    exp = collections.defaultdict(float)
    obs = collections.Counter()
    pair = name == "three_plus_arms"
    for s in C.fetch(adv, term):
        c["fetched"] += 1
        if not outside_primary(s, name):
            c["skipped_not_in_stratum"] += 1
            continue
        row, why = C.extract(s, pair_only=pair)
        if row is None and why == "not_two_arm_two_group":
            c["excl_" + why] += 1
            continue
        if row is None:
            c["excl_" + why] += 1
            continue
        c["analysed"] += 1
        if row["baseline_equals_started"] is not None:
            c["started_known"] += 1
            c["baseline_n_differs_from_started"] += not row["baseline_equals_started"]
        for a in (0.05, 0.01, 0.001, 1e-6):
            p, e = C.evaluate(row, a)
            obs[str(a)] += p < a
            exp[str(a)] += e
        c["identical_split"] += (row["f1"], row["m1"]) == (row["f2"], row["m2"])
    out = dict(c)
    out["thresholds"] = {a: {"observed": obs[a], "expected": round(exp[a], 2),
                             "ratio": round(obs[a] / exp[a], 2) if exp[a] else None} for a in exp}
    return out


if __name__ == "__main__":
    dest = pathlib.Path(__file__).resolve().parents[1] / "pilot"
    for name in sys.argv[1:] or STRATA:
        r = summarise(name)
        (dest / f"{name}.json").write_text(json.dumps(r, indent=1), encoding="utf-8")
        print(name, json.dumps(r), flush=True)
