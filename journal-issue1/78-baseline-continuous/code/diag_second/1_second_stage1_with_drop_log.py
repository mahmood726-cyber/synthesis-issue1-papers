import pathlib as _pl
_ROOT=str(_pl.Path(__file__).resolve().parents[2]).replace("\\","/")
"""Stage 1 (independent second implementation of study 78): AACT -> per-measure rows (MAIN split only).

Usage: python -I build_second.py RAWDIR TABLESDIR OUT_CSV OUT_STAGE1_JSON
RAWDIR   = folder with extracted baseline_measurements, baseline_counts, result_groups, design_groups,
           milestones, brief_summaries, detailed_descriptions (.txt)
TABLESDIR= folder with designs.txt, studies.txt, sponsors.txt
OUT_CSV  = per-measure rows (trial index is an integer; no NCT ids). Delete after stage 2.
Written from PROTOCOL.md text only.
"""
import sys, re, json, math, hashlib, csv, bisect, os
import duckdb

RAW, TAB, OUT_CSV, OUT_JSON = sys.argv[1:5]


def rd(folder, name):
    return ("read_csv('%s/%s.txt',delim='|',quote='\"',escape='\"',all_varchar=true,"
            "ignore_errors=true,null_padding=true)" % (folder.replace('\\', '/'), name))


def bucket(nct):
    return int(hashlib.sha256(("study78|" + nct).encode()).hexdigest()[:8], 16) % 10


con = duckdb.connect()
con.execute("PRAGMA temp_directory='%s/duck_tmp'" % RAW.replace('\\', '/'))
drops = {}
TLOG = {}
MLOG = {}

# ---- 1. candidate trials ------------------------------------------------------------------------
rows = con.execute("""
select s.nct_id, d.allocation, d.masking, s.phase,
       coalesce(s.brief_title,'')||' '||coalesce(s.official_title,'')||' '||coalesce(d.intervention_model_description,'')
from %s s join %s d using(nct_id)
where s.study_type='INTERVENTIONAL' and d.allocation in ('RANDOMIZED','NON_RANDOMIZED')
  and d.intervention_model='PARALLEL' and s.results_first_submitted_date is not null
""" % (rd(TAB, 'studies'), rd(TAB, 'designs'))).fetchall()
drops['interventional_parallel_results_both_alloc'] = len(rows)
cand = {}
for nct, alloc, mask, phase, txt in rows:
    if 2 <= bucket(nct) <= 9:
        cand[nct] = dict(alloc=alloc, mask=mask or '', phase=phase or '', text=txt)
drops['in_main_split'] = len(cand)
con.execute("create table cand(nct_id varchar)")
con.executemany("insert into cand values (?)", [(k,) for k in cand])

# two design groups
r = con.execute("select g.nct_id,count(*) c from %s g join cand using(nct_id) group by 1" % rd(RAW, 'design_groups')).fetchall()
dg = {k: c for k, c in r}
for k in list(cand):
    if dg.get(k) != 2:
        TLOG[k]='dg!=2'; del cand[k]
drops['exactly_two_design_groups'] = len(cand)
con.execute("drop table cand"); con.execute("create table cand(nct_id varchar)")
con.executemany("insert into cand values (?)", [(k,) for k in cand])

# design group text
for nct, t, dsc in con.execute("select g.nct_id,coalesce(g.title,''),coalesce(g.description,'') from %s g join cand using(nct_id)" % rd(RAW, 'design_groups')).fetchall():
    cand[nct]['text'] += ' ' + t + ' ' + dsc

# ---- 2. baseline groups -------------------------------------------------------------------------
SEXAGE = re.compile(r"\b(male|males|female|females|men|man|women|woman|boys?|girls?|sex|gender|aged?|years?|yrs?|"
                    r"months?|elderly|adults?|child|children|pediatric|paediatric|adolescents?|infants?|neonates?|"
                    r"white|black|asian|hispanic|latino|caucasian|african|race|cohort|stratum|strata|stage|subgroup|"
                    r"<|>|<=|>=|\u2264|\u2265|under|over)\b|[<>\u2264\u2265]", re.I)
