"""Number check. (1) Recompute headline counts from the raw saved responses with separate code and compare with results.json.
(2) Re-render the templates and compare with the shipped text. (3) Every number typed by hand in a template must be a declared
constant (protocol, literature) in LITERALS."""
import calendar, datetime as dt, gzip, json, pathlib, re, sys, xml.etree.ElementTree as ET
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "code"))
from common import NAMES
checks, bad = 0, []

def eq(label, a, b, tol=1e-6):
    global checks
    checks += 1
    if (abs(a - b) > tol) if isinstance(a, float) or isinstance(b, float) else a != b: bad.append(f"{label}: {a} != {b}")

def day(s):
    p = [int(v) for v in s.split("-")]
    return dt.date(p[0], p[1], p[2] if len(p) > 2 else calendar.monthrange(p[0], p[1])[1])

def plus(d, months):
    t = d.year * 12 + d.month - 1 + months
    y, m = t // 12, t % 12 + 1
    return dt.date(y, m, min(d.day, calendar.monthrange(y, m)[1]))

def recompute():
    recs = {}
    for f in sorted((ROOT / "data/raw_ctgov").glob("r*.json.gz")):
        for s in json.loads(gzip.decompress(f.read_bytes()))["studies"]:
            recs[s["protocolSection"]["identificationModule"]["nctId"]] = s
    pm = {}
    mon = "jan feb mar apr may jun jul aug sep oct nov dec".split()
    for f in (ROOT / "data/raw_pubmed").glob("efetch*.xml.gz"):
        for a in ET.fromstring(gzip.decompress(f.read_bytes())).iter("PubmedArticle"):
            ds = []
            for node in a.findall(".//Article/Journal/JournalIssue/PubDate") + a.findall(".//Article/ArticleDate"):
                y, m, d = (node.findtext(k) for k in ("Year", "Month", "Day"))
                if not y:
                    words = (node.findtext("MedlineDate") or "").split()
                    if not words or not words[0][:4].isdigit(): continue
                    y = words[0][:4]; m = words[1][:3] if len(words) > 1 and words[1][:3].lower() in mon else None; d = None
                if m is None: ds.append(dt.date(int(y), 12, 31)); continue
                mm = int(m) if m.isdigit() else mon.index(m[:3].lower()) + 1
                ds.append(dt.date(int(y), mm, int(d) if d else calendar.monthrange(int(y), mm)[1]))
            title = "".join(a.find(".//Article/ArticleTitle").itertext()).lower()
            types = {t.text.lower() for t in a.findall(".//Article/PublicationTypeList/PublicationType")}
            excluded = types & {"review", "systematic review", "meta-analysis", "clinical trial protocol", "editorial", "comment"} or any(
                w in title for w in ("protocol", "rationale", "statistical analysis plan", "study design"))
            pm[a.findtext("MedlineCitation/PMID")] = (min(ds) if ds else None, bool(excluded))
    found = {}
    for line in open(ROOT / "data/raw_pubmed/esearch.jsonl", encoding="utf-8"):
        o = json.loads(line); found[o["nct"]] = o["response"]["esearchresult"]["idlist"]
    rows = []
    for nct, s in recs.items():
        p = s["protocolSection"]
        countries = [x.get("country") for x in p["contactsLocationsModule"]["locations"]]
        pcd = p["statusModule"]["primaryCompletionDateStruct"]
        if not any(c in NAMES for c in countries) or pcd.get("type") != "ACTUAL" or p["designModule"].get("enrollmentInfo", {}).get("count") == 0: continue
        end = day(pcd["date"])
        sub = p["statusModule"].get("resultsFirstSubmitDate")
        sub = day(sub) if sub and s.get("hasResults") else None
        ids = set(found[nct]) | {r["pmid"] for r in p.get("referencesModule", {}).get("references", []) if r.get("pmid") and r.get("type") in ("RESULT", "DERIVED")}
        s3 = any(i in pm and pm[i][0] and not pm[i][1] and end <= pm[i][0] <= plus(end, 36) for i in ids)
        P = bool(sub and sub <= plus(end, 36))
        cls = p["sponsorCollaboratorsModule"]["leadSponsor"]["class"]
        g = "Industry" if cls == "INDUSTRY" else "US federal" if cls in ("NIH", "FED") else "Other government" if cls == "OTHER_GOV" else "Academic and other"
        phases = p["designModule"].get("phases", [])
        rows.append(dict(nct=nct, phase="/".join(phases) or "NA", outside=any(c not in NAMES for c in countries), month_only=len(pcd["date"]) == 7,
            enrol=p["designModule"].get("enrollmentInfo", {}).get("count"), fu=(dt.date(2026, 12, 15) - end).days / 30.4375, sp=p["sponsorCollaboratorsModule"]["leadSponsor"].get("name", ""), g=g, us="United States" in countries, P=P, S1=bool(sub and sub <= plus(end, 12)), S3=s3, S4=not P and not s3, year=end.year,
            **{f"posted{m}": bool(s.get("hasResults") and (q := p["statusModule"].get("resultsFirstPostDateStruct", {}).get("date")) and day(q) <= plus(end, m)) for m in (12, 36)}, allfields=(p, pcd)))
    return rows

