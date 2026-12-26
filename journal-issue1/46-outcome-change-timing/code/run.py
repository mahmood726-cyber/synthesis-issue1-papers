"""Stage 2: data/trial_events.csv + results/flow.json -> results/results.json.
usage: python -I run.py <trial_events_csv> <flow_json> <out_json>"""
import csv, json, os, sys
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import aj, boot_aj, pct_ci, wilson, holm, HORIZON, NBOOT, SEED

CURVE = [3, 6, 12, 18, 24]


def load(path):
    rows = list(csv.DictReader(open(path, encoding="utf-8")))
    if not rows:
        sys.exit("run.py: no analysed trials")
    return rows


def fnum(x):
    return None if x in ("", None) else int(x)


def arrays(rows, col, removal_as_event=True):
    t, k = [], []
    for r in rows:
        te = fnum(r[col])
        if te is not None:
            t.append(te); k.append(1)
        else:
            t.append(int(r["tend"])); k.append(2 if (r["removed"] == "1" and removal_as_event) else 0)
    return np.array(t), np.array(k)


def est(rows, col, nboot, seed, **kw):
    t, k = arrays(rows, col, **kw)
    e = aj(t, k)
    b = boot_aj(t, k, nboot, seed)[None]
    return {"cif24": e, "ci95": pct_ci(b), "n": len(t), "events_within_24": int(((k == 1) & (t <= HORIZON)).sum())}


