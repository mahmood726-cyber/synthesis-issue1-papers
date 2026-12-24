import pathlib as _pl
_ROOT=str(_pl.Path(__file__).resolve().parents[2]).replace("\\","/")
import os
TABLES=os.environ.get('AACT_TABLES_DIR','')  # folder with designs.txt studies.txt sponsors.txt
"""Study 78 stage 1: assemble candidate continuous baseline measures (mean, SD, n per arm) from local AACT flat files.

Usage: python build.py --aact DIR --aact-tables DIR [--split pilot|main|all] [--out data/measures.jsonl]
--aact DIR must contain: baseline_measurements.txt baseline_counts.txt result_groups.txt design_groups.txt
baseline_counts.txt brief_summaries.txt detailed_descriptions.txt milestones.txt (pipe-delimited AACT flat files, no network);
--aact-tables DIR: designs.txt studies.txt sponsors.txt.
No balance statistic is computed here: only reported numbers, strata and text flags. Output rows contain registry
identifiers and stay local (data/ is git-ignored). The default split is 'pilot'; 'main' is built only for the frozen run.
"""
import argparse
import json
import os
import pathlib
import sys

import duckdb

sys.path.insert(0, _ROOT+'/code')
import common as C  # noqa: E402


def rc(path):
    return (f"read_csv('{path}',delim='|',header=true,quote='\"',escape='\"',all_varchar=true,"
            "ignore_errors=true,null_padding=true)")


def find(d, name):
    p = pathlib.Path(d) / name
    if not p.exists():
        raise SystemExit(f"missing required AACT file: {p}")
    return p.as_posix()


LOG = {}
SEL = set()


