"""Post hoc analyses P2 and P4 (PROTOCOL_POSTHOC.md): independent re-parse of the registry and text exclusions reinstated.
Stage 1 (--fetch): stream the same query as the frozen run, parse every trial with a SECOND parser (written here, not
derived from common.extract), keep per-trial tables locally in data/ (gitignored, never shipped).
Stage 2 (--report): compare with data/rows_private.csv, compute aggregates, write results/posthoc_audit.json.
Only common.fetch (HTTP streaming), common.exclusion and the frozen text regexes are reused."""
import collections, csv, json, pathlib, re, sys
import numpy as np
import common as C
import posthoc_lib as L
from pilot import RP

ROOT = pathlib.Path(__file__).resolve().parents[1]
PARSED = ROOT / "data" / "audit_parsed_private.json"
SEX_TITLE = re.compile(r"^\s*(sex|gender)\b", re.I)


def to_count(v):
    try:
        x = float(str(v).replace(",", ""))
    except (TypeError, ValueError):
        return None
    return int(x) if x >= 0 and x == int(x) else None


def measure_table(measure, gids):
    """Female/male counts per group id from one measure, or None."""
    classes = measure.get("classes") or []
    if len(classes) != 1:
        return None
    seen = collections.defaultdict(list)
    for cat in classes[0].get("categories") or []:
        t = (cat.get("title") or "").strip().lower()
        if t in ("female", "male"):
            seen[t].append({m.get("groupId"): to_count(m.get("value")) for m in cat.get("measurements") or []})
    if len(seen["female"]) != 1 or len(seen["male"]) != 1:
        return None
    out = []
    for g in gids:
        f, m = seen["female"][0].get(g), seen["male"][0].get(g)
        if f is None or m is None:
            return None
        out.append((f, m))
    return out


def denominators(base, measure):
    d = {}
    for src in (base, measure):
        for den in src.get("denoms") or []:
            if (den.get("units") or "").lower() == "participants":
                d = {c.get("groupId"): to_count(c.get("value")) for c in den.get("counts") or []}
    return d


def parse(s):
    """Return dict(structure ok?, list of candidate tables with eligibility flags, extras)."""
    p = s.get("protocolSection", {})
    res = s.get("resultsSection", {})
    base = res.get("baselineCharacteristicsModule", {})
    flow = res.get("participantFlowModule", {})
    groups = [g for g in (base.get("groups") or []) if (g.get("title") or "").strip().lower() != "total"]
    fgroups = flow.get("groups") or []
    arms = p.get("armsInterventionsModule", {}).get("armGroups") or []
    out = {"structure": len(groups) == 2 and len(fgroups) == 2 and len(arms) == 2, "cands": [], "order_differs": None}
    if not out["structure"]:
        return out
    if len({(g.get("title") or "").strip().lower() for g in groups}) == 2 and \
       len({(g.get("title") or "").strip().lower() for g in fgroups}) == 2:
        out["order_differs"] = [(g.get("title") or "").strip().lower() for g in groups] != \
                               [(g.get("title") or "").strip().lower() for g in fgroups]
    if any(re.search(r"\b(?:male|female|males|females|men|women|boys|girls)\b", g.get("title") or "", re.I) for g in groups):
        out["sex_group_title"] = True
        return out
    gids = [g.get("id") for g in groups]
    started = None
    for per in (flow.get("periods") or [])[:1]:
        for ms in per.get("milestones") or []:
            if (ms.get("type") or "").upper() == "STARTED":
                st = [to_count(a.get("numSubjects")) for a in ms.get("achievements") or []]
                if len(st) == 2 and None not in st:
                    started = st
    for m in base.get("measures") or []:
        if not SEX_TITLE.match(m.get("title") or ""):
            continue
        tab = measure_table(m, gids)
        if tab is None:
            continue
        cand = {"table": [tab[0][0], tab[0][1], tab[1][0], tab[1][1]], "ok": True, "why": None}
        if (m.get("paramType") or "").upper() not in ("COUNT_OF_PARTICIPANTS", "NUMBER", "COUNT_OF_UNITS"):
            cand["ok"], cand["why"] = False, "not_count"
        elif "percent" in (m.get("unitOfMeasure") or "").lower():
            cand["ok"], cand["why"] = False, "percent"
        else:
            den = denominators(base, m)
            n = [den.get(g) for g in gids]
            cand["denom_from_measure"] = any((d.get("units") or "").lower() == "participants" for d in (m.get("denoms") or []))
            if None in n:
                cand["ok"], cand["why"] = False, "no_denominator"
            elif any(f + mm > v for (f, mm), v in zip(tab, n)):
                cand["ok"], cand["why"] = False, "exceeds_denominator"
            else:
                t = cand["table"]
                if t[0] + t[1] == 0 or t[2] + t[3] == 0:
                    cand["ok"], cand["why"] = False, "empty_group"
                elif t[0] + t[2] == 0 or t[1] + t[3] == 0:
                    cand["ok"], cand["why"] = False, "single_sex"
            cand["same_n"] = (sorted(n) == sorted(started)) if started and None not in n else None
        out["cands"].append(cand)
    return out


