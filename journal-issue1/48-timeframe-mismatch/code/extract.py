"""Step 1 (preflight + extraction): AACT flat files -> study-level and outcome-level tables in data/ (gitignored).
usage: python code/extract.py --aact-dir DIR [--zip ZIPFILE]   (DIR holds studies.txt, design_outcomes.txt, sponsors.txt,
calculated_values.txt, designs.txt, outcomes.txt; with --zip they are extracted into DIR first)
No rate is computed here. Writes results/extract_counts.json."""
import argparse
import json
import pathlib
import zipfile

import duckdb

ROOT = pathlib.Path(__file__).resolve().parents[1]
FILES = ["studies", "design_outcomes", "sponsors", "calculated_values", "designs", "outcomes"]


def rd(d, t):
    return (f"read_csv('{(d / (t + '.txt')).as_posix()}',delim='|',quote='\"',escape='\"',header=true,"
            "all_varchar=true,strict_mode=false,max_line_size=10000000,parallel=false)")


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--aact-dir", required=True)
    ap.add_argument("--zip")
    a = ap.parse_args()
    d = pathlib.Path(a.aact_dir)
    d.mkdir(parents=True, exist_ok=True)
    if a.zip:
        with zipfile.ZipFile(a.zip) as z:
            for t in FILES:
                if not (d / (t + ".txt")).exists():
                    z.extract(t + ".txt", d)
    for t in FILES:
        if not (d / (t + ".txt")).exists():
            raise SystemExit("missing required AACT file: " + t + ".txt")
    out = ROOT / "data"
    out.mkdir(exist_ok=True)
    c = duckdb.connect()
    S = rd(d, "studies")
    one = lambda q: c.sql(q).fetchone()[0]
    counts = {"snapshot_zip_name": pathlib.Path(a.zip).name if a.zip else None}
    counts["studies_rows"] = one(f"select count(*) from {S}")
    counts["studies_distinct_nct"] = one(f"select count(distinct nct_id) from {S}")
    counts["design_outcomes_rows"] = one(f"select count(*) from {rd(d, 'design_outcomes')}")
    counts["design_outcomes_primary_rows"] = one(f"select count(*) from {rd(d, 'design_outcomes')} where outcome_type='primary'")
    counts["study_type"] = dict(c.sql(f"select coalesce(study_type,'(null)'),count(*) from {S} group by 1").fetchall())
    counts["outcome_type_values"] = dict(c.sql(f"select coalesce(outcome_type,'(null)'),count(*) from {rd(d, 'design_outcomes')} group by 1").fetchall())
    I = "study_type='INTERVENTIONAL'"
    counts["interventional"] = one(f"select count(*) from {S} where {I}")
    counts["interventional_withdrawn"] = one(f"select count(*) from {S} where {I} and overall_status='WITHDRAWN'")
    counts["interventional_start_actual"] = one(f"select count(*) from {S} where {I} and start_date_type='ACTUAL' and start_date<>''")
    counts["interventional_start_actual_pcd_actual"] = one(
        f"select count(*) from {S} where {I} and start_date_type='ACTUAL' and start_date<>'' and primary_completion_date_type='ACTUAL' and primary_completion_date<>''")
    counts["interventional_start_actual_pcd_actual_not_withdrawn"] = one(
        f"select count(*) from {S} where {I} and overall_status<>'WITHDRAWN' and start_date_type='ACTUAL' and start_date<>'' and primary_completion_date_type='ACTUAL' and primary_completion_date<>''")
    # study table: interventional, actual start, any primary completion date type, not withdrawn
    c.sql(f"""
    create table st as
    select s.nct_id, try_cast(s.start_date as date) as start_date, try_cast(s.primary_completion_date as date) as pcd,
           s.primary_completion_date_type as pcd_type, s.overall_status, s.phase,
           try_cast(s.study_first_submitted_date as date) as first_submitted,
           coalesce(sp.agency_class,'(none)') as sponsor_class, coalesce(d.masking,'(none)') as masking,
           cv.were_results_reported as results_reported, try_cast(cv.actual_duration as double) as actual_duration_months
    from {S} s
    left join (select nct_id, any_value(agency_class) agency_class from {rd(d,'sponsors')} where lower(lead_or_collaborator)='lead' group by 1) sp using(nct_id)
    left join (select nct_id, any_value(masking) masking from {rd(d,'designs')} group by 1) d using(nct_id)
    left join (select nct_id, any_value(were_results_reported) were_results_reported, any_value(actual_duration) actual_duration from {rd(d,'calculated_values')} group by 1) cv using(nct_id)
    where s.study_type='INTERVENTIONAL' and s.overall_status<>'WITHDRAWN' and s.start_date_type='ACTUAL'
      and s.start_date<>'' and s.primary_completion_date<>'' and s.primary_completion_date_type in ('ACTUAL','ESTIMATED')""")
    counts["cohort_rows_actual_start_any_pcd_type"] = one("select count(*) from st")
    counts["cohort_unparseable_dates"] = one("select count(*) from st where start_date is null or pcd is null")
    c.sql("delete from st where start_date is null or pcd is null")
    c.sql(f"""
    create table po as
    select o.id, o.nct_id, o.time_frame from {rd(d,'design_outcomes')} o
    where o.outcome_type='primary' and trim(coalesce(o.time_frame,''))<>'' and o.nct_id in (select nct_id from st)""")
    c.sql(f"""
    create table ro as
    select o.id, o.nct_id, o.time_frame from {rd(d,'outcomes')} o
    where o.outcome_type='PRIMARY' and trim(coalesce(o.time_frame,''))<>'' and o.nct_id in (select nct_id from st)""")
    counts["primary_outcome_rows_with_time_frame_in_cohort"] = one("select count(*) from po")
    counts["results_primary_outcome_rows_with_time_frame_in_cohort"] = one("select count(*) from ro")
    for name in ("st", "po", "ro"):
        c.sql(f"copy {name} to '{(out / (name + '.csv')).as_posix()}' (header, delimiter ',')")
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results" / "extract_counts.json").write_text(json.dumps(counts, indent=1, sort_keys=True), encoding="utf-8")
    print(json.dumps(counts, indent=1, sort_keys=True))


if __name__ == "__main__":
    main()
