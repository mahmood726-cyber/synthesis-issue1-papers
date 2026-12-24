"""Analysis (protocol section 8) and, once the human sheets are filled, linkage correction (section 7)."""
import collections, csv, gzip, hashlib, json, math
import openpyxl
import sponsor_country
import numpy as np, pandas as pd
from lifelines import KaplanMeierFitter
from common import NAMES
from outcomes import build
from trials import add_months, parse_date, ROOT
CLASS_GROUP = {"INDUSTRY": "Industry", "NIH": "US federal", "FED": "US federal", "OTHER_GOV": "Other government",
               "OTHER": "Academic and other", "NETWORK": "Academic and other", "INDIV": "Academic and other", "UNKNOWN": "Academic and other"}
GROUPS = ["Industry", "US federal", "Other government", "Academic and other"]
IND, ACA = "Industry", "Academic and other"
OUTCOMES = ["P", "S1", "S3", "S4"]
Z = 1.959963984540054

def wilson(x, n):
    if n == 0: return None
    p = x / n; d = 1 + Z * Z / n
    c = (p + Z * Z / (2 * n)) / d; h = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / d
    return {"x": x, "n": n, "pct": 100 * p, "lo": 100 * (c - h), "hi": 100 * (c + h)}

def table(ts, keys=OUTCOMES):
    out = {}
    for g in GROUPS + ["All"]:
        s = [t for t in ts if g == "All" or t["group"] == g]
        out[g] = {k: wilson(sum(t[k] for t in s), len(s)) for k in keys}
        out[g]["n"] = len(s)
    return out

def contrast(ts, key="P", boot=True):
    """Risk difference industry minus academic/other, standardised to the pooled US-site distribution of the two groups."""
    two = [t for t in ts if t["group"] in (IND, ACA)]
    n = {(g, u): 0 for g in (IND, ACA) for u in (False, True)}; x = dict(n)
    for t in two:
        n[t["group"], t["us"]] += 1; x[t["group"], t["us"]] += bool(t[key])
    res = {"strata": {}}
    for u, lab in ((False, "no US site"), (True, "US site")):
        a, b = wilson(x[IND, u], n[IND, u]), wilson(x[ACA, u], n[ACA, u])
        res["strata"][lab] = {"industry": a, "academic": b, "rd": a["pct"] - b["pct"] if a and b else None}
    ni, na = n[IND, False] + n[IND, True], n[ACA, False] + n[ACA, True]
    if not ni or not na: return res
    res["crude_rd"] = 100 * ((x[IND, False] + x[IND, True]) / ni - (x[ACA, False] + x[ACA, True]) / na)
    used = [u for u in (False, True) if n[IND, u] + n[ACA, u]]
    w = {u: (n[IND, u] + n[ACA, u]) / len(two) for u in used}
    if any(not n[g, u] for g in (IND, ACA) for u in used): return res
    res["std_rd"] = 100 * sum(w[u] * (x[IND, u] / n[IND, u] - x[ACA, u] / n[ACA, u]) for u in used)
    if not boot: return res
    names = sorted({t["sponsor"] for t in two}); ix = {s: i for i, s in enumerate(names)}
    N = np.zeros((len(names), 4)); X = np.zeros((len(names), 4))
    for t in two:
        c = 2 * (t["group"] == ACA) + int(t["us"])
        N[ix[t["sponsor"]], c] += 1; X[ix[t["sponsor"]], c] += bool(t[key])
    rng = np.random.default_rng(20261216)
    draws, dropped = [], 0
    for _ in range(10000):
        m = np.bincount(rng.integers(0, len(names), len(names)), minlength=len(names))
        bn, bx = m @ N, m @ X
        uu = [int(u) for u in used]
        if any(bn[u] == 0 or bn[2 + u] == 0 for u in uu): dropped += 1; continue
        tot = sum(bn[u] + bn[2 + u] for u in uu)
        draws.append(100 * sum((bn[u] + bn[2 + u]) / tot * (bx[u] / bn[u] - bx[2 + u] / bn[2 + u]) for u in uu))
    res["lo"], res["hi"] = np.percentile(draws, [2.5, 97.5]).tolist()
    res["sponsors"] = len(names); res["dropped_replicates"] = dropped
    return res

