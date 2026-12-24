import pathlib as _pl
_ROOT=str(_pl.Path(__file__).resolve().parents[2]).replace("\\","/")
import json,csv,collections
P=_ROOT+'/'
A=[json.loads(l) for l in open(P+'data/measures_main.jsonl',encoding='utf-8')]
B=list(csv.DictReader(open('second_diag2.csv',encoding='utf-8')))
lg=json.load(open('second_diag2.json.log')); T=lg['T']; M=lg['M']; lab=json.load(open('lab.json'))
kb=lambda r:(r['nct'],r['title'],r['cl'],r['ca'],r['un'])
inB=set(kb(r) for r in B)
cnt=collections.Counter(); ex={}
for r in A:
    k=(r['nct'],r['title'],r['class'],r['category'],r['units'])
    if k in inB: continue
    if r['nct'] in T: why='trial:'+T[r['nct']]
    else:
        mk='|'.join(k[1:])+'||'+k[0]; why='meas:'+lab.get(M.get(mk,''),M.get(mk,'NOTLOGGED'))
    cnt[(r['alloc'],why)]+=1; ex.setdefault(why,[]).append((r['nct'],r['title']))
for k,v in sorted(cnt.items(),key=lambda x:-x[1]): print(v,k)
print({k:v[:2] for k,v in ex.items() if k.startswith('meas')})
json.dump(ex,open('exA.json','w'))
