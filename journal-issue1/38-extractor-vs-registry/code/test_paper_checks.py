"""Paper-level checks added 23 Dec 2026: numbers, abstract length, reference log, placeholders, hashes."""
import json, re, subprocess, sys, hashlib
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
MS = (ROOT / "manuscript.md").read_text(encoding="utf-8")

def test_verify_numbers_zero_mismatches():
    r = subprocess.run([sys.executable, str(ROOT / "code" / "verify_numbers.py")], capture_output=True, text=True, encoding="utf-8")
    assert r.returncode == 0, r.stdout[-2000:]
    assert "mismatches: 0; unaccounted numbers: 0" in r.stdout

def test_abstract_at_most_350_words():
    a = MS[MS.index("**Background.**"):MS.index("## Introduction")]
    assert len(a.split()) <= 350

def test_reference_log_clean_and_matches_manuscript():
    log = json.loads((ROOT / "results" / "reference_resolution_log.json").read_text(encoding="utf-8"))
    refs = re.findall(r"^\d+\. .+PMID (\d+)\.$", MS.split("## References")[1].split("## Appendix")[0], re.M)
    assert log["failed"] == 0 and log["checked_references"] == len(refs) == 8
    assert [r["pmid"] for r in log["log"]] == refs

def test_no_local_paths_or_template_tokens():
    assert not re.search(r"[A-Z]:\\|/home/|\{\{|REPLACE_ME|__PLACEHOLDER__", MS)

def test_frozen_files_unchanged():
    for line in (ROOT / "PROTOCOL.sha256").read_text().splitlines():
        h, name = line.split(" *")
        assert hashlib.sha256((ROOT / name.strip()).read_bytes()).hexdigest() == h