def standardised(ts, key, stratum, boot=True, to="pooled"):
    """Post hoc. Industry minus academic/other, standardised to the distribution over the strata in which both groups occur of
    the two groups together (to="pooled"), of the industry trials (to="industry") or of the academic/other trials (to="academic").
    Trials in strata with only one group are left out, in the estimate and in each bootstrap sample."""
    two = [t for t in ts if t["group"] in (IND, ACA)]
    levels = sorted({stratum(t) for t in two}); at = {v: i for i, v in enumerate(levels)}
    names = sorted({t["sponsor"] for t in two}); ix = {s: i for i, s in enumerate(names)}
    N = np.zeros((len(names), len(levels), 2)); X = np.zeros_like(N)
    for t in two:
        c = ix[t["sponsor"]], at[stratum(t)], int(t["group"] == ACA)
        N[c] += 1; X[c] += bool(t[key])
    def estimate(n, x):
        ok = (n[:, 0] > 0) & (n[:, 1] > 0)
        if not ok.any(): return None
        n, x = n[ok], x[ok]
        w = n.sum(1) if to == "pooled" else n[:, 0 if to == "industry" else 1]
        return 100 * float((w * (x[:, 0] / n[:, 0] - x[:, 1] / n[:, 1])).sum() / w.sum())
    n, x = N.sum(0), X.sum(0)
    ok = (n[:, 0] > 0) & (n[:, 1] > 0)
    res = {"rd": estimate(n, x), "industry_trials": int(n[ok, 0].sum()), "academic_trials": int(n[ok, 1].sum()),
           "left_out_trials": int(n[~ok].sum()), "strata": int(ok.sum())}
    if not boot: return res
    rng = np.random.default_rng(20261216)
    flatN, flatX = N.reshape(len(names), -1), X.reshape(len(names), -1)
    draws = []
    for _ in range(10000):
        m = np.bincount(rng.integers(0, len(names), len(names)), minlength=len(names))
        e = estimate((m @ flatN).reshape(len(levels), 2), (m @ flatX).reshape(len(levels), 2))
        if e is not None: draws.append(e)
    res["lo"], res["hi"] = np.percentile(draws, [2.5, 97.5]).tolist()
    return res

CASE_MIX = [("us", "US site (pre-specified, primary)", lambda t: True, lambda t: (t["us"],)),
    ("us_out", "US site and any site outside sub-Saharan Africa", lambda t: True, lambda t: (t["us"], t["outside"])),
    ("us_phase", "US site and phase (all levels)", lambda t: True, lambda t: (t["us"], t["phase"])),
    ("us_na", "US site and phase not applicable (yes or no)", lambda t: True, lambda t: (t["us"], t["phase"] == "NA")),
    ("us_out_na", "US site, outside sub-Saharan Africa and phase not applicable", lambda t: True, lambda t: (t["us"], t["outside"], t["phase"] == "NA")),
    ("us_out_phase", "US site, outside sub-Saharan Africa and phase (all levels)", lambda t: True, lambda t: (t["us"], t["outside"], t["phase"])),
    ("us_year", "US site and completion year", lambda t: True, lambda t: (t["us"], t["pcd"].year)),
    ("us_out_na_year", "US site, outside sub-Saharan Africa, phase not applicable and completion year", lambda t: True, lambda t: (t["us"], t["outside"], t["phase"] == "NA", t["pcd"].year)),
    ("us_out_phase_year", "US site, outside sub-Saharan Africa, phase (all levels) and completion year", lambda t: True, lambda t: (t["us"], t["outside"], t["phase"], t["pcd"].year)),
    ("in_na", "Only trials with phase not applicable, US site", lambda t: t["phase"] == "NA", lambda t: (t["us"],)),
    ("no_na", "Only trials with a drug-trial phase, US site", lambda t: t["phase"] != "NA", lambda t: (t["us"],))]

def case_mix(ts):
    out = {}
    for k, label, keep, stratum in CASE_MIX:
        out[k] = {"label": label, **standardised([t for t in ts if keep(t)], "P", stratum)}
    return out

AFRICA_ONLY = [("crude", "not adjusted (crude)", lambda t: ()),
    ("phase", "phase (all levels)", lambda t: (t["phase"],)),
    ("na", "phase not applicable (yes or no)", lambda t: (t["phase"] == "NA",)),
    ("year", "completion year", lambda t: (t["pcd"].year,)),
    ("na_year", "phase not applicable and completion year", lambda t: (t["phase"] == "NA", t["pcd"].year)),
    ("phase_year", "phase (all levels) and completion year", lambda t: (t["phase"], t["pcd"].year))]

def africa_only(ts):
    """Post hoc (17 December 2026). Trials with sites only in sub-Saharan Africa. None can have a US site, so the pre-specified
    standardisation changes nothing there and its result is the crude difference."""
    s = [t for t in ts if not t["outside"]]
    two = [t for t in s if t["group"] in (IND, ACA)]
    kinds = (("drug", lambda t: t["phase"] != "NA"), ("na", lambda t: t["phase"] == "NA"))
    return {"trials": len(s), "us_site": sum(t["us"] for t in s),
            "by_phase": {g: {k: wilson(sum(t["P"] for t in two if t["group"] == g and f(t)), sum(t["group"] == g and f(t) for t in two)) for k, f in kinds} for g in (IND, ACA)},
            "adjusted": {k: {"label": label, **standardised(s, "P", stratum)} for k, label, stratum in AFRICA_ONLY},
            "regression": regression(s)}

