import pathlib as _pl
_ROOT=str(_pl.Path(__file__).resolve().parents[2]).replace("\\","/")
import os
TABLES=os.environ.get('AACT_TABLES_DIR','')  # folder with designs.txt studies.txt sponsors.txt
import json,csv,collections,sys
sys.path.insert(0,_ROOT+'/code')
import analyse as A, common as C
P=_ROOT+'/'
Arows=[json.loads(l) for l in open(P+'data/measures_main.jsonl',encoding='utf-8')]
Arows=[r for r in Arows if A.stratum_of(r)]
Ac=A.compute(Arows)
B=list(csv.DictReader(open('second_diag2.csv',encoding='utf-8')))
lg=json.load(open('second_diag2.json.log')); T=lg['T']; M=lg['M']; lab=json.load(open('lab.json'))
kb=lambda r:(r['nct'],r['title'],r['cl'],r['ca'],r['un'])
ka=lambda r:(r['nct'],r['title'],r['class'],r['category'],r['units'])
setB=set(kb(r) for r in B); setA=set(ka(r) for r in Ac)
out={'A_only':{}, 'B_only':{}}
lblmap={"stats['strat_dropped'] += 1":'stratification wording (B windows/text differ)',"stats['total_consistency_dropped'] += 1":'total-row mean tolerance',"stats['dup_dropped'] += 1":'duplicate rule'}
def add(side,stratum,why,p,gross):
    d=out[side].setdefault(stratum+'|'+why,{'measures':0,'gross_p<1e-4':0}); d['measures']+=1; d['gross_p<1e-4']+=int(p<1e-4)
for r in Ac:
    k=ka(r)
    if k in setB: continue
    st='main' if r['alloc']=='RANDOMIZED' else 'pos'
    if r['nct'] in T: why={'sexage':'group-title rule (B: age/years/stage/<,> words)','clx':'cluster/crossover regex'}.get(T[r['nct']],T[r['nct']])
    else:
        mk='|'.join(k[1:])+'||'+k[0]; l=lab.get(M.get(mk,''),'?'); why=lblmap.get(l,l)
    add('A_only',st,why,r['stats']['p'],0)
# B-only
Aex=json.load(open('exB.json'))
reasonB={}
for w,l in Aex.items():
    for n,t in l: reasonB[(n,t)]=w
for r in B:
    if kb(r) in setA: continue
    m1,m2,s1,s2,n1,n2=[float(r[x]) for x in ('m1','m2','s1','s2','n1','n2')]
    t,df,p,se=C.pooled_t(m1,m2,s1,s2,n1,n2)
    add('B_only',r['stratum'],reasonB.get((r['nct'],r['title']),'?'),float(p),0)
for side in out:
    print(side)
    for k,v in sorted(out[side].items()): print('  ',k,v)
    print('  total',sum(v['measures'] for v in out[side].values()),sum(v['gross_p<1e-4'] for v in out[side].values()))
json.dump(out,open('impact.json','w'),indent=1)
