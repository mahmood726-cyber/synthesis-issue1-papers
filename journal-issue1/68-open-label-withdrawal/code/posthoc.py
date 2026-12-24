"""Post hoc and descriptive analyses, written after the frozen results were seen (17 December 2026).
Not part of the frozen protocol. Writes results/posthoc.json. usage: python -B code/posthoc.py"""
import json

import numpy as np

import analyse as A
import core

S = core.ROOT
design, flow = A.read(S / "data/design.jsonl.gz"), A.read(S / "data/main_flow.jsonl.gz")
rows, _ = A.build(design, flow, "single")
full = [r for r in rows if r["complete"]]
out = {"eligible": {"open": 0, "masked": 0}}
for d in design.values():
    if core.eligible_design(d):
        out["eligible"]["open" if A.core.covariates(d)["open"] else "masked"] += 1
out["design_snapshot"] = len(design)


def table1(rs):
    t = {"n": len(rs)}
    for name, f in (("phase 2", lambda r: A.phase_group(r["phase"]) == "2"),
                    ("phase 3", lambda r: A.phase_group(r["phase"]) == "3"),
                    ("phase 4", lambda r: A.phase_group(r["phase"]) == "4"),
                    ("oncology", lambda r: r["condition"] == "oncology"),
                    ("industry", lambda r: r["industry"] == 1),
                    ("any_withdrawal", lambda r: r["ctl_w"] + r["exp_w"] > 0),
                    ("any_death", lambda r: r["ctl_death"] + r["exp_death"] > 0),
                    ("similar_mapping", lambda r: r["mapping"] == "similar")):
        k = sum(map(f, rs))
        t[name] = [k, 100 * k / len(rs)]
    t["median_size"] = float(np.median([r["ctl_n"] + r["exp_n"] for r in rs]))
    t["median_months"] = float(np.median([r["duration"] for r in rs if r["duration"] is not None]))
    years = [int(design[r["nct_id"]]["protocolSection"]["statusModule"]["startDateStruct"]["date"][:4]) for r in rs
             if design[r["nct_id"]]["protocolSection"].get("statusModule", {}).get("startDateStruct")]
    t["start_quartiles"] = [float(np.percentile(years, q)) for q in (25, 75)]
    return t


out["table1"] = {n: table1([r for r in full if r["open"] == o]) for n, o in (("open", 1), ("masked", 0))}
out["incomplete"] = {}
for n, o in (("open", 1), ("masked", 0)):
    rs = [r for r in rows if r["open"] == o and not r["complete"]]
    out["incomplete"][n] = {
        "n": len(rs), "pct_of_parsed": 100 * len(rs) / sum(r["open"] == o for r in rows),
        "unlisted_control_pct": float(np.mean([100 * r["ctl_unreasoned"] / r["ctl_n"] for r in rs])),
        "unlisted_experimental_pct": float(np.mean([100 * r["exp_unreasoned"] / r["exp_n"] for r in rs])),
        "median_unlisted_control_pct": float(np.median([100 * r["ctl_unreasoned"] / r["ctl_n"] for r in rs])),
        "median_unlisted_experimental_pct": float(np.median([100 * r["exp_unreasoned"] / r["exp_n"] for r in rs]))}
# all parsed trials, counting only listed withdrawals
out["all_parsed_listed_only"] = A.estimate(rows)

# unlisted non-completers split in the arm's own listed proportion (arms with nothing listed: pooled proportion)
tot_w = sum(r["ctl_w"] + r["exp_w"] for r in rows)
listed = {}
for nct, d in design.items():
    if core.eligible_design(d) and nct in flow:
        row, _ = core.parse(flow[nct])
        if row is None:
            continue
        fl = flow[nct]["resultsSection"]["participantFlowModule"]
        m = core.map_groups(core.arms_by_type(flow[nct]), fl["groups"])
        listed[nct] = {s: sum(core.arm_flow(fl, g, fl["periods"])["reasons"].values())
                       for s, g in (("ctl", m[0]), ("exp", m[1]))}
