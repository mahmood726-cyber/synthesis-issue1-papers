"""Step 0 supplement (study 90): OSF preprints API (title/description contains), Semantic Scholar retry, OpenAlex retry. Writes results/novelty_step0b.json."""
import sys, os, json, time, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import http_json
out = []
def log(src, q, res):
    out.append({'source': src, 'query': q, 'result': res}); print(src, repr(q), '->', str(res)[:400])
for q in ['clinical trial number', 'trial registration number', 'registry number', 'trial registry', 'Crossref']:
    for fld in ('title', 'description'):
        try:
            r = http_json('https://api.osf.io/v2/preprints/?page%5Bsize%5D=10&filter%5B' + fld + '%5D%5Bicontains%5D=' + urllib.parse.quote(q + (' Crossref' if q != 'Crossref' else ' metadata')), tries=2, pause=2)
            log('OSF-' + fld, q, {'total': r['links']['meta']['total'], 'titles': [x['attributes']['title'][:100] for x in r['data']]})
        except Exception as e:
            log('OSF-' + fld, q, 'ERROR ' + str(e)[:120])
for q in ['Crossref clinical trial number deposit', 'trial registry numbers publisher metadata Crossref PubMed']:
    time.sleep(10)
    try:
        r = http_json('https://api.semanticscholar.org/graph/v1/paper/search?limit=10&fields=title,year,externalIds&query=' + urllib.parse.quote(q), tries=2, pause=5)
        log('SemanticScholar', q, {'total': r.get('total'), 'items': [f"{x.get('year')} {x.get('title','')[:100]}" for x in r.get('data', [])]})
    except Exception as e:
        log('SemanticScholar', q, 'ERROR ' + str(e)[:120])
try:
    r = http_json('https://api.openalex.org/works?per-page=5&select=id,title,publication_year&search=' + urllib.parse.quote('crossref clinical trial number deposit'), tries=1)
    log('OpenAlex', 'crossref clinical trial number deposit', r.get('meta'))
except Exception as e:
    log('OpenAlex', 'crossref clinical trial number deposit', 'ERROR (daily budget exhausted for this network; no key created) ' + str(e)[:100])
json.dump(out, open(sys.argv[1], 'w', encoding='utf8'), indent=1)
