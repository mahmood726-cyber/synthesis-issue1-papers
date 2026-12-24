import pathlib as _pl
_ROOT=str(_pl.Path(__file__).resolve().parents[2]).replace("\\","/")
import os
TABLES=os.environ.get('AACT_TABLES_DIR','')  # folder with designs.txt studies.txt sponsors.txt
import json,csv,sys
sys.path.insert(0,_ROOT+'/code')
import analyse as A, common as C
P=_ROOT+'/'
d=json.load(open(P+'pilot/design.json')); margin={'body':d['body_margin'],'tail':d['tail_margin_per_measure']}
rows=A.compute([r for r in map(json.loads,open(P+'data/measures_main.jsonl',encoding='utf-8')) if A.stratum_of(r)])
T=json.load(open('second_diag2.json.log'))['T']
B=list(csv.DictReader(open('second_diag2.csv',encoding='utf-8')))
setB=set((r['nct'],r['title'],r['cl'],r['ca'],r['un']) for r in B)
def run(rs):
    out={}
    for s in ('main','pos','neg'):
        x=[r for r in rs if s in A.stratum_of(r)]
        t=A.tail_rate(x); b=A.body_ratio(x)
        out[s]={'measures':len(x),'trials':len({r['nct'] for r in x}),'gross_O':t['O'],'gross_E':t['E'],'excess_per_1000':t['delta']*1000,
                'excess_lo_per_1000':t['lo']*1000,'excess_hi_per_1000':t['hi']*1000,'tail_verdict':C.verdict_rate(t),
                'body_O':b['O'],'body_E':b['E'],'body_ratio':b['ratio'],'body_lo':b['lo'],'body_hi':b['hi'],'body_verdict':C.verdict(b,margin['body'])}
    return out
res={'frozen_first_program_all_rows':run(rows),
 'first_program_minus_trials_failing_second_program_group_title_rule':run([r for r in rows if T.get(r['nct'])!='sexage']),
 'measures_in_both_programs':run([r for r in rows if (r['nct'],r['title'],r['class'],r['category'],r['units']) in setB])}
json.dump(res,open('sens_title.json','w'),indent=1)
for k,v in res.items():
    print(k)
    for s,x in v.items(): print('  ',s,{a:(round(b,4) if isinstance(b,float) else b) for a,b in x.items()})