def main(csv_path, flow_path, out_path):
    rows = load(csv_path)
    flow = json.load(open(flow_path, encoding="utf-8"))
    nb = NBOOT
    R = {"n_boot": nb, "seed": SEED, "horizon": HORIZON, "flow": flow, "n_analysed": len(rows)}
    t, k = arrays(rows, "t_d2_085")
    R["primary"] = est(rows, "t_d2_085", nb, SEED)
    R["follow_up"] = {
        "events_d2_total": int((k == 1).sum()),
        "removed_total": int(sum(r["removed"] == "1" for r in rows)),
        "median_followup_months_all": float(np.median([int(r["tend"]) for r in rows])),
        "share_followup_ge_24": float(np.mean([int(r["tend"]) >= HORIZON for r in rows])),
        "n_followup_ge_24": int(sum(int(r["tend"]) >= HORIZON for r in rows)),
        "n_censored_before_24_not_removed": int(sum(1 for r, tt, kk in zip(rows, t, k) if kk == 0 and tt < HORIZON)),
    }
    ev = [int(r["t_d2_085"]) for r in rows if r["t_d2_085"] != ""]
    R["follow_up"]["median_time_first_d2_months"] = float(np.median(ev)) if ev else None
    R["follow_up"]["share_d2_events_at_month0"] = float(np.mean([e == 0 for e in ev])) if ev else None
    # curve
    rng = np.random.default_rng(SEED)
    n = len(t)
    cb = {h: np.empty(nb) for h in CURVE}
    for b in range(nb):
        w = np.bincount(rng.integers(0, n, n), minlength=n).astype(float)
        for h in CURVE:
            cb[h][b] = aj(t, k, h, w)
    R["curve"] = {str(h): {"cif": aj(t, k, h), "ci95": pct_ci(cb[h])} for h in CURVE}
    # S1 D1
    R["d1"] = est(rows, "t_d1", nb, SEED)
    # sensitivity
    R["thr_080"] = est(rows, "t_d2_080", nb, SEED)
    R["thr_090"] = est(rows, "t_d2_090", nb, SEED)
    R["competing_as_censoring"] = est(rows, "t_d2_085", nb, SEED, removal_as_event=False)
    miss = set(flow["missing_copy_idx"])
    sub = [r for r in rows if not any(int(r["origin"]) <= m <= int(r["origin"]) + min(HORIZON, int(r["tend"])) + 0 for m in miss)]
    R["excl_missing_copy_neighbourhood"] = est(sub, "t_d2_085", nb, SEED)
    R["excl_missing_copy_neighbourhood"]["n_excluded"] = len(rows) - len(sub)
    # S4 before completion
    pre = sum(r["pre_d2"] == "1" for r in rows); pre1 = sum(r["pre_d1"] == "1" for r in rows)
    R["s4"] = {"pre_d2": pre, "pre_d2_share": pre / len(rows), "pre_d2_ci95": wilson(pre, len(rows)),
               "pre_d1": pre1, "pre_d1_share": pre1 / len(rows), "pre_d1_ci95": wilson(pre1, len(rows))}
    # categories of first D2
    cats = {}
    for r in rows:
        if r["t_d2_085"] != "" and r["cat_d2"]:
            cats[r["cat_d2"]] = cats.get(r["cat_d2"], 0) + 1
    R["first_d2_categories"] = cats
    # S2 sponsor
    def grp(c):
        return 0 if c == "INDUSTRY" else (1 if c in ("NIH", "FED") else 2)
    names = {0: "industry", 1: "us_federal", 2: "other"}
    g = np.array([grp(r["cls"]) for r in rows])
    bs = boot_aj(t, k, nb, SEED, groups=g)
    R["sponsor"] = {}
    for gi in (0, 1, 2):
        m = g == gi
        R["sponsor"][names[gi]] = {"n": int(m.sum()), "events_within_24": int(((k[m] == 1) & (t[m] <= HORIZON)).sum()),
                                   "cif24": aj(t[m], k[m]), "ci95": pct_ci(bs[gi])}
    pairs = [(0, 2), (0, 1), (1, 2)]
    ps, con = [], {}
    for a, b2 in pairs:
        d = bs[a] - bs[b2]
        p = max(min(1.0, 2 * min(np.mean(d <= 0), np.mean(d >= 0))), 1.0 / nb)
        ps.append(p)
        con["%s_minus_%s" % (names[a], names[b2])] = {"diff": R["sponsor"][names[a]]["cif24"] - R["sponsor"][names[b2]]["cif24"],
                                                      "ci95": pct_ci(d), "p_boot": p}
    for (a, b2), ph in zip(pairs, holm(ps)):
        con["%s_minus_%s" % (names[a], names[b2])]["p_holm"] = ph
    R["sponsor_contrasts"] = con
    # S3 results posting
    def s3(idx, wts):
        evw = pw_in = pw_out = ev_in = ev_out = 0.0
        for i in idx:
            r = rows[i]
            if r["res"] == "":
                continue
            R_ = int(r["res"]); o = int(r["origin"]); w = wts[i]
            te = fnum(r["t_d2_085"])
            if te is not None and te <= HORIZON:
                last = te; event = True
            else:
                last = min(int(r["tend"]), HORIZON); event = False
            months = np.arange(0, last + 1) + o
            inw = (months >= R_ - 3) & (months <= R_)
            pw_in += w * inw.sum(); pw_out += w * (~inw).sum()
            if event:
                if R_ - 3 <= o + te <= R_:
                    ev_in += w
                else:
                    ev_out += w
        return ev_in, pw_in, ev_out, pw_out
    n_rows = len(rows)
    e_in, p_in, e_out, p_out = s3(range(n_rows), np.ones(n_rows))
    rr = (e_in / p_in) / (e_out / p_out) if e_in > 0 and e_out > 0 else None
    rng = np.random.default_rng(SEED + 1)
    sub_idx = np.array([i for i, r in enumerate(rows) if r["res"] != ""])
    rrb = []
    for b in range(nb):
        w = np.bincount(rng.integers(0, n_rows, n_rows), minlength=n_rows).astype(float)
        a1, b1, a2, b2_ = s3(sub_idx, w)
        if a1 > 0 and a2 > 0:
            rrb.append((a1 / b1) / (a2 / b2_))
    R["s3"] = {"n_trials_with_results": int(len(sub_idx)), "events_in_window": e_in, "person_months_in_window": p_in,
               "events_other": e_out, "person_months_other": p_out,
               "rate_ratio": rr, "rr_ci95": pct_ci(rrb) if rrb else None, "n_boot_valid": len(rrb)}
    json.dump(R, open(out_path, "w", encoding="utf-8"), indent=1)
    print(json.dumps({k_: R[k_] for k_ in ("primary", "d1", "s4")}, indent=1))


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
