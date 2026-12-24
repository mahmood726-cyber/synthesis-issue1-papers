"""One SD per trial per cell, then the distribution table. Run after download.py."""
import csv, gzip, json, math, random, re, statistics, sys
from collections import Counter, defaultdict
from pathlib import Path
from rules import (BASELINE_FRAME, MAYBE_TOTAL, NOT_A_TIME_POINT, NOT_AN_ARM, OVERLAP_MARGIN, RANGE, TOO_LARGE_FOR_CHANGE, TOTAL_COLUMN, convert, listed_n, follow_up, level_ok, outcomes_in,
                   pooled_sd, populations, setting, states_change, value_type)

ROOT = Path(__file__).resolve().parents[1]
SOURCES = {("MEAN", "Standard Deviation"): "SD", ("MEAN", "Standard Error"): "SE of mean",
           ("LEAST_SQUARES_MEAN", "Standard Error"): "SE of least squares mean"}
count = Counter()


def num(x):
    try:
        v = float(str(x).replace(",", ""))
        return v if math.isfinite(v) else None
    except ValueError:
        return None


def denom(*levels):
    """First participant denominator found, most specific level first: {groupId: n}."""
    for level in levels:
        for d in level or []:
            if d.get("units", "").lower() == "participants":
                return {c["groupId"]: num(c.get("value")) for c in d.get("counts", [])}
    return {}


def enrolled(base):
    """Participants in the baseline table: the 'Total' column, else the sum of the columns. None when not posted."""
    total = {g["id"] for g in base.get("groups", []) if g.get("title", "").strip().lower() == "total"}
    ns = denom(base.get("denoms"))
    if not ns or any(v is None for v in ns.values()):
        return None
    return sum(v for g, v in ns.items() if g in total) or sum(ns.values())


def measure_rows(measure, module_denoms, total_ids, baseline, groups=(), limit=None):
    """Yield (outcome, row dict) for every usable row of one outcome or baseline measure."""
    title, unit = measure.get("title", ""), measure.get("unitOfMeasure", "")
    skip = set(total_ids) | {g["id"] for g in measure.get("groups") or groups if NOT_AN_ARM.search(g.get("title", ""))}
    columns = measure.get("groups") or groups
    totals = {g["id"] for g in columns if TOTAL_COLUMN.search(g.get("title", ""))}
    if len(totals) < len(columns):
        skip |= totals
    for ci, cls in enumerate(measure.get("classes", [])):
        for ki, cat in enumerate(cls.get("categories", [])):
            row_title = " ".join(x for x in (cls.get("title"), cat.get("title")) if x)
            found = outcomes_in(title, row_title)
            if not found:
                continue
            if NOT_A_TIME_POINT.search(row_title):
                count["row: early withdrawal, not a planned time point"] += 1
                continue
            outcome = found[0]
            count["rows matching an outcome"] += 1
            source = SOURCES.get((measure.get("paramType"), measure.get("dispersionType")))
            if not source:
                count["row: measure or dispersion type not used"] += 1
                continue
            vtype = "baseline" if baseline else value_type(title, row_title, unit)
            if not baseline and vtype == "value" and BASELINE_FRAME.search(measure.get("timeFrame", "")):
                vtype = "baseline"
            if outcome == "HBA1C" and vtype == "percent change" and not re.search(r"percent(?:age)?[- ]change", " ".join((title, row_title, unit)), re.I):
                vtype = "change"
            conv = convert(outcome, vtype, unit)
            if not conv:
                count["row: unit not used"] += 1
                continue
            table_unit, factor = conv
            if outcome == "LDL" and table_unit == "percent":
                vtype = "percent change"
            ns = denom(cls.get("denoms"), measure.get("denoms"), module_denoms)
            measurements = cat.get("measurements", [])
            combined = {g["id"] for g in columns if MAYBE_TOTAL.search(g.get("title", ""))}
            present = [m.get("groupId") for m in measurements if ns.get(m.get("groupId")) is not None]
            summed = {g for g in combined if g in present and len(present) >= 3
                      and ns[g] == sum(ns[o] for o in present if o != g)}
            if not cls.get("denoms"):
                written = listed_n(row_title, [num(m.get("spread")) for m in measurements])
                if written == []:
                    count["row: listed participant numbers cannot be matched"] += 1
                    continue
                if written:
                    ns = {m.get("groupId"): n for m, n in zip(measurements, written)}
            arms, means, signed = [], [], []
            for m in measurements:
                gid, spread = m.get("groupId"), num(m.get("spread"))
                n = ns.get(gid)
                if gid in skip or gid in summed or spread is None or n is None:
                    continue
                if n < 10:
                    count["arm: under 10 participants"] += 1
                    continue
                sd = abs(spread) * factor * (1 if source == "SD" else math.sqrt(n))
                lo, hi = RANGE[(outcome, table_unit)]
                if not lo <= sd <= hi:
                    count["arm: outside plausible range"] += 1
                    continue
                arms.append((int(n), sd))
                if num(m.get("value")) is not None:
                    means.append(abs(num(m.get("value"))) * factor)
                    signed.append(num(m.get("value")) * factor)
            if vtype == "baseline" and source == "SE of least squares mean":
                count["row: baseline value of a model estimate"] += 1
                continue
            posted = [(m.get("value"), m.get("spread")) for m in measurements
                      if m.get("groupId") not in skip and num(m.get("spread")) is not None]
            if source != "SD" and vtype in ("value", "baseline") and len(posted) > 1 and len(set(posted)) == 1:
                count["row: one standard error repeated in every arm"] += 1
                continue
            if vtype == "change" and means and min(means) > TOO_LARGE_FOR_CHANGE.get(outcome, math.inf):
                vtype = "value"
            if vtype in ("value", "baseline") and not level_ok(outcome, table_unit, signed):
                ceiling = TOO_LARGE_FOR_CHANGE.get(outcome, math.inf)
                if (vtype == "value" and states_change(title, measure.get("timeFrame", ""), measure.get("description", ""))
                        and all(v <= ceiling for v in means)):
                    vtype = "change"
                    count["row: value re-classed as change"] += 1
                else:
                    count["row: mean not a possible level"] += 1
                    continue
            if arms and limit and sum(n for n, _ in arms) > limit * OVERLAP_MARGIN:
                count["row: more participants than the baseline table (overlapping groups)"] += 1
                continue
            if arms:
                yield outcome, {"vtype": vtype, "source": source, "unit": table_unit, "registry_unit": unit, "title": title,
                                "row": row_title, "order": (ci, ki), "arms": len(arms), "n": sum(n for n, _ in arms),
                                "sd": pooled_sd(arms), "description": measure.get("description", "")}


