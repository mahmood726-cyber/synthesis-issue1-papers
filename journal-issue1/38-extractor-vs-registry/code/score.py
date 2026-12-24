"""Run the frozen extractor and the baseline once, then score (PROTOCOL.md sections 4, 5 and 7)."""
import csv, gzip, json, math, random, sys
from collections import Counter
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "code"), str(ROOT / "data" / "engine")]
sys.dont_write_bytecode = True

import baseline, freeze
from lib import classify, find_printed, score_triplet, to_decimal, traceable

DATA, OUT = ROOT / "data", ROOT / "results"


def wilson(k, n):
    if not n:
        return [None, None]
    z, p = 1.959963984540054, k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return [c - h, c + h]


def prop(k, n):
    return {"k": k, "n": n, "p": k / n if n else None, "wilson95": wilson(k, n)}


def cluster_interval(pairs, draws=2000, seed=20261216):
    """pairs: (cluster, value). Percentile interval of the mean, resampling clusters."""
    by = {}
    for c, v in pairs:
        by.setdefault(c, []).append(v)
    keys = sorted(by)
    rng, out = random.Random(seed), []
    for _ in range(draws):
        vals = [v for c in rng.choices(keys, k=len(keys)) for v in by[c]]
        out.append(sum(vals) / len(vals))
    out.sort()
    return [out[int(0.025 * draws)], out[int(0.975 * draws) - 1]]


def mcnemar_exact(b, c):
    n = b + c
    if not n:
        return 1.0
    return min(1.0, 2 * sum(math.comb(n, i) for i in range(min(b, c) + 1)) / 2 ** n)


def references(records, window):
    """Rebuild the reference from the saved registry files at another passage length."""
    manifest = json.loads((DATA / "manifest.json").read_text(encoding="utf-8"))
    studies = {}
    for name in sorted(manifest["files"]):
        if name.startswith("ctgov_"):
            for s in json.loads(gzip.decompress((DATA / "raw" / name).read_bytes()))["studies"]:
                studies[s["protocolSection"]["identificationModule"]["nctId"]] = s
    used, out = set(), []
    for r in sorted(records, key=lambda r: int(r["pmid"])):
        oms = studies[r["ncts"][0]].get("resultsSection", {}).get("outcomeMeasuresModule", {}).get("outcomeMeasures", [])
        for om in oms:
            if om.get("type") != "PRIMARY":
                continue
            for a in om.get("analyses", []):
                cls = classify(a.get("paramType"))
                vals = [to_decimal(a.get(k)) for k in ("paramValue", "ciLowerLimit", "ciUpperLimit")]
                if (cls is None or len(a.get("groupIds", [])) != 2 or a.get("ciNumSides") != "TWO_SIDED"
                        or to_decimal(a.get("ciPctValue")) != 95 or None in vals):
                    continue
                hit = find_printed(r["text"], cls, *vals, window=window)
                if hit and tuple(hit["printed"]) not in used:
                    used.add(tuple(hit["printed"]))
                    out.append({"pmid": r["pmid"], "nct": r["ncts"][0], "class": cls, "after_freeze": r["after_freeze"],
                                "registry": [str(v) for v in vals], **hit})
    return out


def score(refs, outputs, key):
    rows = []
    for t in refs:
        rows.append({**t, **score_triplet(t["class"], t["printed"], outputs[t["pmid"]][key])})
    return rows


def summary(refs, outputs):
    ext, base = score(refs, outputs, "extractor"), score(refs, outputs, "baseline")
    n = len(ext)
    m = [r["outcome"] == "match" for r in ext]
    b = [r["outcome"] == "match" for r in base]
    only_e = sum(x and not y for x, y in zip(m, b))
    only_b = sum(y and not x for x, y in zip(m, b))
    res = {"triplets": n, "abstracts": len({r["pmid"] for r in ext})}
    if not n:
        return res
    res.update({
        "recall": prop(sum(m), n),
        "recall_cluster95": cluster_interval([(r["pmid"], int(r["outcome"] == "match")) for r in ext]),
        "class_correct_among_matched": prop(sum(bool(r["class_ok"]) for r in ext), sum(m)),
        "outcomes": {k: prop(sum(r["outcome"] == k for r in ext), n)
                     for k in ("match", "reversed", "limits_wrong", "not_returned")},
        "baseline_recall": prop(sum(b), n),
        "paired": {"only_extractor": only_e, "only_baseline": only_b, "difference": (sum(m) - sum(b)) / n,
                   "difference_cluster95": cluster_interval([(r["pmid"], int(x) - int(y)) for r, x, y in zip(ext, m, b)]),
                   "mcnemar_exact_p": mcnemar_exact(only_e, only_b)},
    })
    return res


