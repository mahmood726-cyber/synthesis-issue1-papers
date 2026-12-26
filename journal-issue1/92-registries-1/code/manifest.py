"""SHA-256 and size of every raw input and derived data file. usage: python manifest.py <out.json> <path> [<path> ...] (directories are walked)"""
import hashlib, json, os, sys
out, paths = sys.argv[1], sys.argv[2:]
rows = {}
for p in paths:
    files = [os.path.join(r, f) for r, _, fs in os.walk(p) for f in fs] if os.path.isdir(p) else [p]
    for f in sorted(files):
        h = hashlib.sha256()
        with open(f, "rb") as fh:
            for chunk in iter(lambda: fh.read(1 << 20), b""):
                h.update(chunk)
        rows[os.path.basename(f) if os.path.isfile(p) else os.path.relpath(f, os.path.dirname(os.path.abspath(p)))] = dict(sha256=h.hexdigest(), bytes=os.path.getsize(f))
json.dump(rows, open(out, "w", encoding="utf-8"), indent=1)
print(len(rows), "files")