def weighting(ts):
    """Post hoc (17 December 2026). Every standardised difference again, weighted to the industry trials and to the academic/other trials."""
    specs = {k: (keep, stratum) for k, _, keep, stratum in CASE_MIX}
    specs.update({"africa_" + k: (lambda t: not t["outside"], stratum) for k, _, stratum in AFRICA_ONLY if k != "crude"})
    specs["africa_drug_by_phase"] = (lambda t: not t["outside"] and t["phase"] != "NA", lambda t: (t["phase"],))
    return {k: {to: standardised([t for t in ts if keep(t)], "P", stratum, to=to) for to in ("industry", "academic")} for k, (keep, stratum) in specs.items()}

def africa_extra(ts):
    """Post hoc (17 December 2026). Region-only trials: the difference within each kind of trial, and its dependence on large industry sponsors."""
    s = [t for t in ts if not t["outside"]]
    drug = [t for t in s if t["phase"] != "NA"]
    n = collections.Counter(t["sponsor"] for t in s if t["group"] == IND)
    top = [v for v, _ in sorted(n.items(), key=lambda kv: (-kv[1], kv[0]))[:5]]
    without = lambda out: standardised([t for t in s if t["sponsor"] not in out], "P", lambda t: ())
    return {"within": {"drug": standardised(drug, "P", lambda t: ()), "na": standardised([t for t in s if t["phase"] == "NA"], "P", lambda t: ()),
                       "drug_by_phase": standardised(drug, "P", lambda t: (t["phase"],))},
            "largest": {"trials": n[top[0]], "posted": sum(t["P"] for t in s if t["sponsor"] == top[0] and t["group"] == IND), "left_out": without(top[:1])},
            "five_left_out": {"trials_of_five": sum(n[v] for v in top), **without(top)},
            "drug_largest_left_out": standardised([t for t in drug if t["sponsor"] != top[0]], "P", lambda t: ()),
            "sponsor_weighted": sponsor_weighted(s)}

def interaction(ts):
    """Post hoc (17 December 2026). Region-only trials, industry minus academic/other: the crude difference among trials with a
    drug-development phase minus that among trials with phase "not applicable", with and without the industry sponsor that has most
    region-only trials. Lead sponsors are resampled once per sample across both kinds of trial."""
    s = [t for t in ts if not t["outside"] and t["group"] in (IND, ACA)]
    n = collections.Counter(t["sponsor"] for t in s if t["group"] == IND)
    largest = sorted(n, key=lambda v: (-n[v], v))[0]
    def estimate(sub):
        names = sorted({t["sponsor"] for t in sub}); ix = {v: i for i, v in enumerate(names)}
        N = np.zeros((len(names), 4)); X = np.zeros_like(N)  # drug industry, drug academic, NA industry, NA academic
        for t in sub:
            c = 2 * (t["phase"] == "NA") + (t["group"] == ACA)
            N[ix[t["sponsor"]], c] += 1; X[ix[t["sponsor"]], c] += bool(t["P"])
        def diff(nn, xx):
            r = xx / nn
            return 100 * float(r[0] - r[1]), 100 * float(r[2] - r[3])
        drug, na = diff(N.sum(0), X.sum(0))
        rng = np.random.default_rng(20261216)
        draws, dropped = [], 0
        for _ in range(10000):
            m = np.bincount(rng.integers(0, len(names), len(names)), minlength=len(names))
            bn = m @ N
            if not bn.all(): dropped += 1; continue
            a, b = diff(bn, m @ X); draws.append(a - b)
        lo, hi = np.percentile(draws, [2.5, 97.5]).tolist()
        return {"drug": drug, "na": na, "rd": drug - na, "lo": lo, "hi": hi, "dropped_replicates": dropped, "trials": len(sub)}
    return {"all": estimate(s), "largest_left_out": estimate([t for t in s if t["sponsor"] != largest])}

def by_posting_date(ts):
    """Results first posted (made public), not submitted, within 12 and 36 months of primary completion."""
    out = {}
    for g in GROUPS + ["All"]:
        s = [t for t in ts if g in ("All", t["group"])]
        out[g] = {k: wilson(sum(bool(t["has_results"] and t["posted"] and t["posted"] <= add_months(t["pcd"], m)) for t in s), len(s)) for k, m in (("P", 36), ("S1", 12))}
    return out

def sponsor_weighted(ts):
    """Post hoc (17 December 2026). Each lead sponsor counts once: the mean over sponsors of the share of its trials with results."""
    out = {}
    for g in (IND, ACA):
        by = collections.defaultdict(list)
        for t in ts:
            if t["group"] == g: by[t["sponsor"]].append(t["P"])
        out[g] = {"sponsors": len(by), "pct": 100 * sum(sum(v) / len(v) for v in by.values()) / len(by)}
    return out

