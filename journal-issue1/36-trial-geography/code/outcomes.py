"""Outcome pipeline (protocol section 5): location share s, DALY share d, ratio R, primary estimand
R(P2)/R(P1), bootstrap over lead sponsors, and the trial- and enrolment-weighted sensitivities.

NOT RUN ON REAL DATA at the time of writing: the WHO DALY file is not on disk and the human checks that
gate the analysis are not done. The functions are tested on small synthetic fixtures only (test_outcomes.py).
The enrolment-weighted sensitivity is a post hoc addition (DEVIATIONS.md D10), not in PROTOCOL.md.
"""
import argparse, csv, json, pathlib
import numpy as np

ROOT = pathlib.Path(__file__).resolve().parent.parent
LMIC_LEVELS = {"LIC", "LMC", "UMC"}  # World Bank low, lower-middle, upper-middle (includes China, Brazil)
SEED, B = 20261216, 10000


class UnmatchedCountry(SystemExit):
    pass


def income_map(wb):
    """wb: parsed worldbank_countries.json -> {iso3: level id}. Aggregates and unclassified are dropped."""
    out = {}
    for c in wb[1]:
        lvl = c["incomeLevel"]["id"]
        if c["region"]["value"] == "Aggregates" or lvl in ("", "INX", "NA"):
            continue
        out[c["id"]] = lvl
    return out


def name_map(wb):
    return {c["name"]: c["id"] for c in wb[1] if c["region"]["value"] != "Aggregates"}


def resolve_country(name, names, aliases=None):
    """Registry country name -> ISO3. Any name that cannot be matched stops the run (protocol section 5)."""
    key = (aliases or {}).get(name, name)
    if key in names:
        return names[key]
    if key in names.values():
        return key
    raise UnmatchedCountry(f"unmatched country name: {name!r}")


def placements(studies, periods, names, aliases=None):
    """Unique trial-country pairs. studies: dicts in the CT.gov v2 shape; periods: {nct: 'P1'|'P2'}."""
    rows = []
    for s in studies:
        p = s["protocolSection"]
        nct = p["identificationModule"]["nctId"]
        if nct not in periods:
            continue
        isos = sorted({resolve_country(l["country"], names, aliases)
                       for l in p.get("contactsLocationsModule", {}).get("locations", []) if l.get("country")})
        enrol = p.get("designModule", {}).get("enrollmentInfo", {}).get("count")
        sponsor = p["sponsorCollaboratorsModule"]["leadSponsor"]["name"]
        for iso in isos:
            rows.append({"nct": nct, "period": periods[nct], "sponsor": sponsor, "iso3": iso, "enrol": enrol})
    return rows


def _weights(rows, mode, in_set):
    """Weight per placement. placement: 1 each. trial: each trial totals 1 over its countries in the set.
    enrolment: each trial totals its enrolment (post hoc; trials with missing enrolment get 0 and are counted)."""
    n_in = {}
    for r in rows:
        if r["iso3"] in in_set:
            n_in[r["nct"]] = n_in.get(r["nct"], 0) + 1
    w = []
    for r in rows:
        if r["iso3"] not in in_set:
            w.append(0.0)
        elif mode == "placement":
            w.append(1.0)
        elif mode == "trial":
            w.append(1.0 / n_in[r["nct"]])
        elif mode == "enrolment":
            w.append(float(r["enrol"] or 0) / n_in[r["nct"]])
        else:
            raise ValueError(mode)
    return w


def daly_share(dalys, income):
    """d: LMIC share of DALYs over countries that are in both files. Zero total stops the run."""
    cs = [c for c in dalys if c in income]
    tot = sum(dalys[c] for c in cs)
    if not cs or tot <= 0:
        raise ValueError("no DALYs in the country set (zero or empty)")
    return sum(dalys[c] for c in cs if income[c] in LMIC_LEVELS) / tot


def by_sponsor(rows, income, dalys, mode="placement"):
    """Per-sponsor (LMIC weight, total weight) arrays within the country set, plus left-out placements."""
    in_set = {c for c in income if c in dalys}
    left_out = sorted({r["iso3"] for r in rows if r["iso3"] not in in_set})
    w = _weights(rows, mode, in_set)
    agg = {}
    for r, wi in zip(rows, w):
        a = agg.setdefault(r["sponsor"], [0.0, 0.0])
        a[1] += wi
        if r["iso3"] in in_set and income[r["iso3"]] in LMIC_LEVELS:
            a[0] += wi
    arr = np.array([agg[k] for k in sorted(agg)], dtype=float).reshape(-1, 2)
    return arr, left_out


def ratio(lm, tot, d):
    if d <= 0:
        raise ValueError("d is zero: R undefined")
    return float("nan") if tot <= 0 else (lm / tot) / d


