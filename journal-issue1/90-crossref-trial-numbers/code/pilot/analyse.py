import sys, io, json, re, math, collections
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
D = sys.argv[1]; years = [int(y) for y in sys.argv[2:]]
def wilson(k, n, z=1.96):
    if n == 0: return (float('nan'),)*2
    p = k/n; d = 1+z*z/n; c = p+z*z/(2*n); a = z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))
    return ((c-a)/d, (c+a)/d)
NCT = re.compile(r'^nct\d{8}$')
def dep_any(c): return bool(c and c['ctn'])
def dep_nct(c): return bool(c and any(NCT.match((x.get('clinical-trial-number') or '').strip().lower()) for x in c['ctn']))
def dep_ctgov_registry(c): return bool(c and any((x.get('registry') or '') == '10.18810/clinical-trials-gov' for x in c['ctn']))
for y in years:
    pm = json.load(open(f'{D}/pm_{y}.json', encoding='utf8')); cr = json.load(open(f'{D}/cr_{y}.json', encoding='utf8'))
    rows = []
    for pmid, v in pm.items():
        d = v['doi']
        if not d or d not in cr: continue
        rows.append((pmid, v, cr[d]))
    n_pm = len(pm); n_doi = sum(1 for v in pm.values() if v['doi']); n_cr = sum(1 for r in rows if r[2] is not None)
    print(f'== {y}: pubmed [si] records {n_pm}; with DOI {n_doi}; looked up in Crossref {len(rows)}; found in Crossref {n_cr}')
    specs = {
      'S1 all-with-DOI, any ctn': (lambda r: True, dep_any),
      'S2 found-in-Crossref, any ctn': (lambda r: r[2] is not None, dep_any),
      'S3 found, NCT-pattern ctn': (lambda r: r[2] is not None, dep_nct),
      'S4 found, journal-article pubtype only, any ctn': (lambda r: r[2] is not None and 'Journal Article' in (r[1]['pt'] or []), dep_any),
      'S5 found, excl. Protocol/Review/MA pubtypes, any ctn': (lambda r: r[2] is not None and not set(r[1]['pt'] or []) & {'Review','Meta-Analysis','Systematic Review','Published Erratum','Comment','Editorial','Letter'}, dep_any),
      'S6 found, Crossref type journal-article, any ctn': (lambda r: r[2] is not None and r[2]['type']=='journal-article', dep_any),
    }
    for name, (flt, dep) in specs.items():
        sub = [r for r in rows if flt(r)]; k = sum(1 for r in sub if dep(r[2])); lo, hi = wilson(k, len(sub))
        print(f'  {name}: {k}/{len(sub)} = {k/len(sub):.3f} (Wilson {lo:.3f}-{hi:.3f})')
    # per-publisher (member id) under S2
    for key in ('member', 'pub'):
        by = collections.defaultdict(lambda: [0, 0, ''])
        for pmid, v, c in rows:
            if c is None: continue
            b = by[c[key]]; b[0] += 1; b[1] += dep_any(c); b[2] = c['pub']
        big = sorted(((k, b) for k, b in by.items() if b[0] >= 100), key=lambda x: -x[1][0])
        print(f'  per-{key}: {len(by)} groups; {len(big)} with n>=100 cover {sum(b[0] for k,b in big)} records')
        if key == 'member':
            for k, b in big[:25]:
                lo, hi = wilson(b[1], b[0]); print(f'    {k:>6} {b[2][:38]:38} n={b[0]:5} dep={b[1]:5} {b[1]/b[0]:.3f} ({lo:.3f}-{hi:.3f})')
            allr = [b[1]/b[0] for k, b in big]
            print('    n>=100 publishers: share with dep>=70%:', sum(r>=.7 for r in allr), 'of', len(allr), '; dep<5%:', sum(r<.05 for r in allr))