def excluded_rows(ts):
    """Post hoc. Trials left out by the status rule, from the later snapshot (data/raw_ctgov_excluded)."""
    man = json.loads((ROOT / "data/raw_ctgov_excluded/manifest.json").read_text(encoding="utf-8"))
    recs = {}
    for f in man["responses"]:
        raw = gzip.decompress((ROOT / "data/raw_ctgov_excluded" / f["file"]).read_bytes())
        assert hashlib.sha256(raw).hexdigest() == f["sha256_uncompressed"], f["file"]
        for st in json.loads(raw)["studies"]:
            recs[st["protocolSection"]["identificationModule"]["nctId"]] = st
    have = {t["nct"] for t in ts}
    extra, overlap, no_country, zero = [], 0, 0, 0
    for nct, st in sorted(recs.items()):
        if nct in have: overlap += 1; continue
        ps = st["protocolSection"]; sm = ps["statusModule"]; dm = ps.get("designModule", {})
        countries = [l.get("country") for l in ps.get("contactsLocationsModule", {}).get("locations", [])]
        if not any(c in NAMES for c in countries): no_country += 1; continue
        n = dm.get("enrollmentInfo", {}).get("count")
        if n == 0: zero += 1; continue
        sp = ps.get("sponsorCollaboratorsModule", {}).get("leadSponsor", {})
        pcd = parse_date(sm["primaryCompletionDateStruct"]["date"])
        submitted = parse_date(sm.get("resultsFirstSubmitDate"))
        extra.append(dict(nct=nct, status=sm["overallStatus"], actual=sm["primaryCompletionDateStruct"].get("type") == "ACTUAL",
            sponsor=sp.get("name", ""), group=CLASS_GROUP[sp.get("class", "UNKNOWN")], us="United States" in countries,
            pcd=pcd, submitted=submitted, P=bool(st.get("hasResults") and submitted and submitted <= add_months(pcd, 36))))
    meta = {"snapshot": man["api"], "fetched_utc": man["fetched_utc"], "retrieved": len(recs), "in_cohort_already": overlap, "no_exact_country": no_country,
        "zero_enrolment": zero}
    return meta, extra

def excluded_summary(ts, extra):
    """Counts by status and the sensitivity analyses that add these trials back."""
    def counts(s):
        return {g: {"n": sum(g == "All" or t["group"] == g for t in s), "posted36": sum(t["P"] for t in s if g == "All" or t["group"] == g)} for g in GROUPS + ["All"]}
    def variant(add):
        s = ts + add
        return {"added": len(add), "trials": len(s), "outcomes": {g: wilson(sum(t["P"] for t in s if g in ("All", t["group"])), sum(g in ("All", t["group"]) for t in s)) for g in GROUPS + ["All"]}, "contrast": contrast(s)}
    main_two = [t for t in extra if t["status"] in ("UNKNOWN", "ACTIVE_NOT_RECRUITING")]
    return {"eligible_otherwise": len(extra),
        "by_status": {k: counts([t for t in extra if t["status"] == k]) for k in sorted({t["status"] for t in extra})},
        "actual_date": {k: sum(t["actual"] for t in extra if t["status"] == k) for k in sorted({t["status"] for t in extra})},
        "unknown_active_actual": variant([t for t in main_two if t["actual"]]),
        "unknown_active_any": variant(main_two),
        "all_any": variant(extra)}

def characteristics(ts):
    """Table 1."""
    out = {}
    for g in GROUPS + ["All"]:
        s = [t for t in ts if g == "All" or t["group"] == g]
        def c(f): k = sum(bool(f(t)) for t in s); return {"x": k, "pct": 100 * k / len(s)}
        q = np.percentile([t["enrol"] for t in s if t["enrol"] is not None], [25, 50, 75]).tolist()
        out[g] = {"n": len(s), "sponsors": len({t["sponsor"] for t in s}), "us": c(lambda t: t["us"]),
            "rand": c(lambda t: t["allocation"] == "RANDOMIZED"), "terminated": c(lambda t: t["status"] == "TERMINATED"),
            "multi_ssa": c(lambda t: t["ssa_n"] > 1), "outside": c(lambda t: t["outside"]), "after_rule": c(lambda t: t["pcd"].isoformat() >= "2017-01-18"),
            "fda_yes": c(lambda t: t["fda"] == "yes"), "fda_no": c(lambda t: t["fda"] == "no"), "fda_nr": c(lambda t: t["fda"] == "not recorded"),
            "phase": {p: c(lambda t: t["phase"] == p) for p in ["EARLY_PHASE1", "PHASE1", "PHASE1/PHASE2", "PHASE2", "PHASE2/PHASE3", "PHASE3", "PHASE4", "NA"]},
            "enrol_q1": q[0], "enrol_median": q[1], "enrol_q3": q[2], "year_median": float(np.median([t["pcd"].year for t in s]))}
    return out