def estimate(rows_by_period, income, dalys_by_period, mode="placement", boot=B, seed=SEED):
    """Point estimates and sponsor-bootstrap percentile intervals for s, R (each period) and R2/R1."""
    ds = {p: daly_share(dalys_by_period[p], income) for p in ("P1", "P2")}
    arr, left = {}, {}
    for p in ("P1", "P2"):
        arr[p], left[p] = by_sponsor(rows_by_period[p], income, dalys_by_period[p], mode)
    out = {"mode": mode, "d": ds, "left_out_countries": left}
    for p in ("P1", "P2"):
        lm, tot = arr[p].sum(axis=0) if len(arr[p]) else (0.0, 0.0)
        out[p] = {"s": lm / tot if tot > 0 else float("nan"), "R": ratio(lm, tot, ds[p]),
                  "n_sponsors": int(len(arr[p])),
                  "top_sponsor_share": float(arr[p][:, 1].max() / tot) if tot > 0 else float("nan")}
    r1, r2 = out["P1"]["R"], out["P2"]["R"]
    out["primary"] = r2 / r1 if r1 and r1 == r1 and r2 == r2 else float("nan")
    rng = np.random.default_rng(seed)
    reps = {"s1": [], "s2": [], "R1": [], "R2": [], "ratio": []}
    for _ in range(boot):
        vals = {}
        for p in ("P1", "P2"):
            a = arr[p]
            n = len(a)
            if n == 0:
                vals[p] = (float("nan"), float("nan"))
                continue
            c = rng.multinomial(n, np.full(n, 1.0 / n))
            lm, tot = c @ a[:, 0], c @ a[:, 1]
            vals[p] = (lm / tot, (lm / tot) / ds[p]) if tot > 0 else (float("nan"), float("nan"))
        reps["s1"].append(vals["P1"][0]); reps["s2"].append(vals["P2"][0])
        reps["R1"].append(vals["P1"][1]); reps["R2"].append(vals["P2"][1])
        reps["ratio"].append(vals["P2"][1] / vals["P1"][1] if vals["P1"][1] > 0 else float("nan"))
    ci = {}
    for k, v in reps.items():
        v = np.array(v)
        ok = v[~np.isnan(v)]
        ci[k] = {"lo": float(np.percentile(ok, 2.5)) if len(ok) else float("nan"),
                 "hi": float(np.percentile(ok, 97.5)) if len(ok) else float("nan"),
                 "failed_replicates": int(np.isnan(v).sum())}
    out["bootstrap"] = ci
    return out


def load_dalys(path, year):
    """WHO file in long form: columns iso3, year, dalys. Missing file, column or year stops the run."""
    path = pathlib.Path(path)
    if not path.exists():
        raise SystemExit(f"WHO DALY file not found: {path}")
    with open(path, newline="", encoding="utf-8") as fh:
        rd = csv.DictReader(fh)
        if not {"iso3", "year", "dalys"} <= set(rd.fieldnames or []):
            raise SystemExit("WHO file needs columns iso3, year, dalys")
        out = {r["iso3"]: float(r["dalys"]) for r in rd if int(r["year"]) == year}
    if not out:
        raise SystemExit(f"no rows for year {year}")
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--who", required=True, help="CSV: iso3,year,dalys (cardiovascular, all ages, both sexes)")
    ap.add_argument("--aliases", help="optional CSV: registry_name,world_bank_name")
    ap.add_argument("--checks-done", action="store_true",
                    help="assert the human checks (protocol section 6) were done and passed")
    a = ap.parse_args()
    if not a.checks_done:
        raise SystemExit("refusing to run: the human checks gate the analysis (PROTOCOL.md section 6)")
    import build_cohort as bc
    wb = json.loads((bc.SNAP / "worldbank_countries.json").read_text(encoding="utf-8"))
    aliases = {}
    if a.aliases:
        with open(a.aliases, newline="", encoding="utf-8") as fh:
            aliases = {r["registry_name"]: r["world_bank_name"] for r in csv.DictReader(fh)}
    _, studies = bc.load_snapshot()
    inc = {r["nct_id"]: r["period"] for r in csv.DictReader(open(bc.OUT / "included.csv", encoding="utf-8"))}
    rows = placements(studies["base"], inc, name_map(wb), aliases)
    rbp = {p: [r for r in rows if r["period"] == p] for p in ("P1", "P2")}
    income = income_map(wb)
    dal = {"P1": load_dalys(a.who, 2015), "P2": load_dalys(a.who, 2022)}
    res = {m: estimate(rbp, income, dal, m) for m in ("placement", "trial", "enrolment")}
    (bc.OUT / "outcomes.json").write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
