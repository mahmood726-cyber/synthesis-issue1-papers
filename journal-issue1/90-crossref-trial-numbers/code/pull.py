"""Frozen data pull (study 90). usage: python pull.py <year> <outdir> [--window dp|edat] [--sample N]
PubMed: "clinicaltrials.gov"[si] records by month ([dp] default, [edat] for the sensitivity window), esummary for DOI/pubtype/journal.
Crossref: works filter=doi:... select clinical-trial-number, publisher, member, type. DOIs that cannot be put in a comma-separated filter
(contain ',') are queried one by one via /works/<doi>. DOIs absent from the response are stored as null (not found in Crossref).
--sample N: random N of the DOIs (seed = SEED + year), the rest are not looked up (time-course years). Census when omitted.
Writes <outdir>/pm_<year>[_edat].json, cr_<year>.json (cache shared by both windows) and a manifest with pull time and SHA-256."""
import sys, io, json, os, time, calendar, random, datetime, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import http_json, sha256_file, SEED


def pull_pubmed(year, window):
    ids = []
    for m in range(1, 13):
        last = calendar.monthrange(year, m)[1]
        term = f'"clinicaltrials.gov"[si] AND {year}/{m:02d}/01:{year}/{m:02d}/{last}[{window}]'
        r = http_json('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&retmax=9999&term=' + urllib.parse.quote(term), pause=0.4)
        c = int(r['esearchresult']['count']); l = r['esearchresult']['idlist']
        assert c > 0, ('zero records for month', year, m)           # fail closed
        assert c == len(l) and c < 9999, ('esearch truncated', m, c, len(l))
        print(year, window, m, c)
        ids += l
    ids = sorted(set(ids)); recs = {}
    for i in range(0, len(ids), 200):
        s = http_json('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id=' + ','.join(ids[i:i + 200]), pause=0.4)
        for k in ids[i:i + 200]:
            x = s['result'].get(k)
            if not x:
                continue
            doi = next((a['value'] for a in x.get('articleids', []) if a['idtype'] == 'doi'), None)
            recs[k] = {'doi': doi.lower().strip() if doi else None, 'pt': x.get('pubtype'), 'journal': x.get('source'),
                       'issn': x.get('issn') or x.get('essn'), 'pd': x.get('pubdate'), 'epd': x.get('epubdate')}
    assert len(recs) == len(ids), ('esummary missing records', len(ids), len(recs))
    return recs


def crossref_item(it):
    return {'ctn': it.get('clinical-trial-number', []), 'pub': it.get('publisher'), 'member': it.get('member'), 'type': it.get('type')}


def pull_crossref(dois, cr, cr_f):
    todo = sorted(set(dois) - set(cr))
    plain = [d for d in todo if ',' not in d]; odd = [d for d in todo if ',' in d]
    B = 40
    sel = 'DOI,clinical-trial-number,publisher,member,type'
    for i in range(0, len(plain), B):
        chunk = plain[i:i + B]
        flt = ','.join('doi:' + d for d in chunk)
        r = http_json('https://api.crossref.org/works?rows=%d&select=%s&filter=%s' % (B, sel, urllib.parse.quote(flt, safe=':,')), pause=0.15)
        assert r.get('status') == 'ok' and 'message' in r, ('bad crossref payload', r.get('status'))
        got = {}
        for it in r['message']['items']:
            got[it['DOI'].lower()] = crossref_item(it)
        for d in chunk:
            cr[d] = got.get(d)         # None = not found
        if (i // B) % 25 == 0:
            print('crossref', i, len(plain)); json.dump(cr, open(cr_f, 'w', encoding='utf8'))
    for d in odd:
        try:
            r = http_json('https://api.crossref.org/works/' + urllib.parse.quote(d, safe='') + '?select=' + sel, pause=0.15)
            cr[d] = crossref_item(r['message'])
        except RuntimeError:
            cr[d] = None
        except Exception:
            cr[d] = None
    json.dump(cr, open(cr_f, 'w', encoding='utf8'))


if __name__ == '__main__':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace', line_buffering=True)
    a = sys.argv[1:]
    year = int(a[0]); out = a[1]; os.makedirs(out, exist_ok=True)
    window = a[a.index('--window') + 1] if '--window' in a else 'dp'
    sample = int(a[a.index('--sample') + 1]) if '--sample' in a else None
    assert window in ('dp', 'edat')
    sfx = '' if window == 'dp' else '_edat'
    pm_f = f'{out}/pm_{year}{sfx}.json'
    if os.path.exists(pm_f):
        recs = json.load(open(pm_f, encoding='utf8'))
    else:
        recs = pull_pubmed(year, window); json.dump(recs, open(pm_f, 'w', encoding='utf8'))
    print(year, window, 'pubmed records', len(recs), 'with DOI', sum(1 for v in recs.values() if v['doi']))
    dois = sorted({v['doi'] for v in recs.values() if v['doi']})
    if sample:
        random.Random(SEED + year).shuffle(dois); dois = sorted(dois[:sample])
    cr_f = f'{out}/cr_{year}.json'
    cr = json.load(open(cr_f, encoding='utf8')) if os.path.exists(cr_f) else {}
    pull_crossref(dois, cr, cr_f)
    man = {'year': year, 'window': window, 'sample': sample, 'pulled_utc_end': datetime.datetime.now(datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ'),
           'n_pubmed': len(recs), 'n_doi': len(dois), 'n_crossref_cache': len(cr),
           'sha256': {os.path.basename(p): sha256_file(p) for p in (pm_f, cr_f)}}
    json.dump(man, open(f'{out}/manifest_{year}{sfx}.json', 'w', indent=1))
    print('done', man)