def completeness(ts, snapshot):
    """Missing and imprecise data, and follow-up from primary completion to the snapshot."""
    fu = [(snapshot - t["pcd"]).days / 30.4375 for t in ts]
    return {"enrolment_missing": sum(t["enrol"] is None for t in ts), "fda_not_recorded": sum(t["fda"] == "not recorded" for t in ts),
        "completion_month_only": sum(len(t["pcd_raw"]) == 7 for t in ts), "phase_not_applicable": sum(t["phase"] == "NA" for t in ts),
        "results_without_submission_date": sum(t["has_results"] and not t["submitted"] for t in ts),
        "follow_up_months_min": min(fu), "follow_up_months_median": float(np.median(fu)), "follow_up_months_max": max(fu)}

def sponsor_bootstrap(ts, key, draws=10000):
    """Post hoc. 95% percentile interval for a percentage, resampling lead sponsors (trials of one sponsor stay together)."""
    names = sorted({t["sponsor"] for t in ts}); ix = {s: i for i, s in enumerate(names)}
    n = np.zeros(len(names)); x = np.zeros(len(names))
    for t in ts:
        n[ix[t["sponsor"]]] += 1; x[ix[t["sponsor"]]] += bool(t[key])
    rng = np.random.default_rng(20261216)
    m = rng.multinomial(len(names), np.full(len(names), 1 / len(names)), size=draws)
    lo, hi = np.percentile(100 * (m @ x) / (m @ n), [2.5, 97.5]).tolist()
    return {"lo": lo, "hi": hi, "sponsors": len(names)}

def km_bootstrap(ts, snapshot, months=(12, 36, 60), draws=10000):
    """Post hoc. The same resampling for the Kaplan-Meier cumulative percentage with results submitted."""
    event = [bool(t["has_results"] and t["submitted"]) for t in ts]
    time = np.array([max(0, ((t["submitted"] if e else snapshot) - t["pcd"]).days) / 30.4375 for t, e in zip(ts, event)])
    names = sorted({t["sponsor"] for t in ts}); ix = {s: i for i, s in enumerate(names)}
    times, at = np.unique(time, return_inverse=True)
    D = np.zeros((len(names), len(times))); N = np.zeros_like(D)
    for t, e, k in zip(ts, event, at):
        N[ix[t["sponsor"]], k] += 1; D[ix[t["sponsor"]], k] += e
    rng = np.random.default_rng(20261216)
    m = rng.multinomial(len(names), np.full(len(names), 1 / len(names)), size=draws).astype(float)
    d, n = m @ D, m @ N
    risk = np.cumsum(n[:, ::-1], axis=1)[:, ::-1]
    surv = np.cumprod(1 - np.divide(d, risk, out=np.zeros_like(d), where=risk > 0), axis=1)
    out = {}
    for mth in months:
        k = np.searchsorted(times, mth, side="right") - 1
        lo, hi = np.percentile(100 * (1 - surv[:, k]), [2.5, 97.5]).tolist()
        out[str(mth)] = {"lo": lo, "hi": hi}
    return out

def proportions_clustered(ts, snapshot):
    out = {}
    for g in GROUPS + ["All"]:
        s = [t for t in ts if g == "All" or t["group"] == g]
        out[g] = {"P": sponsor_bootstrap(s, "P"), "S1": sponsor_bootstrap(s, "S1"), "km": km_bootstrap(s, snapshot)}
    return out

def concentration(ts, group="US federal"):
    s = [t for t in ts if t["group"] == group]
    n = collections.Counter(t["sponsor"] for t in s)
    two = [k for k, _ in sorted(n.items(), key=lambda kv: (-kv[1], kv[0]))[:2]]
    return {"sponsors": len(n), "trials": len(s), "top_two": [{"trials": n[k], "posted": sum(t["P"] for t in s if t["sponsor"] == k)} for k in two]}

def location(ts):
    """Post hoc. Posting by location of the academic and other lead sponsor, once a person has verified every row."""
    if not sponsor_country.SHEET.exists(): return {"status": "pending", "filled": 0, "rows": 0}
    r = sponsor_country.read()
    if r["status"] != "done": return r
    where = r.pop("location")
    two = [t for t in ts if t["group"] == ACA]
    r["groups"] = {}
    for c in sponsor_country.CATEGORIES:
        s = [t for t in two if where[t["sponsor"]] == c]
        r["groups"][c] = {"sponsors": len({t["sponsor"] for t in s}), "trials": len(s)}
        if s:
            r["groups"][c].update(P=wilson(sum(t["P"] for t in s), len(s)), P_boot=sponsor_bootstrap(s, "P"),
                                  S1=wilson(sum(t["S1"] for t in s), len(s)), us=sum(t["us"] for t in s))
    return r

