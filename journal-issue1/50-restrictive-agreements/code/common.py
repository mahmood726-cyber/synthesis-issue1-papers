"""Cohort construction for study 50 (frozen with PROTOCOL_POSTHOC_V2.md).
The AACT zip path comes from the command line or the AACT_ZIP environment variable; nothing is hardcoded."""
import os
import re
import tempfile
import zipfile

import duckdb
import numpy as np
import pandas as pd

TABLES = ("result_agreements", "studies", "sponsors", "study_references")
MAIN_CUTOFF = "2021-12-31"
ERAS = ((2008, 2013), (2014, 2017), (2018, 2021))


def extract(zip_path, workdir):
    with zipfile.ZipFile(zip_path) as z:
        for t in TABLES:
            if not os.path.exists(os.path.join(workdir, t + ".txt")):
                z.extract(t + ".txt", workdir)
    return workdir


def _rd(workdir, t):
    p = os.path.join(workdir, t + ".txt").replace("\\", "/")
    return ("read_csv('%s', delim='|', header=true, quote='\"', escape='\"', all_varchar=true, "
            "sample_size=-1, ignore_errors=false)" % p)


def norm_key(name):
    """Exact-match sponsor key: lower case, whitespace collapsed, no fuzzy matching."""
    return re.sub(r"\s+", " ", (name or "").strip().lower())


def load_cohort(zip_path, workdir=None):
    """Return (DataFrame of eligible studies, flow dict). One row per study."""
    if not zip_path or not os.path.exists(zip_path):
        raise SystemExit("AACT zip not found: %r (pass --zip or set AACT_ZIP)" % zip_path)
    workdir = workdir or tempfile.mkdtemp(prefix="aact50_")
    extract(zip_path, workdir)
    c = duckdb.connect()
    for t in TABLES:
        c.sql("create view %s as select * from %s" % (t, _rd(workdir, t)))
    q = lambda s: c.sql(s).fetchall()
    flow = {}
    flow["ra_rows"], flow["ra_distinct"] = q("select count(*), count(distinct nct_id) from result_agreements")[0]
    if flow["ra_rows"] != flow["ra_distinct"]:
        raise SystemExit("result_agreements is not one row per study; protocol rule needs a decision")
    c.sql("""create view base as
      select ra.nct_id, ra.pi_employee, ra.restriction_type, ra.restrictive_agreement,
             s.study_type, try_cast(s.results_first_posted_date as date) as rdate,
             s.phase, try_cast(s.enrollment as double) as enrollment
      from result_agreements ra join studies s using (nct_id)""")
    flow["joined_to_studies"] = q("select count(*) from base")[0][0]
    flow["interventional"] = q("select count(*) from base where study_type='INTERVENTIONAL'")[0][0]
    flow["pi_not_employee"] = q("select count(*) from base where study_type='INTERVENTIONAL' and pi_employee='f'")[0][0]
    flow["flag_nonblank"] = q("select count(*) from base where study_type='INTERVENTIONAL' and pi_employee='f' and restrictive_agreement in ('t','f')")[0][0]
    flow["has_results_date"] = q("select count(*) from base where study_type='INTERVENTIONAL' and pi_employee='f' and restrictive_agreement in ('t','f') and rdate is not null")[0][0]
    c.sql("""create view lead as
      select nct_id, count(*) as n_lead, any_value(name) as name, any_value(agency_class) as agency_class
      from sponsors where lead_or_collaborator='lead' group by nct_id""")
    c.sql("""create view refs as
      select nct_id,
        max(case when reference_type='RESULT' then 1 else 0 end) as linked_result,
        max(case when reference_type='RESULT' and pmid is not null and trim(pmid)<>'' then 1 else 0 end) as linked_result_pmid,
        max(case when reference_type in ('RESULT','DERIVED') then 1 else 0 end) as linked_any,
        max(case when reference_type='BACKGROUND' then 1 else 0 end) as has_background
      from study_references group by nct_id""")
    df = c.sql("""select b.nct_id, b.restriction_type as rtype, (b.restrictive_agreement='t') as restr,
        b.rdate, b.phase, b.enrollment, l.n_lead, l.name as sponsor, l.agency_class,
        coalesce(r.linked_result,0) as linked_result, coalesce(r.linked_result_pmid,0) as linked_result_pmid,
        coalesce(r.linked_any,0) as linked_any, coalesce(r.has_background,0) as has_background
      from base b left join lead l using (nct_id) left join refs r using (nct_id)
      where b.study_type='INTERVENTIONAL' and b.pi_employee='f' and b.restrictive_agreement in ('t','f')
        and b.rdate is not null""").df()
    flow["no_or_multiple_lead_sponsor"] = int((df["n_lead"].fillna(0) != 1).sum())
    df = df[df["n_lead"] == 1].copy()
    df["year"] = pd.to_datetime(df["rdate"]).dt.year
    df["main"] = pd.to_datetime(df["rdate"]) <= pd.Timestamp(MAIN_CUTOFF)
    df["skey"] = df["sponsor"].map(norm_key)
    df["phase"] = df["phase"].fillna("MISSING")
    df["restr"] = df["restr"].astype(bool)
    for k in ("linked_result", "linked_result_pmid", "linked_any", "has_background"):
        df[k] = df[k].astype(int)
    flow["eligible_all_years"] = int(len(df))
    flow["eligible_main"] = int(df["main"].sum())
    return df.drop(columns=["n_lead"]).reset_index(drop=True), flow
