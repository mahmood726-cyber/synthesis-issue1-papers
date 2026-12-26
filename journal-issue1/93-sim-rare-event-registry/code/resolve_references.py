"""Resolve every reference programmatically (PubMed esummary; Crossref API) and write references_resolved.json.
Usage: python -I code/resolve_references.py references_resolved.json. Fails closed on a title or first-author mismatch."""
import json, sys, time, urllib.parse, urllib.request
PM = [  # key, PMID, word expected in title, first author surname expected
    ('bradburn2007', '16596572', 'Much ado about nothing', 'Bradburn'),
    ('ren2019', '30887438', 'Double-Zero-Event', 'Ren'),
    ('schulz2024', '39136358', 'sparse data meta-analyses', 'Schulz'),
    ('tsujimoto2024', '38750630', 'continuity correction', 'Tsujimoto'),
    ('jansen2023', '36216590', 'data-generating models', 'Jansen'),
    ('brockhaus2016', '27546483', 'Peto odds ratio', 'Brockhaus'),
    ('hodkinson2021', '34139915', 'rare events', 'Hodkinson'),
    ('zhou2020', '32987158', 'rare events', 'Zhou'),
    ('morris2019', '30652356', 'simulation studies', 'Morris'),
    ('tasneem2012', '22438982', 'AACT', 'Tasneem'),
    ('inthout2014', '24548571', 'Hartung-Knapp-Sidik-Jonkman', 'IntHout'),
]
CR = [('viechtbauer2010', '10.18637/jss.v036.i03', 'metafor')]


def get(url):
    for t in range(3):
        try:
            return json.load(urllib.request.urlopen(urllib.request.Request(url, headers={'User-Agent': 'study-93-reference-check'}), timeout=30))
        except Exception:
            time.sleep(2)
    raise SystemExit('unreachable: ' + url)


refs = []
for key, pmid, word, author in PM:
    time.sleep(0.5)
    d = get('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esummary.fcgi?db=pubmed&retmode=json&id=' + pmid)['result'][pmid]
    title = d['title'].rstrip('.')
    names = [a['name'] for a in d['authors'] if a.get('authtype') == 'Author']
    if word.lower() not in title.lower() or not names[0].startswith(author):
        raise SystemExit('reference %s does not match: %s | %s' % (key, names[:1], title))
    first = ', '.join(names[:6]) + (', et al' if len(names) > 6 else '')
    doi = next((a['value'] for a in d['articleids'] if a['idtype'] == 'doi'), None)
    where = '%s. %s;%s%s%s.' % (d['source'], d['pubdate'][:4], d.get('volume', ''), '(%s)' % d['issue'] if d.get('issue') else '', ':' + d['pages'] if d.get('pages') else '')
    refs.append(dict(key=key, pmid=pmid, doi=doi, year=d['pubdate'][:4], title=title, text='%s. %s. %s PMID: %s%s' % (first, title, where, pmid, '. doi:' + doi if doi else '')))
for key, doi, word in CR:
    time.sleep(0.5)
    m = get('https://api.crossref.org/works/' + urllib.parse.quote(doi, safe='/'))['message']
    import re
    title = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', '', (m.get('title') or [''])[0])).strip()
    if word.lower() not in title.lower():
        raise SystemExit('crossref mismatch ' + key + ' ' + title)
    au = m.get('author') or []
    first = au[0].get('family', '') + ' ' + ''.join(w[0] for w in au[0].get('given', '').split()) if au else ''
    yr = (m.get('issued', {}).get('date-parts') or [[None]])[0][0]
    refs.append(dict(key=key, pmid=None, doi=doi, year=str(yr), title=title, text='%s. %s. %s. %s;%s(%s). doi:%s' % (first, title, (m.get('container-title') or [''])[0], yr, m.get('volume', ''), m.get('issue', ''), doi)))
json.dump(refs, open(sys.argv[1], 'w', encoding='utf-8'), indent=1, ensure_ascii=False)
print(len(refs), 'resolved')
