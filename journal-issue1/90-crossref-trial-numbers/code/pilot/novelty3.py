import sys, io, json, time, urllib.request, urllib.parse
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
UA = {'User-Agent': 'kill-test-research/1.0'}
def get(url):
    d=3
    for i in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=60))
        except urllib.error.HTTPError as e:
            if e.code in (429,503,502): time.sleep(d); d*=2; continue
            return {'error':e.code}
        except Exception: time.sleep(d); d*=2
    return {'error':'fail'}
print('=== Europe PMC (incl. preprints)')
for q in ['"clinical trial number" AND Crossref AND publishers AND deposit',
          'Crossref AND ("clinical-trial-number" OR "clinical trial numbers") AND metadata',
          '"trial registration" AND Crossref AND "metadata coverage"',
          'Crossref AND "registry" AND "trial" AND "metadata" AND "publisher" AND "deposited" AND "ClinicalTrials.gov"',
          '"trial registry numbers" AND metadata AND publishers',
          '"trial registration numbers" AND (PubMed OR Crossref) AND metadata AND journals AND missing',
          '"NCT" AND "Crossref" AND "DOI" AND "linking" AND "trial registrations" AND "publications"',
          'Crossref AND "Participation Reports"',
          '"Crossref" AND "clinical trial" AND "registry" AND "persistent identifier" AND "DataCite"']:
    r = get('https://www.ebi.ac.uk/europepmc/webservices/rest/search?format=json&pageSize=6&query='+urllib.parse.quote(q)); time.sleep(0.6)
    print('EPMC',repr(q),r.get('hitCount',r))
    for x in r.get('resultList',{}).get('result',[])[:6]:
        print('    ',x.get('pmid') or x.get('id'),x.get('pubYear'),(x.get('source')),(x.get('title') or '')[:115])
print('=== Crossref bibliographic search (literature)')
for q in ['Crossref clinical trial number metadata deposit publishers','clinical trial registration numbers metadata publishers Crossref coverage','linking clinical trial registries to publications DOI metadata']:
    r = get('https://api.crossref.org/works?rows=8&select=DOI,title,issued,container-title&query.bibliographic='+urllib.parse.quote(q)); time.sleep(1)
    print('CR',repr(q))
    for x in r.get('message',{}).get('items',[]):
        print('    ',x['DOI'],(x.get('issued',{}).get('date-parts') or [[None]])[0][0],(x.get('title') or [''])[0][:110])
