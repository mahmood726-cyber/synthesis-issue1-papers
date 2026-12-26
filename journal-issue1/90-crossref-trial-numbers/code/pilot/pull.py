"""Pull PubMed [si] clinicaltrials.gov records and join to Crossref by DOI. Args: year outdir"""
import sys, io, json, time, os, urllib.request, urllib.parse, calendar
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
UA = {'User-Agent': 'kill-test-research/1.0'}
def get(url, tries=7):
    d = 2
    for i in range(tries):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60))
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504):
                time.sleep(d); d = min(d*2, 60); continue
            raise
        except Exception:
            time.sleep(d); d = min(d*2, 60)
    raise RuntimeError('fail '+url[:120])
year = int(sys.argv[1]); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
pm_f = f'{out}/pm_{year}.json'
if os.path.exists(pm_f):
    recs = json.load(open(pm_f, encoding='utf8'))
else:
    ids = []
    for m in range(1, 13):
        last = calendar.monthrange(year, m)[1]
        term = f'"clinicaltrials.gov"[si] AND {year}/{m:02d}/01:{year}/{m:02d}/{last}[dp]'
        r = get('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&retmax=9999&term=' + urllib.parse.quote(term)); time.sleep(0.4)
        c = int(r['esearchresult']['count']); l = r['esearchresult']['idlist']
        assert c == len(l) and c < 9999, (m, c, len(l))
        print(year, m, c, flush=True); ids += l
    ids = sorted(set(ids)); recs = {}
    for i in range(0, len(ids), 200):
        s = get('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id=' + ','.join(ids[i:i+200])); time.sleep(0.4)
        for k in ids[i:i+200]:
            x = s['result'].get(k)
            if not x: continue
            doi = next((a['value'] for a in x.get('articleids', []) if a['idtype'] == 'doi'), None)
            recs[k] = {'doi': doi.lower() if doi else None, 'pt': x.get('pubtype'), 'journal': x.get('source'), 'pd': x.get('pubdate'), 'title': x.get('title','')[:100]}
    json.dump(recs, open(pm_f, 'w', encoding='utf8'))
print(year, 'pubmed records', len(recs), 'with doi', sum(1 for v in recs.values() if v['doi']), flush=True)
cr_f = f'{out}/cr_{year}.json'
cr = json.load(open(cr_f, encoding='utf8')) if os.path.exists(cr_f) else {}
alld = sorted({v['doi'] for v in recs.values() if v['doi']})
if len(sys.argv) > 3:
    import random; random.Random(20261225).shuffle(alld); alld = sorted(alld[:int(sys.argv[3])])
dois = sorted(set(alld) - set(cr))
B = 40
for i in range(0, len(dois), B):
    chunk = dois[i:i+B]
    flt = ','.join('doi:' + d for d in chunk)
    u = 'https://api.crossref.org/works?rows=%d&select=DOI,clinical-trial-number,publisher,member,type&filter=%s' % (B, urllib.parse.quote(flt, safe=':,'))
    r = get(u)
    for it in r['message']['items']:
        cr[it['DOI'].lower()] = {'ctn': it.get('clinical-trial-number', []), 'pub': it.get('publisher'), 'member': it.get('member'), 'type': it.get('type')}
    for d in chunk: cr.setdefault(d, None)   # None = not found in Crossref
    if (i//B) % 25 == 0:
        print('crossref', i, len(dois), flush=True); json.dump(cr, open(cr_f, 'w', encoding='utf8'))
    time.sleep(0.15)
json.dump(cr, open(cr_f, 'w', encoding='utf8'))
print(year, 'done', len(cr))
