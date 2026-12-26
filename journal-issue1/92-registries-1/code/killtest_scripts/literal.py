import sys,io; sys.path.insert(0,".")
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding="utf-8",errors="replace")
from evalm import *
import json
L={r["ctNumber"]:r for r in json.load(open("ctis_list.json",encoding="utf-8"))}
C["stype"]=C.ct.map(lambda c:L[c].get("sponsorType"))
print(C.stype.value_counts().head(6))
for sp in ("title_only","title+sponsor+year"):
  rows=[]
  for seed in range(10):
    res,m,ph,nh,thr=run("gold3",sp,seed)
    cols=SPECS[sp]
    # literal rule: ph = top1 per held-out trial (gold present among candidates)
    top=ph; 
    ncorr=int(top.gold3.sum()); n=len(top)
    # literal precision at recall>=0.8: sort by s, take smallest k with correct>=0.8*n
    t=top.sort_values("s",ascending=False); cs=t.gold3.cumsum().values; k=np.where(cs>=0.8*n)[0].min()
    rows.append((ncorr/n, cs[k]/(k+1)))
  r=np.array(rows); print(sp,"literal: top1-correct rate (all held-out) mean %.3f ; precision at recall>=0.8 mean %.3f min %.3f"%(r[:,0].mean(),r[:,1].mean(),r[:,1].min()))
# stratify AUC by sponsor type for spec full, seed 0
res,m,ph,nh,thr=run("gold3","title+sponsor+year",0)
from sklearn.metrics import roc_auc_score
ph=ph.merge(C[["ct","stype"]],on="ct"); nh=nh.merge(C[["ct","stype"]],on="ct")
for st in ph.stype.dropna().unique():
    a=ph[ph.stype==st]; b=nh[nh.stype==st]
    if len(a)<30: continue
    sc=np.r_[np.where(a.gold3,a.s,-1e3),b.s]; y=np.r_[np.ones(len(a)),np.zeros(len(b))]
    pp=(a.s>=thr)&a.gold3; fp=(b.s>=thr)
    print(st,"n",len(a),"AUC %.3f recall@thr %.3f removal-FPR@thr %.3f"%(roc_auc_score(y,sc),pp.mean(),fp.mean()))