def stratified(ts, stratum, to="pooled"):
    cells = {}
    for r in ts:
        if r["g"] in ("Industry", "Academic and other"):
            cells.setdefault(stratum(r), {}).setdefault(r["g"], []).append(r["P"])
    both = [v for v in cells.values() if len(v) == 2]
    size = lambda v: len(v["Industry"]) + len(v["Academic and other"]) if to == "pooled" else len(v["Industry" if to == "industry" else "Academic and other"])
    total = sum(size(v) for v in both)
    diff = sum(size(v) * (sum(v["Industry"]) / len(v["Industry"]) - sum(v["Academic and other"]) / len(v["Academic and other"])) for v in both)
    return 100 * diff / total

def poisson(rows, want, outside, label):
    """Point estimates of a Poisson model refitted here by iteratively reweighted least squares."""
    import numpy as np
    rows = [r for r in rows if r["enrol"] is not None]
    cols = {}
    for r in rows:
        p, pcd = r["allfields"]
        x = {"const": 1, "Sponsor: " + r["g"]: 1, "Log enrolment (per unit)": np.log(r["enrol"]), "Completion year (per year)": r["year"] - 2015,
             "More than one country": len({c.get("country") for c in p["contactsLocationsModule"]["locations"] if c.get("country")}) > 1,
             "Terminated": p["statusModule"]["overallStatus"] == "TERMINATED", "US site": r["us"], "Phase: " + r["phase"]: 1}
        if outside: x["Any site outside sub-Saharan Africa"] = r["outside"]
        for k, v in x.items():
            if k not in ("Sponsor: Academic and other", "Phase: NA"): cols.setdefault(k, {})[id(r)] = float(v)
    names = [k for k in cols if any(cols[k].values())]
    X = np.array([[cols[k].get(id(r), 0.0) for k in names] for r in rows]); y = np.array([r["P"] for r in rows], float)
    mu = (y + y.mean()) / 2
    for _ in range(200):
        z = np.log(mu) + (y - mu) / mu
        beta = np.linalg.lstsq(X * np.sqrt(mu)[:, None], z * np.sqrt(mu), rcond=None)[0]
        mu = np.exp(X @ beta)
    eq(f"{label} trials", len(rows), want["n"])
    eq(f"{label} terms", sorted(k for k in names if k != "const"), sorted(want["terms"]))
    for k, b in zip(names, beta):
        if k in want["terms"]: eq(f"{label} {k}", float(np.exp(b)), want["terms"][k]["rr"], 1e-5)