grp = {}
for nct, gid, code, title in con.execute(
        "select g.nct_id,g.id,g.ctgov_group_code,coalesce(g.title,'') from %s g join cand using(nct_id) where g.result_type='Baseline'" % rd(RAW, 'result_groups')).fetchall():
    grp.setdefault(nct, []).append((gid, code, title.strip()))
arms = {}
for nct, gl in grp.items():
    non = [g for g in gl if g[2].lower() != 'total']
    tot = [g for g in gl if g[2].lower() == 'total']
    arms[nct] = (non, tot[0] if tot else None)
n_before = len(cand)
for k in list(cand):
    a = arms.get(k)
    if not a or len(a[0]) != 2:
        TLOG[k]='bg!=2'; del cand[k]
drops['exactly_two_baseline_groups_ex_total'] = len(cand)
for k in list(cand):
    if any(SEXAGE.search(g[2]) for g in arms[k][0]):
        TLOG[k]='sexage'; del cand[k]
drops['group_title_not_sex_age_race_cohort'] = len(cand)

# ---- 3. registry text: cluster/crossover and stratification --------------------------------------
con.execute("drop table cand"); con.execute("create table cand(nct_id varchar)")
con.executemany("insert into cand values (?)", [(k,) for k in cand])
for nm, col in (('brief_summaries', 'description'), ('detailed_descriptions', 'description')):
    for nct, t in con.execute("select b.nct_id,coalesce(b.%s,'') from %s b join cand using(nct_id)" % (col, rd(RAW, nm))).fetchall():
        cand[nct]['text'] += ' ' + t
CLX = re.compile(r"cluster[\s\-]*(randomi|rct|trial|design|controlled)|cluster randomi|cross[\s\-]?over|crossed[\s\-]?over|cross[\s\-]over", re.I)
for k in list(cand):
    if CLX.search(cand[k]['text']):
        TLOG[k]='clx'; del cand[k]
drops['no_cluster_or_crossover_wording'] = len(cand)

STRAT = re.compile(r"stratif|minimi[sz]|stratum|strata|balanced for|adaptive randomi", re.I)
FAMW = {
    'age': re.compile(r"\bage\b|\baged\b|years of age", re.I),
    'anthro': re.compile(r"weight|\bbmi\b|body mass|height|obes|overweight|waist", re.I),
    'bp': re.compile(r"blood pressure|hypertens|systolic|diastolic|\bbp\b", re.I),
}
FAMT = [
    ('age', re.compile(r"\bage\b", re.I)),
    ('bp', re.compile(r"blood pressure|systolic|diastolic|\bbp\b", re.I)),
    ('anthro', re.compile(r"weight|\bbmi\b|body mass|height|waist|body surface|\bbsa\b", re.I)),
    ('lab', re.compile(r"hba1c|glyc|glucose|cholesterol|\bldl|\bhdl|triglycer|creatinine|egfr|h[a]?emoglobin|albumin|bilirubin|\balt\b|\bast\b|platelet|\bwbc\b|\bcrp\b|\bcd4|viral load|serum|plasma|blood|urine|concentration|level", re.I)),
    ('score', re.compile(r"score|scale|index|questionnaire|inventory|rating|scoring|points", re.I)),
]


def family(title):
    for f, rx in FAMT:
        if rx.search(title):
            return f
    return 'other'


def strat_near(text, fam):
    ss = [m.start() for m in STRAT.finditer(text)]
    if not ss:
        return False
    if fam in FAMW:
        ws = [m.start() for m in FAMW[fam].finditer(text)]
        for s in ss:
            i = bisect.bisect_left(ws, s - 160)
            if i < len(ws) and ws[i] <= s + 160:
                return True
        return False
    return True  # other families: anywhere in registry text


# ---- 4. n per arm, STARTED counts -----------------------------------------------------------------
ncount = {}
for gid, c, units in con.execute("select b.result_group_id,b.count,b.units from %s b join cand using(nct_id) where b.scope='overall'" % rd(RAW, 'baseline_counts')).fetchall():
    if units and units.lower() == 'participants' and c is not None:
        try:
            ncount[gid] = int(float(c))
        except ValueError:
            pass
