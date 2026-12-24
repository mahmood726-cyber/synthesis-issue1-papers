"""Paths, number reading and the shared snapshot.

read_num and read_count are copied unchanged from the companion study's code (study 37),
as PROTOCOL.md section 4 requires. The companion folder is only read, never written.
"""
import gzip
import hashlib
import json
import re
from decimal import Decimal
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RESULTS = ROOT / "results"
LOCAL = ROOT / "local"  # files holding NCT numbers or record text: not for release
HUMAN = ROOT / "human_check"
COMPANION = ROOT.parent / "37-registry-consistency"
RAW = COMPANION / "data" / "raw"
MANIFEST = COMPANION / "results" / "snapshot.json"

NUM = r"[+-]?(?:(?:\d{1,3}(?:,\d{3})+|\d+)(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?"
NUM_RE = re.compile(NUM + r"\Z")
P_RE = re.compile(r"(<=|>=|<|>|=)?\s*(" + NUM + r")\Z")
INT_RE = re.compile(r"(\d{1,3}(?:,\d{3})+|\d+)(?:\.0*)?\Z")


def read_num(x):
    """Decimal, or None when the posted text is not a plain number."""
    if x is None:
        return None
    s = str(x).strip()
    if not NUM_RE.match(s):
        return None
    return Decimal(s.replace(",", ""))


def read_p(x):
    """Return (operator, Decimal) or None."""
    if x is None:
        return None
    m = P_RE.match(str(x).strip())
    if not m:
        return None
    return (m.group(1) or "=", Decimal(m.group(2).replace(",", "")))


def read_count(x):
    """Participant count: a non-negative integer (a zero decimal part is allowed)."""
    if x is None:
        return None
    m = INT_RE.match(str(x).strip())
    if not m:
        return None
    return int(m.group(1).replace(",", ""))


def verify_snapshot():
    """Check every raw file against the SHA-256 recorded at download. Raises on any difference."""
    man = json.loads(MANIFEST.read_text(encoding="utf-8"))
    on_disk = sorted(p.name for p in RAW.glob("page_*.json.gz"))
    if on_disk != [p["file"] for p in man["pages"]]:
        raise RuntimeError("raw files do not match the manifest")
    for page in man["pages"]:
        data = (RAW / page["file"]).read_bytes()
        if hashlib.sha256(data).hexdigest() != page["sha256_gz"]:
            raise RuntimeError("hash mismatch " + page["file"])
        if hashlib.sha256(gzip.decompress(data)).hexdigest() != page["sha256_json"]:
            raise RuntimeError("content hash mismatch " + page["file"])
    return man


def iter_studies():
    for f in sorted(RAW.glob("page_*.json.gz")):
        with gzip.open(f, "rt", encoding="utf-8") as fh:
            yield from json.load(fh)["studies"]


def nct_of(s):
    return s["protocolSection"]["identificationModule"]["nctId"]


def write_json(path, obj):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump(obj, fh, indent=1, sort_keys=True, ensure_ascii=False)


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))
