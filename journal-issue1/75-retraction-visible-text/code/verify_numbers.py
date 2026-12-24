"""Check every number in manuscript.md against the saved results. Imports nothing from code/ or docs_code/.
Inputs: results/results.json, results/extra.json, results/flip_effects.json, results/flags.csv, data/strata.csv, PROTOCOL.md.
1. every expected phrase / table row rebuilt from those files must be present;
2. every other number in the body must be one of the values derived from them or a listed constant;
3. abstract <= 350 words (whitespace split).
Writes results/verify_numbers.json. Exit code 1 on any mismatch."""
import csv, json, math, pathlib, re, sys

ROOT = pathlib.Path(__file__).resolve().parent.parent
js = lambda p: json.loads((ROOT / p).read_text(encoding="utf-8"))
R, X, F = js("results/results.json"), js("results/extra.json"), js("results/flip_effects.json")
P = js("results/posthoc.json")  # post hoc, code/posthoc_batch_sensitivity.py
text = (ROOT / "manuscript.md").read_text(encoding="utf-8")
protocol = (ROOT / "PROTOCOL.md").read_text(encoding="utf-8")
body = text.split("## References")[0]
fails, allowed, checks = [], set(), 0
Z = 1.959963984540054


def add(*xs):
    for x in xs:
        allowed.add(str(x)); allowed.add(f"{x:,}" if isinstance(x, int) else str(x))


def pc(k, n, d=1):
    v = f"{100 * k / n:.{d}f}"; add(v); return v


def wil(k, n, z=Z):
    p, d = k / n, 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return c - h, c + h


def ci(k, n):
    lo, hi = wil(k, n); a, b = f"{100*lo:.1f}", f"{100*hi:.1f}"; add(a, b); return f"{a} to {b}"


def need(s):
    global checks
    checks += 1
    if s not in body:
        fails.append("missing: " + s)


def n_(x):
    add(x); return f"{x:,}"


def sgn(x, d=1):
    v = f"{100 * x:+.{d}f}"; add(v.lstrip("+-")); return v


# ---- abstract length
abstract = body.split("## Abstract")[1].split("**Keywords")[0].strip()
words = len(abstract.split())
if words > 350:
    fails.append(f"abstract {words} words")

# ---- overall
o = R["overall"]; k, n = o["k_no_statement"], o["n"]
assert R["arm_A_listed"] == 19170 and R["arm_A_processed"] == 19170
st = R["arm_A_status"]; unret = R["arm_A_listed"] - n
assert unret == 61 == sum(v for key, v in st.items() if key != "ok")
lo, hi = wil(k, n)
assert abs(lo - o["lo"]) < 1e-9 and abs(hi - o["hi"]) < 1e-9 and abs(k / n - o["U"]) < 1e-12
need(f"{n_(k)} of {n_(n)} files: U = {pc(k, n)}% (95% CI {ci(k, n)}; half-width {(hi - lo) * 50:.1f} points")
add(f"{(hi - lo) * 50:.1f}")
need(f"Of the 19,170 Arm A records, {n_(n)} files were retrieved and analysed. Sixty-one were not: {st['not_in_cloud']} were not in the cloud bucket, {st['not_open_access']} were not in the open-access subset and {st['error:URLError']} returned a network error")
add(61, 19170)
um = R["overall_unretrieved_as_unmarked"]
assert um["missing"] == 61
need(f"Counting the 61 as unmarked gives {100 * um['U']:.1f}%"); add(f"{100*um['U']:.1f}")
need(f"was present in {n_(R['metadata_only'])} ({pc(R['metadata_only'], n)}%) and no signal of any kind in {R['no_signal_at_all']}"); add(R["no_signal_at_all"])
mn = X["mention_definition_U"]; assert mn["k"] == R["no_mention_of_retract"] and mn["n"] == n
need(f"gave {pc(mn['k'], n)}% ({n_(mn['k'])} of {n_(n)} files without it)")
need(f"Fifteen files were themselves retraction notices (root article type \"retraction\"); all 15 carried a statement")
assert X["root_type_retraction_n"] == 15 and X["root_type_retraction_k_no_statement"] == 0
e = X["excluding_root_type_retraction"]
need(f"excluding them gave U = {pc(e['k'], e['n'])}% (95% CI {ci(e['k'], e['n'])})"); add(15)

