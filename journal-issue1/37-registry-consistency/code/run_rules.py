"""Step 5: run the rules once. Writes per-trial tallies and flags (local, they hold NCT numbers)."""
import gzip
import json
import platform
import sys

from common import LOCAL, iter_studies
from freeze import check
from rules import VARIANTS, check_study


def meta(s):
    p = s["protocolSection"]
    date = (p.get("statusModule", {}).get("resultsFirstPostDateStruct") or {}).get("date")
    outs = ((s.get("resultsSection") or {}).get("outcomeMeasuresModule") or {}).get("outcomeMeasures") or []
    prim = [o for o in outs if o.get("type") == "PRIMARY"]
    return {"nct": p["identificationModule"]["nctId"],
            "year": int(date[:4]) if date else None,
            "sponsor": (p.get("sponsorCollaboratorsModule", {}).get("leadSponsor") or {}).get("class") or "UNKNOWN",
            "phases": p.get("designModule", {}).get("phases") or [],
            "n_primary": len(prim),
            "n_primary_with_analysis": sum(1 for o in prim if o.get("analyses")),
            "n_primary_analyses": sum(len(o.get("analyses") or []) for o in prim)}


def unit_id(c):
    """Identity of an analysis or group, for the control pool."""
    if c.unit == "flow_group":
        return (c.unit,) + c.key[:3] + (0,)
    return (c.unit,) + c.key


def main():
    changed = check()
    if changed and "--after-fix" not in sys.argv:
        sys.exit(f"code or mapping changed since freeze: {changed}")
    LOCAL.mkdir(exist_ok=True)
    out = LOCAL / "trials.jsonl.gz"
    if out.exists() and "--after-fix" not in sys.argv:
        sys.exit("rules already run")
    n = 0
    with gzip.open(out, "wt", encoding="utf-8") as fh:
        for s in iter_studies():
            rec = meta(s)
            rec["tally"] = {}
            rec["flags"] = []
            for name, v in VARIANTS.items():
                tally, units = {}, {}
                for c in check_study(s, v):
                    t = tally.setdefault(c.rule, [0, 0])
                    t[0] += 1
                    t[1] += c.flag
                    if name == "base":
                        if c.unit in ("analysis", "ae_group", "category", "flow_group"):
                            units.setdefault(unit_id(c), []).append((c.rule, c.flag))
                        if c.flag:
                            rec["flags"].append({"rule": c.rule, "unit": c.unit, "key": list(c.key),
                                                 "info": c.info})
                    elif c.flag:
                        rec.setdefault("vflags", {}).setdefault(name, []).append([c.rule, list(c.key)])
                rec["tally"][name] = tally
                if name == "base":
                    rec["controls"] = sorted([list(u), sorted(r for r, _ in x)]
                                             for u, x in units.items() if not any(f for _, f in x))
            fh.write(json.dumps(rec) + "\n")
            n += 1
            if n % 5000 == 0:
                print(n, flush=True)
    print("done", n, "python", platform.python_version())


if __name__ == "__main__":
    main()
