"""One treatment-placebo pair per trial (PROTOCOL.md).

  python extract.py             counts only (no arm value is written or printed)
  python extract.py --values    also writes data/pairs.json (allowed only after the freeze)
"""
import gzip
import hashlib
import json
import math
import sys
from collections import Counter
from pathlib import Path

from rules import (BASELINE_TITLE, EXTENSION_TITLE, baseline_row, has_inert_wording, PLACEBO_WORD, BOUNDED, NON_RATIO_UNIT, TIME_WORD, choose_treatment, classify_groups,
                   design_excluded, duplicate_key, outcome_excluded, outcome_family, pick_row, therapy_area, to_sd,
                   value_type, dose)

ROOT = Path(__file__).resolve().parents[1]
MIN_N = 10


def num(x):
    try:
        v = float(str(x).replace(",", ""))
    except (TypeError, ValueError):
        return None
    return v if math.isfinite(v) else None


def participants(denoms):
    """{group id: n} from the 'Participants' denominator, or None when this level gives none."""
    for d in denoms or []:
        if d.get("units", "").strip().lower() == "participants":
            return {c["groupId"]: num(c.get("value")) for c in d.get("counts", [])}
    return None


def measure_rows(om, count):
    """Yield (row title, {group id: (n, mean, sd)}) for each row of one outcome measure."""
    for cls in om.get("classes", []):
        ns = participants(cls.get("denoms")) or participants(om.get("denoms")) or {}
        for cat in cls.get("categories", []):
            row = " ".join(x for x in (cls.get("title"), cat.get("title")) if x)
            cells = {}
            for m in cat.get("measurements", []):
                gid = m.get("groupId")
                n, mean = ns.get(gid), num(m.get("value"))
                if n is None or mean is None:
                    continue
                if n < MIN_N:
                    count["group-row: under 10 analysed"] += 1
                    continue
                sd = to_sd(num(m.get("spread")), n, om.get("dispersionType"))
                if sd is None:
                    count["group-row: dispersion missing or zero"] += 1
                    continue
                cells[gid] = (int(n), mean, sd)
            yield row, cells


