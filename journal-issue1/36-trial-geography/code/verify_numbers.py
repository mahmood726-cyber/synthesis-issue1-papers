"""Check every count and percentage in manuscript.md against data/cohort/flow.json, the cohort CSVs,
sponsors_by_period.csv, manifest.json, references.json and binomial recomputation. Exit 1 on any mismatch.
Run: python code/verify_numbers.py   (also imported by test_verify_numbers.py)"""
import csv, io, json, pathlib, re, sys
from math import comb, sqrt

ROOT = pathlib.Path(__file__).resolve().parent.parent
C = ROOT / "data" / "cohort"


def rows(name):
    return list(csv.DictReader(open(C / name, encoding="utf-8")))


def pmf(n, p):
    return [comb(n, k) * p ** k * (1 - p) ** (n - k) for k in range(n + 1)]


def p_pass(p1, p2):
    a, b = pmf(50, p1), pmf(50, p2)
    return sum(a[i] * b[j] for i in range(43, 51) for j in range(43, 51) if abs(i - j) <= 5)


def p_trig(p):
    return sum(pmf(60, p)[13:])


def wilson(x, n, z=1.959964):
    ph = x / n
    d = 1 + z * z / n
    c = ph + z * z / (2 * n)
    h = z * sqrt(ph * (1 - ph) / n + z * z / (4 * n * n))
    return (c - h) / d, (c + h) / d


def num(t):
    return float(t.replace(",", ""))


def expected():
    f = json.loads((C / "flow.json").read_text(encoding="utf-8"))
    inc, exc = rows("included.csv"), rows("excluded_frame.csv")
    spons = rows("sponsors_by_period.csv")
    man = json.loads((ROOT / "data" / "snapshot" / "manifest.json").read_text(encoding="utf-8"))
    bp = f["by_period"]
    E = {"snapshot": f["snapshot_records"], "withdrawn": f["fail_criteria_1_to_5_or_exclusions"]["withdrawn or not yet recruiting"]}
    for tag, key in (("1", "P1"), ("2", "P2"), ("x", "figure_only")):
        d = bp[key]
        E.update({f"elig{tag}": d["eligible_before_condition"], f"nomesh{tag}": d["no_derived_mesh_term_not_included"],
                  f"cv{tag}": d["cardiovascular"], f"nocountry{tag}": d["cardiovascular_no_country_not_included"],
                  f"incl{tag}": d["included"]})
        # internal consistency of flow.json and the CSVs
        assert d["cardiovascular"] - d["cardiovascular_no_country_not_included"] == d["included"], key
        assert sum(r["period"] == key for r in inc) == d["included"], key
    for tag, key in (("1", "P1"), ("2", "P2")):
        E[f"frame{tag}"] = f["excluded_frame"][key]
        assert sum(r["period"] == key for r in exc) == f["excluded_frame"][key]
        sp = [r for r in spons if r["period"] == key]
        assert sum(int(r["trials"]) for r in sp) == f["by_period"][key]["included"]
        E[f"spons{tag}"] = len(sp)
        E[f"single{tag}"] = sum(r["trials"] == "1" for r in sp)
        E[f"top{tag}"] = max(int(r["trials"]) for r in sp)
        E[f"pctnomesh{tag}"] = round(100 * E[f"nomesh{tag}"] / E[f"elig{tag}"], 1)
    assert f["data_timestamp"].startswith("2026-12-15") and man["api"]["dataTimestamp"] == f["data_timestamp"]
    assert man["api"]["apiVersion"] == "2.0.5" and man["totals"]["base"] == f["snapshot_records"]
    lo, hi = wilson(43, 50)
    lo2, hi2 = wilson(12, 60)
    E.update({"pp95": round(p_pass(.95, .95), 2), "pp90": round(p_pass(.9, .9), 2), "pp87": round(p_pass(.87, .87), 2),
              "pp85": round(p_pass(.85, .85), 2), "pp80": round(p_pass(.8, .8), 2), "pp9585": round(p_pass(.95, .85), 2),
              "pt15": round(p_trig(.15), 2), "pt20": round(p_trig(.2), 2), "pt25": round(p_trig(.25), 2),
              "pt30": round(p_trig(.3), 2), "w43lo": round(100 * lo, 1), "w43hi": round(100 * hi, 1),
              "w12lo": round(100 * lo2, 1), "w12hi": round(100 * hi2, 1)})
    return E


