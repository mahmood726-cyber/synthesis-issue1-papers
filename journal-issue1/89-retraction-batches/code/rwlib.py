"""Study 89 library: Retraction Watch loading, batch flags, nulls. Pure functions, tested in tests/test_study89.py."""
import re
import numpy as np
import pandas as pd

MIN_DATE_FORMAT = '%m/%d/%Y %H:%M'


def load_rw(path):
    d = pd.read_csv(path, encoding='utf-8', low_memory=False)
    d = d.loc[:, ~d.columns.str.startswith('Unnamed')]
    return d


def norm(s):
    return re.sub(r'\s+', ' ', str(s).strip().lower())


def clean_journal(s):
    """Sensitivity key: drop parenthetical text and anything after ' - ' (name variants)."""
    s = norm(s)
    s = re.sub(r'\([^)]*\)', ' ', s)
    s = s.split(' - ')[0]
    return re.sub(r'\s+', ' ', s).strip()


def clean_publisher(s):
    """Sensitivity key: first piece before ' - ', ' (' or ':' (e.g. 'springer - nature publishing group' -> 'springer')."""
    s = norm(s)
    s = re.split(r' - | \(|:', s)[0]
    return s.strip()


def prep(d):
    """Return the analysis table: RetractionNature == 'Retraction' only."""
    for c in ('RetractionNature', 'Journal', 'Publisher', 'RetractionDate', 'OriginalPaperDate', 'ArticleType', 'OriginalPaperPubMedID'):
        if c not in d.columns:
            raise KeyError('missing column ' + c + '; have ' + ', '.join(d.columns))
    r = d[d['RetractionNature'] == 'Retraction'].copy()
    if len(r) == 0:
        raise ValueError('no Retraction rows')
    r['rd'] = pd.to_datetime(r['RetractionDate'], errors='coerce', format=MIN_DATE_FORMAT)
    r['od'] = pd.to_datetime(r['OriginalPaperDate'], errors='coerce', format=MIN_DATE_FORMAT)
    if r['rd'].isna().any():
        raise ValueError('unparseable retraction dates: %d' % int(r['rd'].isna().sum()))
    r['rday'] = r['rd'].dt.normalize()
    r['ry'] = r['rd'].dt.year
    r['oy'] = r['od'].dt.year
    r['lat'] = (r['rd'] - r['od']).dt.days / 365.25
    r['jn'] = r['Journal'].fillna('').map(norm)
    r['pn'] = r['Publisher'].fillna('').map(norm)
    r['jc'] = r['Journal'].fillna('').map(clean_journal)
    r['pc'] = r['Publisher'].fillna('').map(clean_publisher)
    r['conf'] = r['ArticleType'].fillna('').str.contains('Conference')
    r['meta'] = r['ArticleType'].fillna('').str.contains('Meta-Analysis')
    r['pm'] = r['OriginalPaperPubMedID'].fillna(0) > 0
    r['day1'] = r['rd'].dt.day == 1
    return r.reset_index(drop=True)


def group_size(r, keys):
    return r.groupby(keys)['rday'].transform('size').values


def window_count(r, half=3):
    """Number of same-journal notices within +-half days (inclusive), including the notice itself."""
    t = r['rday'].values.astype('datetime64[D]').astype(np.int64)
    cnt = np.zeros(len(r), dtype=int)
    for _, idx in r.groupby('jn').indices.items():
        tt = np.sort(t[idx])
        order = np.argsort(t[idx], kind='stable')
        lo = np.searchsorted(tt, tt - half, 'left'); hi = np.searchsorted(tt, tt + half, 'right')
        c = np.empty(len(idx), dtype=int); c[order] = hi - lo
        cnt[idx] = c
    return cnt


def definitions(r):
    """Dict name -> (counts array, key description). Flag = counts >= threshold."""
    D = {}
    cj = group_size(r, ['jn', 'rday']); cp = group_size(r, ['pn', 'rday'])
    cw = window_count(r)
    D['journal-day'] = cj; D['publisher-day'] = cp; D['journal+-3d'] = cw
    D['journal-day(clean names)'] = group_size(r, ['jc', 'rday'])
    D['publisher-day(clean names)'] = group_size(r, ['pc', 'rday'])
    return D


def share_excluding_day1(r, thr):
    """Batch defined inside the subset of notices whose retraction date is not day 1 of a month."""
    s = r[~r['day1']]
    c = group_size(s, ['jn', 'rday'])
    return float((c >= thr).mean()), int(len(s))


def inject(r, n_extra, rng, trials):
    """Add n_extra synthetic notices to a random singleton journal-day; return fraction flagged (>=20) by the real size function."""
    cj = group_size(r, ['jn', 'rday'])
    singles = np.flatnonzero(cj == 1)
    hits = 0
    base = r[['jn', 'rday']]
    for _ in range(trials):
        i = int(rng.choice(singles))
        extra = pd.DataFrame({'jn': [r['jn'].iat[i]] * n_extra, 'rday': [r['rday'].iat[i]] * n_extra})
        aug = pd.concat([base.iloc[[i]], extra], ignore_index=True)
        hits += int(group_size(aug, ['jn', 'rday']).max() >= 20)
    return hits / trials


def null_dates(r, rng, mode, cap):
    """Redraw each notice's date within its own retraction year. mode 'uniform': any day of the year;
    mode 'weekday': any day of the year with the same weekday. Days after cap (last date in the file) are not allowed."""
    ry = r['ry'].values; wd = r['rday'].dt.dayofweek.values
    out = np.empty(len(r), dtype='datetime64[D]')
    cap = np.datetime64(cap, 'D')
    for y in np.unique(ry):
        sel = np.flatnonzero(ry == y)
        y0 = np.datetime64(f'{y}-01-01', 'D'); y1 = min(np.datetime64(f'{y}-12-31', 'D'), cap)
        days = np.arange(y0, y1 + 1)
        if mode == 'uniform':
            out[sel] = days[rng.integers(0, len(days), len(sel))]
        else:
            dw = ((days.astype('datetime64[D]').astype(np.int64) + 3) % 7)  # 1970-01-01 is a Thursday (dayofweek 3)
            for w in np.unique(wd[sel]):
                s2 = sel[wd[sel] == w]; cand = days[dw == w]
                out[s2] = cand[rng.integers(0, len(cand), len(s2))] if len(cand) else days[rng.integers(0, len(days), len(s2))]
    return out


def null_share(r, rng, mode, thr, reps, cap):
    res = []
    for _ in range(reps):
        nd = null_dates(r, rng, mode, cap)
        tmp = pd.DataFrame({'jn': r['jn'].values, 'd': nd})
        c = tmp.groupby(['jn', 'd'])['jn'].transform('size').values
        res.append(float((c >= thr).mean()))
    return float(np.mean(res)), float(np.min(res)), float(np.max(res))


def boot_weights(n_groups, reps, rng):
    """Cluster bootstrap weights: reps x n_groups multinomial counts (rows sum to n_groups)."""
    for _ in range(reps):
        yield np.bincount(rng.integers(0, n_groups, n_groups), minlength=n_groups)


def pct(a, lo=2.5, hi=97.5):
    a = np.asarray(a, dtype=float); a = a[np.isfinite(a)]
    return [float(np.percentile(a, lo)), float(np.percentile(a, 50)), float(np.percentile(a, hi))] if len(a) else [None, None, None]