def trial(study, count):
    """(main pair or None, [negative-control pairs])."""
    p = study["protocolSection"]
    nct = p["identificationModule"]["nctId"]
    ident, desc, design = p["identificationModule"], p.get("descriptionModule", {}), p.get("designModule", {})
    ai = p.get("armsInterventionsModule", {})
    arms, interventions = ai.get("armGroups", []), ai.get("interventions", [])
    title_text = ident.get("briefTitle", "") + " . " + ident.get("officialTitle", "")
    all_text = " . ".join((title_text, desc.get("briefSummary", ""), desc.get("detailedDescription", "")))
    if not any(a.get("type") == "PLACEBO_COMPARATOR" for a in arms):
        count["trial excluded: no placebo-comparator arm"] += 1
        return None, []
    why = design_excluded(design, title_text, all_text, [a.get("label", "") for a in arms])
    if why:
        count["trial excluded: " + why] += 1
        return None, []
    derived = study.get("derivedSection", {})
    cond = derived.get("conditionBrowseModule", {})
    mesh = [x["term"] for k in ("meshes", "ancestors") for x in cond.get(k, [])]
    drugs = sorted({x["term"] for x in derived.get("interventionBrowseModule", {}).get("meshes", [])})
    base = {"nct": nct, "sponsor": p.get("sponsorCollaboratorsModule", {}).get("leadSponsor", {}).get("name", "").strip().lower() or nct,
            "area": therapy_area(mesh), "drugs": drugs}
    oms = study.get("resultsSection", {}).get("outcomeMeasuresModule", {}).get("outcomeMeasures", [])
    main, controls, seen_kinds = None, [], set()
    stage = 0  # furthest stage any primary outcome reached, for the flow counts
    for index, om in enumerate(oms):
        if om.get("type") != "PRIMARY":
            continue
        stage = max(stage, 1)
        if om.get("paramType") != "MEAN" or om.get("dispersionType") not in ("Standard Deviation", "Standard Error"):
            continue
        if om.get("typeUnitsAnalyzed") and om["typeUnitsAnalyzed"].strip().lower() != "participants":
            continue
        title, unit, d = om.get("title", ""), om.get("unitOfMeasure", ""), om.get("description", "")
        if BASELINE_TITLE.search(title) or EXTENSION_TITLE.search(title):
            count["outcome excluded: baseline or extension title"] += 1
            continue
        stage = max(stage, 2)
        groups = om.get("groups", [])
        roles = classify_groups(groups, arms, interventions)
        names = {g["id"]: g.get("title", "") for g in groups}
        order = [g["id"] for g in groups]
        for g, (role, how) in list(roles.items()):
            if role == "placebo" and not has_inert_wording(arms, names[g]):
                roles[g] = (None, None)
                count["group: placebo-comparator arm with no inert-comparator wording"] += 1
        if any(r == "placebo" for r, _ in roles.values()):
            stage = max(stage, 3)
        eligible, pl_rows, dup_rows = [], [], []
        for row, cells in measure_rows(om, count):
            if baseline_row(row):
                continue
            reason = outcome_excluded(title, unit, row, d)
            if reason:
                count["row excluded: " + reason] += 1
                continue
            placebo = [(cells[g][0], names[g], g) for g in order if roles[g][0] == "placebo" and g in cells]
            treat = [(cells[g][0], names[g], g) for g in order if roles[g][0] == "experimental" and g in cells]
            treat = treat or [(cells[g][0], names[g], g) for g in order if roles[g][0] == "active" and g in cells]
            if placebo and treat:
                eligible.append((row, (cells, placebo, treat)))
            # negative controls: two independent groups given the same thing
            if len(placebo) >= 2 and not any(TIME_WORD.search(x[1]) for x in placebo[:2]):
                pl_rows.append((row, (cells, placebo[0][2], placebo[1][2])))
            seen = {}
            for g in order:
                if roles[g][0] in ("experimental", "active") and g in cells and dose(names[g]) and not TIME_WORD.search(names[g]):
                    key = duplicate_key(names[g])
                    if key in seen:
                        dup_rows.append((row, (cells, seen[key], g)))
                        break
                    seen[key] = g

        def pair(row, cells, t, c, kind):
            (nt, mt, st), (nc, mc, sc) = cells[t], cells[c]
            vtype = value_type(title, row, unit, om.get("timeFrame", ""), d)
            return dict(base, kind=kind, outcome_index=index, vtype=vtype, nt=nt, mt=mt, st=st, np=nc, mp=mc, sp=sc,
                        se=om["dispersionType"] == "Standard Error", ratio_unit=not NON_RATIO_UNIT.search(unit + " " + title),
                        bounded=bool(BOUNDED.search(unit + " " + title)), family=outcome_family(title, unit),
                        matched_by_label=roles[t][1] == "label" and roles[c][1] == "label",
                        placebo_word=has_inert_wording(arms, names[c], PLACEBO_WORD),
                        outcome_title=title, unit=unit, row=row, treatment_group=names[t], placebo_group=names[c])

        for kind, found in (("placebo-placebo", pl_rows), ("same-treatment", dup_rows)):
            if found and kind not in seen_kinds:
                row, (cells, a, b) = pick_row(found)
                controls.append(pair(row, cells, a, b, kind))
                seen_kinds.add(kind)
        if eligible and main is None:
            row, (cells, placebo, treat) = pick_row(eligible)
            largest = max(range(len(placebo)), key=lambda k: (placebo[k][0], -k))
            main = pair(row, cells, choose_treatment(treat)[2], placebo[largest][2], "main")
    if main is None:
        count["trial excluded: " + ("no primary outcome", "no primary mean with SD or SE",
                                    "no identifiable placebo group", "no eligible row with both groups")[stage]] += 1
    return main, controls


def stratum(r):
    if r["vtype"] == "change":
        return "change"
    return "final, ratio scale, positive means" if r["ratio_unit"] and r["mt"] > 0 and r["mp"] > 0 else "final, no CV"


def studies():
    manifest = json.loads((ROOT / "data" / "manifest.json").read_text(encoding="utf-8"))
    for name, meta in sorted(manifest["files"].items()):
        blob = (ROOT / "data" / "raw" / name).read_bytes()
        assert hashlib.sha256(blob).hexdigest() == meta["sha256"], "raw file changed: " + name
        yield from json.loads(gzip.decompress(blob))["studies"]


def summarise(mains, controls, count):
    out = {"flow": dict(sorted(count.items())), "eligible trials": len(mains), "arms in main pairs": 2 * len(mains),
           "sponsors": len({r["sponsor"] for r in mains})}
    for name, key in (("stratum", stratum), ("therapy area", lambda r: r["area"]), ("outcome family", lambda r: r["family"])):
        out["by " + name] = dict(Counter(key(r) for r in mains).most_common())
    out["standard errors converted"] = sum(r["se"] for r in mains)
    out["bounded scale"] = sum(r["bounded"] for r in mains)
    out["placebo or vehicle wording"] = sum(r["placebo_word"] for r in mains)
    out["both groups matched by exact arm label"] = sum(r["matched_by_label"] for r in mains)
    out["negative-control pairs"] = dict(Counter(r["kind"] for r in controls))
    return out


def main():
    count, mains, controls = Counter(), [], []
    for s in studies():
        count["trials downloaded"] += 1
        m, c = trial(s, count)
        if m:
            mains.append(m)
        controls += c
    out = summarise(mains, controls, count)
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results" / "counts.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
    if "--values" in sys.argv:
        from analyse import require_freeze
        require_freeze()
        (ROOT / "data" / "pairs.json").write_text(json.dumps(mains + controls), encoding="utf-8")
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
