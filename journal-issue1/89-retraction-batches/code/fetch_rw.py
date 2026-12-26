"""Download the Retraction Watch CSV distributed by Crossref and print its SHA-256 (compare with data/rw_snapshots.json).
Usage: python code/fetch_rw.py OUTPUT_PATH. The file is third-party and is not committed."""
import hashlib, sys, urllib.request
URL = 'https://gitlab.com/crossref/retraction-watch-data/-/raw/main/retraction_watch.csv'
def main(out):
    h = hashlib.sha256()
    req = urllib.request.Request(URL, headers={'User-Agent': 'retraction-batches-fetch/1.0'})
    with urllib.request.urlopen(req, timeout=120) as r, open(out, 'wb') as f:
        for ch in iter(lambda: r.read(1 << 20), b''):
            f.write(ch); h.update(ch)
    print(h.hexdigest())
if __name__ == '__main__':
    if len(sys.argv) != 2: raise SystemExit('usage: fetch_rw.py OUTPUT_PATH')
    main(sys.argv[1])
