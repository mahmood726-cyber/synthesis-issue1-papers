import sys,io; sys.path.insert(0,".")
import numpy as np,pandas as pd,pickle,json,re
from sklearn.linear_model import LogisticRegression
F=pd.read_parquet("cands2.parquet"); C=pd.read_parquet("ctis.parquet")

F["ymatch"]=(F.dyear.abs()<=1).astype(float); F["ymiss"]=F.dyear.isna().astype(float)
F["y2"]=(F.dyear.abs()<=2).astype(float)
SPECS={"title_only":["t_all"],"title_jaccard":["t_jac"],"title_multi":["t_all","t_brief","t_off","t_main","t_short"],
 "title+sponsor":["t_all","t_main","t_short","t_brief","sponsor"],
 "title+sponsor+year":["t_all","t_main","t_short","t_brief","sponsor","ymatch","ymiss"],
 "title+sponsor+year2":["t_all","t_main","t_short","t_brief","sponsor","y2","ymiss"]}
def curve(pos,neg,gc,npos,pi):
    """pos: best candidate per positive trial (with gold present); neg: best per trial with gold removed.
    returns thresholds sorted desc with recall and precision at prevalence pi"""
    sp=pos.s.values; cp=pos[gc].values.astype(float); sn=neg.s.values
    ths=np.sort(np.unique(np.concatenate([sp,sn])))[::-1]
    tp=np.array([cp[sp>=t].sum() for t in ths]); fpn=np.array([(sn>=t).sum() for t in ths])
    wrongpos=np.array([((sp>=t)&(cp==0)).sum() for t in ths])
    R=tp/npos
    # per-trial rates: TPR=tp/npos ; FPR_neg=fpn/len(sn) ; pos-wrong counted as FP too
    fpr=(fpn/len(sn)+wrongpos/npos)/1.0
    # at prevalence pi: precision = pi*TPR /(pi*TPR+(1-pi)*FPR_neg+pi*wrongrate)
    P=pi*R/np.maximum(pi*R+(1-pi)*(fpn/len(sn))+pi*(wrongpos/npos),1e-12)
    return ths,R,P
def run(goldcol,spec,seed,frac=0.3,pi=0.5,Ptarget=0.9,Rtarget=0.8):
    gold_cts=sorted(F.loc[F[goldcol],"ct"].unique())
    rng=np.random.default_rng(seed); rng.shuffle(gold_cts)
    nh=int(round(frac*len(gold_cts))); held=set(gold_cts[:nh]); train=set(gold_cts[nh:])
    cols=SPECS[spec]
    tr=F[F.ct.isin(train)]
    m=LogisticRegression(C=10,max_iter=3000).fit(tr[cols].fillna(0),tr[goldcol])
    def best(df):
        df=df.copy(); df["s"]=m.decision_function(df[cols].fillna(0))
        return df.sort_values("s",ascending=False).groupby("ct").head(1)
    ptr,ntr=best(tr),best(tr[~tr[goldcol]])
    ths,R,P=curve(ptr,ntr,goldcol,len(train),pi)
    ok=np.where(P>=Ptarget)[0]
    thr=ths[ok.max()] if len(ok) else np.inf
    th=F[F.ct.isin(held)]; ph,nh_=best(th),best(th[~th[goldcol]])
    ths2,R2,P2=curve(ph,nh_,goldcol,len(held),pi)
    idx=np.searchsorted(-ths2,-thr,side="right")-1 if np.isfinite(thr) else -1
    k=np.where(ths2>=thr)[0]; kk=k.max() if len(k) else None
    Rh=R2[kk] if kk is not None else 0.0; Ph=P2[kk] if kk is not None else np.nan
    k8=np.where(R2>=Rtarget)[0]; P_at_R80=P2[k8.min()] if len(k8) else np.nan   # best precision with recall>=0.8
    R_at_P90=R2[np.where(P2>=Ptarget)[0].max()] if (P2>=Ptarget).any() else 0.0
    from sklearn.metrics import roc_auc_score
    auc=roc_auc_score(np.r_[np.ones(len(ph)),np.zeros(len(nh_))],np.r_[ph.s.values+0*ph[goldcol].values-1e3*(1-ph[goldcol].values.astype(float)),nh_.s.values])
    return dict(n_gold=len(gold_cts),n_held=len(held),thr=float(thr),P=Ph,R=Rh,P_at_R80=P_at_R80,R_at_P90=R_at_P90,auc=auc,
                block_recall=th.groupby("ct")[goldcol].max().mean(),neg_s_med=float(nh_.s.median()),pos_s_med=float(ph.s.median())),m,ph,nh_,thr
if __name__=="__main__":
    sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding="utf-8",errors="replace")
    for pi in (0.5,0.2):
      for gc in ["gold3","gold1","gold2","g_C"]:
        for sp in SPECS:
            d=pd.DataFrame([run(gc,sp,s,pi=pi)[0] for s in range(5)])
            print("pi",pi,gc,sp,"| held",int(d.n_held.mean()),"P@trainthr mean %.3f min %.3f R mean %.3f min %.3f | P@R>=.8 mean %.3f min %.3f | R@P>=.9 mean %.3f max %.3f| AUC %.3f"%(d.P.mean(),d.P.min(),d.R.mean(),d.R.min(),d.P_at_R80.mean(),d.P_at_R80.min(),d.R_at_P90.mean(),d.R_at_P90.max(),d.auc.mean()))
