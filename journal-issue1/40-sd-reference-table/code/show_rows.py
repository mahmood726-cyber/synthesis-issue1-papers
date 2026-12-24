"""Print sampled rows beside the saved record, for reading. Usage: python code/show_rows.py SAMPLE.json FIRST LAST"""
import io, json, sys

from common import RESULTS, ROOT, load, records


def cut(s, n):
    s = " ".join(str(s or "").split())
    return s if len(s) <= n else s[:n] + "..."


def show(i, r, s):
    p, res = s["protocolSection"], s["resultsSection"]
    kind, j = r["measure"].split()
    base = res.get("baselineCharacteristicsModule", {})
    if kind == "outcome":
        m = res["outcomeMeasuresModule"]["outcomeMeasures"][int(j)]
        groups = m.get("groups", [])
    else:
        m, groups = base["measures"][int(j)], base.get("groups", [])
    print(f"=== {i} {r['nct']} {r['outcome']} | {r['vtype']} | {r['source']} | set={r['setting']} | fu={r['follow_up']} | SD={r['sd']:.3f} {r['unit']} | n={r['n']} arms={r['arms']}")
    d = p.get("designModule", {})
    info = d.get("designInfo", {})
    print("trial:", cut(p["identificationModule"].get("briefTitle"), 150), "| model:", info.get("interventionModel"), "| enrolled", d.get("enrollmentInfo", {}).get("count"))
    print("cond:", cut("; ".join(p.get("conditionsModule", {}).get("conditions", [])), 160), "->", "; ".join(r["populations"]))
    bd = [(c["groupId"], c["value"]) for x in base.get("denoms", []) if x.get("units", "").lower() == "participants" for c in x["counts"]]
    print("baseline n:", bd, "| baseline cols:", cut("; ".join(g.get("title", "") for g in base.get("groups", [])), 160))
    print(f"measure[{r['measure']}] {m.get('type')}: {m.get('title')}")
    print("  tf:", cut(m.get("timeFrame"), 160), "| unit:", m.get("unitOfMeasure"), "|", m.get("paramType"), m.get("dispersionType"))
    print("  desc:", cut(m.get("description"), 260))
    if m.get("populationDescription"):
        print("  pop:", cut(m.get("populationDescription"), 160))
    print("  groups:", " | ".join(f"{g['id'][-3:]}={cut(g.get('title'), 50)}" for g in groups))
    for x in m.get("denoms", []):
        print("  denom", x.get("units"), [(c["groupId"][-3:], c["value"]) for c in x["counts"]])
    classes = m.get("classes", [])
    shown = 0
    for cls in classes:
        for cat in cls.get("categories", []):
            t = " ".join(x for x in (cls.get("title"), cat.get("title")) if x)
            sel = t == r["row"]
            if not sel and (shown >= 6):
                continue
            shown += 1
            ds = [(c["groupId"][-3:], c["value"]) for x in cls.get("denoms", []) for c in x["counts"]]
            vals = " ; ".join(f"{m_.get('groupId', '')[-3:]}: {m_.get('value')} ({m_.get('spread')})" for m_ in cat.get("measurements", []))
            print(f"  {'>>' if sel else '  '} row[{cut(t, 90)}] {('n=' + str(ds)) if ds else ''} {vals}")
    total = sum(len(c.get("categories", [])) for c in classes)
    if total > shown:
        print(f"  ({total} rows in all)")


def main():
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    sample = load(RESULTS / sys.argv[1])
    a, b = int(sys.argv[2]), int(sys.argv[3])
    cache = ROOT / "data" / ("cache_" + sys.argv[1])  # the sampled records, so the raw pages are read once
    if not cache.exists():
        cache.write_text(json.dumps(records({r["nct"] for r in sample})), encoding="utf-8")
    study = load(cache)
    for i, r in enumerate(sample[a - 1:b], a):
        show(i, r, study[r["nct"]])


if __name__ == "__main__":
    main()
