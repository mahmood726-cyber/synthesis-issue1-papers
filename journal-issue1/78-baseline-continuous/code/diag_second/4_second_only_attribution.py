import pathlib as _pl
_ROOT=str(_pl.Path(__file__).resolve().parents[2]).replace("\\","/")
import os
TABLES=os.environ.get('AACT_TABLES_DIR','')  # folder with designs.txt studies.txt sponsors.txt
import json,csv,collections,sys
import build_diag as b
st=b.build('raw','a_rebuild.jsonl',TABLES,'main')
print(st['measures_written'])
B=list(csv.DictReader(open('second_diag2.csv',encoding='utf-8')))
A=set((json.loads(l)['nct'],json.loads(l)['title'],json.loads(l)['class'],json.loads(l)['category'],json.loads(l)['units']) for l in open('a_rebuild.jsonl',encoding='utf-8'))
cnt=collections.Counter();ex={}
for r in B:
    k=(r['nct'],r['title'],r['cl'],r['ca'],r['un'])
    if k in A: continue
    if r['nct'] not in b.SEL: why='trial not in A candidate set'
    else: why='A:'+b.LOG.get(k,'NOTLOGGED(no mean/sd row pair)')
    cnt[(r['stratum'],why)]+=1; ex.setdefault(why,[]).append((r['nct'],r['title']))
for k,v in sorted(cnt.items(),key=lambda x:-x[1]): print(v,k)
print({k:v[:2] for k,v in ex.items()})
json.dump(ex,open('exB.json','w'))
