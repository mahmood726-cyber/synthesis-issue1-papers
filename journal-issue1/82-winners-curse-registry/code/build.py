"""Stage 1: AACT flat-file zip -> data/analyses.csv (one row per registry analysis with a usable estimate and 95% CI).
Usage: python -I build.py <aact_zip> <scratch_dir> <out_csv> <out_flow_json>
Open registry data only (no Cochrane data). Fails closed on missing columns, zero rows, unmatched outcomes."""
import json, os, sys, zipfile
import duckdb

zip_path, scratch, out_csv, out_flow = sys.argv[1:5]
os.makedirs(scratch, exist_ok=True)
NEED = {"outcome_analyses.txt": ["id", "nct_id", "outcome_id", "param_type", "param_value", "p_value_modifier", "p_value",
                                 "ci_n_sides", "ci_percent", "ci_lower_limit", "ci_upper_limit", "non_inferiority_type"],
        "outcomes.txt": ["id", "nct_id", "outcome_type"],
        "studies.txt": ["nct_id", "phase"],
        "sponsors.txt": ["nct_id", "agency_class", "lead_or_collaborator"]}
zf = zipfile.ZipFile(zip_path)
for name, cols in NEED.items():
    zf.extract(name, scratch)
    hdr = open(os.path.join(scratch, name), encoding="utf-8", errors="replace").readline().rstrip("\n").split("|")
    miss = [c for c in cols if c not in hdr]
    if miss:
        raise SystemExit(f"FAIL CLOSED: {name} missing columns {miss}")

con = duckdb.connect()
def rd(name, cols):
    p = os.path.join(scratch, name).replace("\\", "/")
    return (f"(select {', '.join(cols)} from read_csv('{p}', delim='|', quote='\"', escape='\"', header=true, "
            "all_varchar=true, ignore_errors=true, strict_mode=false))")
for t, name in (("oa", "outcome_analyses.txt"), ("oc", "outcomes.txt"), ("st", "studies.txt"), ("sp", "sponsors.txt")):
    con.execute(f"create table {t} as select * from {rd(name, NEED[name])}")
flow = {k: con.execute(f"select count(*) from {t}").fetchone()[0] for k, t in
        (("rows_outcome_analyses", "oa"), ("rows_outcomes", "oc"), ("rows_studies", "st"))}
if min(flow.values()) == 0:
    raise SystemExit("FAIL CLOSED: zero rows")
con.execute("""create table lead as select nct_id, any_value(agency_class) agency_class from sp
               where lower(lead_or_collaborator)='lead' group by 1""")
con.execute("""create table j as
 select oa.id::bigint aid, oa.nct_id, oc.outcome_type, oa.param_type, try_cast(oa.param_value as double) est,
        oa.p_value_modifier pmod, try_cast(oa.p_value as double) p, oa.ci_n_sides ci_sides,
        try_cast(oa.ci_percent as double) ci_pct, try_cast(oa.ci_lower_limit as double) lo,
        try_cast(oa.ci_upper_limit as double) hi, oa.non_inferiority_type nit,
        st.phase, lead.agency_class lead_class
 from oa left join oc on oa.outcome_id = oc.id left join st on oa.nct_id = st.nct_id left join lead on oa.nct_id = lead.nct_id""")
flow["analyses_joined"] = con.execute("select count(*) from j").fetchone()[0]
flow["analyses_without_outcome_match"] = con.execute("select count(*) from j where outcome_type is null").fetchone()[0]
flow["outcome_types"] = dict(con.execute("select outcome_type,count(*) from j group by 1 order by 2 desc").fetchall())
if flow["analyses_joined"] != flow["rows_outcome_analyses"]:
    raise SystemExit("FAIL CLOSED: join changed the row count")
if flow["analyses_without_outcome_match"] != 0:
    raise SystemExit("FAIL CLOSED: analyses without a matching outcome")
ratio = ("(lower(param_type) like '%hazard ratio%' or lower(param_type) like '%odds ratio%' or lower(param_type) like '%risk ratio%' "
         "or lower(param_type) like '%relative risk%' or lower(param_type) like '%rate ratio%')")
diff = "(lower(param_type) like '%difference%' and lower(param_type) not like '%ratio%' and lower(param_type) not like '%median%')"
con.execute(f"""create table k as select *, case when {ratio} and est>0 and lo>0 and hi>lo then 'ratio'
   when {diff} and hi>lo and est>=lo and est<=hi then 'diff' else null end scale
   from j where ci_pct=95 and est is not null and lo is not null and hi is not null""")
con.execute("delete from k where scale is null")
flow["with_est_ci95_in_scope_scale"] = con.execute("select count(*) from k").fetchone()[0]
flow["by_scale_and_outcome_type"] = [list(r) for r in con.execute("select scale,outcome_type,count(*) from k group by 1,2 order by 1,3 desc").fetchall()]
flow["primary_total"] = con.execute("select count(*) from j where upper(outcome_type)='PRIMARY'").fetchone()[0]
flow["primary_with_est_ci95_any_param"] = con.execute(
    "select count(*) from j where upper(outcome_type)='PRIMARY' and est is not null and lo is not null and hi is not null and ci_pct=95").fetchone()[0]
if flow["with_est_ci95_in_scope_scale"] == 0:
    raise SystemExit("FAIL CLOSED: no usable analyses")
os.makedirs(os.path.dirname(os.path.abspath(out_csv)), exist_ok=True)
con.execute(f"copy (select * from k order by aid) to '{out_csv.replace(chr(92), '/')}' (header, delimiter ',')")
json.dump(flow, open(out_flow, "w", encoding="utf-8"), indent=1, default=str)
print(json.dumps(flow, indent=1, default=str))