def poisson_cluster(X, y, groups):
    """Poisson log-link fit by Newton steps, with a cluster-robust (sandwich) covariance and small-sample factor G/(G-1) x (N-1)/(N-K)."""
    beta = np.zeros(X.shape[1]); beta[0] = math.log(y.mean())  # column 0 is the constant
    converged = False
    for _ in range(100):
        mu = np.exp(X @ beta)
        step = np.linalg.solve(X.T @ (X * mu[:, None]), X.T @ (y - mu))
        beta += step
        if np.abs(step).max() < 1e-10: converged = True; break
    mu = np.exp(X @ beta)
    bread = np.linalg.inv(X.T @ (X * mu[:, None]))
    G, (N, K) = int(groups.max()) + 1, X.shape
    U = np.zeros((G, K)); np.add.at(U, groups, X * (y - mu)[:, None])
    return beta, bread @ (U.T @ U) @ bread * G / (G - 1) * (N - 1) / (N - K), converged

def regression(ts, outside=False):
    d = pd.DataFrame([t for t in ts if t["enrol"] is not None])
    X = pd.DataFrame({"const": 1.0}, index=d.index)
    def dummy(col, ref, prefix):
        for lv in sorted(d[col].unique()):
            if lv != ref: X[f"{prefix}: {lv}"] = (d[col] == lv).astype(float)
    dummy("group", ACA, "Sponsor")
    X["US site"] = d["us"].astype(float)
    dummy("phase", "NA", "Phase")
    X["Log enrolment (per unit)"] = np.log(d["enrol"].astype(float))
    X["Completion year (per year)"] = [p.year - 2015 for p in d["pcd"]]
    X["More than one country"] = [float(len(c) > 1) for c in d["countries"]]
    X["Terminated"] = (d["status"] == "TERMINATED").astype(float)
    if outside: X["Any site outside sub-Saharan Africa"] = d["outside"].astype(float)
    X = X.loc[:, (X != 0).any()]  # a term that no trial has (a US site, among trials run only in the region) is dropped
    names, groups = list(X.columns), pd.factorize(d["sponsor"])[0]
    beta, cov, converged = poisson_cluster(X.to_numpy(float), d["P"].to_numpy(float), groups)
    se = np.sqrt(np.diag(cov))
    return {"n": len(d), "events": int(d["P"].sum()), "sponsors": int(groups.max() + 1), "converged": converged,
            "terms": {k: {"rr": float(np.exp(beta[i])), "lo": float(np.exp(beta[i] - Z * se[i])), "hi": float(np.exp(beta[i] + Z * se[i])),
                          "n": int((X[k] != 0).sum()), "events": int(d["P"][X[k] != 0].sum())} for i, k in enumerate(names) if k != "const"}}

def km(ts, snapshot):
    out, curves = {}, {}
    for g in GROUPS:
        s = [t for t in ts if t["group"] == g]
        event = [bool(t["has_results"] and t["submitted"]) for t in s]
        time = [max(0, ((t["submitted"] if e else snapshot) - t["pcd"]).days) / 30.4375 for t, e in zip(s, event)]
        f = KaplanMeierFitter().fit(time, event)
        ci = f.confidence_interval_
        at = {}
        for m in (12, 36, 60):
            row = ci[ci.index <= m].iloc[-1]
            at[str(m)] = {"pct": 100 * (1 - float(f.predict(m))), "lo": 100 * (1 - float(row.iloc[1])), "hi": 100 * (1 - float(row.iloc[0]))}
        med = float(f.median_survival_time_)
        out[g] = {"n": len(s), "at_risk": {str(m): sum(v >= m for v in time) for m in range(0, 97, 12)}, "events": sum(event), "negative_times_set_to_zero": sum(bool(e and t["submitted"] < t["pcd"]) for t, e in zip(s, event)),
                  "median_months": med if math.isfinite(med) else None, "at": at}
        curves[g] = [(float(i), 1 - float(v)) for i, v in zip(f.survival_function_.index, f.survival_function_.iloc[:, 0])]
    return out, curves

def read_sheet(folder, name, tab, col):
    ws = openpyxl.load_workbook(folder / name, read_only=True)[tab]
    rows = ws.iter_rows(values_only=True)
    head = list(next(rows))
    out = [dict(zip(head, r)) for r in rows if r and r[1]]
    return out, [str(r[col] or "").strip().lower() for r in out]

