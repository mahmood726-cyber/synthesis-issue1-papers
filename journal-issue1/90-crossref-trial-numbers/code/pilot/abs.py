import sys, io, urllib.request, time, re
sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8', errors='replace')
for p in sys.argv[1:]:
    u='https://eutils.ncbi.nlm.nih.gov/entrez/eutils/efetch.fcgi?db=pubmed&rettype=abstract&retmode=text&id='+p
    for i in range(4):
        try:
            t=urllib.request.urlopen(u,timeout=40).read().decode('utf8','replace'); break
        except Exception as e:
            time.sleep(3*(i+1)); t='ERR '+str(e)
    print('=====',p); print(t[:2600]); time.sleep(1.2)
