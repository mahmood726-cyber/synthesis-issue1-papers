"""Post-freeze helper (study 90): write data manifests (pull time = file modification time, UTC; SHA-256) for every pulled file.
Needed because the frozen pull.py crashed at its last line (open(..., indent=1) typo) after all data files had been saved; see DEVIATIONS.md.
usage: python manifest.py <datadir> <outjson>"""
import sys, os, json, glob, datetime
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import sha256_file
D, out = sys.argv[1], sys.argv[2]
man = {}
for p in sorted(glob.glob(os.path.join(D, '*.json'))):
    mt = datetime.datetime.fromtimestamp(os.path.getmtime(p), datetime.timezone.utc).strftime('%Y-%m-%dT%H:%M:%SZ')
    man[os.path.basename(p)] = {'sha256': sha256_file(p), 'last_modified_utc': mt, 'bytes': os.path.getsize(p)}
json.dump(man, open(out, 'w', encoding='utf8'), indent=1)
print(len(man), 'files')
