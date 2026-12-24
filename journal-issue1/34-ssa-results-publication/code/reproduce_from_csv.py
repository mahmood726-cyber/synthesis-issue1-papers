"""Recompute the sponsor contrasts (primary and post hoc, with sponsor bootstrap intervals) from results/trial_level.csv alone,
and compare them with results/results.json."""
import csv, json, pathlib, sys
import numpy as np
ROOT = pathlib.Path(__file__).resolve().parent.parent
IND, ACA = "Industry", "Academic and other"

def contrast(rows, stratum, to="pooled"):
    two = [r for r in rows if r["group"] in (IND, ACA)]
    levels = sorted({stratum(r) for r in two}); names = sorted({r["sponsor_key"] for r in two})
    at = {v: i for i, v in enumerate(levels)}; ix = {s: i for i, s in enumerate(names)}
    T = np.zeros((len(names), 4 * len(levels)))  # per sponsor and stratum: industry n, posted; academic n, posted
    for r in two:
        c = 4 * at[stratum(r)] + 2 * (r["group"] == ACA)
        T[ix[r["sponsor_key"]], c] += 1; T[ix[r["sponsor_key"]], c + 1] += r["P"] == "True"
    def estimate(v):
        a = v.reshape(len(levels), 4); a = a[(a[:, 0] > 0) & (a[:, 2] > 0)]
        weight = a[:, 0] + a[:, 2] if to == "pooled" else a[:, 0 if to == "industry" else 2]
        return 100 * float((weight * (a[:, 1] / a[:, 0] - a[:, 3] / a[:, 2])).sum() / weight.sum())
    rng = np.random.default_rng(20261216)
    draws = [estimate(np.bincount(rng.integers(0, len(names), len(names)), minlength=len(names)) @ T) for _ in range(10000)]
    return [estimate(T.sum(0)), *np.percentile(draws, [2.5, 97.5]).tolist()]

def interaction(rows):
    """Difference (industry minus academic) with a drug-development phase minus that with phase not applicable."""
    names = sorted({r["sponsor_key"] for r in rows}); ix = {s: i for i, s in enumerate(names)}
    T = np.zeros((len(names), 8))  # n and posted for: drug industry, drug academic, NA industry, NA academic
    for r in rows:
        c = 4 * (r["phase"] == "NA") + 2 * (r["group"] == ACA)
        T[ix[r["sponsor_key"]], c] += 1; T[ix[r["sponsor_key"]], c + 1] += r["P"] == "True"
    def estimate(v):
        if not v[0::2].all(): return None
        p = v[1::2] / v[0::2]
        return 100 * float((p[0] - p[1]) - (p[2] - p[3]))
    rng = np.random.default_rng(20261216)
    draws = [estimate(np.bincount(rng.integers(0, len(names), len(names)), minlength=len(names)) @ T) for _ in range(10000)]
    return [estimate(T.sum(0)), *np.percentile([d for d in draws if d is not None], [2.5, 97.5]).tolist()]

