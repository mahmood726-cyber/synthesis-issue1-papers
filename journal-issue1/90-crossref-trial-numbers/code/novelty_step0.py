"""Step 0 novelty search for study 90. Writes results/novelty_step0.json and prints a log.
Sources: Europe PMC (title/abstract AND full text, incl. preprints), PubMed E-utilities, Semantic Scholar graph API,
OSF preprints API, Crossref bibliographic search, OpenAlex (attempted; reports budget error if refused).
Polite delays between calls. No keys, no e-mail address sent. usage: python novelty_step0.py <outjson>"""
import sys, io, json, time, urllib.request, urllib.parse
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
UA = {'User-Agent': 'meta-research-novelty-search/1.0'}
def get(url, tries=5, delay=1.5):
    d = 3
    for i in range(tries):
        try:
            time.sleep(delay)
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60))
        except urllib.error.HTTPError as e:
            body = ''
            try: body = e.read().decode('utf8', 'replace')[:200]
            except Exception: pass
            if e.code in (429, 500, 502, 503, 504) and 'daily_budget' not in body:
                time.sleep(d); d = min(d * 2, 60); continue
            return {'_error': e.code, '_body': body}
        except Exception as ex:
            time.sleep(d); d = min(d * 2, 60)
    return {'_error': 'fail'}
Q = [
 'Crossref clinical trial number metadata publishers deposit',
 'clinical-trial-number Crossref field coverage',
 'trial registration number machine-readable metadata publishers',
 'registry identifier metadata completeness journal articles clinical trials',
 'linking trial registrations to publications DOI metadata publisher',
 'ClinicalTrials.gov PubMed secondary source identifier DataBank completeness',
]
EPMC_Q = [
 '("clinical-trial-number" OR "clinical trial number") AND Crossref AND (deposit OR deposited OR metadata)',
 '"trial registration number" AND Crossref AND (metadata OR deposited) AND publishers',
 'Crossref AND "clinical trial" AND (registry OR registration) AND (metadata completeness OR coverage)',
 '"DataBank" AND ClinicalTrials.gov AND PubMed AND (linkage OR link) AND publishers',
 '"secondary source" AND ClinicalTrials.gov AND PubMed AND (publisher OR journals) AND (missing OR incomplete)',
 '("NCT number" OR "registry number") AND (structured OR machine-readable) AND (metadata OR Crossref OR DataCite)',
]
EPMC_FT = [
 '"clinical-trial-number" AND Crossref',
 '"has-clinical-trial-number"',
 '("Crossref" AND "clinical trial number" AND "deposit")',
]
out = {'queries': []}
def rec(src, q, n, items):
    out['queries'].append({'source': src, 'query': q, 'count': n, 'items': items})
    print(f'[{src}] {q!r} -> {n}'); [print('    ', i) for i in items]
for q in EPMC_Q:
    r = get('https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&pageSize=25&resultType=lite&query=' + urllib.parse.quote(q))
    if '_error' in r: rec('EuropePMC-abs', q, 'ERROR %s' % r['_error'], []); continue
    rec('EuropePMC-abs', q, r.get('hitCount'), [f"{x.get('id')} {x.get('pubYear')} {x.get('title','')[:110]}" for x in r.get('resultList', {}).get('result', [])[:25]])
for q in EPMC_FT:   # full-text search (open-access full text)
    r = get('https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&pageSize=25&resultType=lite&query=' + urllib.parse.quote('(' + q + ') AND (OPEN_ACCESS:y)'))
    if '_error' in r: rec('EuropePMC-fulltext', q, 'ERROR %s' % r['_error'], []); continue
    rec('EuropePMC-fulltext', q, r.get('hitCount'), [f"{x.get('id')} {x.get('pubYear')} {x.get('title','')[:110]}" for x in r.get('resultList', {}).get('result', [])[:25]])
for q in Q:
    r = get('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&retmax=15&term=' + urllib.parse.quote(q), delay=1.0)
    if '_error' in r: rec('PubMed', q, 'ERROR %s' % r['_error'], []); continue
    ids = r['esearchresult']['idlist']; items = []
    if ids:
        s = get('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id=' + ','.join(ids), delay=1.0)
        items = [f"{k} {s['result'][k].get('pubdate','')[:4]} {s['result'][k].get('title','')[:110]}" for k in ids if k in s.get('result', {})]
    rec('PubMed', q, r['esearchresult']['count'], items)
for q in Q:
    r = get('https://api.semanticscholar.org/graph/v1/paper/search?limit=10&fields=title,year,externalIds&query=' + urllib.parse.quote(q), tries=2, delay=3.0)
    if '_error' in r: rec('SemanticScholar', q, 'ERROR %s' % r['_error'], []); continue
    rec('SemanticScholar', q, r.get('total'), [f"{(x.get('externalIds') or {}).get('DOI') or (x.get('externalIds') or {}).get('PubMed')} {x.get('year')} {x.get('title','')[:110]}" for x in r.get('data', [])])
for q in Q[:4]:
    r = get('https://api.osf.io/v2/search/?q=' + urllib.parse.quote(q) + '&page[size]=10', delay=2.0)
    if '_error' in r: rec('OSF', q, 'ERROR %s' % r['_error'], []); continue
    rec('OSF', q, (r.get('links', {}).get('meta') or {}).get('total'), [f"{x.get('id')} {str(x.get('attributes',{}).get('date_created',''))[:4]} {x.get('attributes',{}).get('title') or x.get('attributes',{}).get('name','')}"[:130] for x in r.get('data', [])])
for q in Q:
    r = get('https://api.crossref.org/works?rows=8&select=DOI,title,issued,type&query.bibliographic=' + urllib.parse.quote(q), delay=1.0)
    if '_error' in r: rec('Crossref', q, 'ERROR %s' % r['_error'], []); continue
    rec('Crossref', q, r['message'].get('total-results'), [f"{x['DOI']} {(x.get('issued',{}).get('date-parts') or [[None]])[0][0]} {(x.get('title') or [''])[0][:110]}" for x in r['message']['items']])
r = get('https://api.openalex.org/works?per-page=5&select=id,doi,title,publication_year&search=' + urllib.parse.quote('crossref clinical trial number deposit publishers'), delay=2.0)
rec('OpenAlex', 'crossref clinical trial number deposit publishers', 'ERROR %s %s' % (r['_error'], r.get('_body', '')[:120]) if '_error' in r else r.get('meta', {}).get('count'),
    [] if '_error' in r else [f"{x.get('doi')} {x.get('publication_year')} {x.get('title','')[:110]}" for x in r.get('results', [])])
json.dump(out, open(sys.argv[1], 'w', encoding='utf8'), indent=1)