started = {}
mrows = con.execute("select m.nct_id,m.id,m.period,m.count,m.result_group_id from %s m join cand using(nct_id) where upper(m.title)='STARTED'" % rd(RAW, 'milestones')).fetchall()
firstp = {}
for nct, i, per, c, g in mrows:
    i = int(i)
    if nct not in firstp or i < firstp[nct][0]:
        firstp[nct] = (i, per)
for nct, i, per, c, g in mrows:
    if per == firstp[nct][1] and c not in (None, ''):
        try:
            started.setdefault(nct, []).append(int(float(c)))
        except ValueError:
            pass

# sponsors (lead class)
lead = {}
for nct, cls in con.execute("select s.nct_id,s.agency_class from %s s join cand using(nct_id) where s.lead_or_collaborator='lead'" % rd(TAB, 'sponsors')).fetchall():
    lead[nct] = cls

# ---- 5. measures ------------------------------------------------------------------------------------
PLAIN = re.compile(r"^-?\d+(\.\d+)?$")
gid2 = {}
for nct, (non, tot) in arms.items():
    if nct in cand:
        gid2[non[0][0]] = (nct, 0)
        gid2[non[1][0]] = (nct, 1)
        if tot:
            gid2[tot[0]] = (nct, 2)
meas = {}  # (nct,key) -> {slot: [rows]}
q = con.execute("""select m.nct_id,m.result_group_id,m.title,coalesce(m.classification,''),coalesce(m.category,''),coalesce(m.units,''),
        m.param_type,m.param_value,m.dispersion_type,m.dispersion_value
        from %s m join cand using(nct_id) where m.param_type='MEAN'""" % rd(RAW, 'baseline_measurements'))
cnt = dict(rows_mean=0)
while True:
    chunk = q.fetchmany(200000)
    if not chunk:
        break
    for nct, gid, title, cl, ca, un, pt, pv, dt, dv in chunk:
        if gid not in gid2:
            continue
        cnt['rows_mean'] += 1
        _, slot = gid2[gid]
        meas.setdefault((nct, (title, cl, ca, un)), {}).setdefault(slot, []).append((pv, dt, dv))
drops['measure_keys_with_mean_rows'] = len(meas)


def dec(s):
    return len(s.split('.')[1]) if '.' in s else 0


stats = dict(k_two_arms=0, one_value_per_arm=0, sd_type=0, plain=0, n10=0, sd_res=0, sd_le_mean=0, rounding_ok=0,
             total_consistency_dropped=0, dup_dropped=0, strat_dropped=0, total_checked=0)
