"""Stage 3 (second post hoc plan, PROTOCOL_POSTHOC2.md): analyses requested by the first fresh review.
usage: python -I review_extra.py <monthly_dir> <trial_events_csv> <out_json>
Reads the monthly copies (dates and outcomes) only for trials in trial_events.csv. Fails closed on missing inputs."""
import bisect, csv, glob, json, os, re, sys
import numpy as np
import duckdb
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import month_idx, aj, boot_aj, pct_ci, HORIZON, NBOOT, SEED


def fnum(x):
    return None if x in ("", None) else int(x)


def est(t, k, nboot=NBOOT):
    t = np.asarray(t); k = np.asarray(k)
    return {"cif24": aj(t, k), "ci95": pct_ci(boot_aj(t, k, nboot, SEED)[None]), "n": int(len(t)),
            "events_within_24": int(((k == 1) & (t <= HORIZON)).sum())}


def tk(rows, drop_event_ids=frozenset()):
    t, k = [], []
    for r in rows:
        te = fnum(r["t_d2_085"])
        if te is not None and r["nct_id"] not in drop_event_ids:
            t.append(te); k.append(1)
        elif te is not None:
            t.append(te); k.append(0)          # event judged an artefact: censored at its time
        else:
            t.append(int(r["tend"])); k.append(0)
    return np.array(t), np.array(k)