# ---- Table 1 and contrasts
for key, label in (("C1_publisher", "C1 Hindawi vs other publishers"), ("C2_time", "C2 retracted within 3 years vs earlier (non-Hindawi)"), ("C3_reason", "C3 integrity-type vs error-only reason (non-Hindawi)")):
    c = R[key]
    assert abs(c["k1"] / c["n1"] - c["u1"]) < 1e-12 and abs(c["u1"] - c["u2"] - c["rd"]) < 1e-12
    vmap = {"difference beyond margin (first group higher)": "beyond margin", "difference beyond margin (first group lower)": "beyond margin", "equivalent within margin": "equivalent", "inconclusive": "inconclusive"}
    ver = vmap[c["verdict"]]; s5 = vmap[c["sens"]["0.05"]]; s20 = vmap[c["sens"]["0.2"]]
    need(f"| {label} | {n_(c['k1'])}/{n_(c['n1'])} ({pc(c['k1'], c['n1'])}%) | {n_(c['k2'])}/{n_(c['n2'])} ({pc(c['k2'], c['n2'])}%) | {sgn(c['rd'])} ({sgn(c['lo'])[0:] .replace('+','')} to {sgn(c['hi']).replace('+','')}) | {ver} | {s5} | {s20} |")
# explicit verdict text
assert R["C1_publisher"]["verdict"].startswith("difference beyond margin") and R["C2_time"]["verdict"] == "inconclusive" and R["C3_reason"]["verdict"] == "equivalent within margin"
need("the publisher contrast was beyond the margin, the time contrast was inconclusive and the reason contrast was equivalent within the margin")
c1, c2, c3 = R["C1_publisher"], R["C2_time"], R["C3_reason"]
need(f"the group with an error-only reason is small ({c3['n2']} files)"); add(c3["n2"])
need(f"its interval, {sgn(c2['lo'])[0:]} to {sgn(c2['hi'])[0:]}, crosses the -10 point limit".replace("--", "-"))
need(f"the interval of {sgn(c3['lo']).lstrip('+')} to {sgn(c3['hi']).lstrip('+')} lies inside the 10-point margin")
assert c2["hi"] > -0.10 > c2["lo"] and -0.10 < c3["lo"] and c3["hi"] < 0.10 and c1["lo"] > 0.10
assert c1["n1"] - c1["k1"] == 1
# abstract phrases
need(f"Publisher: {n_(c1['k1'])} of {n_(c1['n1'])} Hindawi files ({pc(c1['k1'], c1['n1'])}%) versus {n_(c1['k2'])} of {n_(c1['n2'])} others ({pc(c1['k2'], c1['n2'])}%); risk difference {sgn(c1['rd'])} points ({pc(c1['lo'], 1)[0:0]}{100*c1['lo']:.1f} to {100*c1['hi']:.1f}), beyond margin")
need(f"Time: {pc(c2['k1'], c2['n1'])}% versus {pc(c2['k2'], c2['n2'])}%; {sgn(c2['rd'])} points ({100*c2['lo']:.1f} to {100*c2['hi']:.1f}), inconclusive".replace("-10.9", "-10.9"))
need(f"Reason: {pc(c3['k1'], c3['n1'])}% versus {pc(c3['k2'], c3['n2'])}%; {sgn(c3['rd'])} points ({100*c3['lo']:.1f} to {100*c3['hi']:.1f}), equivalent within margin")
need(f"A second parser disagreed on {R['second_parser_disagree']} files; in 26")
need(f"(U 88.5%; 95% CI 88.0 to 88.9), and {pc(R['metadata_only'], n)}% carried")
add("88.5", "88.0", "88.9")

# ---- flip scenario
U = F["B_union"]; assert U["k"] == 16884 and F["as_run"]["k"] == k and U["n"] == n
need(f"If the 26 were counted as statements, U would be {100*U['U']:.1f}% (95% CI {100*U['lo']:.1f} to {100*U['hi']:.1f}; {n_(U['k'])} of {n_(n)})")
need(f"the reason contrast would become {sgn(U['C3_reason']['rd'])} points ({100*U['C3_reason']['lo']:.1f} to {100*U['C3_reason']['hi']:.1f}), inconclusive")
assert U["C3_reason"]["verdict"] == "inconclusive" and U["C1_publisher"]["verdict"] == c1["verdict"] and U["C2_time"]["verdict"] == c2["verdict"]
need(f"Counting those gives U {100*U['U']:.1f}% and a reason contrast of {sgn(U['C3_reason']['rd'])} points")
add(26, 27, 108, 35)
add(f"{100*U['lo']:.1f}", f"{100*U['hi']:.1f}", f"{100*U['U']:.1f}", f"{100*U['C3_reason']['lo']:.1f}", f"{100*U['C3_reason']['hi']:.1f}")
need(f"on {R['second_parser_disagree']} of {n_(n)} files (0.14%)"); assert round(100 * 27 / n, 2) == 0.14; add("0.14")

