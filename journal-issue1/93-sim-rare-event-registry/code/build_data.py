"""Build trial-level two-arm tables from the local AACT snapshot (read straight from the zip). Open data only.
Outputs results/trials_*.csv (one row per trial: nct_id, arm sizes, events) and results/sufficiency.json."""
import zipfile,io,json,sys,pandas as pd,numpy as np
ZIP=sys.argv[1]
z=zipfile.ZipFile(ZIP)
def rd(name,cols=None):
    f=[i.filename for i in z.infolist() if i.filename.endswith('/'+name+'.txt') or i.filename==name+'.txt'][0]
    with z.open(f) as fh: return pd.read_csv(fh,sep='|',usecols=cols,dtype=str,quotechar='"',on_bad_lines='skip',low_memory=False)
ret=rd('reported_event_totals'); 
print('reported_event_totals rows',len(ret),'cols',list(ret.columns)); print(ret.event_type.value_counts().to_dict())
for c in ['subjects_affected','subjects_at_risk']: ret[c]=pd.to_numeric(ret[c],errors='coerce')
des=rd('designs',['nct_id','allocation','intervention_model','masking'])
st=rd('studies',['nct_id','study_type','start_date','results_first_posted_date','phase'])
dg=rd('design_groups',['nct_id','group_type'])
print('designs',len(des),des.allocation.value_counts(dropna=False).to_dict())
S={}
rows={}
def table(ev,label):
    s=ret[(ret.event_type==ev)].dropna(subset=['subjects_affected','subjects_at_risk'])
    s=s[s.subjects_at_risk>0]
    anom=((s.subjects_affected>s.subjects_at_risk)|(s.subjects_affected<0)).sum()
    s=s[(s.subjects_affected<=s.subjects_at_risk)&(s.subjects_affected>=0)]
    n=s.groupby('nct_id').size(); two=s[s.nct_id.isin(n[n==2].index)].sort_values(['nct_id','ctgov_group_code'])
    g=two.groupby('nct_id')
    t=pd.DataFrame({'x0':g.subjects_affected.first(),'n0':g.subjects_at_risk.first(),'x1':g.subjects_affected.last(),'n1':g.subjects_at_risk.last()}).astype(int)
    return t,int(anom),int(len(n)),int((n==2).sum())
dgc=dg.groupby('nct_id').group_type.agg(lambda v:sorted(v)).to_dict()
def arms2(nct):
    v=dgc.get(nct); return v is not None and len(v)==2
def comparator2(nct):
    v=dgc.get(nct); 
    return v is not None and len(v)==2 and 'EXPERIMENTAL' in v and any(x in v for x in ('PLACEBO_COMPARATOR','NO_INTERVENTION','ACTIVE_COMPARATOR','SHAM_COMPARATOR'))
for ev in ['serious','deaths']:
    t,anom,ntr,ntwo=table(ev,ev)
    t=t.join(des.set_index('nct_id'),how='left').join(st.set_index('nct_id'),how='left')
    t['randomised']=t.allocation.eq('RANDOMIZED'); t['parallel']=t.intervention_model.eq('PARALLEL'); t['interv']=t.study_type.eq('INTERVENTIONAL')
    t['dg2']=[arms2(i) for i in t.index]; t['cmp2']=[comparator2(i) for i in t.index]
    t.to_csv(f'results/trials_{ev}.csv')
    S[ev]={'rows_with_atrisk_gt0_anomalous_removed':anom,'trials_with_any_group':ntr,'trials_exactly_two_groups':ntwo}
    specs={'A_all_two_group':t.index==t.index,
           'B_randomised_parallel_interv':(t.randomised&t.parallel&t.interv).values,
           'C_B_and_two_design_groups':(t.randomised&t.parallel&t.interv&t.dg2).values,
           'D_C_with_experimental_vs_comparator':(t.randomised&t.parallel&t.interv&t.cmp2).values,
           'E_D_min_arm_ge10':((t.randomised&t.parallel&t.interv&t.cmp2)&(t[['n0','n1']].min(axis=1)>=10)).values}
    for k,m in specs.items():
        u=t[m]; a=u.x0+u.x1; dz=(a==0).mean(); sz=((u.x0==0)^(u.x1==0)).mean()
        r=np.r_[(u.x0/u.n0).values,(u.x1/u.n1).values]; n=np.r_[u.n0.values,u.n1.values]
        imb=(u[['n0','n1']].max(axis=1)/u[['n0','n1']].min(axis=1))
        S[ev][k]={'trials':int(len(u)),'double_zero':round(float(dz),4),'single_zero':round(float(sz),4),
          'risk_q':{q:round(float(np.quantile(r,q)),4) for q in (.5,.75,.9,.95)},'size_q':{q:float(np.quantile(n,q)) for q in (.1,.25,.5,.75,.9)},
          'imbalance_ratio_q':{q:round(float(imb.quantile(q)),2) for q in (.5,.75,.9)},
          'trials_with_ge1_event':int((a>0).sum()),'trials_total_events_ge5':int((a>=5).sum())}
        print(ev,k,S[ev][k])
json.dump(S,open('results/sufficiency.json','w'),indent=1)