def main(mdir, csv_path, out_path):
    rows = list(csv.DictReader(open(csv_path, encoding="utf-8")))
    if not rows:
        sys.exit("review_extra.py: no trials")
    files = {}
    for f in glob.glob(os.path.join(mdir, "*_dates.parquet")):
        m = re.match(r"(\d{4}-\d\d)_dates\.parquet$", os.path.basename(f))
        o = f.replace("_dates.parquet", "_outcomes.parquet")
        if m and os.path.exists(o):
            files[month_idx(m.group(1))] = (f, o)
    copies = sorted(files)
    if len(copies) < 12:
        sys.exit("review_extra.py: fewer than 12 copies")
    con = duckdb.connect()
    R = {"n_trials": len(rows)}

    # ---- R1: date type and postponement at the reach copy
    prev_of, need = {}, []
    for r in rows:
        reach = int(r["reach"])
        j = bisect.bisect_left(copies, reach) - 1
        if j < 0:
            continue
        prev_of[r["nct_id"]] = copies[j]
        need.append((reach, r["nct_id"])); need.append((copies[j], r["nct_id"]))
    con.register("need_df", pd.DataFrame(need, columns=["idx", "nct_id"]).drop_duplicates())
    con.execute("create table need as select * from need_df")
    info = {}
    for c in sorted({i for i, _ in need}):
        f = files[c][0].replace("\\", "/")
        cols = {x[0] for x in con.execute("describe select * from read_parquet('%s')" % f).fetchall()}
        if "primary_completion_date" in cols:
            dexpr = "cast(primary_completion_date as varchar)"
        else:
            dexpr = "cast(coalesce(try_strptime(primary_completion_month_year, '%B %d, %Y'), try_strptime(primary_completion_month_year, '%B %Y')) as date)"
        q = ("select d.nct_id, cast(%s as varchar), primary_completion_date_type from read_parquet('%s') d "
             "where d.nct_id in (select nct_id from need where idx=%d)") % (dexpr, f, c)
        for nid, pc, ty in con.execute(q).fetchall():
            info[(c, nid)] = (month_idx(pc), ty)
    ok_rows, actual, postponed, anticip, unresolved = [], set(), 0, 0, 0
    for r in rows:
        nid = r["nct_id"]
        a = info.get((int(r["reach"]), nid)); b = info.get((prev_of.get(nid), nid))
        if a is None or b is None or a[0] is None or b[0] is None:
            unresolved += 1
            continue
        ok_rows.append(r)
        if (a[1] or "").upper() == "ACTUAL":
            actual.add(nid)
        else:
            anticip += 1
        if a[0] > b[0]:
            postponed += 1
    ra = [r for r in ok_rows if r["nct_id"] in actual]
    rn = [r for r in ok_rows if r["nct_id"] not in actual]
    types = {}
    for r in ok_rows:
        ty = (info[(int(r["reach"]), r["nct_id"])][1] or "MISSING").upper()
        types[ty] = types.get(ty, 0) + 1
    R["r1"] = {"n_resolved": len(ok_rows), "n_unresolved": unresolved, "type_at_reach_counts": types,
               "n_actual_at_reach": len(ra), "n_not_actual_at_reach": len(rn), "n_postponed_vs_previous_copy": postponed}
    for name, sub in (("actual_at_reach", ra), ("not_actual_at_reach", rn)):
        if sub:
            t, k = tk(sub)
            R["r1"][name] = est(t, k)
    R["r1"]["actual_postponed_share_note"] = "postponed = month of date in the reach copy later than in the previous copy"

    # ---- R3: first D2 events whose new primary set is empty
    ev_rows = [r for r in rows if r["t_d2_085"] != ""]
    by_copy = {}
    for r in ev_rows:
        by_copy.setdefault(int(r["origin"]) + int(r["t_d2_085"]), []).append(r["nct_id"])
    for c in by_copy:
        if c not in files:
            sys.exit("review_extra.py: event copy %d has no file" % c)
    empty = set()
    for c, ids in sorted(by_copy.items()):
        con.register("ids_df", pd.DataFrame({"nct_id": ids}))
        con.execute("create or replace table ids as select * from ids_df")
        o = files[c][1].replace("\\", "/")
        have = dict(con.execute("select nct_id, count(*) filter (where outcome_type='primary') from read_parquet('%s') "
                                "where nct_id in (select nct_id from ids) group by 1" % o).fetchall())
        for nid in ids:
            if have.get(nid, 0) == 0:
                empty.add(nid)
    cats = {}
    for r in ev_rows:
        if r["nct_id"] in empty:
            cats[r["cat_d2"]] = cats.get(r["cat_d2"], 0) + 1
    t, k = tk(rows, frozenset(empty))
    R["r3"] = {"n_first_d2_events": len(ev_rows), "n_empty_new_primary_set": len(empty), "categories_of_empty": cats,
               "n_empty_within_24": int(sum(1 for r in ev_rows if r["nct_id"] in empty and int(r["t_d2_085"]) <= HORIZON)),
               "censor_empty": est(t, k)}

    # ---- R4: composition of the "other" sponsor class
    comp = {}
    for r in rows:
        if r["cls"] not in ("INDUSTRY", "NIH", "FED"):
            comp[r["cls"] or "MISSING"] = comp.get(r["cls"] or "MISSING", 0) + 1
    R["r4_other_composition"] = comp

    # ---- R2: results posting, stratified by months since origin
    res = [r for r in rows if r["res"] != ""]
    n = len(res)
    H = HORIZON + 1
    ein = np.zeros((n, H)); eout = np.zeros((n, H)); pin = np.zeros((n, H)); pout = np.zeros((n, H))
    for i, r in enumerate(res):
        Rm, o = int(r["res"]), int(r["origin"])
        te = fnum(r["t_d2_085"])
        if te is not None and te <= HORIZON:
            last, event = te, True
        else:
            last, event = min(int(r["tend"]), HORIZON), False
        for t_ in range(0, last + 1):
            if Rm - 3 <= o + t_ <= Rm:
                pin[i, t_] = 1
            else:
                pout[i, t_] = 1
        if event:
            (ein if Rm - 3 <= o + te <= Rm else eout)[i, te] = 1

    def mh(w, sel):
        a = w[sel] @ ein[sel]; b = w[sel] @ eout[sel]; c = w[sel] @ pin[sel]; d = w[sel] @ pout[sel]
        tot = c + d
        m = tot > 0
        num = (a[m] * d[m] / tot[m]).sum(); den = (b[m] * c[m] / tot[m]).sum()
        return num / den if den > 0 and num > 0 else float("nan")

    allsel = np.ones(n, dtype=bool)
    wsel = (pin.sum(axis=1) > 0)
    crude = (ein.sum() / pin.sum()) / (eout.sum() / pout.sum())
    out = {"n_trials_with_results": n, "crude_rr_recomputed": float(crude),
           "events_in_window": int(ein.sum()), "person_months_in_window": int(pin.sum()),
           "events_other": int(eout.sum()), "person_months_other": int(pout.sum()),
           "n_trials_with_in_window_month": int(wsel.sum())}
    rng = np.random.default_rng(SEED + 1)
    for name, sel in (("mh_all", allsel), ("mh_in_window_trials", wsel)):
        point = mh(np.ones(n), sel)
        bs = []
        for _ in range(NBOOT):
            w = np.bincount(rng.integers(0, n, n), minlength=n).astype(float)
            v = mh(w, sel)
            if np.isfinite(v):
                bs.append(v)
        out[name] = {"rr": float(point), "ci95": pct_ci(bs), "n_boot_valid": len(bs)}
    out["in_window_trials_crude_rr"] = float((ein[wsel].sum() / pin[wsel].sum()) / (eout[wsel].sum() / pout[wsel].sum()))
    # crude hazard by months since origin, all post-completion person-time among trials with results
    risk = (pin + pout).sum(axis=0); evt = (ein + eout).sum(axis=0)
    out["hazard_by_month_since_origin_per_100"] = [float(100 * evt[t_] / risk[t_]) if risk[t_] > 0 else None for t_ in range(H)]
    out["mean_months_since_origin_in_window"] = float((pin.sum(axis=0) * np.arange(H)).sum() / pin.sum())
    out["mean_months_since_origin_other"] = float((pout.sum(axis=0) * np.arange(H)).sum() / pout.sum())
    R["r2"] = out
    json.dump(R, open(out_path, "w", encoding="utf-8"), indent=1)
    print(json.dumps(R, indent=1)[:3000])


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    main(*sys.argv[1:])