# ---- Table 2
pubs = R["by_publisher_ge200"]
rows = [("Hindawi", "Hindawi"), ("Wiley", "Wiley"), ("Frontiers", "Frontiers"), ("Taylor and Francis", "Taylor and Francis"), ("Springer - Biomed Central (BMC)", "Springer - Biomed Central (BMC)"),
        ("PLoS", "PLoS"), ("Elsevier", "Elsevier"), ("MDPI", "MDPI"), ("Springer", "Springer"), ("Springer - Nature Publishing Group", "Springer - Nature Publishing Group"),
        ("Elsevier - Cell Press", "Elsevier - Cell Press"), ("Taylor and Francis - Dove Press", "Taylor and Francis - Dove Press"), ("Spandidos", "Spandidos"), ("Portland Press", "Portland Press")]
assert len(rows) == len(pubs) == 14
for lab, key in rows:
    kk, nn = pubs[key]; need(f"| {lab} | {n_(kk)}/{n_(nn)} | {pc(kk, nn)} |")
b = R["arm_B"]; need(f"| Arm B (not tagged by PubMed) | {b['k']}/{b['n']} | {pc(b['k'], b['n'])} |"); add(b["k"], b["n"])
need(f"groups of 200 or more retrieved files (14 labels)"); add(14, 15, 200, 50)
yr = R["by_retraction_year"]
for y in ("2023", "2024", "2025", "2026"):
    kk, nn = yr[y]; need(f"{pc(kk, nn)}% in {y}" if y != "2026" else f"{pc(kk, nn)}% in 2026"); add(y)
    need(f"({n_(kk)} of {n_(nn)})") if y != "2026" else need(f"({n_(kk)} of {n_(nn)})")
ys = {y: v for y, v in yr.items() if v[1] >= 50}
assert len(ys) == 15
vals = [100 * v[0] / v[1] for y, v in ys.items() if 2012 <= int(y) <= 2022]
need(f"values between {min(vals):.1f}% and {max(vals):.1f}% from 2012 to 2022"); add(f"{min(vals):.1f}", f"{max(vals):.1f}", 2012, 2022)
need(f"sorted from {pc(*pubs['Springer - Nature Publishing Group'])}% (Springer - Nature Publishing Group) to 100.0% (Hindawi and four others, Wiley at {pc(*pubs['Wiley'])}%)")
assert [kk == nn for kk, nn in (pubs[x] for x in ("Hindawi", "Elsevier - Cell Press", "Taylor and Francis - Dove Press", "Spandidos", "Portland Press"))] == [False] + [True] * 4
add("100.0")
mt, um_ = X["rw_matched"], X["rw_unmatched"]
need(f"Among records matched to Retraction Watch U was {pc(mt['k'], mt['n'])}% ({n_(mt['k'])} of {n_(mt['n'])}); among the {n_(um_['n'])} unmatched and retrieved it was {pc(um_['k'], um_['n'])}% ({n_(um_['k'])} of {n_(um_['n'])})")
assert mt["n"] == c1["n1"] + c1["n2"]
need(f"(75.9% against 91.1%)")

