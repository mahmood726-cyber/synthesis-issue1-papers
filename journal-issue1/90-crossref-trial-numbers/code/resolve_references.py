"""Resolve every reference programmatically and write references_resolved.json. usage: python resolve_references.py <out.json>
PubMed items via esummary; Crossref items via api.crossref.org/works/<doi>; web pages by HTTP status. Fails closed on title or first-author mismatch."""
import sys, os, json, time, urllib.parse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import http_json, http_bytes
import urllib.request
PM = [  # key, PMID, word expected in title, first author expected
    ('holt2025', '39891272', 'Distribution of trial registry numbers', 'Holt'),
    ('salholz2022', '35362331', 'inadequately linked', 'Salholz'),
    ('liu2022', '34970844', 'unreported links', 'Liu'),
    ('kober2026', '43234281', 'Automated methods for linkage', 'Kober'),
    ('dejonge2026', '41871134', 'metadata completeness in Crossref', 'de Jonge'),
    ('trials2pubs2026', '42035165', 'Trials to Publications', ''),
    ('thread2014', '25248292', 'Linked publications from a single trial', ''),
    ('strobe2007', '17941714', 'Strengthening the Reporting of Observational Studies', ''),
]
CR = [('crossref2016', '10.64000/ahjmk-mre44', 'Linking clinical trials')]
WEB = [('crossmark', 'https://www.crossref.org/documentation/crossmark/linked-clinical-trials/', 'Crossref. Linked clinical trials (Crossmark documentation)'),
       ('nlmhelp', 'https://pubmed.ncbi.nlm.nih.gov/help/', 'National Library of Medicine. PubMed User Guide'),
       ('nlmxml', 'https://wayback.archive-it.org/org-350/20240220194809/https://www.nlm.nih.gov/bsd/licensee/elements_descriptions.html', 'National Library of Medicine. MEDLINE/PubMed XML element descriptions (archived copy of 20 February 2024)')]
refs = []
for key, pmid, word, author in PM:
    time.sleep(1.0)
    d = http_json('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id=' + pmid)['result'][pmid]
    title = d['title'].rstrip('.')
    names = [a['name'] for a in d['authors'] if a.get('authtype') == 'Author']
    first = ', '.join(names[:6]) + (', et al' if len(names) > 6 else '')
    doi = next((a['value'] for a in d['articleids'] if a['idtype'] == 'doi'), None)
    where = '%s. %s;%s%s%s.' % (d['source'], d['pubdate'][:4], d.get('volume', ''), '(%s)' % d['issue'] if d.get('issue') else '', ':' + d['pages'] if d.get('pages') else '')
    if (word and word.lower() not in title.lower()) or (author and not names[0].startswith(author)):
        raise SystemExit('reference %s does not match: %s | %s' % (key, first, title))
    refs.append(dict(key=key, pmid=pmid, doi=doi, year=d['pubdate'][:4], title=title, text='%s. %s. %s PMID: %s%s' % (first, title, where, pmid, '. doi:' + doi if doi else '')))
for key, doi, word in CR:
    time.sleep(1.0)
    m = http_json('https://api.crossref.org/works/' + urllib.parse.quote(doi, safe='/'))['message']
    title = (m.get('title') or [''])[0]
    if word.lower() not in title.lower():
        raise SystemExit('crossref reference mismatch ' + key + ' ' + title)
    yr = (m.get('issued', {}).get('date-parts') or [[None]])[0][0]
    refs.append(dict(key=key, pmid=None, doi=doi, year=str(yr), title=title, text='Crossref. %s. Crossref blog, %s. doi:%s' % (title, yr, doi)))
for key, url, label in WEB:
    time.sleep(1.0)
    try:
        http_bytes(url, tries=2); status = 'reachable'
    except Exception:
        raise SystemExit('web reference not reachable: ' + url)
    refs.append(dict(key=key, pmid=None, doi=None, year=None, title=label, text='%s. %s. Accessed 26 December 2026.' % (label, url)))
json.dump(refs, open(sys.argv[1], 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(len(refs), 'resolved')
