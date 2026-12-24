"""Frozen analysis. usage: python analyse.py design.jsonl.gz main_flow.jsonl.gz results.json
Refuses to run unless PROTOCOL.sha256 matches. Pilot trials are never analysed."""
import collections
import gzip
import json
import sys

import numpy as np

import core

REPS, SEED = 2000, 68


def read(path):
    return {s["protocolSection"]["identificationModule"]["nctId"]: s
            for s in map(json.loads, gzip.open(path, "rt", encoding="utf-8")) if "protocolSection" in s}


def build(design, flow, scope):
    rows, excl = [], collections.Counter()
    for nct, d in sorted(design.items()):
        if not core.eligible_design(d):
            continue
        g = core.covariates(d)
        if nct not in flow:
            excl[(g["open"], "not returned")] += 1
            continue
        row, why = core.parse(flow[nct], scope)
        if row is None:
            excl[(g["open"], why)] += 1
            continue
        rows.append(dict(row, **g))
    return rows, {f"{'open' if o else 'masked'}: {w}": n for (o, w), n in sorted(excl.items())}


def phase_group(p):
    return {"PHASE3": "3", "PHASE2/PHASE3": "3", "PHASE4": "4", "PHASE2": "2", "PHASE1/PHASE2": "2",
            "PHASE1": "1", "EARLY_PHASE1": "1"}.get(p, "NA")


def matrix(rows):
    """Columns: open first, then covariates (no intercept; added by the fitter)."""
    dur = [r["duration"] for r in rows if r["duration"] is not None]
    med = float(np.median(dur)) if dur else 12.0
    cols = [[r["open"] for r in rows]]
    for lev in ("1", "2", "4", "NA"):
        cols.append([int(phase_group(r["phase"]) == lev) for r in rows])
    for lev in ("oncology", "infection", "mental", "cardiometabolic", "neurology", "respiratory", "musculoskeletal"):
        cols.append([int(r["condition"] == lev) for r in rows])
    cols.append([r["industry"] for r in rows])
    cols.append([np.log(r["ctl_n"] + r["exp_n"]) for r in rows])
    cols.append([np.log(r["ctl_n"] / r["exp_n"]) for r in rows])
    cols.append([np.log1p(med if r["duration"] is None else r["duration"]) for r in rows])
    cols.append([int(r["duration"] is None) for r in rows])
    return np.array(cols, float).T


def demean(a, groups, w):
    _, ix = np.unique(groups, return_inverse=True)
    tot = np.bincount(ix, weights=w)
    a2 = a.reshape(len(a), -1).astype(float)
    means = np.stack([np.bincount(ix, weights=w * a2[:, j]) / np.where(tot > 0, tot, 1) for j in range(a2.shape[1])], 1)
    return (a2 - means[ix]).reshape(a.shape)


def coef(y, x, w, strata=None):
    """Coefficient of the first column of x, weighted least squares, with intercept or stratum fixed effects."""
    if strata is None:
        strata = np.zeros(len(y))
    xd, yd = demean(x, strata, w), demean(y, strata, w)
    r = np.sqrt(w)
    return float(np.linalg.lstsq(xd * r[:, None], yd * r, rcond=None)[0][0])


def estimate(rows, y=None, adjust=True, strata=None, weight=None, reps=REPS):
    """Open minus masked in the mean within-trial difference, with lead-sponsor cluster percentile limits."""
    counts = {"n_open": sum(r["open"] for r in rows), "n_masked": sum(1 - r["open"] for r in rows)}
    if not counts["n_open"] or not counts["n_masked"]:
        return dict(counts, estimate=None, lo=None, hi=None)
    y = np.array([core.diff(r, "w") for r in rows] if y is None else y, float)
    x = matrix(rows) if adjust else np.array([[r["open"]] for r in rows], float)
    w = np.ones(len(rows)) if weight is None else np.array([weight(r) for r in rows], float)
    st = None if strata is None else np.array([r[strata] for r in rows])
    clusters = collections.defaultdict(list)
    for i, r in enumerate(rows):
        clusters[r["sponsor_key"]].append(i)
    groups = [np.array(v) for _, v in sorted(clusters.items())]
    rng = np.random.default_rng(SEED)
    boot = []
    for _ in range(reps):
        k = np.bincount(rng.integers(0, len(groups), len(groups)), minlength=len(groups))
        mult = np.zeros(len(rows))
        for g, n in zip(groups, k):
            mult[g] = n
        keep = mult > 0
        boot.append(coef(y[keep], x[keep], (w * mult)[keep], None if st is None else st[keep]))
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return {"estimate": coef(y, x, w, st), "lo": float(lo), "hi": float(hi),
            "sponsors": len(groups), **counts}