def correction(ts, folder=ROOT / "linkage_check"):
    """AMENDMENT_1.md: only the 'neither' share (S4) is corrected; values are given for industry, non-industry and all."""
    pr, pv = read_sheet(folder, "Part1_linkage_check.xlsx", "A_trials", "ANSWER (yes / no / unsure)")
    rr, rv = [], []
    for name in ("Part1_linkage_check.xlsx", "Part2_linkage_check.xlsx"):
        r, v = read_sheet(folder, name, "B_search", "ANSWER (found / not found / unsure)"); rr += r; rv += v
    if len(pv) != 40 or len(rv) != 52: raise SystemExit("unexpected number of rows in the linkage workbooks")
    if not all(v in ("yes", "no", "unsure") for v in pv) or not all(v in ("found", "not found", "unsure") for v in rv):
        return {"status": "pending", "precision_filled": sum(bool(v) for v in pv), "precision_n": len(pv), "recall_filled": sum(bool(v) for v in rv), "recall_n": len(rv)}
    by = {t["nct"]: t for t in ts}
    out = {"status": "done", "precision_unsure": pv.count("unsure"), "scenarios": {}}
    xf, nf = pv.count("no") + pv.count("unsure"), len(pv)  # an unsure precision row is not a confirmed link
    for scen, hit in (("unsure as not found", ("found",)), ("unsure as found", ("found", "unsure"))):
        miss = {}
        for lab, is_ind in (("Industry", True), ("Non-industry", False)):
            v = [val for r, val in zip(rr, rv) if (by[r["trial number"]]["group"] == IND) == is_ind]
            miss[lab] = (sum(x in hit for x in v), len(v))
        rng = np.random.default_rng(20261217)
        f = rng.beta(xf + .5, nf - xf + .5, 10000)
        m = {k: rng.beta(x + .5, n - x + .5, 10000) for k, (x, n) in miss.items()}
        res = {"false_link": wilson(xf, nf), "missed": {k: wilson(*v) for k, v in miss.items()}, "groups": {}}
        for g in ("Industry", "Non-industry", "All"):
            parts = [(k, [t for t in ts if (t["group"] == IND) == (k == "Industry")]) for k in miss if g in ("All", k)]
            total = sum(len(sub) for _, sub in parts)
            pt = up = low = 0.0; draws = np.zeros(10000)
            for k, sub in parts:
                share = len(sub) / total
                s4 = np.mean([t["S4"] for t in sub]); lnp = np.mean([t["S3"] and not t["P"] for t in sub])
                fp, mm = xf / nf, miss[k][0] / miss[k][1]
                pt += share * (s4 * (1 - mm) + fp * lnp); up += share * (s4 + fp * lnp); low += share * s4 * (1 - mm)
                draws += share * (s4 * (1 - m[k]) + f * lnp)
            res["groups"][g] = {"pct": 100 * float(pt), "lo": 100 * float(np.percentile(draws, 2.5)), "hi": 100 * float(np.percentile(draws, 97.5)),
                                "no_missed_articles": 100 * float(up), "no_false_links": 100 * float(low)}
        out["scenarios"][scen] = res
    return out

def posthoc(ts):
    """Post hoc (16 December 2026): leave out the five industry lead sponsors with the most trials."""
    n = collections.Counter(t["sponsor"] for t in ts if t["group"] == IND)
    top = [s for s, _ in sorted(n.items(), key=lambda kv: (-kv[1], kv[0]))[:5]]
    one = [contrast([t for t in ts if t["sponsor"] != s], boot=False)["std_rd"] for s in top]
    rest = [t for t in ts if t["sponsor"] not in top]
    return {"trials_of_top_five": sum(n[s] for s in top), "industry_trials": sum(n.values()), "one_at_a_time_min": min(one), "one_at_a_time_max": max(one),
            "all_five_out": {"trials": len(rest), "contrast": contrast(rest), "outcomes": table(rest)}}

