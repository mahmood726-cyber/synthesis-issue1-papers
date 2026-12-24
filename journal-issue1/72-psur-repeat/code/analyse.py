"""count: eligible pairs only (no outcome tabulated).  run: the frozen analysis (once, after timestamping)."""
import hashlib
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import psurlib as L

SNAPSHOT = "bf31cb59d90582c1f1e10ec4485cb49a46a3c05ead54d7622ab240d36aca664d"
ROOT = Path(__file__).resolve().parents[1]


def summary(ps, reps=10000):
    ci = L.boot_ci(ps, L.rr, reps)
    return dict(after_maintenance=L.prop(ps, "M"), after_variation=L.prop(ps, "V"),
                rr=L.rr(ps), rr_ci=ci, rd=L.rd(ps), rd_ci=L.boot_ci(ps, L.rd, reps))


def analyse(records, reps=10000):
    ps = L.pairs(records)
    out = dict(primary=summary(ps, reps))
    out["decision"] = L.decide(out["primary"]["rr_ci"])
    band = lambda p: 0 if p["gap"] < 24 else 1 if p["gap"] < 48 else 2
    out["mh_by_gap"] = dict(rr=L.mh_rr(ps, band),
                            ci=L.boot_ci(ps, lambda s: L.mh_rr(s, band), reps))
    year = lambda p: p["dlp1"][:4]
    out["mh_by_year"] = dict(rr=L.mh_rr(ps, year),
                             ci=L.boot_ci(ps, lambda s: L.mh_rr(s, year), reps))
    first = {}
    for p in ps:
        first.setdefault(p["entry"], p)
    subsets = dict(gap_12_plus=[p for p in ps if p["gap"] >= 12],
                   same_scope_text=[p for p in ps if p["same_scope"]],
                   first_pair_only=list(first.values()),
                   first_dlp_2016_on=[p for p in ps if p["dlp0"] >= "201601"])
    for i, label in enumerate(["gap_under_24", "gap_24_47", "gap_48_plus"]):
        subsets[label] = [p for p in ps if band(p) == i]
    out["sensitivity"] = {k: summary(v, reps) for k, v in subsets.items()}
    mm = [p for p in ps if p["prev"] == "M" and p["prev2"] == "M"]
    out["after_two_maintenance"] = dict(
        k_n=L.prop(mm, "M"),
        ci=L.boot_ci(mm, lambda s: (lambda k, n: k / n if n else None)(*L.prop(s, "M")), reps))
    return out


def main():
    path = ROOT / "data" / "psusa.json"
    assert hashlib.sha256(path.read_bytes()).hexdigest() == SNAPSHOT, "data snapshot changed"
    records = L.load(path)
    mode = sys.argv[1] if len(sys.argv) > 1 else "count"
    if mode == "count":
        ps = L.pairs(records)
        print(json.dumps(dict(records=len(records),
                              parsed=sum(L.parse(r["procedure_number"]) is not None for r in records),
                              entries=len(L.chains(records)), pairs=len(ps),
                              entries_with_pair=len({p["entry"] for p in ps})), indent=1))
    elif mode == "run":
        res = ROOT / "results.json"
        assert not res.exists(), "results.json already exists"
        res.write_text(json.dumps(analyse(records), indent=1), encoding="utf-8")
        print("written", res.name)
    else:
        raise SystemExit("usage: analyse.py count|run")


if __name__ == "__main__":
    main()