def verdict(e):
    if e["estimate"] >= 2 and e["lo"] > 0:
        return "material excess"
    if e["estimate"] <= -2 and e["hi"] < 0:
        return "material deficit"
    if e["lo"] > -1 and e["hi"] < 1:
        return "negligible"
    return "inconclusive"


def mixed_strata(rows, key):
    """Rows whose stratum holds both open and masked trials (and is not blank)."""
    seen = collections.defaultdict(set)
    for r in rows:
        seen[r[key]].add(r["open"])
    return [r for r in rows if r[key] and len(seen[r[key]]) == 2]


def arm_means(rows):
    out = {}
    for name, o in (("open", 1), ("masked", 0)):
        rs = [r for r in rows if r["open"] == o]
        out[name] = {"n": len(rs), "control_pct": float(np.mean([100 * r["ctl_w"] / r["ctl_n"] for r in rs])),
                     "experimental_pct": float(np.mean([100 * r["exp_w"] / r["exp_n"] for r in rs])),
                     "difference": float(np.mean([core.diff(r, "w") for r in rs]))}
    return out


def run(design, flow, reps=REPS):
    rows, excl = build(design, flow, "single")
    full = [r for r in rows if r["complete"]]
    primary = estimate(full, reps=reps)
    neg = estimate(full, y=[core.diff(r, "death") for r in full], reps=reps)
    out = {"flow": {"excluded": excl, "parsed": len(rows), "complete": len(full),
                    "incomplete_open": sum(r["open"] for r in rows if not r["complete"]),
                    "incomplete_masked": sum(1 - r["open"] for r in rows if not r["complete"])},
           "arm_means": arm_means(full), "primary": primary, "verdict": verdict(primary),
           "negative_control_death": neg,
           "negative_control_flag": bool(abs(neg["estimate"]) > 0.5 and (neg["lo"] > 0 or neg["hi"] < 0))}
    s = out["secondary"] = {}
    s["unadjusted"] = estimate(full, adjust=False, reps=reps)
    s["preset_category_only"] = estimate(full, y=[core.diff(r, "w_preset") for r in full], reps=reps)
    s["same_comparator_drug"] = estimate(mixed_strata(full, "comparator_key"), strata="comparator_key", reps=reps)
    s["same_sponsor"] = estimate(mixed_strata(full, "sponsor_key"), strata="sponsor_key", reps=reps)
    s["weighted_by_size"] = estimate(full, weight=lambda r: min(r["ctl_n"] * r["exp_n"] / (r["ctl_n"] + r["exp_n"]), 250),
                                     reps=reps)
    for name, keep in (("min_50_per_arm", lambda r: min(r["ctl_n"], r["exp_n"]) >= 50),
                       ("phase_3", lambda r: phase_group(r["phase"]) == "3"),
                       ("oncology", lambda r: r["condition"] == "oncology"),
                       ("not_oncology", lambda r: r["condition"] != "oncology"),
                       ("exact_title_mapping", lambda r: r["mapping"] == "exact")):
        s[name] = estimate([r for r in full if keep(r)], reps=reps)
    for scope in ("first", "all"):
        rs, _ = build(design, flow, scope)
        s[scope + "_periods"] = estimate([r for r in rs if r["complete"]], reps=reps)
    # trials with unlisted reasons: extreme allocations, and allocation in the arm's listed proportion
    hi = [core.diff(r, "w", r["ctl_unreasoned"], 0) if r["open"] else core.diff(r, "w", 0, r["exp_unreasoned"])
          for r in rows]
    lo = [core.diff(r, "w", 0, r["exp_unreasoned"]) if r["open"] else core.diff(r, "w", r["ctl_unreasoned"], 0)
          for r in rows]
    s["missing_reasons_bound_high"] = estimate(rows, y=hi, reps=reps)
    s["missing_reasons_bound_low"] = estimate(rows, y=lo, reps=reps)
    return out


if __name__ == "__main__":
    if not core.check_frozen():
        sys.exit("protocol or code does not match PROTOCOL.sha256")
    res = run(read(sys.argv[1]), read(sys.argv[2]))
    with open(sys.argv[3], "w", encoding="utf-8", newline="\n") as f:
        json.dump(res, f, indent=1, sort_keys=True)
    print(res["verdict"], res["primary"])
