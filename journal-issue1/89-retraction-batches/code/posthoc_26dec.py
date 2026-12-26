"""Study 89 post-hoc analyses (26 December 2026, after the frozen run; see PROTOCOL_POSTHOC_2.md).
Usage: python code/posthoc_26dec.py --rw data/rw_2026-12-25.csv
Writes results/posthoc_26dec.json. Reuses rwlib (frozen) unchanged."""
import argparse, hashlib, json, os, sys
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import rwlib as L

ROOT = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
SEED = 89027
B = 2000


def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--rw', required=True)
    ap.add_argument('--out', default=os.path.join(ROOT, 'results'))
    a = ap.parse_args()
    h = hashlib.sha256(open(a.rw, 'rb').read()).hexdigest()
    pinned = json.load(open(os.path.join(ROOT, 'data', 'rw_snapshots.json'), encoding='utf-8'))['primary']['sha256']
    if h != pinned:
        raise SystemExit('raw file hash differs from pinned hash; refusing to run')
    r = L.prep(L.load_rw(a.rw)); N = len(r)
    cj = L.group_size(r, ['jn', 'rday'])
    J20 = cj >= 20; J10 = cj >= 10
    P = {'N': N, 'raw_sha256': h, 'seed': SEED, 'B': B}
    # F1: by retraction year, shares at thresholds 10 and 20, largest journal-day, count of journal-days >= 10 / >= 20
    rows = []
    for y in sorted(r.ry.unique()):
        m = (r.ry == y).values
        if y < 2010: continue
        g = pd.Series(cj[m]).max()
        jd10 = int(r[m & J10].groupby(['jn', 'rday']).ngroups); jd20 = int(r[m & J20].groupby(['jn', 'rday']).ngroups)
        rows.append({'year': int(y), 'all': int(m.sum()), 'share_ge20': float(J20[m].mean()), 'share_ge10': float(J10[m].mean()),
                     'largest_journal_day': int(g), 'journal_days_ge10': jd10, 'journal_days_ge20': jd20})
    P['by_year'] = rows
    # share of notices in journal-days of 2 to 19 (clusters not removed by the journal-day >= 20 rule)
    P['share_in_days_2_19'] = float(((cj >= 2) & (cj < 20)).mean())
    P['share_in_days_ge10_lt20'] = float(((cj >= 10) & (cj < 20)).mean())
    # F5: notices dated before 2000
    pre = (r.ry < 2000).values
    P['pre2000'] = {'n': int(pre.sum()), 'earliest': str(r.rd.min().date()), 'batch_notices': int((pre & J20).sum()),
                    'primary_share_excluding_pre2000': float(J20[~pre].mean()), 'n_excluding': int((~pre).sum()),
                    'latest_before_2000': str(r.rd[pre].max().date())}
    # F8: publisher-level cluster bootstrap of the primary share (flags fixed from the full file), two publisher keys
    rng = np.random.default_rng(SEED)
    P['publisher_bootstrap'] = {}
    for key in ('pc', 'pn'):
        codes, uniq = pd.factorize(r[key]); G = len(uniq)
        num = np.bincount(codes, weights=J20.astype(float), minlength=G); den = np.bincount(codes, minlength=G).astype(float)
        nc = ~r.conf.values
        num_nc = np.bincount(codes, weights=(J20 & nc).astype(float), minlength=G); den_nc = np.bincount(codes, weights=nc.astype(float), minlength=G)
        v, vn = [], []
        for w in L.boot_weights(G, B, rng):
            v.append((w @ num) / (w @ den)); vn.append((w @ num_nc) / (w @ den_nc))
        P['publisher_bootstrap'][key] = {'n_publishers': int(G), 'all': L.pct(v), 'non_conference': L.pct(vn)}
    json.dump(P, open(os.path.join(a.out, 'posthoc_26dec.json'), 'w', encoding='utf-8'), indent=1)
    print(json.dumps({k: P[k] for k in ('pre2000', 'publisher_bootstrap', 'share_in_days_2_19')}, indent=1))
    print([x for x in rows if x['year'] in (2018, 2019, 2020, 2023)])


if __name__ == '__main__':
    main()
