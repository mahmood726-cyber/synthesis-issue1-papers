"""Frozen controls (study 90). usage: python controls.py <datadir> <year>
(a) reverse direction: server-side random sample of Crossref journal-articles of <year> WITH a deposited trial number (4 x sample=100, de-duplicated);
    for each, is the DOI in PubMed and does the PubMed record carry a ClinicalTrials.gov [si] link?
(b) concordance: 300 random deposited + 300 random non-deposited records of the <year> census (seed SEED); efetch XML; compare the
    Crossref NCT-pattern set with the PubMed ClinicalTrials.gov DataBank set; NCT mentions in the abstract text of the non-deposited stratum.
Writes <datadir>/reverse_<year>.json and <datadir>/concord_<year>.json."""
import sys, io, json, os, re, random, time, urllib.parse, xml.etree.ElementTree as ET
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import http_json, http_bytes, SEED, NCT_RE
D = sys.argv[1]; year = int(sys.argv[2])


def reverse():
    items = []
    for _ in range(4):
        r = http_json(f'https://api.crossref.org/works?sample=100&select=DOI,clinical-trial-number,publisher,member&filter=has-clinical-trial-number:true,type:journal-article,from-pub-date:{year}-01-01,until-pub-date:{year}-12-31', pause=1.0)
        assert r.get('status') == 'ok'
        items += r['message']['items']
    items = list({i['DOI'].lower(): i for i in items}.values())
    assert len(items) > 0
    res = []
    for it in items:
        d = it['DOI'].lower()
        a = http_json('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&term=' + urllib.parse.quote(f'"{d}"[aid]'), pause=0.4)
        ids = a['esearchresult']['idlist']; si = None
        if ids:
            b = http_json('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/esearch.fcgi?db=pubmed&retmode=json&term=' + urllib.parse.quote(f'{ids[0]}[uid] AND "clinicaltrials.gov"[si]'), pause=0.4)
            si = int(b['esearchresult']['count'])
        res.append({'doi': d, 'member': it.get('member'), 'pub': it.get('publisher'), 'pm': ids, 'si': si,
                    'ctn': [{'registry': x.get('registry'), 'nct': bool(NCT_RE.match((x.get('clinical-trial-number') or '').strip().lower()))} for x in it['clinical-trial-number']]})
    json.dump(res, open(f'{D}/reverse_{year}.json', 'w'))
    print('reverse', len(res))


def concordance():
    pm = json.load(open(f'{D}/pm_{year}.json', encoding='utf8')); cr = json.load(open(f'{D}/cr_{year}.json', encoding='utf8'))
    dep = sorted(p for p, v in pm.items() if v['doi'] and cr.get(v['doi']) and cr[v['doi']]['ctn'])
    non = sorted(p for p, v in pm.items() if v['doi'] and cr.get(v['doi']) and not cr[v['doi']]['ctn'])
    rng = random.Random(SEED)
    S = rng.sample(dep, 300) + rng.sample(non, 300)
    res = {}
    for i in range(0, len(S), 100):
        root = ET.fromstring(http_bytes('https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id=' + ','.join(S[i:i + 100]), pause=0.6))
        for a in root.findall('.//PubmedArticle'):
            pid = a.findtext('.//PMID')
            dbs = [(db.findtext('DataBankName'), [x.text for x in db.findall('.//AccessionNumber')]) for db in a.findall('.//DataBank')]
            abst = ' '.join((t.text or '') for t in a.findall('.//AbstractText'))
            res[pid] = {'stratum': 'deposited' if pid in set(S[:300]) else 'not_deposited',
                        'nct_pm': sorted({x.upper() for n, l in dbs if n == 'ClinicalTrials.gov' for x in l if x}),
                        'nct_cr': sorted({x['clinical-trial-number'].strip().upper() for x in cr[pm[pid]['doi']]['ctn'] if NCT_RE.match((x.get('clinical-trial-number') or '').strip().lower())}),
                        'nct_in_abstract': sorted(set(re.findall(r'NCT\d{8}', abst.upper())))}
    assert len(res) > 0
    json.dump(res, open(f'{D}/concord_{year}.json', 'w'))
    print('concordance', len(res))


if __name__ == '__main__':
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace', line_buffering=True)
    reverse(); concordance()