N = r"(\d{1,3}(?:,\d{3})*)"
# (label, expected keys, regex with one capture group per key). Each regex must match exactly once.
CHECKS = [
    ("abstract cohort", ("incl1", "incl2"), rf"The cohort is built: {N} trials in 2012-2015 and {N} in 2021-2024"),
    ("abstract eligible", ("elig1", "elig2"), rf"\(from {N} and {N} eligible before the condition rule"),
    ("abstract nomesh", ("nomesh1", "pctnomesh1", "nomesh2", "pctnomesh2"),
     rf"leaves out {N} \((\d+\.\d)%\) and {N} \((\d+\.\d)%\) eligible"),
    ("snapshot records", ("snapshot",), rf"The snapshot holds {N} records"),
    ("withdrawn", ("withdrawn",), rf"of which {N} were withdrawn"),
    ("flow P1", ("elig1", "nomesh1", "cv1", "incl1", "nocountry1"),
     rf"In period 1, {N} trials met the criteria other than condition and location; {N} of them had no derived MeSH term, {N} had a qualifying condition, and {N} of these listed a country and were included \({N} had no country\)"),
    ("flow P2", ("elig2", "nomesh2", "cv2", "incl2", "nocountry2"),
     rf"the corresponding numbers were {N}, {N}, {N} and {N} \({N} had no country\)"),
    ("2016-2020", ("eligx", "nomeshx", "cvx", "inclx", "nocountryx"),
     rf"The same rules gave {N} eligible trials, of which {N} had no derived MeSH term and {N} had a qualifying condition; {N} of these listed a country \({N} did not\)"),
    ("sponsors", ("spons1", "spons2", "single1", "single2", "top1", "top2"),
     rf"has {N} distinct lead sponsors in period 1 and {N} in period 2; {N} and {N} of them have a single trial, and the largest sponsor holds {N} of 327 trials in period 1 and {N} of 272 in period 2"),
    ("results snapshot", ("snapshot", "elig1", "elig2"), rf"Of {N} snapshot records, {N} \(period 1\) and {N} \(period 2\)"),
    ("results cohort", ("incl1", "incl2"), rf"The cohort has {N} trials in period 1 and {N} in period 2"),
    ("results frame", ("frame1", "frame2"), rf"did not include\) has {N} trials in period 1 and {N} in period 2"),
    ("results pct", ("pctnomesh1", "pctnomesh2"), r"MeSH term was (\d+\.\d)% in period 1 and (\d+\.\d)% in period 2"),
    ("lim1", ("nomesh1", "elig1", "pctnomesh1", "nomesh2", "elig2", "pctnomesh2"),
     rf"In period 1, {N} of {N} eligible trials \((\d+\.\d)%\) and in period 2, {N} of {N} \((\d+\.\d)%\)"),
    ("lim2", ("frame1", "frame2"), rf"the {N} and {N} excluded trials"),
    ("lim4 pass", ("pp95", "pp90", "pp87", "pp85", "pp80"),
     r"chance of passing is (\d\.\d\d) if true precision is 95% in both periods, (\d\.\d\d) at 90%, (\d\.\d\d) at 87%, (\d\.\d\d) at 85% and (\d\.\d\d) at 80%"),
    ("lim4 mixed", ("pp9585",), r"in the other it is (\d\.\d\d),"),
    ("lim4 wilson 43/50", ("w43lo", "w43hi"), r"43/50 has a 95% Wilson interval of (\d+\.\d)% to (\d+\.\d)%"),
    ("lim4 trigger", ("pt15", "pt20", "pt25", "pt30"),
     r"triggering is (\d\.\d\d) if the true proportion is 15%, (\d\.\d\d) at 20%, (\d\.\d\d) at 25% and (\d\.\d\d) at 30%"),
    ("lim4 wilson 12/60", ("w12lo", "w12hi"), r"12/60 has an interval of (\d+\.\d)% to (\d+\.\d)%"),
    ("lim7 sponsors", ("spons1", "spons2"), rf"with {N} and {N} sponsors"),
]
# Table 1 rows: label -> expected keys for columns P1, P2, 2016-2020.
TABLE = {"Eligible before condition rule": ("elig1", "elig2", "eligx"),
         "No registry-derived MeSH term (not included)": ("nomesh1", "nomesh2", "nomeshx"),
         "Qualifying cardiovascular condition": ("cv1", "cv2", "cvx"),
         "of these, no country listed": ("nocountry1", "nocountry2", "nocountryx"),
         "Included": ("incl1", "incl2", "inclx"),
         "Excluded-sample frame (query \"cardiovascular\", rule not met)": ("frame1", "frame2", None)}