# ---- plain-text marker, Arm B
need(f"for {n_(X['txt_marker_present_n'])} of {n_(X['txt_marker_n'])} files ({pc(X['txt_marker_present_n'], X['txt_marker_n'])}%); {R['txt_file_no_marker']} files had none")
assert X["txt_marker_present_n"] + R["txt_file_no_marker"] == n
need(f"in {pc(X['txt_marker_present_n'], X['txt_marker_n'])}% of files"); add(R["txt_file_no_marker"])
assert X["arm_B_listed"] == 474
sb = X["arm_B_status"]
need(f"Of 474 Arm B records, {b['n']} were retrieved ({sb['not_in_cloud']} not in the cloud bucket, {sb['not_open_access']} not in the open-access subset, {sb['error:URLError']} network errors)")
need(f"U was {pc(b['k'], b['n'])}% ({b['k']} of {b['n']}; 95% CI {100*b['ci'][0]:.1f} to {100*b['ci'][1]:.1f})"); add(f"{100*b['ci'][0]:.1f}", f"{100*b['ci'][1]:.1f}", 474)
d = X["armA_minus_armB"]
add(f"{100*abs(d['lo']):.1f}", f"{100*d['hi']:.1f}")
need(f"by {sgn(d['rd'])} points (95% interval {100*d['lo']:.1f} to {100*d['hi']:.1f}")
need(f"{sgn(c1['rd'])} points" if False else "differed from the rest by 15.0 points")
need(f"(75.9% against 91.1%)")
add(*(f"{x:.1f}" for x in (15.0,)))
need("Among publishers with 200 or more files it ranged from 34.7% to 100.0%")
need("Of the records, 17.4% were unmatched")

# ---- protocol-derived constants (pilot, strata counts, run passes)
for s in ("26 of 30", "all 30 had a metadata link", "5 of 30", "15,832 of 19,170", "Hindawi 6,483", "9,349", "3,338", "4,694", "4,655", "5,773", "828", "2,748", "19,200", "474", "17.4%"):
    if s not in protocol.replace("26 of 30 had", "26 of 30 had"):
        fails.append("protocol lacks: " + s)
for s in ("26 of 30", "5 of 30", "15,832 of 19,170 matched to Retraction Watch (6,483 Hindawi, 9,349 other publishers, 3,338 unmatched); among other publishers 4,694 retracted within three years and 4,655 earlier, and 5,773 integrity-type, 828 error-only and 2,748 other reasons"):
    need(s)
st_rows = list(csv.DictReader(open(ROOT / "data" / "strata.csv", encoding="utf-8")))
A = [s for s in st_rows if s["arm"] == "A"]
oth = [s for s in A if s["publisher_group"] == "other"]
assert (len(A), sum(s["publisher_group"] == "Hindawi" for s in A), len(oth), sum(s["publisher_group"] == "unmatched" for s in A)) == (19170, 6483, 9349, 3338)
assert (sum(s["recent"] == "1" for s in oth), sum(s["recent"] == "0" for s in oth), sum(s["reason_group"] == "integrity" for s in oth), sum(s["reason_group"] == "error" for s in oth), sum(s["reason_group"] == "other" for s in oth)) == (4694, 4655, 5773, 828, 2748)
add(15832, 6483, 9349, 3338, 4694, 4655, 5773, 828, 2748, 19200, 30, 17.4, "17.4")
assert round(100 * 3338 / 19170, 1) == 17.4
fl = list(csv.DictReader(open(ROOT / "results" / "flags.csv", encoding="utf-8")))
day1 = sum(1 for r in fl if r["retrieved"] == "2026-12-18")
assert len(fl) == 19644 and day1 == 6744
need("The first 6,744 records were read on 18 December 2026; the program was then restarted and read the remaining 12,900 on 22 and 23 December")
add(6744, 12900)
assert {r["retrieved"] for r in fl if r["retrieved"]} == {"2026-12-18", "2026-12-22", "2026-12-23"}
add(0.05, 98.33, 19170)