def build(aact_dir, out_path, extra_dir=None, split="pilot"):
    d = aact_dir
    e = extra_dir or aact_dir
    con = duckdb.connect()
    con.execute(f"create view bm as select * from {rc(find(d, 'baseline_measurements.txt'))}")
    con.execute(f"create view bc as select * from {rc(find(d, 'baseline_counts.txt'))}")
    con.execute(f"create view rg as select * from {rc(find(d, 'result_groups.txt'))}")
    con.execute(f"create view dg as select * from {rc(find(d, 'design_groups.txt'))}")
    con.execute(f"create view dz as select * from {rc(find(e, 'designs.txt'))}")
    con.execute(f"create view st as select * from {rc(find(e, 'studies.txt'))}")
    con.execute(f"create view sp as select * from {rc(find(e, 'sponsors.txt'))}")
    con.execute(f"create view bs as select * from {rc(find(d, 'brief_summaries.txt'))}")
    con.execute(f"create view dd as select * from {rc(find(d, 'detailed_descriptions.txt'))}")
    con.execute(f"create view ms as select * from {rc(find(d, 'milestones.txt'))}")

    con.execute("""create table trial as
      select dz.nct_id, dz.allocation, dz.masking, st.phase,
             coalesce(sp.agency_class,'') sponsor_class
      from dz join st using(nct_id)
      left join (select nct_id, min(agency_class) agency_class from sp where lead_or_collaborator='lead' group by 1) sp using(nct_id)
      join (select nct_id from rg where result_type='Baseline' group by 1) b using(nct_id)
      join (select nct_id from dg group by 1 having count(*)=2) a using(nct_id)
      join (select nct_id from rg where result_type='Baseline' and lower(trim(title))<>'total' group by 1 having count(*)=2) g using(nct_id)
      where dz.intervention_model='PARALLEL' and st.study_type='INTERVENTIONAL'
        and dz.allocation in ('RANDOMIZED','NON_RANDOMIZED')""")
    keep = [r[0] for r in con.execute("select nct_id from trial").fetchall()]
    if split != "all":
        want = {n for n in keep if (C.is_pilot(n) == (split == "pilot"))}
        con.execute("create table sel(nct_id varchar)")
        if want:
            con.executemany("insert into sel values (?)", [(n,) for n in sorted(want)])
    else:
        con.execute("create table sel as select nct_id from trial")
    SEL.update(want if split!='all' else keep)
    ntr = con.execute("select count(*) from sel").fetchone()[0]

    groups = {}
    for nct, code, title in con.execute(
            "select nct_id, ctgov_group_code, title from rg where result_type='Baseline' and "
            "lower(trim(title))<>'total' and nct_id in (select nct_id from sel) order by nct_id, ctgov_group_code").fetchall():
        groups.setdefault(nct, []).append((code, title or ""))

    bn = {}
    for nct, code, cnt in con.execute(
            "select nct_id, ctgov_group_code, count from bc where scope='overall' and lower(units)='participants' "
            "and nct_id in (select nct_id from sel)").fetchall():
        try:
            bn.setdefault(nct, {})[code] = int(float(cnt))
        except (TypeError, ValueError):
            pass
    total_code = {}
    for nct, code in con.execute(
            "select nct_id, ctgov_group_code from rg where result_type='Baseline' and lower(trim(title))='total' "
            "and nct_id in (select nct_id from sel)").fetchall():
        total_code[nct] = code

    started = {}
    for nct, grp in con.execute(
            "with f as (select nct_id, arg_min(period, cast(id as bigint)) period from ms where title='STARTED' group by 1) "
            "select m.nct_id, list(m.count) from ms m join f on m.nct_id=f.nct_id and m.period=f.period "
            "where m.title='STARTED' and m.nct_id in (select nct_id from sel) group by 1").fetchall():
        try:
            started[nct] = [int(float(c)) for c in grp]
        except (TypeError, ValueError):
            pass

    text = {}
    for nct, t in con.execute(
            "select t.nct_id, coalesce(st.brief_title,'')||' '||coalesce(st.official_title,'')||' '||"
            "coalesce(bs.description,'')||' '||coalesce(dd.description,'')||' '||coalesce(dz.intervention_model_description,'') "
            "from sel t join st using(nct_id) join dz using(nct_id) left join bs using(nct_id) left join dd using(nct_id)").fetchall():
        text[nct] = t

    meta = {}
    for nct, alloc, mask, phase, spc in con.execute(
            "select nct_id, allocation, masking, phase, sponsor_class from trial where nct_id in (select nct_id from sel)").fetchall():
        meta[nct] = (alloc, mask, phase, spc)

    disp_counts = dict(con.execute(
        "select coalesce(dispersion_type,'(none)'), count(*) from bm where param_type='MEAN' "
        "and nct_id in (select nct_id from sel) group by 1").fetchall())

    rows = con.execute(
        "select nct_id, title, coalesce(classification,''), coalesce(category,''), coalesce(units,''), "
        "list((ctgov_group_code, param_value, dispersion_type, dispersion_value, number_analyzed, "
        "coalesce(number_analyzed_units,''))) "
        "from bm where param_type='MEAN' and param_value is not null and dispersion_value is not null "
        "and nct_id in (select nct_id from sel) group by nct_id, title, classification, category, units").fetchall()

    rows = sorted(rows, key=lambda r: tuple("" if x is None else str(x) for x in r[:5]))   # deterministic order (seeds depend on row index)

    stats = {"split": split, "trials_candidate": ntr, "mean_sd_measure_rows": len(rows),
             "dispersion_labels_for_MEAN_rows": disp_counts}
    drop = {}

    def skip(reason):
        drop[reason] = drop.get(reason, 0) + 1
        LOG[(nct, title, cl, cat, units)] = reason

    flags_cache = {}
    seen = set()
    n_out = 0
    pathlib.Path(out_path).parent.mkdir(parents=True, exist_ok=True)
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        for nct, title, cl, cat, units, cells in rows:
            g = groups.get(nct)
            if not g:
                skip("no_groups")
                continue
            codes = [c for c, _ in g]
            if any(C.POP_GROUP_TITLE.search(t) for _, t in g):
                skip("population_defined_group")
                continue
            by = {}
            tot = None
            for code, pv, dt, dv, na, nu in cells:
                if code in codes:
                    by.setdefault(code, []).append((pv, dt, dv))
                elif code == total_code.get(nct):
                    tot = pv
            nb = bn.get(nct, {})
            if codes[0] not in nb or codes[1] not in nb:
                skip("no_baseline_group_n")
                continue
            if len(by) != 2 or any(len(v) != 1 for v in by.values()):
                skip("not_exactly_one_value_per_arm")
                continue
            vals = []
            bad = None
            for code in codes:
                pv, dt, dv = by[code][0]
                dm, ds = C.decimals(pv), C.decimals(dv)
                if dm is None or ds is None:
                    bad = "unparseable_number"
                    break
                try:
                    n = nb[code]
                    m = float(pv)
                    sd = C.to_sd(dv, dt, n)
                except (TypeError, ValueError):
                    bad = "unparseable_number"
                    break
                if sd is None:
                    bad = "dispersion_not_sd_or_se"
                    break
                vals.append((m, sd, n, dm, ds, dt))
            if bad:
                skip(bad)
                continue
            (m1, s1, n1, dm1, ds1, t1), (m2, s2, n2, dm2, ds2, t2) = vals
            ok, why = C.usable_measure(m1, m2, s1, s2, n1, n2, 10.0 ** -ds1, 10.0 ** -ds2)
            if not ok:
                skip(why)
                continue
            # n-consistency screen: the registry field number_analyzed is unusable in this snapshot (see PROTOCOL.md), so
            # the group baseline n is used; where a Total row exists, the reported total mean must equal the n-weighted
            # mean of the two arm means within the rounding of the three reported means.
            verified = None
            if tot is not None:
                dt_ = C.decimals(tot)
                if dt_ is not None:
                    wm = (n1 * m1 + n2 * m2) / (n1 + n2)
                    tol = (max(10.0 ** -dm1, 10.0 ** -dm2) + 10.0 ** -dt_) / 2.0 * (1 + 1e-9)
                    verified = abs(float(tot) - wm) <= tol
                    if not verified:
                        skip("n_inconsistent_with_total_mean")
                        continue
            if C.rounding_ratio(s1, s2, n1, n2, 10.0 ** -dm1, 10.0 ** -dm2) > C.ROUND_MAX:
                skip("rounding_dominates")
                continue
            key = (nct, round(m1, 9), round(m2, 9), round(s1, 9), round(s2, 9), n1, n2)
            if key in seen:
                skip("duplicate_measure_in_trial")
                continue
            seen.add(key)
            if nct not in flags_cache:
                t = text.get(nct, "")
                f = C.strat_flags(t)
                f["cluster"] = bool(C.CLUSTER.search(t))
                f["crossover"] = bool(C.CROSSOVER.search(t))
                flags_cache[nct] = f
            f = flags_cache[nct]
            if f["cluster"]:
                skip("cluster_text")
                continue
            if f["crossover"]:
                skip("crossover_text")
                continue
            fam = C.family_of(title)
            if C.table_excluded_by_text(fam, f):
                skip("stratified_on_this_variable")
                continue
            sv = started.get(nct)
            eq = (sorted(sv) == sorted([n1, n2])) if (sv is not None and len(sv) == 2) else None
            alloc, mask, phase, spc = meta[nct]
            cvm = C.cv_min(m1, m2, s1, s2)
            rec = {"nct": nct, "split": "pilot" if C.is_pilot(nct) else "main", "alloc": alloc, "masking": mask,
                   "phase": phase, "sponsor": spc, "family": fam, "title": title, "class": cl, "category": cat, "units": units,
                   "m": [m1, m2], "sd": [s1, s2], "n": [n1, n2], "dm": [dm1, dm2], "dsd": [ds1, ds2],
                   "disp": [t1, t2], "cv_min": cvm, "n_verified": verified, "base_eq_started": eq, "strat_any": f["strat_any"]}
            if verified is True:
                stats["n_verified_by_total_row"] = stats.get("n_verified_by_total_row", 0) + 1
            fh.write(json.dumps(rec, ensure_ascii=True) + "\n")
            n_out += 1
    stats["measures_written"] = n_out
    stats["dropped"] = drop
    return stats


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--aact", default=os.environ.get("AACT_EXTRACT_DIR"))
    ap.add_argument("--aact-tables", default=os.environ.get("AACT_TABLES_DIR"))
    ap.add_argument("--split", default="pilot", choices=["pilot", "main", "all"])
    ap.add_argument("--out", default="data/measures.jsonl")
    a = ap.parse_args()
    if not a.aact:
        raise SystemExit("give --aact or set AACT_EXTRACT_DIR")
    print(json.dumps(build(a.aact, a.out, a.aact_tables, a.split), indent=1))
