"""Shared helpers for study 90 (frozen). No local paths. Standard library only."""
import json, math, re, time, urllib.request, urllib.error, urllib.parse, hashlib

UA = {'User-Agent': 'crossref-trial-number-study/1.0 (open-metadata research; no contact details embedded)'}
CTGOV_REGISTRY_DOI = '10.18810/clinical-trials-gov'
NCT_RE = re.compile(r'^nct\d{8}$')
EXCLUDED_PUBTYPES = {'Review', 'Meta-Analysis', 'Systematic Review', 'Published Erratum', 'Comment', 'Editorial', 'Letter'}
BIG_N = 100          # publishers shown individually
SEED = 20261226


def http_json(url, tries=7, pause=0.0):
    """GET json with exponential backoff on 429/5xx and on non-JSON (HTML error) payloads. Raises after `tries`."""
    d = 2
    last = None
    for _ in range(tries):
        try:
            if pause:
                time.sleep(pause)
            raw = urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=90).read()
            return json.loads(raw)          # an HTML error page raises ValueError here -> retried
        except urllib.error.HTTPError as e:
            last = e
            if e.code in (429, 500, 502, 503, 504):
                time.sleep(d); d = min(d * 2, 60); continue
            raise
        except Exception as e:                # network error, truncated body, HTML payload
            last = e
            time.sleep(d); d = min(d * 2, 60)
    raise RuntimeError('request failed after %d tries: %s (%s)' % (tries, url[:140], last))


def http_bytes(url, tries=6, pause=0.0):
    d = 3
    for _ in range(tries):
        try:
            if pause:
                time.sleep(pause)
            return urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=120).read()
        except Exception:
            time.sleep(d); d = min(d * 2, 60)
    raise RuntimeError('request failed: ' + url[:140])


def wilson(k, n, z=1.959964):
    if n <= 0:
        return (float('nan'), float('nan'))
    p = k / n
    d = 1 + z * z / n
    c = p + z * z / (2 * n)
    a = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n))
    return ((c - a) / d, (c + a) / d)


def dep_any(c):
    """Any clinical-trial-number entry on the Crossref record (primary definition)."""
    return bool(c and c.get('ctn'))


def dep_nct(c):
    return bool(c and any(NCT_RE.match((x.get('clinical-trial-number') or '').strip().lower()) for x in c['ctn']))


def dep_ctgov_registry(c):
    return bool(c and any((x.get('registry') or '') == CTGOV_REGISTRY_DOI for x in c['ctn']))


def sha256_file(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''):
            h.update(b)
    return h.hexdigest()


def join_records(pm, cr):
    """pm: {pmid: {doi,pt,journal,...}}, cr: {doi: dict|None}. Returns list of (pmid, rec, crossref-or-None) for records with a DOI that was looked up."""
    rows = []
    for pmid, v in pm.items():
        d = v.get('doi')
        if d and d in cr:
            rows.append((pmid, v, cr[d]))
    return rows
