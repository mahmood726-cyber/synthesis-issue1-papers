"""Stage 1: monthly AACT copies -> one row per trial (data/trial_events.csv) and flow counts.
usage: python -I build.py <monthly_dir> <snapshot_tables_dir> <out_csv> <flow_json>
monthly_dir has YYYY-MM_dates.parquet and YYYY-MM_outcomes.parquet pairs. Fails closed on missing inputs."""
import csv, glob, json, os, re, sys
import duckdb
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import month_idx, idx_label, THRESHOLDS
from outcome_text import classify_change

START_MIN = "2017-01-01"
LEAD_MONTHS = 3
CSVOPT = "delim='|', quote='\"', escape='\"', header=true, all_varchar=true"


def die(msg):
    sys.exit("build.py: " + msg)


def main(mdir, tdir, out_csv, flow_json):
    files = {}
    for f in glob.glob(os.path.join(mdir, "*_dates.parquet")):
        m = re.match(r"(\d{4}-\d\d)_dates\.parquet$", os.path.basename(f))
        o = f.replace("_dates.parquet", "_outcomes.parquet")
        if m and os.path.exists(o):
            files[month_idx(m.group(1))] = (f, o)
    if len(files) < 12:
        die("fewer than 12 complete copies found: %d" % len(files))
    copies = sorted(files)
    first_c, last_c = copies[0], copies[-1]
    missing = [idx_label(i) for i in range(first_c, last_c + 1) if i not in files]
    for t in ("studies.txt", "sponsors.txt"):
        if not os.path.exists(os.path.join(tdir, t)):
            die("missing " + t)
    con = duckdb.connect()
    flow = {"copies": len(copies), "first_copy": idx_label(first_c), "last_copy": idx_label(last_c), "missing_copies": missing}

    # ---- snapshot tables
    con.execute("create table studies as select nct_id, study_type, results_first_posted_date from read_csv('%s', %s)" %
                (os.path.join(tdir, "studies.txt").replace("\\", "/"), CSVOPT))
    con.execute("create table lead as select nct_id, any_value(agency_class) cls from read_csv('%s', %s) where lead_or_collaborator='lead' group by 1" %
                (os.path.join(tdir, "sponsors.txt").replace("\\", "/"), CSVOPT))

    # ---- stage A: dates
    con.execute("create table d (idx int, nct_id varchar, start_date varchar, pc varchar)")
    for i in copies:
        f = files[i][0].replace("\\", "/")
        cols = {r[0] for r in con.execute("describe select * from read_parquet('%s')" % f).fetchall()}
        if {"start_date", "primary_completion_date"} <= cols:
            sel = "cast(start_date as varchar), cast(primary_completion_date as varchar)"
        elif {"start_month_year", "primary_completion_month_year"} <= cols:   # earliest copy (2017-01) has text dates only
            mk = lambda c: "cast(coalesce(try_strptime(%s, '%%B %%d, %%Y'), try_strptime(%s, '%%B %%Y')) as date)" % (c, c)
            sel = "cast(%s as varchar), cast(%s as varchar)" % (mk("start_month_year"), mk("primary_completion_month_year"))
            flow.setdefault("copies_with_text_dates_only", []).append(idx_label(i))
        else:
            die("no usable date columns in " + f)
        con.execute("insert into d select %d, nct_id, %s from read_parquet('%s')" % (i, sel, f))
    flow["trials_any_copy"] = con.execute("select count(distinct nct_id) from d").fetchone()[0]
    con.execute("create table fst as select nct_id, min(idx) fidx from d group by 1")
    con.execute("create table f1 as select d.nct_id, d.idx fidx, d.start_date, d.pc from d join fst on d.nct_id=fst.nct_id and d.idx=fst.fidx")
    n = lambda q: con.execute(q).fetchone()[0]
    flow["f_start_2017"] = n("select count(*) from f1 where start_date >= '%s'" % START_MIN)
    flow["f_interventional"] = n("select count(*) from f1 join studies s using(nct_id) where f1.start_date >= '%s' and s.study_type='INTERVENTIONAL'" % START_MIN)
    flow["f_start_2017_not_in_snapshot"] = n("select count(*) from f1 where start_date >= '%s' and nct_id not in (select nct_id from studies)" % START_MIN)
    con.execute("create table cand as select f1.* from f1 join studies s using(nct_id) where f1.start_date >= '%s' and s.study_type='INTERVENTIONAL'" % START_MIN)
    rows = con.execute("select nct_id, fidx, pc from cand").fetchall()
    keep = []
    c_pc = c_lead = 0
    c_nopc = 0
    for nid, fi, pc in rows:
        p = month_idx(pc)
        if p is None:
            c_nopc += 1
            continue
        if p - fi < LEAD_MONTHS:
            c_lead += 1
            continue
        if p > last_c:
            c_pc += 1
            continue
        keep.append(nid)
    flow["f_no_pc_date_first_copy"] = c_nopc
    flow["f_pc_less_than_3m_after_first_copy"] = c_lead
    flow["f_pc_after_window_end"] = c_pc
    flow["f_date_filters_passed"] = len(keep)
    con.register("keep_df", __import__("pandas").DataFrame({"nct_id": keep}))
    con.execute("create table cohort as select * from keep_df")
    seq = {}
    for nid, i, pc in con.execute("select d.nct_id, d.idx, d.pc from d join cohort using(nct_id) order by d.nct_id, d.idx").fetchall():
        seq.setdefault(nid, []).append((i, month_idx(pc)))

    # ---- stage B: outcome hashes and changes
    last_h, state, events, nobase = {}, {}, {}, set()
    present = {i: [] for i in copies}
    for nid, s in seq.items():
        for i, _ in s:
            present[i].append(nid)
    HQ = ("select nct_id, "
          "md5(string_agg(coalesce(measure,'')||chr(31)||coalesce(time_frame,'')||chr(31)||coalesce(description,''), chr(30) order by coalesce(measure,''),coalesce(time_frame,''),coalesce(description,'')) filter (where outcome_type='primary')) ph, "
          "md5(string_agg(coalesce(measure,''), chr(30) order by coalesce(measure,'')) filter (where outcome_type='secondary')) sh "
          "from read_parquet('%s') where outcome_type in ('primary','secondary') and nct_id in (select nct_id from cohort) group by nct_id")
    RQ = ("select o.nct_id, o.outcome_type, o.measure, o.time_frame, o.description from read_parquet('%s') o join chg c on o.nct_id=c.nct_id "
          "where o.outcome_type in ('primary','secondary') order by 1,2,3,4,5")
    import pandas as pd
    prev_copy = {}
    for ci in copies:
        of = files[ci][1].replace("\\", "/")
        hs = {r[0]: (r[1] or "", r[2] or "") for r in con.execute(HQ % of).fetchall()}
        pres = present[ci]
        changed = []
        for nid in pres:
            if nid in nobase:
                continue
            h = hs.get(nid, ("", ""))
            if nid not in last_h:
                if h[0] == "":
                    nobase.add(nid)
                    continue
                changed.append(nid)
            elif h != last_h[nid]:
                changed.append(nid)
        if changed:
            con.register("chg_df", pd.DataFrame({"nct_id": changed}))
            con.execute("create or replace table chg as select * from chg_df")
            cur = {}
            for nid, t, m, tf, de in con.execute(RQ % of).fetchall():
                cur.setdefault(nid, {"primary": [], "secondary": []})[t].append({"title": m, "time_frame": tf, "description": de})
            for nid in changed:
                new = cur.get(nid, {"primary": [], "secondary": []})
                h = hs.get(nid, ("", ""))
                if nid in last_h and h[0] != last_h[nid][0]:
                    old = state[nid]
                    ev = [classify_change(old["primary"], new["primary"], old["secondary"], new["secondary"], threshold=t) for t in THRESHOLDS]
                    if not ev[0]["raw_changed"]:
                        die("hash changed but raw lists equal for " + nid)
                    events.setdefault(nid, []).append((ci, prev_copy[nid], int(ev[0]["set_change"]), int(ev[1]["set_change"]), int(ev[2]["set_change"]), ev[0]["category"]))
                state[nid] = new
                last_h[nid] = h
        for nid in pres:
            prev_copy[nid] = ci
    flow["f_no_primary_in_first_copy"] = len(nobase)

    # ---- stage C: clock and per-trial rows
    cls_map = dict(con.execute("select nct_id, cls from lead").fetchall())
    res_map = dict(con.execute("select nct_id, results_first_posted_date from studies").fetchall())
    flow["f_with_baseline"] = len(seq) - len(nobase)
    never_reached = removed_before = 0
    out = []
    for nid, s in seq.items():
        if nid in nobase:
            continue
        reach = origin = None
        for k in range(1, len(s)):
            pp = s[k - 1][1]
            if pp is not None and s[k][0] >= pp:
                reach, origin = s[k][0], max(pp, s[k - 1][0])   # a date edited into the past cannot start the clock before the previous copy
                break
        last_idx = s[-1][0]
        rem = last_idx < last_c
        if reach is None:
            if rem:
                removed_before += 1
            else:
                never_reached += 1
            continue
        if rem:
            nxt = [c for c in copies if c > last_idx]
            end = nxt[0]
        else:
            end = last_idx
        evs = events.get(nid, [])
        post = [e for e in evs if e[0] >= reach]
        pre = [e for e in evs if e[0] < reach]
        def first(col, lst=post):
            for e in lst:
                if col is None or e[col]:
                    return e[0] - origin
            return ""
        d2 = [e for e in post if e[2]]
        out.append({
            "nct_id": nid, "cls": cls_map.get(nid) or "", "first_idx": s[0][0], "origin": origin, "reach": reach,
            "last": last_idx, "removed": int(rem), "tend": end - origin,
            "t_d1": first(None), "t_d2_085": first(2), "t_d2_080": first(3), "t_d2_090": first(4),
            "cat_d2": d2[0][5] if d2 else "",
            "pre_d1": int(len(pre) > 0), "pre_d2": int(any(e[2] for e in pre)),
            "res": month_idx(res_map.get(nid)) if res_map.get(nid) else ""})
    flow["f_never_reached_completion_in_window"] = never_reached
    flow["f_removed_before_reaching_completion"] = removed_before
    flow["f_analysed"] = len(out)
    flow["origin_range"] = [idx_label(min(r["origin"] for r in out)), idx_label(max(r["origin"] for r in out))] if out else None
    flow["missing_copy_idx"] = [month_idx(m) for m in missing]
    os.makedirs(os.path.dirname(os.path.abspath(out_csv)), exist_ok=True)
    with open(out_csv, "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, fieldnames=list(out[0].keys()) if out else ["nct_id"])
        w.writeheader()
        w.writerows(out)
    with open(flow_json, "w", encoding="utf-8") as fh:
        json.dump(flow, fh, indent=1)
    print(json.dumps(flow, indent=1))


if __name__ == "__main__":
    if len(sys.argv) != 5:
        sys.exit(__doc__)
    main(*sys.argv[1:])
