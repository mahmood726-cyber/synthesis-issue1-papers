"""Study 89 frozen analysis. Usage: python code/run_frozen.py --rw data/rw_2026-12-25.csv [--earlier PATH_TO_EARLIER_SNAPSHOT]
Writes results/summary.json and results/*.csv. Seeds fixed below. See PROTOCOL.md."""
import argparse, hashlib, json, os, sys, io
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rwlib as L

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SEED = 89026
B = 2000            # cluster bootstrap replicates
NULL_REPS = 50
INJ_TRIALS = 200
THR = (10, 20, 50)
COH_YEARS = list(range(2010, 2023))
WINDOWS = (2, 4)
EXCL = ('none', 'JD20', 'PD20', 'JD10', 'JD50')


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for ch in iter(lambda: f.read(1 << 20), b''):
            h.update(ch)
    return h.hexdigest()


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--rw', required=True); ap.add_argument('--earlier', default=None)
    ap.add_argument('--oa', default=os.path.join(ROOT, 'data', 'openalex_by_year.json'))
    ap.add_argument('--out', default=os.path.join(ROOT, 'results'))
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    rng = np.random.default_rng(SEED)
    S = {'seed': SEED, 'B': B, 'rw_sha256': sha(a.rw), 'oa_sha256': sha(a.oa)}
    r = L.prep(L.load_rw(a.rw)); N = len(r)
    S['N_rows_total_file'] = int(len(L.load_rw(a.rw))); S['N_retractions'] = N
    S['retraction_date_min'] = str(r.rd.min().date()); S['retraction_date_max'] = str(r.rd.max().date())
    S['latency_usable'] = int((r.lat >= 0).sum()); S['latency_negative'] = int((r.lat < 0).sum())
    S['frac_day1'] = float(r.day1.mean()); S['frac_conf'] = float(r.conf.mean()); S['frac_pm'] = float(r.pm.mean())
    S['n_meta_type'] = int(r.meta.sum())
    D = L.definitions(r)
    flags = {}
    for name in ('journal-day', 'publisher-day', 'journal+-3d'):
        for t in THR: flags[f'{name}>={t}'] = D[name] >= t
    flags['journal-day(clean names)>=20'] = D['journal-day(clean names)'] >= 20
    flags['publisher-day(clean names)>=20'] = D['publisher-day(clean names)'] >= 20
    JD20 = flags['journal-day>=20']
    # ---- strata
    strata = {'all': np.ones(N, bool), 'conference': r.conf.values, 'non-conference': ~r.conf.values, 'PubMed-linked': r.pm.values,
              'retraction year >=2015': (r.ry >= 2015).values, 'non-conference & >=2015': (~r.conf & (r.ry >= 2015)).values,
              'Meta-Analysis type': r.meta.values}
    S['n_strata'] = {k: int(v.sum()) for k, v in strata.items()}
    grid = {}
    for dn, f in flags.items():
        grid[dn] = {sn: float(f[m].mean()) if m.sum() else None for sn, m in strata.items()}
    S['grid'] = grid
    S['batch_journal_days_20'] = int(r[JD20].groupby(['jn', 'rday']).ngroups)
    S['batch_notices_20'] = int(JD20.sum())
    S['batch_journals_20'] = int(r[JD20]['jn'].nunique()); S['batch_publishers_20'] = int(r[JD20]['pc'].nunique())
    S['n_journal_days_ge'] = {str(t): int(r[D['journal-day'] >= t].groupby(['jn', 'rday']).ngroups) for t in (5, 10, 20, 50, 100)}
    S['excl_day1'] = {str(t): L.share_excluding_day1(r, t) for t in THR}
    # decomposition of the primary batch notices
    gd = r[JD20].groupby(['jn', 'rday']).size().sort_values(ascending=False)
    S['largest_batch_day_share'] = float(gd.iloc[0] / N); S['top20_batch_days_share'] = float(gd.head(20).sum() / N)
    pub = r[JD20].groupby('pc').size().sort_values(ascending=False)
    S['decomp_publisher'] = [{'publisher': k, 'batch_notices': int(v), 'share_of_all': float(v / N), 'share_of_batch': float(v / JD20.sum())} for k, v in pub.head(10).items()]
    S['decomp_conf'] = {'batch_notices_conference': int((JD20 & r.conf.values).sum()), 'batch_notices_non_conference': int((JD20 & ~r.conf.values).sum())}
    S['top_batch_days'] = [{'journal_day_rank': i + 1, 'n': int(v)} for i, v in enumerate(gd.head(10).values)]
    pd.DataFrame([{'journal': k[0], 'date': str(k[1].date()), 'n': int(v)} for k, v in gd.head(30).items()]).to_csv(os.path.join(a.out, 'top_batch_days.csv'), index=False)
    # batch-flag resource: journal-day keys and counts only
    gall = r.groupby(['jn', 'rday']).size(); gall = gall[gall >= 10].reset_index(); gall.columns = ['journal', 'date', 'n']; gall['date'] = gall['date'].dt.date
    gall.sort_values('n', ascending=False).to_csv(os.path.join(a.out, 'batch_flag_table_ge10.csv'), index=False)
    # ---- by retraction year
    by = []
    for y in range(2010, 2027):
        m = (r.ry == y).values
        by.append({'year': y, 'all': int(m.sum()), 'excl_JD20': int((m & ~JD20).sum()), 'batch_share': float(JD20[m].mean()) if m.any() else None})
    S['by_retraction_year'] = by; pd.DataFrame(by).to_csv(os.path.join(a.out, 'by_retraction_year.csv'), index=False)
    # ---- cohort incidence
    oa = json.load(open(a.oa, encoding='utf-8'))['data']
    art = {int(k): v for k, v in oa['article'].items()}; allret = {int(k): v for k, v in oa['all_retracted'].items()}
    exflags = {'none': np.zeros(N, bool), 'JD20': JD20, 'PD20': flags['publisher-day>=20'], 'JD10': flags['journal-day>=10'], 'JD50': flags['journal-day>=50']}
    nc = ~r.conf.values; oy = r.oy.values; lat = r.lat.values
    coh_rows = []; cells = []   # cells: (y, W, ex) -> per-journal counts later
    for y in COH_YEARS:
        for W in WINDOWS:
            base = nc & (oy == y) & (lat >= 0) & (lat <= W)
            for ex in EXCL:
                m = base & ~exflags[ex]; cells.append((y, W, ex, m))
                coh_rows.append({'cohort': y, 'window': W, 'excl': ex, 'n': int(m.sum()), 'per10k': float(m.sum() / art[y] * 1e4)})
    coh = pd.DataFrame(coh_rows); coh.to_csv(os.path.join(a.out, 'cohort_incidence.csv'), index=False)
    S['cohort'] = coh_rows
    def get(y, W, ex): return float(coh[(coh.cohort == y) & (coh.window == W) & (coh.excl == ex)].per10k.iloc[0])
    S['ratios'] = {f'{W}y_{ex}': {'2022/2012': get(2022, W, ex) / get(2012, W, ex), '2020/2012': get(2020, W, ex) / get(2012, W, ex)} for W in WINDOWS for ex in EXCL}
    S['denominator_check'] = {str(y): {'rw_by_original_year': int((r.oy == y).sum()), 'openalex_is_retracted_all_types': allret[y], 'ratio': float((r.oy == y).sum() / allret[y])} for y in range(2005, 2026)}
    rat = [S['denominator_check'][str(y)]['ratio'] for y in range(2010, 2023)]
    S['denominator_ratio_range_2010_2022'] = [min(rat), max(rat)]; S['denominator_stop_rule_triggered'] = bool(max(rat) > 2 or min(rat) < 0.5)
    # ---- cluster bootstrap over journals (batch flags fixed from the full file)
    codes, uniq = pd.factorize(r['jn']); J = len(uniq)
    cols = []; names = []
    for dn, f in flags.items():
        for sn, m in strata.items():
            names.append(('share', dn, sn, 'num')); cols.append(np.bincount(codes, weights=(f & m).astype(float), minlength=J))
            names.append(('share', dn, sn, 'den')); cols.append(np.bincount(codes, weights=m.astype(float), minlength=J))
    for (y, W, ex, m) in cells:
        names.append(('coh', y, W, ex)); cols.append(np.bincount(codes, weights=m.astype(float), minlength=J))
    M = np.vstack(cols).T; idx = {n: i for i, n in enumerate(names)}
    bs_share = {}; bs_ratio = {}
    sh_keys = [(dn, sn) for dn in flags for sn in strata]
    T = np.empty((B, M.shape[1]))
    wl = []
    for b, w in enumerate(L.boot_weights(J, B, rng)):
        wl.append(w)
        if len(wl) == 200 or b == B - 1:
            T[b + 1 - len(wl):b + 1] = np.array(wl, dtype=np.float64) @ M; wl = []
    for dn, sn in sh_keys:
        num = T[:, idx[('share', dn, sn, 'num')]]; den = T[:, idx[('share', dn, sn, 'den')]]
        with np.errstate(invalid='ignore', divide='ignore'): bs_share[f'{dn}|{sn}'] = L.pct(num / den)
    S['bootstrap_share'] = bs_share
    for W in WINDOWS:
        for ex in EXCL:
            inc = {y: T[:, idx[('coh', y, W, ex)]] / art[y] * 1e4 for y in (2012, 2020, 2022)}
            with np.errstate(invalid='ignore', divide='ignore'):
                bs_ratio[f'{W}y_{ex}'] = {'2022/2012': L.pct(inc[2022] / inc[2012]), '2020/2012': L.pct(inc[2020] / inc[2012])}
    S['bootstrap_ratio'] = bs_ratio
    # ---- latency (descriptive)
    ok = lat >= 0; lat_res = {}
    def med(x): return float(np.median(x)) if len(x) else None
    for nm, m in (('all', np.ones(N, bool)), ('non-conference', nc), ('PubMed-linked', r.pm.values)):
        for dn in ('journal-day>=10', 'journal-day>=20', 'journal-day>=50', 'publisher-day>=20'):
            f = flags[dn]; lat_res[f'{nm}|{dn}'] = {'batch_median': med(lat[m & ok & f]), 'other_median': med(lat[m & ok & ~f]), 'n_batch': int((m & ok & f).sum()), 'n_other': int((m & ok & ~f).sum())}
    S['latency_pooled'] = lat_res
    jn_idx = [np.flatnonzero(codes == j) for j in range(J)]
    def bootdiff(mask):
        res = []
        for b in range(B):
            pick = rng.integers(0, J, J); ii = np.concatenate([jn_idx[j] for j in pick]); ii = ii[mask[ii] & ok[ii]]
            f = JD20[ii]; l = lat[ii]
            res.append(np.median(l[f]) - np.median(l[~f]) if f.any() and (~f).any() else np.nan)
        return L.pct(res)
    S['latency_bootstrap_diff_all'] = bootdiff(np.ones(N, bool)); S['latency_bootstrap_diff_nonconf'] = bootdiff(nc)
    g = pd.DataFrame({'jn': r.jn, 'rday': r.rday, 'lat': lat})[ok].groupby(['jn', 'rday'])['lat'].agg(['size', 'median'])
    S['event_level'] = {'batch_days_ge20': {'median_of_medians': float(g[g['size'] >= 20]['median'].median()), 'n': int((g['size'] >= 20).sum())},
                        'days_2_19': {'median_of_medians': float(g[(g['size'] > 1) & (g['size'] < 20)]['median'].median()), 'n': int(((g['size'] > 1) & (g['size'] < 20)).sum())},
                        'singletons': {'median_of_medians': float(g[g['size'] == 1]['median'].median()), 'n': int((g['size'] == 1).sum())}}
    yrs = []
    for y in range(2012, 2026):
        m = (r.ry == y).values & nc & ok; x = lat[m & JD20]; z = lat[m & ~JD20]
        if len(x) >= 20 and len(z) >= 20: yrs.append({'year': y, 'n_batch': int(len(x)), 'n_other': int(len(z)), 'diff': float(np.median(x) - np.median(z))})
    S['latency_within_year'] = yrs
    S['latency_years_negative'] = int(sum(v['diff'] < 0 for v in yrs)); S['latency_years_n'] = len(yrs)
    S['latency_sign_stable'] = bool(len(yrs) > 0 and max(S['latency_years_negative'], len(yrs) - S['latency_years_negative']) / len(yrs) >= 0.8)
    # matched: publisher (clean) x original year, non-conference, >=5 batch and >=5 other
    t = pd.DataFrame({'pc': r.pc, 'oy': oy, 'f': JD20, 'lat': lat})[nc & ok]
    mrows = []
    for (p, y), grp in t.groupby(['pc', 'oy']):
        x = grp[grp.f].lat; z = grp[~grp.f].lat
        if len(x) >= 5 and len(z) >= 5: mrows.append({'n_b': len(x), 'n_o': len(z), 'diff': float(x.median() - z.median())})
    if mrows:
        mm = pd.DataFrame(mrows); w = np.minimum(mm.n_b, mm.n_o)
        S['latency_matched'] = {'strata': int(len(mm)), 'negative': int((mm['diff'] < 0).sum()), 'weighted_mean_diff': float((mm['diff'] * w).sum() / w.sum()), 'median_diff': float(mm['diff'].median())}
    else:
        S['latency_matched'] = {'strata': 0}
    # ---- nulls and injection
    cap = r.rday.max().date()
    S['null'] = {}
    for mode in ('uniform', 'weekday'):
        S['null'][mode] = {str(t): L.null_share(r, rng, mode, t, NULL_REPS, cap) for t in THR}
    S['injection'] = {'extra_19_flagged_at_20': L.inject(r, 19, rng, INJ_TRIALS), 'extra_18_flagged_at_20': L.inject(r, 18, rng, INJ_TRIALS)}
    # ---- positive controls selected from the data (largest batch days), decomposition only
    S['hindawi_2023'] = {'retractions_2023': int(((r.pc == 'hindawi') & (r.ry == 2023)).sum()), 'in_JD20': int(((r.pc == 'hindawi') & (r.ry == 2023) & JD20).sum())}
    # ---- decision rules
    nonconf = grid
    rng_set = ['journal-day>=10', 'journal-day>=20', 'journal-day>=50', 'publisher-day>=10', 'publisher-day>=20', 'publisher-day>=50']
    vals = [grid[k]['non-conference'] for k in rng_set]
    S['rule_nonconf_range'] = {'min': min(vals), 'max': max(vals), 'factor': max(vals) / min(vals), 'limited_finding': bool(max(vals) / min(vals) > 3)}
    S['rule_grid_min'] = min(v for dn in grid.values() for k, v in dn.items() if k in ('all', 'conference', 'non-conference', 'PubMed-linked', 'retraction year >=2015', 'non-conference & >=2015') and v is not None)
    # ---- earlier snapshot stability
    if a.earlier:
        r2 = L.prep(L.load_rw(a.earlier)); D2 = L.definitions(r2)
        S['earlier'] = {'sha256': sha(a.earlier), 'N_retractions': int(len(r2)), 'share_JD20': float((D2['journal-day'] >= 20).mean()),
                        'share_JD10': float((D2['journal-day'] >= 10).mean()), 'share_JD50': float((D2['journal-day'] >= 50).mean()),
                        'latency_batch_median': med(r2.lat[(r2.lat >= 0) & (D2['journal-day'] >= 20)]), 'latency_other_median': med(r2.lat[(r2.lat >= 0) & (D2['journal-day'] < 20)]),
                        'records_added_by_Record_ID': int(len(set(r['Record ID']) - set(r2['Record ID']))), 'records_dropped_by_Record_ID': int(len(set(r2['Record ID']) - set(r['Record ID'])))}
    json.dump(S, open(os.path.join(a.out, 'summary.json'), 'w', encoding='utf-8'), indent=1, default=lambda o: o.item() if hasattr(o, 'item') else str(o))
    print('primary share JD>=20:', grid['journal-day>=20']['all'], 'bootstrap', bs_share['journal-day>=20|all'])
    print('done')


if __name__ == '__main__':
    main()
