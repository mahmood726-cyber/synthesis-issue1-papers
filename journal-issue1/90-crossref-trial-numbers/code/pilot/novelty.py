import sys, io, json, time, urllib.request, urllib.parse
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
UA = {'User-Agent': 'kill-test/1.0 (research; mailto:none@example.org)'}
def get(url, tries=5):
    d = 2
    for i in range(tries):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40))
        except urllib.error.HTTPError as e:
            if e.code in (429, 503):
                time.sleep(d); d *= 2; continue
            return {'error': e.code}
        except Exception as e:
            time.sleep(d); d *= 2
    return {'error': 'fail'}
Q = [
 'Crossref clinical trial number metadata',
 'Crossref clinical-trial-number deposit publishers',
 'trial registration number metadata publishers deposit',
 'trial registry number Crossref linkage articles',
 'clinicaltrials.gov secondary source identifier completeness PubMed',
 'registry identifier metadata completeness journal articles',
 'trial registration number machine-readable metadata',
 'linking clinical trial registrations to publications metadata',
 'NCT number structured metadata publisher',
 'DataBank accession number PubMed completeness trial registry',
 'trial registration number reporting abstract journals',
 'ClinicalTrials.gov NCT number PubMed indexing missing',
 'trial identifiers persistent identifiers registry publications',
 'clinical trial registration number Crossref',
 'secondary source ID PubMed registry linking accuracy',
 'registry to publication linkage trial results publications',
]
for q in Q:
    for fld in ['[tiab]']:
        term = q
        u = 'https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&retmax=8&term=' + urllib.parse.quote(term)
        r = get(u); time.sleep(1.2)
        if 'error' in r: print('PM', q, r); continue
        ids = r['esearchresult']['idlist']; print('PM', repr(q), 'count', r['esearchresult']['count'], ids)
        if ids:
            s = get('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id=' + ','.join(ids)); time.sleep(1.2)
            for i in ids:
                x = s.get('result', {}).get(i)
                if x: print('    ', i, x['pubdate'][:4], x['title'][:120])
print('=== Europe PMC')
for q in ['"Crossref" AND "clinical trial number"', '"clinical-trial-number" Crossref', '"trial registration number" AND Crossref AND metadata AND publishers',
          '"trial registry" AND "Crossref" AND (deposit OR deposited) AND metadata', '"secondary source" AND "ClinicalTrials.gov" AND PubMed AND completeness',
          '"NCT" AND "Crossref" AND "registry" AND "linking"', 'trial registration number metadata publishers machine-readable']:
    u = 'https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&pageSize=8&query=' + urllib.parse.quote(q)
    r = get(u); time.sleep(0.5)
    print('EPMC', repr(q), r.get('hitCount', r))
    for x in r.get('resultList', {}).get('result', [])[:8]:
        print('    ', x.get('pmid') or x.get('id'), x.get('pubYear'), (x.get('title') or '')[:120])
print('=== OpenAlex')
for q in ['Crossref clinical trial number metadata', 'trial registration number metadata publishers', 'clinical trial registry publication linkage metadata']:
    u = 'https://api.openalex.org/works?per-page=8&select=id,title,publication_year,doi&search=' + urllib.parse.quote(q)
    r = get(u); time.sleep(1)
    print('OA', repr(q), r.get('meta', {}).get('count', r.get('error')) if isinstance(r, dict) else r)
    for x in r.get('results', [])[:8]:
        print('    ', x.get('doi'), x.get('publication_year'), (x.get('title') or '')[:120])
