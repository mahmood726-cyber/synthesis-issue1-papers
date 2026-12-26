"""Frozen analysis (study 90). usage: python analyse.py <datadir> <primary_year> <outjson> <year> [<year> ...]   (years = all years pulled, incl. primary)
Reads pm_<y>.json, cr_<y>.json (+ pm_<primary>_edat.json, reverse_<primary>.json, concord_<primary>.json when present). Writes one results JSON. No network."""
import sys, io, os, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import wilson, dep_any, dep_nct, dep_ctgov_registry, join_records, BIG_N, EXCLUDED_PUBTYPES


def ranks(xs):
    order = sorted(range(len(xs)), key=lambda i: xs[i]); r = [0.0] * len(xs); i = 0
    while i < len(xs):
        j = i
        while j + 1 < len(xs) and xs[order[j + 1]] == xs[order[i]]:
            j += 1
        for t in range(i, j + 1):
            r[order[t]] = (i + j) / 2 + 1
        i = j + 1
    return r


def spearman(a, b):
    if len(a) < 3:
        return None
    ra, rb = ranks(a), ranks(b); n = len(a); ma, mb = sum(ra) / n, sum(rb) / n
    num = sum((x - ma) * (y - mb) for x, y in zip(ra, rb)); da = sum((x - ma) ** 2 for x in ra) ** .5; db = sum((y - mb) ** 2 for y in rb) ** .5
    return None if da == 0 or db == 0 else num / (da * db)


def est(k, n):
    lo, hi = wilson(k, n)
    return {'k': k, 'n': n, 'p': (k / n if n else None), 'lo': lo, 'hi': hi}


def by_group(rows, key, dep):
    g = collections.defaultdict(lambda: {'n': 0, 'k': 0, 'name': ''})
    for pmid, v, c in rows:
        if c is None:
            continue
        b = g[c[key]]; b['n'] += 1; b['k'] += dep(c); b['name'] = c['pub']
    return g


def specs(rows_dp, rows_edat):
    L = lambda r: r[2] is not None
    return {
        'S1_all_with_doi_any': (rows_dp, lambda r: True, dep_any),
        'S2_primary_found_any': (rows_dp, L, dep_any),
        'S3_found_nct_pattern': (rows_dp, L, dep_nct),
        'S4_found_journal_article_pubtype': (rows_dp, lambda r: L(r) and 'Journal Article' in (r[1]['pt'] or []), dep_any),
        'S5_found_excl_review_etc': (rows_dp, lambda r: L(r) and not set(r[1]['pt'] or []) & EXCLUDED_PUBTYPES, dep_any),
        'S6_found_crossref_journal_article': (rows_dp, lambda r: L(r) and r[2]['type'] == 'journal-article', dep_any),
        'S7_found_ctgov_registry_doi': (rows_dp, L, dep_ctgov_registry),
        'S8_found_any_edat_window': (rows_edat, L, dep_any),
    }


