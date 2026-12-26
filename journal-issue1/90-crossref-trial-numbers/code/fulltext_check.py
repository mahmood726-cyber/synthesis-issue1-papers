"""Step 0: download open-access full texts from Europe PMC and report every sentence-level hit for Crossref / deposited trial-number terms.
usage: python fulltext_check.py <outjson> PMCID [PMCID ...]. Text is held in memory only; only short context snippets are written."""
import sys, re, json, time, os, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import http_bytes
out = {}
for p in sys.argv[2:]:
    t = None
    for i in range(5):
        try:
            t = http_bytes(f'https://www.ebi.ac.uk/europepmc/webservices/rest/{p}/fullTextXML', tries=1).decode('utf8', 'replace')
            if t.lstrip().startswith('<'): break
        except Exception: pass
        time.sleep(4 * (i + 1)); t = None
    if t is None:
        out[p] = {'error': 'could not download'}; print(p, 'ERROR'); continue
    txt = re.sub(r'\s+', ' ', re.sub(r'<[^>]+>', ' ', t))
    hits = [txt[max(0, m.start() - 100):m.end() + 140] for m in re.finditer(r'(?i)crossref|clinical[- ]trial[- ]number|openalex|datacite', txt)]
    out[p] = {'chars': len(txt), 'n_hits': len(hits), 'snippets': hits[:12]}
    print(p, len(txt), len(hits))
    for h in hits[:12]: print('    ', h.encode('ascii', 'replace').decode())
json.dump(out, open(sys.argv[1], 'w', encoding='utf8'), indent=1)
