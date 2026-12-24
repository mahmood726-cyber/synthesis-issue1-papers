"""PROTOCOL.md section 6 step 3: hash code, plan and reference before the extractor is run.

`python freeze.py` writes FREEZE.json once; `verify()` is called by score.py.
"""
import hashlib, json, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = ["PROTOCOL.md", "AMENDMENT_1.md", "AMENDMENT_2.md", "code/lib.py", "code/baseline.py", "code/build.py", "code/score.py",
         "code/freeze.py", "data/reference.json", "data/records.json", "data/param_map.json", "data/flow.json"]


def digest(path):
    return hashlib.sha256((ROOT / path).read_bytes()).hexdigest()


def engine_digest():
    h = hashlib.sha256()
    base = ROOT / "data" / "engine"
    for f in sorted(base.rglob("*")):
        if f.is_file() and "__pycache__" not in f.parts:
            h.update(f.relative_to(base).as_posix().encode() + b"\0" + f.read_bytes())
    return h.hexdigest()


def current():
    return {"files": {f: digest(f) for f in FILES}, "engine_sha256": engine_digest()}


def verify():
    saved = json.loads((ROOT / "FREEZE.json").read_text(encoding="utf-8"))
    now = current()
    changed = [f for f in FILES if saved["files"].get(f) != now["files"][f]]
    if saved["engine_sha256"] != now["engine_sha256"]:
        changed.append("data/engine")
    if changed:
        sys.exit("changed since freeze: " + ", ".join(changed))


if __name__ == "__main__":
    out = ROOT / "FREEZE.json"
    if out.exists():
        sys.exit("FREEZE.json exists; freeze happens once")
    out.write_text(json.dumps({"frozen": time.strftime("%Y-%m-%dT%H:%M:%S"), **current()}, indent=1), encoding="utf-8")
    print(out.read_text(encoding="utf-8"))