def main():
    freeze.verify()
    if (OUT / "outputs.json").exists():
        sys.exit("already run once")
    OUT.mkdir(exist_ok=True)
    import rct_extractor
    assert Path(rct_extractor.__file__).resolve().is_relative_to(DATA / "engine"), "wrong extractor copy"
    records = json.loads((DATA / "records.json").read_text(encoding="utf-8"))
    primary = json.loads((DATA / "reference.json").read_text(encoding="utf-8"))
    wide = {w: references(records, w) for w in (100, 160, 250)}
    assert [(t["pmid"], t["printed"]) for t in wide[160]] == [(t["pmid"], t["printed"]) for t in primary]
    text = {r["pmid"]: r for r in records}
    outputs = {}
    for pmid in sorted({t["pmid"] for w in wide.values() for t in w}, key=int):
        t = text[pmid]["text"]
        row = {"baseline": baseline.extract(t), "extractor": [], "specialty": None, "error": None}
        try:
            res = rct_extractor.extract(t, specialty="auto")
            row["specialty"] = res.get("specialty")
            row["extractor"] = [{"type": e.get("type"), "est": e.get("effect_size"), "lo": e.get("ci_lower"),
                                 "hi": e.get("ci_upper"), "endpoint": e.get("endpoint"),
                                 "source": e.get("source_text")} for e in res.get("effects") or []]
        except Exception as exc:  # PROTOCOL section 6: a crash counts as nothing returned
            row["error"] = repr(exc)
        outputs[pmid] = row
    (OUT / "outputs.json").write_text(json.dumps(outputs, indent=1, ensure_ascii=False), encoding="utf-8")

    res = {"primary": summary(primary, outputs)}
    res["after_frozen_commit"] = summary([t for t in primary if t["after_freeze"]], outputs)
    res["before_frozen_commit"] = summary([t for t in primary if not t["after_freeze"]], outputs)
    res["sensitivity"] = {
        "as_posted_only": summary([t for t in primary if t["orientation"] == "as_posted"], outputs),
        "passage_100": summary(wide[100], outputs), "passage_250": summary(wide[250], outputs),
        "first_triplet_per_abstract": summary(list({t["pmid"]: t for t in reversed(primary)}.values()), outputs)}
    res["strata"] = {}
    for name, key in (("class", lambda t: t["class"]), ("specialty", lambda t: outputs[t["pmid"]]["specialty"]),
                      ("orientation", lambda t: t["orientation"]), ("structured", lambda t: text[t["pmid"]]["structured"])):
        res["strata"][name] = {str(v): summary([t for t in primary if key(t) == v], outputs)
                               for v in sorted({key(t) for t in primary}, key=str)}

    pmids = sorted({t["pmid"] for t in primary}, key=int)
    full = [(p, e) for p in pmids for e in outputs[p]["extractor"] if None not in (e["est"], e["lo"], e["hi"])]
    res["extractor_effects"] = {"all": sum(len(outputs[p]["extractor"]) for p in pmids), "with_full_interval": len(full),
                                "not_traceable": prop(sum(not traceable(e, text[p]["text"]) for p, e in full), len(full))}
    res["crashes"] = sum(bool(outputs[p]["error"]) for p in pmids)
    res["flow"] = json.loads((DATA / "flow.json").read_text(encoding="utf-8"))
    (OUT / "results.json").write_text(json.dumps(res, indent=1), encoding="utf-8")

    # Human check sheet: no verdicts are filled in.
    rng = random.Random(20261217)
    missed = [r for r in score(primary, outputs, "extractor") if r["outcome"] != "match"]
    effects = [(p, e) for p in pmids for e in outputs[p]["extractor"]]
    items = [{"kind": "reference", "pmid": r["pmid"], "measure": r["class"], "estimate": r["printed"][0],
              "lower": r["printed"][1], "upper": r["printed"][2], "endpoint": ""}
             for r in rng.sample(missed, min(40, len(missed)))]
    items += [{"kind": "extracted", "pmid": p, "measure": e["type"], "estimate": e["est"], "lower": e["lo"],
               "upper": e["hi"], "endpoint": e["endpoint"]} for p, e in rng.sample(effects, min(40, len(effects)))]
    rng.shuffle(items)
    with open(OUT / "human_check_sheet.csv", "w", newline="", encoding="utf-8-sig") as f:
        w = csv.DictWriter(f, ["item", "kind", "pmid", "link", "measure", "estimate", "lower", "upper", "endpoint",
                               "abstract", "verdict_yes_no_cannot_decide", "what_is_wrong"])
        w.writeheader()
        for i, it in enumerate(items, 1):
            cell = text[it["pmid"]]["text"]
            w.writerow({"item": i, "link": f"https://pubmed.ncbi.nlm.nih.gov/{it['pmid']}/", **it,
                        "abstract": "'" + cell if cell[:1] in "=+@-" else cell})
    print(json.dumps({k: res[k] for k in ("primary", "after_frozen_commit", "extractor_effects", "crashes")}, indent=1))


if __name__ == "__main__":
    main()
