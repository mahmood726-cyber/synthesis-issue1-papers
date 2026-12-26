"""Positive control / reverse direction: random Crossref journal-articles WITH a deposited ctn (2022) -> is the DOI in PubMed, and does PubMed carry the CT.gov [si] link?"""
import sys, io, json, time, urllib.request, urllib.parse, collections, math
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
UA = {'User-Agent': 'kill-test-research/1.0'}
def get(url):
    d=3
    for i in range(7):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60))
        except urllib.error.HTTPError as e:
            if e.code in (429,503,502): time.sleep(d); d=min(d*2,60); continue
            return {'error':e.code}
        except Exception: time.sleep(d); d=min(d*2,60)
    return {'error':'fail'}
N = 400
items=[]
for _ in range(4):
  r = get('https://api.crossref.org/works?sample=100&select=DOI,clinical-trial-number,publisher,member&filter=has-clinical-trial-number:true,type:journal-article,from-pub-date:2022-01-01,until-pub-date:2022-12-31')
  items += r['message']['items']
items = list({i['DOI'].lower(): i for i in items}.values()); print('crossref sample', len(items))
res = []
for it in items:
    d = it['DOI'].lower()
    a = get('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&term=' + urllib.parse.quote(f'"{d}"[aid]')); time.sleep(0.4)
    ids = a.get('esearchresult', {}).get('idlist', []) if 'error' not in a else None
    si = None
    if ids:
        b = get('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&term=' + urllib.parse.quote(f'{ids[0]}[uid] AND "clinicaltrials.gov"[si]')); time.sleep(0.4)
        si = int(b['esearchresult']['count']) if 'error' not in b else None
    res.append({'doi': d, 'member': it.get('member'), 'pub': it.get('publisher'), 'pm': ids, 'si': si, 'ctn': [x.get('registry') for x in it['clinical-trial-number']]})
json.dump(res, open('../reverse_2022.json', 'w'))
inpm = [x for x in res if x['pm']]; er = [x for x in res if x['pm'] is None]
print('lookups errored', len(er), '; in PubMed', len(inpm), 'of', len(res))
ok = [x for x in inpm if x['si'] is not None]
k = sum(x['si'] for x in ok); n = len(ok); p = k/n; z=1.96
d=1+z*z/n; c=p+z*z/(2*n); a=z*math.sqrt(p*(1-p)/n+z*z/(4*n*n))
print(f'PubMed [si] CT.gov link among Crossref-deposited and in PubMed: {k}/{n} = {p:.3f} (Wilson {(c-a)/d:.3f}-{(c+a)/d:.3f})')
reg = collections.Counter(r for x in res for r in set(x['ctn'])); print('registries in sample', reg.most_common(8))
mem = collections.Counter(x['pub'] for x in res); print('publishers', mem.most_common(8))