def fetch_stage():
    recs = []
    for i, s in enumerate(C.fetch(RP)):
        p = s.get("protocolSection", {})
        why = C.exclusion(s)
        t_title = " ".join(filter(None, [p.get("identificationModule", {}).get("briefTitle"),
                                         p.get("identificationModule", {}).get("officialTitle")]))
        info = parse(s)
        info.update(nct=p.get("identificationModule", {}).get("nctId"), text_excl=why,
                    industry=p.get("sponsorCollaboratorsModule", {}).get("leadSponsor", {}).get("class") == "INDUSTRY",
                    crossover_in_title=bool(C.CROSSOVER.search(t_title)),
                    crossover_in_text=bool(C.CROSSOVER.search(C.study_text(s))))
        recs.append(info)
        if i % 5000 == 0:
            print("fetched", i, flush=True)
    PARSED.parent.mkdir(exist_ok=True)
    PARSED.write_text(json.dumps(recs), encoding="utf-8")
    print("done", len(recs))


def eval_tables(tabs):
    """O (p<0.01) and E for a list of 4-tuples, with the second implementation."""
    o, e = 0, 0.0
    for t in tabs:
        p, c = L.p_and_cum(*t, [0.01])
        o += p < 0.01
        e += c[0]
    a, b = L.poisson_ci(int(o))
    return {"trials": len(tabs), "observed": int(o), "expected": e, "ratio": o / e, "lower95": a / e, "upper95": b / e}


