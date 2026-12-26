import sys, io, json, time, urllib.request, urllib.parse
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
UA = {'User-Agent': 'kill-test-research/1.0'}
def get(url):
    d=3
    for i in range(6):
        try: return json.load(urllib.request.urlopen(urllib.request.Request(url, headers=UA), timeout=40))
        except urllib.error.HTTPError as e:
            if e.code in (429,503): time.sleep(d); d*=2; continue
            return {'error':e.code}
        except Exception: time.sleep(d); d*=2
    return {'error':'fail'}
Q = ['Crossref[tiab] AND trial[tiab] AND registration[tiab]',
 'Crossref[tiab] AND "registry number"[tiab]',
 'Crossref[tiab] AND ClinicalTrials.gov[tiab]',
 'Crossref[tiab] AND "trial registration"[tiab]',
 '"Crossref" AND "clinical trial" AND metadata[tiab] AND publishers[tiab]',
 '"trial registration number" AND metadata[ti]',
 '"registry identifiers" AND publishers AND metadata',
 '"secondary source ID" AND PubMed',
 '"databank" AND "ClinicalTrials.gov" AND PubMed AND "accession number" AND journals',
 'NCT[tiab] AND abstract[tiab] AND "trial registration number" AND journals AND reported[tiab] AND proportion',
 '"trial registration" AND "publisher" AND metadata AND "machine-readable"',
 'ICMJE AND "trial registration number" AND abstract AND compliance AND journals',
 'open citations AND "clinical trials" AND registry AND links',
 'Crossref[tiab] AND metadata[tiab] AND completeness[tiab]',
 'Crossref[tiab] AND "funder"[tiab] AND metadata[tiab] AND coverage[tiab]',
 'Crossref[tiab] AND ("clinical trial number" OR "trial number")']
for q in Q:
    r = get('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&retmax=10&term='+urllib.parse.quote(q)); time.sleep(1.5)
    if 'error' in r: print('Q',q,r); continue
    ids=r['esearchresult']['idlist']; print('Q',repr(q),'count',r['esearchresult']['count'])
    if ids:
        s=get('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id='+','.join(ids)); time.sleep(1.5)
        for i in ids:
            x=s.get('result',{}).get(i)
            if x: print('   ',i,x['pubdate'][:4],x['title'][:125])