def main():
    rows = [r for r in csv.DictReader((ROOT / "results/trial_level.csv").open(encoding="utf-8")) if r["in_ssa"] == "True"]
    R = json.loads((ROOT / "results/results.json").read_text(encoding="utf-8"))
    na = lambda r: r["phase"] == "NA"
    yr = lambda r: r["pcd"][:4]
    spec = {"us": (lambda r: True, lambda r: (r["us"],)), "us_out": (lambda r: True, lambda r: (r["us"], r["outside"])),
            "us_phase": (lambda r: True, lambda r: (r["us"], r["phase"])), "us_na": (lambda r: True, lambda r: (r["us"], na(r))),
            "us_out_na": (lambda r: True, lambda r: (r["us"], r["outside"], na(r))), "us_out_phase": (lambda r: True, lambda r: (r["us"], r["outside"], r["phase"])),
            "in_na": (na, lambda r: (r["us"],)), "no_na": (lambda r: not na(r), lambda r: (r["us"],)),
            "us_year": (lambda r: True, lambda r: (r["us"], yr(r))), "us_out_na_year": (lambda r: True, lambda r: (r["us"], r["outside"], na(r), yr(r))),
            "us_out_phase_year": (lambda r: True, lambda r: (r["us"], r["outside"], r["phase"], yr(r)))}
    only = lambda r: r["outside"] == "False"
    africa = {"crude": lambda r: (), "phase": lambda r: (r["phase"],), "na": lambda r: (na(r),), "year": lambda r: (yr(r),),
              "na_year": lambda r: (na(r), yr(r)), "phase_year": lambda r: (r["phase"], yr(r))}
    for k, f in africa.items(): spec["africa " + k] = (only, f)
    bad = 0
    want = {"primary": [R["primary"][k] for k in ("std_rd", "lo", "hi")], **{k: [v[x] for x in ("rd", "lo", "hi")] for k, v in R["case_mix"].items()},
            **{"africa " + k: [v[x] for x in ("rd", "lo", "hi")] for k, v in R["africa_only"]["adjusted"].items()}}
    for name, expected in want.items():
        keep, stratum = spec["us" if name == "primary" else name]
        got = contrast([r for r in rows if keep(r)], stratum)
        ok = max(abs(a - b) for a, b in zip(got, expected)) < 1e-6
        bad += not ok
        print(f"{name}: {got[0]:.1f} ({got[1]:.1f} to {got[2]:.1f}) {'matches' if ok else 'DIFFERS'}")
    spec.update({"africa_drug_by_phase": (lambda r: only(r) and not na(r), lambda r: (r["phase"],)),
                 **{"africa_" + k: (only, f) for k, f in africa.items() if k != "crude"}})
    extra = 0
    for name, by in R["weighting"].items():
        keep, stratum = spec[name]
        for to, v in by.items():
            got = contrast([r for r in rows if keep(r)], stratum, to)
            ok = max(abs(a - v[x]) for a, x in zip(got, ("rd", "lo", "hi"))) < 1e-6
            bad += not ok; extra += 1
            print(f"{name}, {to} mix: {got[0]:.1f} ({got[1]:.1f} to {got[2]:.1f}) {'matches' if ok else 'DIFFERS'}")
    region = [r for r in rows if r["outside"] == "False" and r["group"] in (IND, ACA)]
    sizes = {}
    for r in region:
        if r["group"] == IND: sizes[r["sponsor_key"]] = sizes.get(r["sponsor_key"], 0) + 1
    largest = sorted(sizes, key=lambda k: (-sizes[k], k))[0]  # keys follow the order of the names
    for label, sub in (("all", region), ("largest_left_out", [r for r in region if r["sponsor_key"] != largest])):
        got = interaction(sub)
        ok = max(abs(a - R["interaction"][label][k]) for a, k in zip(got, ("rd", "lo", "hi"))) < 1e-6
        bad += not ok; extra += 1
        print(f"interaction, {label}: {got[0]:.1f} ({got[1]:.1f} to {got[2]:.1f}) {'matches' if ok else 'DIFFERS'}")
    print(f"{len(want) + extra} contrasts, {bad} mismatches")
    for g in ("Industry", "US federal", "Other government", "Academic and other", "All"):
        s = [r for r in rows if g in ("All", r["group"])]
        names = sorted({r["sponsor_key"] for r in s}); ix = {v: i for i, v in enumerate(names)}
        T = np.zeros((len(names), 2))
        for r in s: T[ix[r["sponsor_key"]]] += 1, r["P"] == "True"
        m = np.random.default_rng(20261216).multinomial(len(names), np.full(len(names), 1 / len(names)), size=10000) @ T
        got = np.percentile(100 * m[:, 1] / m[:, 0], [2.5, 97.5])
        ok = max(abs(got[i] - R["clustered"][g]["P"][k]) for i, k in enumerate(("lo", "hi"))) < 1e-6
        bad += not ok
        print(f"percentage, {g}: {got[0]:.1f} to {got[1]:.1f} {'matches' if ok else 'DIFFERS'}")
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()