def extended(R, rows):
    """Post hoc results, recomputed from the raw saved responses."""
    na = lambda r: r["phase"] == "NA"
    spec = {"us": (rows, lambda r: r["us"]), "us_out": (rows, lambda r: (r["us"], r["outside"])), "us_phase": (rows, lambda r: (r["us"], r["phase"])),
            "us_na": (rows, lambda r: (r["us"], na(r))), "us_out_na": (rows, lambda r: (r["us"], r["outside"], na(r))),
            "us_out_phase": (rows, lambda r: (r["us"], r["outside"], r["phase"])),
            "in_na": ([r for r in rows if na(r)], lambda r: r["us"]), "no_na": ([r for r in rows if not na(r)], lambda r: r["us"]),
            "us_year": (rows, lambda r: (r["us"], r["year"])), "us_out_na_year": (rows, lambda r: (r["us"], r["outside"], na(r), r["year"])),
            "us_out_phase_year": (rows, lambda r: (r["us"], r["outside"], r["phase"], r["year"]))}
    eq("case-mix keys", sorted(spec), sorted(R["case_mix"]))
    for k, (ts, f) in spec.items(): eq(f"case mix {k}", stratified(ts, f), R["case_mix"][k]["rd"])
    for g in ("Industry", "Academic and other"):
        s = [r for r in rows if r["g"] == g]
        eq(f"phase NA share {g}", 100 * sum(map(na, s)) / len(s), R["characteristics"][g]["phase"]["NA"]["pct"])
    only = [r for r in rows if not r["outside"]]
    A = R["africa_only"]
    eq("region-only trials", len(only), A["trials"]); eq("region-only with a US site", sum(r["us"] for r in only), 0)
    for k, f in (("crude", lambda r: 0), ("phase", lambda r: r["phase"]), ("na", na), ("year", lambda r: r["year"]),
                 ("na_year", lambda r: (na(r), r["year"])), ("phase_year", lambda r: (r["phase"], r["year"]))):
        eq(f"region only {k}", stratified(only, f), A["adjusted"][k]["rd"])
    for g in ("Industry", "Academic and other"):
        for kind, flag in (("drug", False), ("na", True)):
            v = [r["P"] for r in only if r["g"] == g and na(r) == flag]
            eq(f"region only {g} {kind}", [sum(v), len(v)], [A["by_phase"][g][kind]["x"], A["by_phase"][g][kind]["n"]])
        by = {}
        for r in rows:
            if r["g"] == g: by.setdefault(r["sp"], []).append(r["P"])
        eq(f"sponsor-weighted {g}", sum(sum(v) / len(v) for v in by.values()) / len(by) * 100, R["sponsor_weighted"][g]["pct"])
    drug = [r for r in only if not na(r)]
    spec.update({"africa_phase": (only, lambda r: r["phase"]), "africa_na": (only, na), "africa_year": (only, lambda r: r["year"]),
                 "africa_na_year": (only, lambda r: (na(r), r["year"])), "africa_phase_year": (only, lambda r: (r["phase"], r["year"])),
                 "africa_drug_by_phase": (drug, lambda r: r["phase"])})
    eq("weighting keys", sorted(spec), sorted(R["weighting"]))
    for k, (ts, f) in spec.items():
        for to in ("industry", "academic"): eq(f"weighting {k} {to}", stratified(ts, f, to), R["weighting"][k][to]["rd"])
    E = R["africa_extra"]
    for g, v in R["by_posting_date"].items():
        s = [r for r in rows if g in ("All", r["g"])]
        for k, m in (("P", 36), ("S1", 12)): eq(f"posted by date {g} {k}", sum(r[f"posted{m}"] for r in s), v[k]["x"])
    sizes = {}
    for r in only:
        if r["g"] == "Industry": sizes[r["sp"]] = sizes.get(r["sp"], 0) + 1
    big = sorted(sizes, key=lambda k: (-sizes[k], k))[0]
    eq("region drug-phase without largest", stratified([r for r in drug if r["sp"] != big], lambda r: 0), E["drug_largest_left_out"]["rd"])
    for k, ts, f in (("drug", drug, lambda r: 0), ("na", [r for r in only if na(r)], lambda r: 0), ("drug_by_phase", drug, lambda r: r["phase"])):
        eq(f"region only within {k}", stratified(ts, f), E["within"][k]["rd"])
    n = {}
    for r in only:
        if r["g"] == "Industry": n[r["sp"]] = n.get(r["sp"], 0) + 1
    order = sorted(n, key=lambda k: (-n[k], k))
    eq("largest region sponsor trials", n[order[0]], E["largest"]["trials"])
    eq("largest region sponsor posted", sum(r["P"] for r in only if r["sp"] == order[0] and r["g"] == "Industry"), E["largest"]["posted"])
    for k, out in (("largest", order[:1]), ("five", order[:5])):
        got = stratified([r for r in only if r["sp"] not in out], lambda r: 0)
        eq(f"region only without {k}", got, (E["largest"]["left_out"] if k == "largest" else E["five_left_out"])["rd"])
    for g in ("Industry", "Academic and other"):
        by = {}
        for r in only:
            if r["g"] == g: by.setdefault(r["sp"], []).append(r["P"])
        eq(f"region only sponsor-weighted {g}", sum(sum(v) / len(v) for v in by.values()) / len(by) * 100, E["sponsor_weighted"][g]["pct"])
    poisson(rows, R["regression_outside"], True, "outside model")
    poisson(only, A["regression"], False, "region-only model")
    ratio = lambda g: sum(r["P"] for r in rows if r["g"] == g) / sum(r["g"] == g for r in rows)
    eq("crude ratio", ratio("Industry") / ratio("Academic and other"), R["crude_ratio"])
    Q = R["completeness"]
    eq("enrolment missing", sum(r["enrol"] is None for r in rows), Q["enrolment_missing"])
    eq("month-only dates", sum(r["month_only"] for r in rows), Q["completion_month_only"])
    fu = sorted(r["fu"] for r in rows); n = len(fu)
    eq("follow-up median", (fu[(n - 1) // 2] + fu[n // 2]) / 2, Q["follow_up_months_median"])
    eq("follow-up minimum", fu[0], Q["follow_up_months_min"])

    E = R["excluded_status"]
    have = {r["nct"] for r in rows}
    extra = {}
    for f in (ROOT / "data/raw_ctgov_excluded").glob("x*.json.gz"):
        for s in json.loads(gzip.decompress(f.read_bytes()))["studies"]:
            p = s["protocolSection"]; nct = p["identificationModule"]["nctId"]
            countries = [x.get("country") for x in p["contactsLocationsModule"]["locations"]]
            if nct in have or not any(c in NAMES for c in countries) or p.get("designModule", {}).get("enrollmentInfo", {}).get("count") == 0: continue
            pcd = p["statusModule"]["primaryCompletionDateStruct"]
            sub = p["statusModule"].get("resultsFirstSubmitDate")
            cls = p["sponsorCollaboratorsModule"]["leadSponsor"]["class"]
            extra[nct] = dict(status=p["statusModule"]["overallStatus"], actual=pcd.get("type") == "ACTUAL", us="United States" in countries,
                g="Industry" if cls == "INDUSTRY" else "US federal" if cls in ("NIH", "FED") else "Other government" if cls == "OTHER_GOV" else "Academic and other",
                P=bool(s.get("hasResults") and sub and day(sub) <= plus(day(pcd["date"]), 36)))
    extra = list(extra.values())
    eq("excluded total", len(extra), E["eligible_otherwise"])
    for status, v in E["by_status"].items():
        for g in v:
            s = [r for r in extra if r["status"] == status and g in ("All", r["g"])]
            eq(f"{status} {g} n", len(s), v[g]["n"]); eq(f"{status} {g} posted", sum(r["P"] for r in s), v[g]["posted36"])
    open_ = [r for r in extra if r["status"] in ("UNKNOWN", "ACTIVE_NOT_RECRUITING")]
    for k, add in (("unknown_active_actual", [r for r in open_ if r["actual"]]), ("unknown_active_any", open_), ("all_any", extra)):
        s = rows + add
        eq(f"{k} trials", len(s), E[k]["trials"])
        for g in ("Industry", "Academic and other", "All"):
            v = [r["P"] for r in s if g in ("All", r["g"])]
            eq(f"{k} {g}", 100 * sum(v) / len(v), E[k]["outcomes"][g]["pct"])
        eq(f"{k} difference", stratified(s, lambda r: r["us"]), E[k]["contrast"]["std_rd"])

def clustered(R, rows):
    """Sponsor-bootstrap intervals by a second method (resampling sponsor lists, another seed): agreement within Monte Carlo error."""
    import random
    for g in ("Industry", "Academic and other", "Other government", "All"):
        by = {}
        for r in rows:
            if g in ("All", r["g"]):
                v = by.setdefault(r["sp"], [0, 0]); v[0] += 1; v[1] += r["P"]
        cells, rng, draws = list(by.values()), random.Random(1), []
        for _ in range(4000):
            s = rng.choices(cells, k=len(cells))
            draws.append(100 * sum(v[1] for v in s) / sum(v[0] for v in s))
        draws.sort()
        for q, k in ((0.025, "lo"), (0.975, "hi")):
            want = R["clustered"][g]["P"][k]
            eq(f"clustered {g} {k} within tolerance", abs(draws[int(q * len(draws))] - want) < max(1.0, 0.05 * want), True)
    fed = {}
    for r in rows:
        if r["g"] == "US federal":
            v = fed.setdefault(r["sp"], [0, 0]); v[0] += 1; v[1] += r["P"]
    top = sorted(fed.values(), key=lambda v: -v[0])[:2]
    eq("US federal sponsors", len(fed), R["us_federal"]["sponsors"])
    eq("US federal top two", [{"trials": a, "posted": b} for a, b in top], R["us_federal"]["top_two"])

def interaction_check(R, rows):
    """Region-only interaction: point values from the raw records, interval by another resampler and seed."""
    import random
    only = [r for r in rows if not r["outside"] and r["g"] in ("Industry", "Academic and other")]
    n = {}
    for r in only:
        if r["g"] == "Industry": n[r["sp"]] = n.get(r["sp"], 0) + 1
    big = sorted(n, key=lambda k: (-n[k], k))[0]
    for label, sub in (("all", only), ("largest_left_out", [r for r in only if r["sp"] != big])):
        want = R["interaction"][label]
        by = {}
        for r in sub:
            v = by.setdefault(r["sp"], [0] * 8); c = 4 * (r["phase"] == "NA") + 2 * (r["g"] != "Industry")
            v[c] += 1; v[c + 1] += r["P"]
        def estimate(cells):
            t = [sum(v) for v in zip(*cells)]
            if not all(t[0::2]): return None
            return 100 * ((t[1] / t[0] - t[3] / t[2]) - (t[5] / t[4] - t[7] / t[6]))
        cells, rng = list(by.values()), random.Random(2)
        eq(f"interaction {label}", estimate(cells), want["rd"])
        draws = sorted(d for d in (estimate(rng.choices(cells, k=len(cells))) for _ in range(4000)) if d is not None)
        for q, k in ((0.025, "lo"), (0.975, "hi")):
            eq(f"interaction {label} {k} within tolerance", abs(draws[int(q * len(draws))] - want[k]) < 2.0, True)

def figure_labels(R, rows, w):
    """The numbers and headings written inside Figures 1 and 3, read from the drawn figures and compared with counts from the raw records."""
    import io
    man = json.loads((ROOT / "data/raw_ctgov/manifest.json").read_text(encoding="utf-8"))
    snapshot = day(man["api"]["dataTimestamp"][:10])
    groups = w.GROUPS[:-1]
    drawn = [t.get_text() for t in w.km_figure(R).axes[1].texts]
    want = [w.AT_RISK_HEADING]
    for g in groups:
        time = []
        for r in rows:
            if r["g"] != g: continue
            p, pcd = r["allfields"]
            sub = p["statusModule"].get("resultsFirstSubmitDate")
            posted = p["statusModule"].get("resultsFirstPostDateStruct", {}).get("date")
            time.append(max(0, ((day(sub) if sub and posted else snapshot) - day(pcd["date"])).days) / 30.4375)
        want += [g] + [str(sum(v >= m for v in time)) for m in range(0, 97, 12)]
    eq("figure 3 labels", drawn, want)
    eq("figure 3 heading says at risk", "at risk" in drawn[0], True)
    text = (ROOT / "manuscript.md").read_text(encoding="utf-8")
    caption = text.split("**Figure 3.")[1].split("\n")[0]
    eq("figure 3 caption says at risk", "number still at risk" in caption and "not yet having" not in caption, True)

    records = {}
    for f in sorted((ROOT / "data/raw_ctgov").glob("r*.json.gz")):
        for s in json.loads(gzip.decompress(f.read_bytes()))["studies"]:
            records[s["protocolSection"]["identificationModule"]["nctId"]] = s["protocolSection"]
    ssa = [p for p in records.values() if any(x.get("country") in NAMES for x in p["contactsLocationsModule"]["locations"])]
    actual = [p for p in ssa if p["statusModule"].get("primaryCompletionDateStruct", {}).get("type") == "ACTUAL"]
    zero = [p for p in actual if p["designModule"].get("enrollmentInfo", {}).get("count") == 0]
    counts = [len(ssa), len(ssa) - len(actual), len(zero), len(rows)] + [sum(r["g"] == g for r in rows) for g in groups]
    labels = [t.get_text() for t in w.flow_figure(R).axes[0].texts]  # arrows are annotations with empty text
    eq("figure 1 labels", [int(v) for t in labels for v in re.findall(r"(?::\s|\n)(\d+)(?=\n|$)", t)], counts)
    eq("figure 1 adds up", counts[0] - counts[1] - counts[2], counts[3])

    for name, draw in (("figure1.png", w.flow_figure), ("figure3.png", w.km_figure)):
        buf = io.BytesIO(); draw(R).savefig(buf, format="png", dpi=300)
        eq(f"{name} is the current drawing", buf.getvalue() == (ROOT / "figures" / name).read_bytes(), True)
    w.plt.close("all")

def pending_and_done(R, w):
    """While the human check is pending no publication value may reach the text; the finished version must still render."""
    global checks
    for name in w.TEMPLATES:
        body = (ROOT / "templates" / name).read_text(encoding="utf-8")
        body = re.sub(r"\{\{#pub\}\}.*?\{\{/pub\}\}", "", body, flags=re.S)
        eq(f"{name}: publication placeholders outside the publication blocks", re.findall(r"\{\{((?:S3|S4|rd_S3|rd_S4|link|corr)_?\w*)\}\}", body), [])
    if R["correction"]["status"] == "pending":
        text = "".join(w.render(R).values())
        for phrase in ("Linked article within", "Neither at 36 months", "PROVISIONAL", "linked article for"):
            eq(f"pending text holds '{phrase}'", phrase in text, False)
    v = {"pct": 1.0, "lo": 0.5, "hi": 1.5, "x": 1, "n": 2, "no_missed_articles": 1.0, "no_false_links": 1.0}  # dummy values, never written
    fake = {"status": "done", "scenarios": {"unsure as not found": {"false_link": v, "missed": {"Industry": v, "Non-industry": v}, "groups": {"All": v}}}}
    for name in w.TEMPLATES:
        body = (ROOT / "templates" / name).read_text(encoding="utf-8")
        body = re.sub(r"\{\{#country\}\}.*?\{\{/country\}\}", "", body, flags=re.S)
        eq(f"{name}: location placeholders outside the location blocks", re.findall(r"\{\{(loc_\w+)\}\}", body), [])
    if R["sponsor_country"]["status"] == "pending":
        eq("pending text holds a location result", "led from sub-Saharan Africa" in "".join(w.render(R).values()), False)
    place = {"sponsors": 1, "trials": 2, "P": v, "P_boot": v, "S1": v, "us": 0}
    loc = {"status": "done", "rows": 1, "changed_from_draft": 0, "groups": {c: place for c in ("sub-Saharan Africa", "outside sub-Saharan Africa", "unclear")}}
    done = w.render({**R, "sponsor_country": loc})
    eq("finished version renders the location table", "Table 6." in done["manuscript.md"], True)
    out = w.render({**R, "correction": fake})
    eq("finished version renders the publication parts", all(t in out["manuscript.md"] + out["supplement.md"] for t in ("Table 5.", "Linkage to publications", "## S11.")), True)

def main():
    R = json.loads((ROOT / "results/results.json").read_text(encoding="utf-8"))
    rows = recompute()
    eq("eligible", len(rows), R["eligible"])
    for g, o in R["outcomes"].items():
        s = [r for r in rows if g in ("All", r["g"])]
        eq(f"n {g}", len(s), o["n"])
        for k in ("P", "S1", "S3", "S4"):
            x = sum(r[k] for r in s); eq(f"{k} {g}", x, o[k]["x"]); eq(f"{k} {g} pct", 100 * x / len(s), o[k]["pct"])
    two = [r for r in rows if r["g"] in ("Industry", "Academic and other")]
    def p(g, u): v = [r["P"] for r in two if r["g"] == g and r["us"] == u]; return sum(v) / len(v)
    std = 100 * sum(sum(r["us"] == u for r in two) / len(two) * (p("Industry", u) - p("Academic and other", u)) for u in (False, True))
    eq("standardised RD", std, R["primary"]["std_rd"])
    count = {}
    for r in rows:
        if r["g"] == "Industry": count[r["sp"]] = count.get(r["sp"], 0) + 1
    top = sorted(count, key=lambda k: (-count[k], k))[:5]
    two = [r for r in two if r["sp"] not in top]
    five = 100 * sum(sum(r["us"] == u for r in two) / len(two) * (p("Industry", u) - p("Academic and other", u)) for u in (False, True))
    eq("five largest left out, RD", five, R["posthoc"]["all_five_out"]["contrast"]["std_rd"])
    eq("five largest, trials", sum(count[k] for k in top), R["posthoc"]["trials_of_top_five"])
    extended(R, rows)
    clustered(R, rows)
    interaction_check(R, rows)
    from importlib import import_module
    w = import_module("05_write")
    pending_and_done(R, w)
    figure_labels(R, rows, w)
    for name, text in w.render(R).items():
        eq(f"{name} matches template render", (ROOT / name).read_text(encoding="utf-8"), text)
    for name in w.TEMPLATES:
        body = (ROOT / "templates" / name).read_text(encoding="utf-8").split("\n## References")[0].split("## S10. STROBE")[0]
        body = re.sub(r"\{\{.*?\}\}|\[@[^\]]*\]|\d{4}-\d{2}-\d{2}|SHA-256|\d\d:\d\d:\d\d|commit [0-9a-f]+|https?://\S+|NCT\d+|PMC?\d+|10\.\d{4,}/\S+|\[\d+(?:[,-]\d+)*\]", " ", body)
        for tok in re.findall(r"(?<![A-Za-z\d.])\d+(?:\.\d+)?", body):
            global checks
            checks += 1
            if tok not in w.LITERALS: bad.append(f"{name}: hand-typed number not declared: {tok}")
    import zipfile
    z = zipfile.ZipFile(ROOT / "deposit/ssa-results-data-and-code.zip")
    eq("deposit: PubMed columns", re.findall(r"(?i)pmid|doi|S3|S4", z.read("results/trial_level.csv").split(b"\n")[0].decode()), [])
    eq("deposit: publication results", re.findall(r'"(?:S3|S4|linkage)"', z.read("results/results.json").decode()), [])
    eq("deposit: trial_level.csv current", z.read("results/trial_level.csv") == (ROOT / "results/trial_level.csv").read_bytes(), True)
    eq("deposit: other_status_trials.csv current", z.read("results/other_status_trials.csv") == (ROOT / "results/other_status_trials.csv").read_bytes(), True)
    for name in z.namelist():
        if name.startswith(("code/", "templates/")): eq(f"deposit: {name} current", z.read(name) == (ROOT / name).read_bytes(), True)
    print(f"{checks} checks, {len(bad)} mismatches")
    for b in bad[:40]: print(b[:300])
    sys.exit(1 if bad else 0)

if __name__ == "__main__":
    main()