def report_stage():
    recs = json.loads(PARSED.read_text(encoding="utf-8"))
    frozen = {}
    with open(ROOT / "data" / "rows_private.csv", encoding="utf-8") as f:
        for r in csv.DictReader(f):
            frozen[r["nct"]] = tuple(int(r[k]) for k in ("f1", "m1", "f2", "m2"))
    out = {"fetched": len(recs)}
    # second-parser sample: no text exclusion, protocol-literal rule = first candidate that passes every check
    mine, multi = {}, collections.Counter()
    for r in recs:
        if not r["structure"] or r.get("sex_group_title"):
            continue
        ok = [c for c in r["cands"] if c["ok"]]
        if len(r["cands"]) > 1:
            multi["trials_with_more_than_one_table_shaped_sex_measure"] += 1
        if len(ok) > 1:
            multi["trials_with_more_than_one_fully_usable_sex_measure"] += 1
            if len({tuple(c["table"]) for c in ok}) > 1:
                multi["usable_measures_with_different_tables"] += 1
        if r["cands"] and not r["cands"][0]["ok"] and ok:
            multi["first_table_unusable_later_one_usable"] += 1
        if ok:
            mine[r["nct"]] = (tuple(ok[0]["table"]), r)
    primary_mine = {k: v for k, v in mine.items() if v[1]["text_excl"] is None}
    both = set(primary_mine) & set(frozen)
    exact = sum(1 for k in both if primary_mine[k][0] == frozen[k])
    swapped = sum(1 for k in both if primary_mine[k][0] != frozen[k] and
                  primary_mine[k][0] == (frozen[k][2], frozen[k][3], frozen[k][0], frozen[k][1]))
    other = [k for k in both if primary_mine[k][0] != frozen[k] and primary_mine[k][0] != (frozen[k][2], frozen[k][3], frozen[k][0], frozen[k][1])]
    out["agreement"] = {"frozen_rows": len(frozen), "second_parser_rows": len(primary_mine), "in_both": len(both),
                        "only_frozen": len(set(frozen) - set(primary_mine)), "only_second": len(set(primary_mine) - set(frozen)),
                        "identical_tables": exact, "tables_equal_after_swapping_arms": swapped,
                        "different_tables": len(other)}
    out["multi_measure"] = dict(multi)
    only_f = sorted(set(frozen) - set(primary_mine))
    only_s = sorted(set(primary_mine) - set(frozen))
    byid = {r["nct"]: r for r in recs}
    out["only_frozen_causes"] = dict(collections.Counter(
        ("not_structure" if not byid[k]["structure"] else "first_measure_unusable" if byid[k]["cands"] else "no_table") if k in byid else "not_refetched" for k in only_f))
    out["only_second_causes"] = dict(collections.Counter(
        "first_table_failed_later_usable" if (byid[k]["cands"] and not byid[k]["cands"][0]["ok"]) else "other" for k in only_s))
    # O and E from the second parser's rows for trials in both, and for the frozen rows
    out["O_E_frozen_rows_second_implementation"] = eval_tables(list(frozen.values()))
    out["O_E_second_parser_rows"] = eval_tables([v[0] for v in primary_mine.values()])
    order = [r["order_differs"] for r in recs if r["structure"] and r["nct"] in frozen and r["order_differs"] is not None]
    out["group_order"] = {"analysed_with_comparable_titles": len(order), "baseline_order_differs_from_flow_order": int(sum(order))}
    out["denominator_from_measure_in_analysed"] = sum(1 for k in both if any(c.get("denom_from_measure") for c in byid[k]["cands"]))
    # P4 text exclusions reinstated
    base = eval_tables([v[0] for v in primary_mine.values()])
    out["reinstated"] = {}
    for rule in ("cluster", "crossover_text", "stratified_by_sex"):
        tabs = [v[0] for v in mine.values() if v[1]["text_excl"] == rule]
        d = eval_tables(tabs) if tabs else {"trials": 0}
        if tabs:
            d["primary_ratio_if_added_back"] = (base["observed"] + d["observed"]) / (base["expected"] + d["expected"])
        out["reinstated"][rule] = d
    xs = [r for r in recs if r["text_excl"] == "crossover_text"]
    out["crossover_match_location"] = {"excluded": len(xs), "in_title": sum(r["crossover_in_title"] for r in xs),
                                       "only_summary_or_description": sum(not r["crossover_in_title"] for r in xs)}
    xo = [r for r in xs if r["nct"] in mine]
    out["crossover_match_location"]["parseable_otherwise"] = len(xo)
    out["crossover_match_location"]["parseable_only_summary_or_description"] = sum(not r["crossover_in_title"] for r in xo)
    tabs_sd = [mine[r["nct"]][0] for r in xo if not r["crossover_in_title"]]
    if tabs_sd:
        d = eval_tables(tabs_sd)
        d["primary_ratio_if_added_back"] = (base["observed"] + d["observed"]) / (base["expected"] + d["expected"])
        out["crossover_match_location"]["summary_or_description_only_reinstated"] = d
    # local-only list of trials that disagree, never shipped
    (ROOT / "data" / "audit_disagreements_private.json").write_text(json.dumps(
        {"different": other, "only_frozen": only_f, "only_second": only_s}), encoding="utf-8")
    (ROOT / "results" / "posthoc_audit.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1:] == ["--fetch"]:
        fetch_stage()
    elif sys.argv[1:] == ["--report"]:
        report_stage()
    else:
        raise SystemExit("usage: posthoc_audit.py --fetch | --report")