def main():
    D, py, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]; years = [int(y) for y in sys.argv[4:]]
    R = {'primary_year': py}
    ld = lambda f: json.load(open(f'{D}/{f}', encoding='utf8'))
    pm = ld(f'pm_{py}.json'); cr = ld(f'cr_{py}.json'); rows = join_records(pm, cr)
    found = [r for r in rows if r[2] is not None]
    dois = [v['doi'] for v in pm.values() if v['doi']]
    R['flow'] = {'pubmed_records': len(pm), 'with_doi': len(dois), 'without_doi': len(pm) - len(dois), 'duplicate_doi_records': len(dois) - len(set(dois)),
                 'looked_up': len(rows), 'found_in_crossref': len(found), 'not_found_in_crossref': len(rows) - len(found)}
    R['overall'] = est(sum(dep_any(r[2]) for r in found), len(found))
    # per publisher (Crossref member id)
    g = by_group(rows, 'member', dep_any)
    big = sorted(((m, b) for m, b in g.items() if b['n'] >= BIG_N), key=lambda t: -t[1]['n'])
    R['publishers'] = [dict(member=m, name=b['name'], **est(b['k'], b['n'])) for m, b in big]
    rest = [(m, b) for m, b in g.items() if b['n'] < BIG_N]
    R['other_publishers'] = dict(groups=len(rest), **est(sum(b['k'] for m, b in rest), sum(b['n'] for m, b in rest)))
    R['n_publisher_groups'] = len(g)
    ps = [x['p'] for x in R['publishers']]
    R['classes'] = {'n_big': len(big), 'ge70': sum(p >= .7 for p in ps), 'lt5': sum(p < .05 for p in ps), 'between': sum(.05 <= p < .7 for p in ps), 'zero': sum(p == 0 for p in ps),
                    'records_in_big': sum(x['n'] for x in R['publishers']),
                    'records_in_lt5': sum(x['n'] for x in R['publishers'] if x['p'] < .05), 'records_in_ge70': sum(x['n'] for x in R['publishers'] if x['p'] >= .7),
                    'records_in_zero': sum(x['n'] for x in R['publishers'] if x['p'] == 0)}
    kk = sorted((b['k'] for b in g.values()), reverse=True); tot = sum(kk)
    R['concentration'] = {'deposits': tot, 'top1': kk[0] / tot if tot else None, 'top2': sum(kk[:2]) / tot if tot else None, 'top3': sum(kk[:3]) / tot if tot else None,
                          'top1_name': max(g.values(), key=lambda b: b['k'])['name'] if g else None}
    R['missed_by_crossref_only_linker'] = {'share': 1 - R['overall']['p'], 'k': R['overall']['n'] - R['overall']['k'], 'n': R['overall']['n']}
    # specification grid
    try:
        rows_edat = join_records(ld(f'pm_{py}_edat.json'), cr)
    except FileNotFoundError:
        rows_edat = []
    grid = {}; prim_p = {x['member']: x['p'] for x in R['publishers']}
    for name, (rs, flt, dep) in specs(rows, rows_edat).items():
        sub = [r for r in rs if flt(r)]
        e = est(sum(dep(r[2]) for r in sub), len(sub))
        gg = by_group(sub, 'member', dep); common = [m for m in prim_p if m in gg and gg[m]['n'] > 0]
        e['spearman_vs_primary_big'] = spearman([prim_p[m] for m in common], [gg[m]['k'] / gg[m]['n'] for m in common])
        e['n_big_compared'] = len(common)
        grid[name] = e
    gn = by_group(rows, 'pub', dep_any)
    bign = {b['name'] for b in gn.values() if b['n'] >= BIG_N}; bigm = {x['name'] for x in R['publishers']}
    grid['S9_group_by_publisher_name'] = {'n_big_by_name': len(bign), 'n_big_by_member': len(bigm), 'same_name_set_as_member_grouping': bign == bigm,
                                          'only_by_name': sorted(bign - bigm), 'only_by_member': sorted(bigm - bign)}
    ov = [grid[k]['p'] for k in grid if 'p' in grid[k] and grid[k]['p'] is not None]
    R['grid'] = grid
    R['stability'] = {'overall_range_pp': (max(ov) - min(ov)) * 100, 'overall_min': min(ov), 'overall_max': max(ov),
                      'min_spearman': min([x['spearman_vs_primary_big'] for x in grid.values() if x.get('spearman_vs_primary_big') is not None] or [None], key=lambda v: (v is None, v)),
                      'criterion_overall_lt_1pp': (max(ov) - min(ov)) * 100 < 1.0}
    R['stability']['criterion_rank_ge_0.95'] = R['stability']['min_spearman'] is not None and R['stability']['min_spearman'] >= 0.95
    # journal level (primary year, big publishers)
    JL = []
    for x in R['publishers']:
        by = collections.defaultdict(lambda: [0, 0])
        for pmid, v, c in rows:
            if c is not None and c['member'] == x['member']:
                b = by[v['journal']]; b[0] += 1; b[1] += dep_any(c)
        n5 = {j: b for j, b in by.items() if b[0] >= 5}; dep = x['k']
        top5 = sorted(by.values(), key=lambda b: -b[1])[:5]
        JL.append({'member': x['member'], 'name': x['name'], 'journals': len(by), 'journals_ge5': len(n5), 'journals_with_deposit': sum(1 for b in by.values() if b[1] > 0),
                   'journals_ge5_zero': sum(1 for b in n5.values() if b[1] == 0), 'journals_ge5_rate_ge80': sum(1 for b in n5.values() if b[1] / b[0] >= .8),
                   'deposits': dep, 'deposits_from_journals_ge5_rate_ge80': sum(b[1] for b in n5.values() if b[1] / b[0] >= .8),
                   'top5_share_of_deposits': (sum(b[1] for b in top5) / dep if dep else None)})
    R['journal_level'] = JL
    allj = collections.defaultdict(lambda: [0, 0, ''])
    for pmid, v, c in rows:
        if c is not None:
            b = allj[(c['member'], v['journal'])]; b[0] += 1; b[1] += dep_any(c); b[2] = c['pub']
    R['journals_ge20'] = sorted(({'journal': j, 'publisher': b[2], 'n': b[0], 'k': b[1]} for (m, j), b in allj.items() if b[0] >= 20), key=lambda t: -t['k'])[:25]
    R['journal_overall'] = {'journals': len(allj), 'journals_with_deposit': sum(1 for b in allj.values() if b[1] > 0)}
    # registry stratum among deposits
    reg = collections.Counter(); regr = collections.Counter()
    for pmid, v, c in found:
        if dep_any(c):
            for rg in {x.get('registry') or 'none' for x in c['ctn']}:
                reg[rg] += 1
            regr['records_deposited'] += 1
            regr['any_ctgov_registry'] += dep_ctgov_registry(c); regr['any_nct_pattern'] += dep_nct(c)
            regr['n_entries_gt1'] += len(c['ctn']) > 1
    R['registry_among_deposits'] = {'by_registry_doi_records': dict(reg.most_common()), 'counts': dict(regr)}
    # time course
    TC = []
    top4 = [x['member'] for x in R['publishers'][:4]]
    for y in years:
        pmy = ld(f'pm_{y}.json'); cry = ld(f'cr_{y}.json'); ry = join_records(pmy, cry); fy = [r for r in ry if r[2] is not None]
        e = est(sum(dep_any(r[2]) for r in fy), len(fy)); e.update({'year': y, 'pubmed_records': len(pmy), 'looked_up': len(ry), 'census': len(ry) == sum(1 for v in pmy.values() if v['doi'])})
        gy = by_group(ry, 'member', dep_any)
        e['top4'] = {m: est(gy[m]['k'], gy[m]['n']) if m in gy else None for m in top4}
        TC.append(e)
    R['time_course'] = TC; R['top4_members'] = top4
    # controls
    if os.path.exists(f'{D}/reverse_{py}.json'):
        rv = ld(f'reverse_{py}.json'); inpm = [x for x in rv if x['pm']]
        dep_ct = [x for x in inpm if any(c['registry'] == '10.18810/clinical-trials-gov' for c in x['ctn'])]
        R['reverse'] = {'sampled': len(rv), 'in_pubmed': len(inpm), 'ctgov_depositors_in_pubmed': est(sum(x['si'] for x in dep_ct), len(dep_ct)),
                        'registries': dict(collections.Counter(c['registry'] for x in rv for c in x['ctn']).most_common())}
    if os.path.exists(f'{D}/concord_{py}.json'):
        cc = ld(f'concord_{py}.json'); A = [v for v in cc.values() if v['stratum'] == 'deposited']; B = [v for v in cc.values() if v['stratum'] == 'not_deposited']
        Ar = [v for v in A if v['nct_cr']]
        R['concordance'] = {'deposited_n': len(A), 'deposited_with_nct_pattern': len(Ar), 'exact_set_match': sum(v['nct_cr'] == v['nct_pm'] for v in Ar),
                            'crossref_subset_of_pubmed': sum(set(v['nct_cr']) <= set(v['nct_pm']) for v in Ar), 'any_overlap': sum(bool(set(v['nct_cr']) & set(v['nct_pm'])) for v in Ar),
                            'not_deposited_n': len(B), 'nd_pubmed_databank': sum(bool(v['nct_pm']) for v in B), 'nd_nct_in_abstract': sum(bool(v['nct_in_abstract']) for v in B),
                            'nd_abstract_nct_subset_of_databank': sum(bool(v['nct_in_abstract']) and set(v['nct_in_abstract']) <= set(v['nct_pm']) for v in B)}
    json.dump(R, open(out, 'w', encoding='utf8'), indent=1)
    print('wrote', out, 'overall', R['overall']['k'], '/', R['overall']['n'])


if __name__ == '__main__':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace', line_buffering=True)
    main()
