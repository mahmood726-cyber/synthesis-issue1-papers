import sys, io, json, collections, math, random
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
D=sys.argv[1]   # data directory (local path removed before sharing)
pm=json.load(open(f'{D}/pm_2022.json',encoding='utf8')); cr=json.load(open(f'{D}/cr_2022.json',encoding='utf8'))
for mem,name in (('297','Springer'),('276','Ovid/WK'),('78','Elsevier')):
    by=collections.defaultdict(lambda:[0,0])
    for p,v in pm.items():
        c=cr.get(v['doi']) if v['doi'] else None
        if c and c['member']==mem: b=by[v['journal']]; b[0]+=1; b[1]+=bool(c['ctn'])
    tot=sum(b[0] for b in by.values()); dep=sum(b[1] for b in by.values())
    big=sorted(by.items(),key=lambda t:-t[1][1])
    print(name,'journals',len(by),'records',tot,'deposited',dep)
    print('  journals with >=1 deposit:',sum(1 for k,b in by.items() if b[1]>0),'; journals with >=80% deposit and n>=5:',sum(1 for k,b in by.items() if b[0]>=5 and b[1]/b[0]>=.8),'; journals n>=5 with 0 deposit:',sum(1 for k,b in by.items() if b[0]>=5 and b[1]==0),'of',sum(1 for k,b in by.items() if b[0]>=5))
    print('  top5 deposit journals:',[(k,b[0],b[1]) for k,b in big[:5]],'share of deposits in top5:',round(sum(b[1] for k,b in big[:5])/max(dep,1),3))
    # within-publisher intraclass-style: share of deposits from journals w/ >=80% rate
    hi=sum(b[1] for k,b in by.items() if b[0]>=5 and b[1]/b[0]>=.8); print('  deposits from >=80%-rate journals (n>=5):',hi,'of',dep)
