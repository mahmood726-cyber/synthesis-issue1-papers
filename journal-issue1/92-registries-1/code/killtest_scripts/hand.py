import sys,io; sys.path.insert(0,".")
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding="utf-8",errors="replace")
from evalm import *
import duckdb
cols=SPECS["title+sponsor+year"]
res,m,ph,nh,thr=run("gold3","title+sponsor+year",0)
print(res)
# final model on all gold
gold_cts=set(F.loc[F.gold3,"ct"])
tr=F[F.ct.isin(gold_cts)]
m=LogisticRegression(C=10,max_iter=3000).fit(tr[cols].fillna(0),tr["gold3"])
F["s"]=m.decision_function(F[cols].fillna(0))
unl=F[~F.ct.isin(gold_cts)]
best=unl.sort_values("s",ascending=False).groupby("ct").head(1)
print("unlinked CTIS trials",best.ct.nunique(),"above thr",(best.s>=thr).sum(),"thr",thr)
for t in (thr,thr+2,thr+4): print(" s>=",round(t,2),(best.s>=t).sum())
best.to_parquet("unlinked_best2.parquet")
pickle.dump(thr,open("thr.pkl","wb"))
cand=best[best.s>=thr].sample(50,random_state=20261227)
con=duckdb.connect("aact/ctg.duckdb",read_only=True)
G=pd.read_parquet("ctg.parquet").set_index("nct_id"); Cc=C.set_index("ct")
idi=con.execute("select nct_id,id_type,id_value from idi").df()
g=idi.groupby("nct_id")
cited_eu=set(a for a,_ in set())
n=0
for r in cand.itertuples():
    n+=1
    ids=g.get_group(r.nct) if r.nct in g.groups else pd.DataFrame(columns=["id_type","id_value"])
    org=[v for t,v in zip(ids.id_type,ids.id_value) if t=="ORG_STUDY_ID"]
    eu=[v for v in ids.id_value if re.match(r"^20\d\d-\d{6}-\d\d",str(v))]
    c=Cc.loc[r.ct]
    print(f"#{n} {r.ct} <-> {r.nct} s={r.s:.2f} tcos={r.t_all:.2f} sp={r.sponsor:.2f} dy={r.dyear}")
    print("  CTIS:",c.titles_full[:230],"|",c.sponsor_raw,"| short:",c.title_short,"| start",c.start_year,"| N",c.enrol,"|",c.phase)
    print("  CTG :",(G.loc[r.nct,"brief_title"] or "")[:150],"//",(G.loc[r.nct,"official_title"] or "")[:200],"|",G.loc[r.nct,"lead"],"| start",G.loc[r.nct,"start_date"],"| N",G.loc[r.nct,"enrollment"])
    print("  CTG ids: org=",org[:3],"eu=",eu[:3])
