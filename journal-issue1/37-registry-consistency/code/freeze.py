"""Step 4: SHA-256 of the code and of the effect-type mapping. `freeze.py --check` verifies."""
import hashlib
import sys
import time

from common import RESULTS, ROOT

FILES = ["code/common.py", "code/rules.py", "code/test_rules.py", "code/test_pipeline.py", "code/download.py",
         "code/parse_only.py", "code/run_rules.py", "code/sample.py", "code/analysis.py",
         "code/freeze.py", "results/paramtype_mapping.json", "results/snapshot.json"]
OUT = RESULTS / "frozen_hashes.txt"


def digest(rel):
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def check():
    lines = [l.split() for l in OUT.read_text().splitlines() if l and not l.startswith("#")]
    changed = [rel for h, rel in lines if digest(rel) != h]
    return changed


if __name__ == "__main__":
    if "--check" in sys.argv:
        print("changed since freeze:", check())
    else:
        if OUT.exists():
            sys.exit("already frozen")
        stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        OUT.write_text("# frozen " + stamp + " before any rule was run\n"
                       + "".join(f"{digest(f)} {f}\n" for f in FILES), newline="\n")
        print(OUT.read_text())