out = []
seen_sig = {}
trial_idx = {}
for (nct, key), d in meas.items():
    if 0 not in d or 1 not in d:
        MLOG[(nct,key)]='L200'
        continue
    stats['k_two_arms'] += 1
    if len(d[0]) != 1 or len(d[1]) != 1:
        stats['dup_dropped'] += 1
        MLOG[(nct,key)]='L204'
        continue
    stats['one_value_per_arm'] += 1
    n = []
    ok = True
    for sl in (0, 1):
        gid = arms[nct][0][sl][0]
        n.append(ncount.get(gid))
    pv0, dt0, dv0 = d[0][0]
    pv1, dt1, dv1 = d[1][0]
    if dt0 != dt1 or dt0 not in ('STANDARD_DEVIATION', 'STANDARD_ERROR'):
        MLOG[(nct,key)]='L214'
        continue
    stats['sd_type'] += 1
    if not all(x is not None and PLAIN.match(x) for x in (pv0, pv1, dv0, dv1)):
        MLOG[(nct,key)]='L217'
        continue
    stats['plain'] += 1
    if n[0] is None or n[1] is None or n[0] < 10 or n[1] < 10:
        MLOG[(nct,key)]='L220'
        continue
    stats['n10'] += 1
    m = [float(pv0), float(pv1)]
    s = [float(dv0), float(dv1)]
    if dt0 == 'STANDARD_ERROR':
        s = [s[0] * math.sqrt(n[0]), s[1] * math.sqrt(n[1])]
        sddec = [None, None]
    sdu = [10.0 ** -dec(dv0), 10.0 ** -dec(dv1)]
    if dt0 == 'STANDARD_ERROR':
        sdu = [0, 0]
    if not (s[0] > 0 and s[1] > 0):
        MLOG[(nct,key)]='L231'
        continue
    if dt0 == 'STANDARD_DEVIATION' and not (s[0] >= 10 * sdu[0] - 1e-12 and s[1] >= 10 * sdu[1] - 1e-12):
        MLOG[(nct,key)]='L233'
        continue
    stats['sd_res'] += 1
    if (m[0] > 0 and s[0] > m[0]) or (m[1] > 0 and s[1] > m[1]):
        MLOG[(nct,key)]='L236'
        continue
    stats['sd_le_mean'] += 1
    u = [10.0 ** -dec(pv0), 10.0 ** -dec(pv1)]
    df = n[0] + n[1] - 2
    sp = math.sqrt(((n[0] - 1) * s[0] ** 2 + (n[1] - 1) * s[1] ** 2) / df)
    se = sp * math.sqrt(1 / n[0] + 1 / n[1])
    if (u[0] + u[1]) / se > 0.5:
        MLOG[(nct,key)]='L243'
        continue
    stats['rounding_ok'] += 1
    # total-mean consistency screen
    verified = 0
    if 2 in d and len(d[2]) == 1 and d[2][0][0] is not None and PLAIN.match(d[2][0][0]) and d[2][0][1] == dt0:
        stats['total_checked'] += 1
        tm = float(d[2][0][0]); ut = 10.0 ** -dec(d[2][0][0])
        w = (n[0] * m[0] + n[1] * m[1]) / (n[0] + n[1])
        tol = ut / 2 + (n[0] * u[0] + n[1] * u[1]) / (n[0] + n[1]) / 2 + 1e-9
        if abs(tm - w) > tol:
            stats['total_consistency_dropped'] += 1
            MLOG[(nct,key)]='L254'
            continue
        verified = 1
    fam = family(key[0])
    if strat_near(cand[nct]['text'], fam):
        stats['strat_dropped'] += 1
        MLOG[(nct,key)]='L259'
        continue
    sig = (nct, round(m[0], 9), round(m[1], 9), round(s[0], 9), round(s[1], 9), n[0], n[1])
    if sig in seen_sig:
        stats['dup_dropped'] += 1
        MLOG[(nct,key)]='L263'
        continue
    seen_sig[sig] = 1
    ti = trial_idx.setdefault(nct, len(trial_idx))
    st = sorted(started.get(nct, []))
    neq = int(len(st) == 2 and st == sorted(n))
    neg = int(cand[nct]['alloc'] == 'RANDOMIZED' and lead.get(nct) == 'INDUSTRY' and cand[nct]['mask'] in ('DOUBLE', 'TRIPLE', 'QUADRUPLE')
              and cand[nct]['phase'] == 'PHASE3' and neq == 1)
    out.append((nct, key[0], key[1], key[2], key[3], ('main' if cand[nct]['alloc'] == 'RANDOMIZED' else 'pos'), ti, fam, m[0], m[1], s[0], s[1], n[0], n[1],
                u[0], u[1], (-1 if dt0 == 'STANDARD_ERROR' else dec(dv0)), (-1 if dt0 == 'STANDARD_ERROR' else dec(dv1)), verified, neq, neg))

with open(OUT_CSV, 'w', newline='', encoding='utf-8') as f:
    w = csv.writer(f)
    w.writerow(['nct','title','cl','ca','un','stratum', 'trial', 'family', 'm1', 'm2', 's1', 's2', 'n1', 'n2', 'u1', 'u2', 'sdd1', 'sdd2', 'verified', 'n_eq_started', 'neg'])
    for r in out:
        w.writerow(r)
json.dump({'T':TLOG,'M':{'|'.join(k[1])+'||'+k[0]:v for k,v in MLOG.items()}},open(OUT_JSON+'.log','w'))
res = dict(trial_drops=drops, measure_drops=stats, rows_mean_in_candidate_groups=cnt['rows_mean'],
           kept_measures=len(out), kept_trials=len(trial_idx))
json.dump(res, open(OUT_JSON, 'w'), indent=1)
print(json.dumps(res, indent=1))
