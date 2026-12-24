"""Re-run the frozen stage 1 (code/build.py, unchanged) on the main split to record the counts the manuscript quotes
that data/measures_main.jsonl alone cannot give: candidate trials and measures dropped by the total-row check.
Usage: python code/counts_extra.py --aact RAWDIR --aact-tables TABLESDIR [--out results/counts_extra.json]
Also reports whether the rebuilt measure file is identical (SHA-256) to data/measures_main.jsonl."""
import argparse, hashlib, json, os, sys, tempfile, pathlib
HERE = pathlib.Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
import build


def sha(p):
    h = hashlib.sha256()
    with open(p, "rb") as f:
        for b in iter(lambda: f.read(1 << 20), b""):
            h.update(b)
    return h.hexdigest()


ap = argparse.ArgumentParser()
ap.add_argument("--aact", required=True)
ap.add_argument("--aact-tables", required=True)
ap.add_argument("--out", default=str(ROOT / "results" / "counts_extra.json"))
a = ap.parse_args()
with tempfile.TemporaryDirectory() as td:
    tmp = os.path.join(td, "measures_main_rebuild.jsonl")
    st = build.build(a.aact, tmp, a.aact_tables, "main")
    main_file = ROOT / "data" / "measures_main.jsonl"
    res = {"source": "code/build.py (frozen) re-run on split=main",
           "trials_candidate": st["trials_candidate"],
           "measures_written": st["measures_written"],
           "dropped_by_reason": st["dropped"],
           "n_inconsistent_with_total_mean": st["dropped"].get("n_inconsistent_with_total_mean"),
           "n_verified_by_total_row": st.get("n_verified_by_total_row"),
           "rebuild_sha256": sha(tmp), "committed_measures_main_sha256": sha(main_file),
           "rebuild_identical_to_committed": sha(tmp) == sha(main_file)}
pathlib.Path(a.out).write_text(json.dumps(res, indent=1), encoding="utf-8")
print(json.dumps(res, indent=1))
