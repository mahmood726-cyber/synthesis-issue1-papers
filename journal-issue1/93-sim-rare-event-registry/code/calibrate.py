"""Calibrate a trial-level control-risk distribution to registry two-arm data by marginal ML.
Model M1: p ~ logit-normal(mu,sigma), both arms share p (null of no effect; exchangeable arms).
Model M2: as M1 plus structural-zero probability pi0 (trial reported no events by non-collection).
Then posterior-predictive check on double-zero share, single-zero share, share total>=5, total events median among >=1.
Output results/calibration.json"""
import numpy as np,pandas as pd,json
from scipy.optimize import minimize
from scipy.special import expit,gammaln,logsumexp
rng=np.random.default_rng(20261226)
GH_x,GH_w=np.polynomial.hermite_e.hermegauss(60); GH_lw=np.log(GH_w/np.sqrt(2*np.pi))
def lbin(x,n,lp,l1p): return gammaln(n+1)-gammaln(x+1)-gammaln(n-x+1)+x*lp+(n-x)*l1p
def trial_ll(d,mu,sg):
    z=mu+sg*GH_x; p=np.clip(expit(z),1e-300,1-1e-16); lp=np.log(p)[None,:]; l1p=np.log1p(-p)[None,:]
    ll=lbin(d.x0.values[:,None],d.n0.values[:,None],lp,l1p)+lbin(d.x1.values[:,None],d.n1.values[:,None],lp,l1p)
    return logsumexp(ll+GH_lw[None,:],axis=1)
def fit(d,zero=False):
    def nll(th):
        mu,ls=th[0],th[1]; sg=np.exp(ls); l=trial_ll(d,mu,sg)
        if zero:
            pi=expit(th[2]); dz=(d.x0.values+d.x1.values==0)
            l=np.where(dz,np.logaddexp(np.log(pi),np.log1p(-pi)+l),np.log1p(-pi)+l)
        return -l.sum()
    th0=[-4,0.3]+([-1.0] if zero else [])
    r=min((minimize(nll,np.array(th0)+off,method='Nelder-Mead',options={'maxiter':2000,'xatol':1e-4,'fatol':1e-4}) for off in (0,np.r_[1,.3,0][:len(th0)])),key=lambda r:r.fun)
    out={'mu':float(r.x[0]),'sigma':float(np.exp(r.x[1])),'nll':float(r.fun)}
    if zero: out['pi0']=float(expit(r.x[2]))
    return out
def ppc(d,par,reps=1):
    N=len(d); n0=d.n0.values; n1=d.n1.values
    p=expit(par['mu']+par['sigma']*rng.normal(size=(reps,N)))
    x0=rng.binomial(n0,p); x1=rng.binomial(n1,p)
    if 'pi0' in par:
        sz=rng.random((reps,N))<par['pi0']; x0=np.where(sz,0,x0); x1=np.where(sz,0,x1)
    tot=x0+x1
    return {'double_zero':float((tot==0).mean()),'single_zero':float(((x0==0)^(x1==0)).mean()),'tot_ge5':float((tot>=5).mean()),
            'median_tot_given_ge1':float(np.median(tot[tot>0]))}
def obs(d):
    tot=d.x0+d.x1
    return {'double_zero':float((tot==0).mean()),'single_zero':float(((d.x0==0)^(d.x1==0)).mean()),'tot_ge5':float((tot>=5).mean()),'median_tot_given_ge1':float(np.median(tot[tot>0]))}
res={}
for ev in ['serious','deaths']:
    t=pd.read_csv(f'results/trials_{ev}.csv',index_col=0)
    B=t[t.randomised&t.parallel&t.interv]; D=t[t.randomised&t.parallel&t.interv&t.cmp2]; E=D[D[['n0','n1']].min(axis=1)>=10]
    for sp,d in [('B',B),('D',D),('E',E)]:
        d=d.reset_index(drop=True)
        for m in ['M1','M2']:
            f=fit(d,zero=(m=='M2')); f['ppc']=ppc(d,f,reps=1); f['obs']=obs(d); f['n_trials']=len(d)
            res[f'{ev}_{sp}_{m}']=f; print(ev,sp,m,{k:(round(v,3) if isinstance(v,float) else v) for k,v in f.items() if k in('mu','sigma','pi0','n_trials')},'\n  obs',{k:round(v,3) for k,v in f['obs'].items()},'\n  ppc',{k:round(v,3) for k,v in f['ppc'].items()},flush=True)
json.dump(res,open('results/calibration.json','w'),indent=1)
