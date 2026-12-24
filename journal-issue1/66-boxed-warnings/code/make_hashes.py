"""Write results/hashes.txt (SHA-256 of the files behind the results) and put the table into supplement.md (S5)."""
import hashlib
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
FILES = ["PROTOCOL.md", "code/boxlib.py", "code/confirm.py", "code/splxml.py", "code/load.py", "code/run.py",
         "code/second_impl.py", "code/secondary.py", "code/posthoc.py", "code/adjudication_record.py",
         "results/main.json", "results/second_main.json", "results/secondary.json", "results/posthoc.json", "adjudication/adjudication.json"]
rows = ["| File | SHA-256 (first 16) |", "|---|---|"]
txt = []
for f in FILES:
    h = hashlib.sha256((ROOT / f).read_bytes()).hexdigest()
    rows.append(f"| `{f}` | {h[:16]} |")
    txt.append(f"{h}  {f}")
(ROOT / "results" / "hashes.txt").write_text("\n".join(txt) + "\n", encoding="utf-8")
p = ROOT / "supplement.md"
s = p.read_text(encoding="utf-8")
s = re.sub(r"(## S5\. File checksums\n\n.*?\n\n)(.*)\Z", lambda m: m.group(1) + "\n".join(rows) + "\n", s, flags=re.S)
p.write_text(s, encoding="utf-8")
print(len(FILES), "files")