pooled = tot_w / sum(v for x in listed.values() for v in x.values())
out["pooled_withdrawal_share_of_listed_reasons"] = 100 * pooled


def imputed(r, s):
    n = listed[r["nct_id"]][s]
    share = r[s + "_w"] / n if n else pooled
    return r[s + "_unreasoned"] * share


y = [core.diff(r, "w", imputed(r, "ctl"), imputed(r, "exp")) for r in rows]
out["all_parsed_proportional_imputation"] = A.estimate(rows, y=y)


# oncology minus other: interaction of open labelling with oncology (same covariates)
def interaction(rs, y):
    y = np.array(y, float)
    x = A.matrix(rs)
    onc = np.array([r["condition"] == "oncology" for r in rs], float)
    x = np.column_stack([x[:, 0] * onc, x])
    cl = {}
    for i, r in enumerate(rs):
        cl.setdefault(r["sponsor_key"], []).append(i)
    groups = [np.array(v) for _, v in sorted(cl.items())]
    rng = np.random.default_rng(A.SEED)
    boot = []
    for _ in range(A.REPS):
        mult = np.zeros(len(rs))
        for g, k in zip(groups, np.bincount(rng.integers(0, len(groups), len(groups)), minlength=len(groups))):
            mult[g] = k
        keep = mult > 0
        boot.append(A.coef(y[keep], x[keep], mult[keep]))
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return {"estimate": A.coef(y, x, np.ones(len(rs))), "lo": float(lo), "hi": float(hi)}


out["interaction_oncology"] = interaction(full, [core.diff(r, "w") for r in full])
onc = [r for r in full if r["condition"] == "oncology"]
out["oncology_arm_means"] = A.arm_means(onc)
out["non_oncology_arm_means"] = A.arm_means([r for r in full if r["condition"] != "oncology"])
out["oncology_death"] = A.estimate(onc, y=[core.diff(r, "death") for r in onc])
out["oncology_same_sponsor"] = A.estimate(A.mixed_strata(onc, "sponsor_key"), strata="sponsor_key")


# losses before "started": control share of started participants (percentage points), open minus masked
def share(rs):
    y = np.array([100 * r["ctl_n"] / (r["ctl_n"] + r["exp_n"]) for r in rs])
    x = np.delete(A.matrix(rs), -3, axis=1)  # drop the allocation-ratio covariate (it is the outcome)
    cl = {}
    for i, r in enumerate(rs):
        cl.setdefault(r["sponsor_key"], []).append(i)
    groups = [np.array(v) for _, v in sorted(cl.items())]
    rng = np.random.default_rng(A.SEED)
    boot = []
    for _ in range(A.REPS):
        mult = np.zeros(len(rs))
        for g, k in zip(groups, np.bincount(rng.integers(0, len(groups), len(groups)), minlength=len(groups))):
            mult[g] = k
        keep = mult > 0
        boot.append(A.coef(y[keep], x[keep], mult[keep]))
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return {"estimate": A.coef(y, x, np.ones(len(rs))), "lo": float(lo), "hi": float(hi), "n": len(rs),
            "mean_open": float(y[[r["open"] == 1 for r in rs]].mean()),
            "mean_masked": float(y[[r["open"] == 0 for r in rs]].mean())}


near = [r for r in rows if 0.4 <= r["ctl_n"] / (r["ctl_n"] + r["exp_n"]) <= 0.6]
out["control_share_near_equal"] = share(near)
out["control_share_near_equal_oncology"] = share([r for r in near if r["condition"] == "oncology"])
with open(S / "results/posthoc.json", "w", encoding="utf-8", newline="\n") as f:
    json.dump(out, f, indent=1, sort_keys=True)
print(json.dumps(out, indent=1, sort_keys=True))
