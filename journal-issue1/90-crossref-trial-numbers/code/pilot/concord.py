import sys, io, json, random, time, urllib.request, re, xml.etree.ElementTree as ET
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
D=sys.argv[1]   # data directory (local path removed before sharing)
pm=json.load(open(f'{D}/pm_2022.json',encoding='utf8')); cr=json.load(open(f'{D}/cr_2022.json',encoding='utf8'))
dep=[p for p,v in pm.items() if v['doi'] and cr.get(v['doi']) and cr[v['doi']]['ctn']]
non=[p for p,v in pm.items() if v['doi'] and cr.get(v['doi']) and not cr[v['doi']]['ctn']]
rng=random.Random(20261225); S=rng.sample(dep,300)+rng.sample(non,300)
def fetch(ids):
    u='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&retmode=xml&id='+','.join(ids)
    for i in range(6):
        try: return ET.fromstring(urllib.request.urlopen(urllib.request.Request(u,headers={'User-Agent':'kill-test-research/1.0'}),timeout=90).read())
        except Exception: time.sleep(3*(i+1))
    raise RuntimeError('fetch')
res={}
for i in range(0,len(S),100):
    root=fetch(S[i:i+100]); time.sleep(0.6)
    for a in root.findall('.//PubmedArticle'):
        pid=a.findtext('.//PMID'); dbs=[(db.findtext('DataBankName'),[x.text for x in db.findall('.//AccessionNumber')]) for db in a.findall('.//DataBank')]
        abst=' '.join((t.text or '') for t in a.findall('.//AbstractText'))
        res[pid]={'nct_pm':sorted({x.upper() for n,l in dbs if n=='ClinicalTrials.gov' for x in l}),'nct_in_abstract':sorted(set(re.findall(r'NCT\d{8}',abst.upper())))}
json.dump(res,open('../concord_2022.json','w'))
def cset(p):
    return {x['clinical-trial-number'].upper() for x in cr[pm[p]['doi']]['ctn'] if x.get('clinical-trial-number')}
A=[p for p in S[:300] if p in res]; B=[p for p in S[300:] if p in res]
print('deposited stratum n',len(A))
eq=sum(1 for p in A if cset(p)==set(res[p]['nct_pm'])); sub=sum(1 for p in A if cset(p)<=set(res[p]['nct_pm'])); inter=sum(1 for p in A if cset(p)&set(res[p]['nct_pm']))
print(' crossref set == pubmed NCT set',eq,'; crossref subset of pubmed',sub,'; any overlap',inter)
print(' pubmed has CT.gov databank entry',sum(1 for p in A if res[p]['nct_pm']))
print('not-deposited stratum n',len(B))
print(' pubmed has CT.gov databank entry',sum(1 for p in B if res[p]['nct_pm']),'; NCT in abstract text',sum(1 for p in B if res[p]['nct_in_abstract']),'; abstract NCT subset of databank',sum(1 for p in B if res[p]['nct_in_abstract'] and set(res[p]['nct_in_abstract'])<=set(res[p]['nct_pm'])))
