import sys; sys.path.insert(0,".")
import json,re,unicodedata,numpy as np,pandas as pd,duckdb,pickle
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.preprocessing import normalize
TOPK=50
def norm(s):
    if not s: return ""
    s=unicodedata.normalize("NFKD",s); s="".join(ch for ch in s if not unicodedata.combining(ch))
    s=s.lower(); s=re.sub(r"[^a-z0-9]+"," ",s); return s.strip()
SPW=r"\b(inc|incorporated|ltd|limited|llc|gmbh|ag|sa|s a|sas|spa|s p a|bv|b v|nv|n v|co|corp|corporation|company|plc|kg|kgaa|ab|as|aps|oy|pty|the|of|de|di|und|and|for|et|e v|ev|srl|s r l|sl|s l|lp)\b"
def spn(s): return re.sub(SPW," ",norm(s)).strip()
# CTIS
L={r["ctNumber"]:r for r in json.load(open("ctis_list.json",encoding="utf-8"))}
R={}
for fn in ("ctis_ret.jsonl","ctis_ret_b.jsonl","ctis_ret_c.jsonl","ctis_ret_d.jsonl"):
  for l in open(fn,encoding="utf-8"):
    try: r=json.loads(l)
    except Exception: continue
    R[r["ct"]]=r
cts=[c for c in L if c in R]
print("ctis with retrieve",len(cts),"of",len(L))
rows=[]
for c in cts:
    l=L[c]; r=R[c]
    titles=[r.get("full"),r.get("pub"),r.get("short"),l.get("ctTitle")]
    seen=[];[seen.append(t) for t in titles if t and t not in seen]
    sec=r.get("addreg") or {}
    nct=((sec.get("nctNumber") or {}).get("number")) if isinstance(sec,dict) else None
    st=r.get("start") or ""
    try: sy=int(st[:4])
    except: sy=None
    if sy is None:
        try: sy=int((r.get("decision") or "")[:4])
        except: sy=None
    rows.append(dict(ct=c,titles_full=" ".join(seen),title_main=norm(r.get("full") or r.get("pub") or l.get("ctTitle")),
        title_short=norm(r.get("short")),sponsor=spn(l.get("sponsor")),sponsor_raw=l.get("sponsor"),start_year=sy,start_src=("est_recruit" if st else "decision"),
        ctis_nct=nct,enrol=l.get("totalNumberEnrolled"),phase=l.get("trialPhase")))
C=pd.DataFrame(rows)
C["title_all"]=[norm(t) for t in C.titles_full]
# CT.gov
con=duckdb.connect("aact/ctg.duckdb",read_only=True)
G=con.execute("""select s.nct_id,s.brief_title,s.official_title,s.start_date,s.study_type,s.overall_status,s.enrollment,
 (select name from sponsors p where p.nct_id=s.nct_id and p.lead_or_collaborator='lead' limit 1) as lead
 from studies s where s.study_type='INTERVENTIONAL'""").df()
G["sy"]=pd.to_numeric(G.start_date.str[:4],errors="coerce")
G["t_all"]=[norm((a or "")+" "+(b or "")) for a,b in zip(G.brief_title,G.official_title)]
G["t_brief"]=[norm(a) for a in G.brief_title]
G["t_off"]=[norm(a) for a in G.official_title]
G["sp"]=[spn(x) for x in G.lead]
print("ctg interventional",len(G))
# gold
idi=con.execute("select nct_id,id_value,id_type from idi where id_value ~ '^20[0-9]{2}-[0-9]{6}-[0-9]{2}-[0-9]{2}$'").df()
idi["id_value"]=idi.id_value.str.strip()
gold_ctg=set((a,b) for a,b in zip(idi.nct_id,idi.id_value))
gold_ctis=set((r.ctis_nct,r.ct) for r in C.itertuples() if r.ctis_nct)
nset=set(G.nct_id)
print("AACT-cited (nct,eu) pairs",len(gold_ctg),"distinct nct",idi.nct_id.nunique(),"distinct eu",idi.id_value.nunique())
ctlist=set(C.ct)
g1=set(p for p in gold_ctg if p[1] in ctlist and p[0] in nset)
g2=set(p for p in gold_ctis if p[0] in nset)
print("pairs CTG-cited & EU in CTIS list & NCT interventional:",len(g1))
print("pairs CTIS-listed & NCT in AACT interventional:",len(g2),"union",len(g1|g2),"both",len(g1&g2))
# eu numbers cited by ctg that aren't in the public list
print("CTG-cited EU numbers not in CTIS public list:",len(set(b for a,b in gold_ctg)-ctlist))
# similarity
tv=TfidfVectorizer(ngram_range=(1,2),sublinear_tf=True,min_df=2,max_df=0.05,dtype=np.float32)
tv.fit(list(G.t_all)+list(C.title_all))
Xg=normalize(tv.transform(G.t_all)).tocsr(); Xc=normalize(tv.transform(C.title_all)).tocsr()
Xg_b=normalize(tv.transform(G.t_brief)).tocsr(); Xg_o=normalize(tv.transform(G.t_off)).tocsr()
Xc_m=normalize(tv.transform(C.title_main)).tocsr(); Xc_s=normalize(tv.transform(C.title_short)).tocsr()
sv=TfidfVectorizer(analyzer="char_wb",ngram_range=(3,4),sublinear_tf=True,dtype=np.float32)
sv.fit(list(G.sp.fillna(""))+list(C.sponsor))
Sg=normalize(sv.transform(G.sp.fillna(""))).tocsr(); Sc=normalize(sv.transform(C.sponsor)).tocsr()
nct_arr=G.nct_id.values; gsy=G.sy.values
TG=[set(t.split()) for t in G.t_all]; TC=[set(t.split()) for t in C.title_all]
def jac(a,b): return len(a&b)/len(a|b) if (a or b) else 0.0
out=[]
for i0 in range(0,len(C),100):
    i1=min(i0+100,len(C))
    M=(Xc[i0:i1]@Xg.T).toarray()
    top=np.argpartition(-M,TOPK,axis=1)[:,:TOPK]
    for k in range(i1-i0):
        i=i0+k; idx=top[k]
        sp=(Sc[i]@Sg[idx].T).toarray().ravel()
        tb=(Xc[i]@Xg_b[idx].T).toarray().ravel(); to=(Xc[i]@Xg_o[idx].T).toarray().ravel()
        jc=[jac(TC[i],TG[ix]) for ix in idx]
        tm=(Xc_m[i]@Xg[idx].T).toarray().ravel(); ts=(Xc_s[i]@Xg_b[idx].T).toarray().ravel()
        for j,ix in enumerate(idx):
            out.append((C.ct[i],nct_arr[ix],float(M[k,ix]),float(tb[j]),float(to[j]),float(tm[j]),float(ts[j]),float(sp[j]),jc[j],
                        (C.start_year[i]-gsy[ix]) if (C.start_year[i] and not np.isnan(gsy[ix])) else np.nan))
    if i0%2000==0: print(i0,flush=True)
F=pd.DataFrame(out,columns=["ct","nct","t_all","t_brief","t_off","t_main","t_short","sponsor","t_jac","dyear"])
F["gold1"]=[(a,b) in g1 for a,b in zip(F.nct,F.ct)]
F["gold2"]=[(a,b) in g2 for a,b in zip(F.nct,F.ct)]
F.to_parquet("cands.parquet"); C.to_parquet("ctis.parquet"); G.drop(columns=["t_all","t_brief","t_off"]).to_parquet("ctg.parquet")
pickle.dump((g1,g2,gold_ctg,gold_ctis),open("gold.pkl","wb"))
print("done",len(F))