def trial_cells(study):
    p = study["protocolSection"]
    nct = p["identificationModule"]["nctId"]
    pops = populations(p.get("conditionsModule", {}).get("conditions", []))
    res = study.get("resultsSection", {})
    cells = {}  # (outcome, vtype, source, setting, follow-up) -> row
    limit = enrolled(res.get("baselineCharacteristicsModule", {}))
    oms = res.get("outcomeMeasuresModule", {}).get("outcomeMeasures", [])
    ranked = sorted((om for om in enumerate(oms) if om[1].get("type") in ("PRIMARY", "SECONDARY")),
                    key=lambda x: (x[1]["type"] != "PRIMARY", x[0]))
    for i, om in ranked:
        rows = defaultdict(list)
        for outcome, r in measure_rows(om, None, set(), False, limit=limit):
            fu = "not applicable" if r["vtype"] == "baseline" else follow_up(r["row"], om.get("timeFrame", ""), r["title"])
            rows[(outcome, r["vtype"], r["source"], setting(outcome, r["title"], r["description"]), fu)].append(r)
        for key, rs in rows.items():
            if key not in cells:  # first listed primary measure wins; within it, the last row
                cells[key] = dict(max(rs, key=lambda r: r["order"]), measure=f"outcome {i}", time_frame=om.get("timeFrame", ""))
    base = res.get("baselineCharacteristicsModule", {})
    total = {g["id"] for g in base.get("groups", []) if g.get("title", "").strip().lower() == "total"}
    for i, m in enumerate(base.get("measures", [])):
        for outcome, r in measure_rows(m, base.get("denoms"), total, True, base.get("groups", []), limit):
            key = (outcome, "baseline", r["source"], setting(outcome, r["title"], r["description"]), "not applicable")
            cells.setdefault(key, dict(r, measure=f"baseline {i}", time_frame="baseline"))
    return nct, pops, cells


def quantile(values, q):
    v = sorted(values)
    k = (len(v) - 1) * q
    f = math.floor(k)
    return v[f] + (v[min(f + 1, len(v) - 1)] - v[f]) * (k - f)


def main():
    rows = []
    for f in sorted((ROOT / "data" / "raw").glob("page_*.json.gz")):
        for study in json.loads(gzip.decompress(f.read_bytes()))["studies"]:
            count["studies"] += 1
            nct, pops, cells = trial_cells(study)
            if cells and not pops:
                count["trial with rows but no listed population"] += 1
            for (outcome, vtype, source, sett, fu), r in cells.items():
                rows.append({"nct": nct, "populations": pops, "outcome": outcome, "vtype": vtype, "source": source,
                             "setting": sett, "follow_up": fu, **{k: r[k] for k in (
                                 "sd", "unit", "n", "arms", "measure", "title", "row", "registry_unit", "time_frame")}})
    groups = defaultdict(list)
    for r in rows:
        for p in r["populations"]:
            groups[(r["outcome"], p, r["vtype"], r["setting"], r["follow_up"], r["source"], r["unit"])].append(r["sd"])
    table = []
    for key, v in sorted(groups.items()):
        if len(v) >= 10:
            table.append(dict(zip(("outcome", "population", "value_type", "setting", "follow_up", "source", "unit"), key),
                              trials=len(v), p10=round(quantile(v, .1), 3), q1=round(quantile(v, .25), 3),
                              median=round(statistics.median(v), 3), q3=round(quantile(v, .75), 3), p90=round(quantile(v, .9), 3)))
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "data" / "rows.json").write_text(json.dumps(rows), encoding="utf-8")
    with open(ROOT / "results" / "table.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.DictWriter(fh, table[0].keys() if table else ["outcome"])
        w.writeheader(); w.writerows(table)
    count["trial cells"] = len(rows)
    count["trials with a cell"] = len({r["nct"] for r in rows})
    count["table rows (10 or more trials)"] = len(table)
    (ROOT / "results" / "counts.json").write_text(json.dumps(dict(count), indent=1), encoding="utf-8")
    print(json.dumps(dict(count), indent=1))


if __name__ == "__main__":
    main()
