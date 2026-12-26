import sys,io,json,glob,re,pickle; sys.path.insert(0,".")
sys.stdout=io.TextIOWrapper(sys.stdout.buffer,encoding="utf-8",errors="replace")
import pandas as pd,duckdb
C=pd.read_parquet("ctis.parquet"); F=pd.read_parquet("cands.parquet")
eud={}
for f in glob.glob("ctis_ret*.jsonl"):
    for l in open(f,encoding="utf-8"):
        r=json.loads(l); e=r.get("eudract") or {}
        if e.get("eudraCtCode"): eud[r["ct"]]=e["eudraCtCode"].strip()
con=duckdb.connect("aact/ctg.duckdb",read_only=True)
nset=set(pd.read_parquet("ctg.parquet").nct_id)
idi=con.execute("select nct_id,id_value,id_type from idi").df(); idi["v"]=idi.id_value.astype(str).str.strip()
ctset=set(C.ct); ctset3={c[:-3]:c for c in ctset}
# route A: CT.gov cites EU CT number (4-part, or 3-part with leading 5 = CTIS-style)
A=set()
for n,v in zip(idi.nct_id,idi.v):
    if re.fullmatch(r"20\d\d-\d{6}-\d\d-\d\d",v) and v in ctset: A.add((n,v))
    elif re.fullmatch(r"20\d\d-5\d{5}-\d\d",v) and v in ctset3: A.add((n,ctset3[v]))
A={p for p in A if p[0] in nset}
# route B: CTIS lists NCT
B={(r.ctis_nct,r.ct) for r in C.itertuples() if r.ctis_nct and r.ctis_nct in nset}
# route C: CT.gov cites EudraCT number == CTIS eudraCtCode (transition)
inv={}
for c,e in eud.items(): inv.setdefault(e,[]).append(c)
Cr=set()
for n,v in zip(idi.nct_id,idi.v):
    if re.fullmatch(r"20\d\d-\d{6}-\d\d",v) and v in inv and n in nset:
        for c in inv[v]: Cr.add((n,c))
print("route A (CTG cites EU CT no.)",len(A),"CTIS trials",len({b for a,b in A}))
print("route B (CTIS lists NCT)",len(B),"CTIS trials",len({b for a,b in B}))
print("route C (EudraCT transition)",len(Cr),"CTIS trials",len({b for a,b in Cr}))
U=A|B|Cr
print("union pairs",len(U),"CTIS trials",len({b for a,b in U}),"of",len(C))
cu=lambda S:{b for a,b in S}
print("trials in A only/B only/C only:",len(cu(A)-cu(B)-cu(Cr)),len(cu(B)-cu(A)-cu(Cr)),len(cu(Cr)-cu(A)-cu(B)))
print("A&B",len(cu(A)&cu(B)),"A|B",len(cu(A)|cu(B)))
# direction: among trials with a link in exactly one direction
print("CTIS trials with NCT not in AACT interventional (B raw):",sum(1 for r in C.itertuples() if r.ctis_nct)-len(B))
# multi-NCT per CTIS
import collections
m=collections.Counter(b for a,b in U); print("CTIS trials with >1 NCT:",sum(1 for v in m.values() if v>1))
F["g_A"]=[(a,b) in A for a,b in zip(F.nct,F.ct)]; F["g_B"]=[(a,b) in B for a,b in zip(F.nct,F.ct)]; F["g_C"]=[(a,b) in Cr for a,b in zip(F.nct,F.ct)]
F["gold3"]=F.g_A|F.g_B|F.g_C
print("gold pairs captured within top50 candidates:",int(F.gold3.sum()),"of",len(U))
F["gold1"]=F.g_A; F["gold2"]=F.g_B
F.to_parquet("cands2.parquet"); pickle.dump((A,B,Cr),open("gold2.pkl","wb"))
