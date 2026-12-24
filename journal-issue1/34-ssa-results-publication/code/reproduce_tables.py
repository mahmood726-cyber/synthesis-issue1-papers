"""Recompute Table 1, the Table 2 proportions, the Poisson models, time to first results submission and the trials with other
statuses from results/trial_level.csv and results/other_status_trials.csv, with the functions of code/04_analyze.py, and compare
with results/results.json. No raw registry or PubMed record is read. The publication outcomes are not in the files."""
import csv, datetime, importlib, json, pathlib, sys
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "code"))
from common import NAMES
A = importlib.import_module("04_analyze")
day = lambda s: datetime.date.fromisoformat(s) if s else None

def read(name):
    out = []
    for r in csv.DictReader((ROOT / "results" / name).open(encoding="utf-8")):
        t = dict(r, sponsor=r["sponsor_key"], pcd=day(r["pcd"]), submitted=day(r["submitted"]))
        for k in ("in_ssa", "sudan", "us", "outside", "actual", "P", "S1"):
            if k in r: t[k] = r[k] == "True"
        if "countries" in r:
            t["countries"] = r["countries"].split(";")
            t["ssa_n"] = len({NAMES[c] for c in t["countries"] if c in NAMES})
            t["enrol"] = int(r["enrol"]) if r["enrol"] else None
            t["posted"] = day(r["posted"]); t["has_results"] = bool(t["posted"])
        out.append(t)
    return out

def differences(got, want, path=""):
    """Every value of `got` against results.json (which may hold more keys)."""
    if isinstance(got, dict):
        return [e for k, v in got.items() for e in (differences(v, want[k], f"{path}.{k}") if k in want else [f"{path}.{k}: absent"])]
    if isinstance(got, list):
        return [f"{path}: length"] if len(got) != len(want) else [e for i, (a, b) in enumerate(zip(got, want)) for e in differences(a, b, f"{path}[{i}]")]
    if isinstance(got, float) or isinstance(want, float):
        return [] if got is not None and want is not None and abs(got - want) < 1e-6 else [f"{path}: {got} != {want}"]
    return [] if got == want else [f"{path}: {got} != {want}"]

def main():
    R = json.loads((ROOT / "results/results.json").read_text(encoding="utf-8"))
    ts = [t for t in read("trial_level.csv") if t["in_ssa"]]
    extra = read("other_status_trials.csv")
    snapshot = day(R["snapshot"]["dataTimestamp"][:10])
    out, curves = A.km(ts, snapshot)
    boot = {g: {"km": A.km_bootstrap([t for t in ts if g in ("All", t["group"])], snapshot)} for g in A.GROUPS + ["All"]}
    parts = [("Table 1", ("characteristics",), A.characteristics(ts)),
             ("Table 2 proportions", ("outcomes",), A.table(ts, ("P", "S1"))),
             ("Poisson model", ("regression",), A.regression(ts)),
             ("Poisson model with sites outside the region", ("regression_outside",), A.regression(ts, outside=True)),
             ("Poisson model, region-only trials", ("africa_only", "regression"), A.regression([t for t in ts if not t["outside"]])),
             ("time to submission", ("km",), out),
             ("time to submission, sponsor-bootstrap intervals", ("clustered",), boot),
             ("trials with other statuses", ("excluded_status",), A.excluded_summary(ts, extra))]
    bad = 0
    for label, keys, got in parts:
        want = R
        for k in keys: want = want[k]
        errors = differences(got, want)
        bad += len(errors)
        print(f"{label}: {'matches' if not errors else 'DIFFERS ' + str(errors[:3])}")
    saved = json.loads((ROOT / "results/km_curves.json").read_text(encoding="utf-8"))
    errors = differences({g: [list(p) for p in v] for g, v in curves.items()}, saved)
    bad += len(errors)
    print(f"Kaplan-Meier curves: {'match' if not errors else 'DIFFER ' + str(errors[:3])}")
    print(f"{len(parts) + 1} parts, {bad} mismatches")
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()
