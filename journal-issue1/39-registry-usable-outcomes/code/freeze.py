"""Step 3: SHA-256 of the code before the rules are run. `freeze.py --check` verifies."""
import hashlib
import sys
import time

from common import RESULTS, ROOT

FILES = ["PROTOCOL.md", "DEVIATIONS.md", "code/common.py", "code/rules.py", "code/test_rules.py",
         "code/test_pipeline.py", "code/parse_only.py", "code/run_rules.py", "code/sample.py",
         "code/make_sheets.py", "code/score.py", "code/freeze.py", "results/parse_summary.json"]
OUT = RESULTS / "frozen_hashes.txt"


def digest(rel):
    return hashlib.sha256((ROOT / rel).read_bytes()).hexdigest()


def check():
    lines = [l.split() for l in OUT.read_text().splitlines() if l and not l.startswith("#")]
    return [rel for h, rel in lines if digest(rel) != h]


if __name__ == "__main__":
    if "--check" in sys.argv:
        # DEVIATIONS.md may gain entries after the freeze; code must not change.
        print("changed since freeze:", check())
    else:
        if OUT.exists():
            sys.exit("already frozen")
        stamp = time.strftime("%Y-%m-%dT%H:%M:%SZ", time.gmtime())
        OUT.write_text("# frozen " + stamp + " before any rule was run on the snapshot\n"
                       + "".join(f"{digest(f)} {f}\n" for f in FILES), newline="\n")
        print(OUT.read_text())