def main():
    man, allt, flow, arts = build()
    snapshot = __import__("datetime").date.fromisoformat(man["api"]["dataTimestamp"][:10])
    ts = [t for t in allt if t["in_ssa"]]
    R = {"snapshot": man["api"], "fetched_utc": man["fetched_utc"], "flow": flow, "eligible": len(ts)}
    R["characteristics"] = characteristics(ts)
    R["outcomes"] = table(ts)
    R["primary"] = contrast(ts)
    R["secondary_contrasts"] = {k: contrast(ts, k) for k in ("S1", "S3", "S4")}
    R["subgroups"] = {}
    subs = {"US site": lambda t: t["us"], "No US site": lambda t: not t["us"],
            "Completion before 2017-01-18": lambda t: t["pcd"].isoformat() < "2017-01-18", "Completion from 2017-01-18": lambda t: t["pcd"].isoformat() >= "2017-01-18",
            "FDA-regulated: yes": lambda t: t["fda"] == "yes", "FDA-regulated: no": lambda t: t["fda"] == "no", "FDA-regulated: not recorded": lambda t: t["fda"] == "not recorded",
            "Sites only in sub-Saharan Africa": lambda t: not t["outside"], "Sites also elsewhere": lambda t: t["outside"]}
    for k, f in subs.items():
        s = [t for t in ts if f(t)]
        R["subgroups"][k] = {"outcomes": table(s), "contrast": contrast(s)}
    def variant(s): return {"outcomes": table(s), "contrast": contrast(s)}
    def relabel(f):
        return [{**t, "P": f(t)} for t in ts]
    unposted = lambda t: t["P"] or bool(t["unposted"] and t["unposted"] <= add_months(t["pcd"], 36))
    R["sensitivity"] = {
        "Randomised trials only": variant([t for t in ts if t["allocation"] == "RANDOMIZED"]),
        "Completed trials only": variant([t for t in ts if t["status"] == "COMPLETED"]),
        "Unposted submissions counted as posted": variant([{**t, "P": unposted(t), "S4": not unposted(t) and not t["S3"]} for t in ts]),
        "Sudan added": variant(allt),
        "South Africa-only trials excluded": variant([t for t in ts if t["countries"] != ["South Africa"]]),
        "Date first posted instead of submitted": variant([{**t, "P": bool(t["has_results"] and t["posted"] and t["posted"] <= add_months(t["pcd"], 36))} for t in ts])}
    for v in ("Unposted submissions counted as posted",):
        R["sensitivity"][v]["trials_changed"] = sum(unposted(t) != t["P"] for t in ts)
    R["regression"] = regression(ts)
    R["km"], curves = km(ts, snapshot)
    linked = [t for t in ts if t["S3"]]
    R["linkage"] = {"with_link": len(linked), "from_reference_only": sum(t["cand_ref"] and not t["cand_search"] for t in linked),
        "from_search_only": sum(t["cand_search"] and not t["cand_ref"] for t in linked), "from_both": sum(t["cand_ref"] and t["cand_search"] for t in linked),
        "earliest_is_preprint": sum("Preprint" in arts[t["cands"][0]]["types"] for t in linked),
        "pmids_fetched": len(arts), "pmids_without_record": len(json.loads((ROOT / "data/raw_pubmed/missing_pmids.json").read_text())),
        "posted_36_and_article": sum(t["P"] and t["S3"] for t in ts), "posted_36_only": sum(t["P"] and not t["S3"] for t in ts),
        "article_only": sum(t["S3"] and not t["P"] for t in ts), "neither": sum(t["S4"] for t in ts)}
    R["ever_posted"] = sum(t["has_results"] for t in ts)
    R["posted_after_36"] = sum(t["has_results"] and not t["P"] for t in ts)
    R["unposted_annotation"] = sum(bool(t["unposted"]) for t in ts)
    R["correction"] = correction(ts)
    R["clustered"] = proportions_clustered(ts, snapshot)
    R["us_federal"] = concentration(ts)
    R["sponsor_country"] = location(ts)
    R["case_mix"] = case_mix(ts)
    R["africa_only"] = africa_only(ts)
    R["regression_outside"] = regression(ts, outside=True)  # post hoc
    R["sponsor_weighted"] = sponsor_weighted(ts)
    R["weighting"] = weighting(ts)
    R["africa_extra"] = africa_extra(ts)
    R["by_posting_date"] = by_posting_date(ts)
    R["interaction"] = interaction(ts)
    meta, extra = excluded_rows(ts)
    R["excluded_status"] = {**meta, **excluded_summary(ts, extra)}
    R["completeness"] = completeness(ts, snapshot)
    R["crude_ratio"] = R["outcomes"][IND]["P"]["pct"] / R["outcomes"][ACA]["P"]["pct"]
    R["posthoc"] = posthoc(ts)
    (ROOT / "results").mkdir(exist_ok=True)
    (ROOT / "results/results.json").write_text(json.dumps(R, indent=1), encoding="utf-8")
    (ROOT / "results/km_curves.json").write_text(json.dumps(curves), encoding="utf-8")
    with (ROOT / "results/trial_level.csv").open("w", encoding="utf-8", newline="") as fh:
        cols = ["nct", "in_ssa", "sudan", "sponsor_key", "group", "cls", "us", "outside", "countries", "status", "phase", "allocation", "fda",
                "enrol", "pcd", "submitted", "posted", "unposted", "P", "S1"]  # no publication identifiers: those outcomes await a human check
        w = csv.writer(fh, lineterminator="\n"); w.writerow(cols)
        # sponsor_key follows the sort order of the registry lead-sponsor name, so the sponsor bootstrap reproduces from this file
        # one key list over both row files, so that the sorted order, and with it every bootstrap, is unchanged
        keys = {name: f"S{i:04d}" for i, name in enumerate(sorted({t["sponsor"] for t in allt + extra}), 1)}
        for t in allt:
            row = dict(t, sponsor_key=keys[t["sponsor"]], countries=";".join(t["countries"]))
            w.writerow([row[c] for c in cols])
    with (ROOT / "results/other_status_trials.csv").open("w", encoding="utf-8", newline="") as fh:
        cols = ["nct", "status", "actual", "sponsor_key", "group", "us", "pcd", "submitted", "P"]
        w = csv.writer(fh, lineterminator="\n"); w.writerow(cols)
        for t in extra:
            row = dict(t, sponsor_key=keys[t["sponsor"]])
            w.writerow([row[c] for c in cols])
    print(json.dumps({"primary": R["primary"], "out": {g: {k: round(v["pct"], 1) for k, v in o.items() if k != "n"} for g, o in R["outcomes"].items()}}, indent=1))

if __name__ == "__main__":
    main()