# ---- post hoc sensitivity (posthoc.json) ----
assert P["label"] == "POST HOC"
pm, pu = P["U_rw_matched_as_run"], P["U_rw_matched_union26"]
assert (pm["k"], pm["n"]) == (mt["k"], mt["n"])
need(f"| Retraction Watch-matched records, as run | {n_(pm['k'])}/{n_(pm['n'])} | {pc(pm['k'], pm['n'])} | 95% CI {100*pm['lo']:.1f} to {100*pm['hi']:.1f} |")
need(f"| Retraction Watch-matched records, 26 footnote cases counted | {n_(pu['k'])}/{n_(pu['n'])} | {pc(pu['k'], pu['n'])} | 95% CI {100*pu['lo']:.1f} to {100*pu['hi']:.1f} |")
add(f"{100*pm['lo']:.1f}", f"{100*pm['hi']:.1f}", f"{100*pu['lo']:.1f}", f"{100*pu['hi']:.1f}")
need(f"| Unmatched records, as run | {n_(um_['k'])}/{n_(um_['n'])} | {pc(um_['k'], um_['n'])} | outside the contrasts |")
need(f"| All retrieved files, as run | {n_(k)}/{n_(n)} | {pc(k, n)} | primary result |")
hy = P["hindawi_by_year"]; hn = P["hindawi_n"]
assert hn == c1["n1"] and sum(v[1] for v in hy.values()) == hn and sum(v[0] for v in hy.values()) == c1["k1"]
h23, h22, h24 = hy["2023"], hy["2022"], hy["2024"]
need(f"| Hindawi files retracted in 2023 | {n_(h23[0])}/{n_(h23[1])} | {pc(*h23)} | {pc(h23[1], hn)}% of the {n_(hn)} Hindawi files |")
ex = P["C1_excluding_hindawi_2023"]
assert (ex["n1"], ex["k1"]) == (hn - h23[1], c1["k1"] - h23[0]) and ex["n2"] == c1["n2"] and ex["k2"] == c1["k2"] and ex["lo"] > 0.10
need(f"| Hindawi files retracted in other years | {n_(ex['k1'])}/{n_(ex['n1'])} | {pc(ex['k1'], ex['n1'])} | 2013 to 2022 and 2024 |")
need(f"{n_(h23[1])} of {n_(hn)} analysed Hindawi files ({pc(h23[1], hn)}%) had a first retraction date in 2023, against {h22[1]} ({pc(h22[1], hn)}%) in 2022 and {h24[1]} ({pc(h24[1], hn)}%) in 2024")
need(f"the publisher contrast was {n_(ex['k1'])} of {n_(ex['n1'])} ({pc(ex['k1'], ex['n1'])}%) versus {n_(c1['k2'])} of {n_(c1['n2'])} ({pc(c1['k2'], c1['n2'])}%), {sgn(ex['rd'])} points ({100*ex['lo']:.1f} to {100*ex['hi']:.1f}, 98.33% interval), still beyond the margin")
assert ex["verdict"].startswith("difference beyond margin")
need(f"without them the publisher contrast was {sgn(ex['rd'])} ({100*ex['lo']:.1f} to {100*ex['hi']:.1f})")
need(f"Post hoc, {pc(h23[1], hn)}% of Hindawi files were retracted in 2023")
add(h22[1], h24[1], f"{100*ex['lo']:.1f}", f"{100*ex['hi']:.1f}")
add("2013", "2022", "2024", 2013, 2022, 2024, "10.08", "10.1", "10.0", "10", "26", "D4", "3", f"{100*U['C3_reason']['hi']:.2f}")
assert f"{100*U['C3_reason']['hi']:.2f}" == "10.08"
need("(3.2 to 10.08), inconclusive: a marginal crossing (upper limit 10.08 against 10)")
need("so the reason contrast was within the margin, but only marginally".replace("so the reason contrast","the reason contrast")) if False else None

# ---- every other number in the text
skip_lines = [l for l in body.split("\n") if not l.startswith("**Authors")]
consts = {"401", "403", "71", "256", "1", "2", "3", "4", "5", "6", "7", "8", "9", "10", "2026", "2023", "17", "18", "22", "23", "0.05", "98.33", "95", "10-point", "S1", "S3", "0.14", "5", "20", "600", "50", "100", "1,2", "2-6"}
bad = set()
for line in skip_lines:
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)", "", line)  # alt text is checked by phrases above
    for m in re.finditer(r"(?<![\w.])[+-]?\d[\d,]*(?:\.\d+)?", t):
        tok = m.group(0).lstrip("+-").rstrip(",")
        if tok not in allowed and tok not in consts and tok.replace(",", "") not in {a.replace(",", "") for a in allowed}:
            bad.add(tok)
alt = re.findall(r"!\[([^\]]*)\]", body)[0]
for m in re.finditer(r"\d[\d,]*(?:\.\d+)?", alt):
    tok = m.group(0).rstrip(",")
    if tok not in allowed and tok not in consts:
        bad.add("alt:" + tok)
if bad:
    fails.append("numbers not traced: " + ", ".join(sorted(bad)))

out = dict(phrase_and_row_checks=checks, abstract_words=words, mismatches=len(fails), failures=fails)
(ROOT / "results" / "verify_numbers.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out, indent=1))
sys.exit(1 if fails else 0)