ALLOWED_YEARS = range(2006, 2027)
# Numbers in the text that are design constants or identifiers, not results (kept explicit so nothing slips by).
CONSTANTS = {"20261217", "20261216", "10,000", "6,363", "6,633", "117,180", "115,000"}


def column(text, section_start, section_end):
    return text[text.index(section_start):text.index(section_end)]


def run(manuscript=None):
    text = (manuscript or (ROOT / "manuscript.md").read_text(encoding="utf-8"))
    E = expected()
    mism, n = [], 0
    for label, keys, rx in CHECKS:
        ms = list(re.finditer(rx, text))
        if len(ms) != 1:
            mism.append(f"{label}: pattern matched {len(ms)} times")
            continue
        for k, g in zip(keys, ms[0].groups()):
            n += 1
            if abs(num(g) - E[k]) > 1e-9:
                mism.append(f"{label} {k}: text {g} vs data {E[k]}")
    # Table 1
    for lab, keys in TABLE.items():
        m = [l for l in text.splitlines() if l.startswith("| " + lab + " |")]
        if len(m) != 1:
            mism.append(f"table row {lab!r}: found {len(m)}")
            continue
        cells = [c.strip() for c in m[0].strip("|").split("|")][1:]
        for cell, k in zip(cells, keys):
            if k is None:
                continue
            n += 1
            if num(cell) != E[k]:
                mism.append(f"table {lab} {k}: text {cell} vs data {E[k]}")
    # Untraced numbers: any 3+ digit number or comma number must be a table/check value or an allowed constant.
    body = text.split("## References")[0]
    body = re.sub(r"\bPMID \d+|doi:\S+|SHA-\d+|ISO 3166-1|I00-I99", "", body)
    known = {f"{int(v):,}" for k, v in E.items() if isinstance(v, int)} | {str(v) for v in E.values() if isinstance(v, int)} | CONSTANTS
    for m in re.finditer(r"(?<![\w.])(\d{1,3}(?:,\d{3})+|\d{3,})(?![\w.,]\d)", body):
        t = m.group(1)
        if t not in known and not (t.isdigit() and int(t) in ALLOWED_YEARS):
            mism.append(f"untraced number in text: {t!r}")
    # references vs resolved PubMed records
    refs = json.loads((ROOT / "data" / "references.json").read_text(encoding="utf-8"))
    block = text.split("## References")[1].split("## Appendix")[0]
    for r in refs:
        n += 1
        line = [l for l in block.splitlines() if l.startswith(f"{r['n']}. ")]
        if len(line) != 1 or f"PMID {r['pmid']}" not in line[0] or r["title"] not in line[0] or ("doi:" + r["doi"]) not in line[0]:
            mism.append(f"reference {r['n']} does not match references.json")
    return n, mism


if __name__ == "__main__":
    sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding="utf-8", errors="replace")
    n, mism = run()
    print(f"{n} checks, {len(mism)} mismatches")
    for m in mism:
        print("MISMATCH:", m)
    sys.exit(1 if mism else 0)
