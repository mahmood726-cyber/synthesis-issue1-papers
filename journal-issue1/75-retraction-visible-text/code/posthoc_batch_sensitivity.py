"""POST HOC (not in the frozen protocol). Reads results/flags.csv and data/strata.csv through analyse75 (unchanged).
Writes results/posthoc.json:
 1. Hindawi analysed files by year of first retraction (strata.csv retraction_date): share of Hindawi in each year;
 2. C1 recomputed excluding Hindawi files retracted in 2023 (the batch year); only year is available, no batch id;
 3. U among Retraction Watch-matched records, with the 26 footnote cases counted as statements;
 4. U by publisher group and Wiley/Hindawi descriptive counts."""
import json, pathlib, sys, collections
ROOT = pathlib.Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "code"))
import analyse75 as an

flags, strata = an.load()
ok = {k: r for k, r in flags.items() if r["status"] == "ok" and k[0] == "A"}
H = collections.Counter(); HU = collections.Counter(); H_noyear = 0
h_in, o_in = [], []
for k, r in ok.items():
    s = strata.get(k)
    if s is None or s["rw_match"] != "1" and s["publisher_group"] not in ("Hindawi", "other"):
        continue
    u = not an.b(r["visible"])
    if s["publisher_group"] == "Hindawi":
        y = (s["retraction_date"] or "")[:4]
        if not y: H_noyear += 1
        H[y] += 1; HU[y] += u
        h_in.append((y, u))
    elif s["publisher_group"] == "other":
        o_in.append(u)
nH = sum(H.values())
out = {"label": "POST HOC", "hindawi_n": nH, "hindawi_no_year": H_noyear,
       "hindawi_by_year": {y: [HU[y], H[y]] for y in sorted(H)},
       "hindawi_share_by_year": {y: H[y] / nH for y in sorted(H)}}
z = an.ZC
c = lambda g1, g2: an.contrast("x", g1, g2)
non = [u for y, u in h_in if y != "2023"]
b23 = [u for y, u in h_in if y == "2023"]
base = c([u for _, u in h_in], o_in)
out["C1_as_run"] = {x: base[x] for x in ("n1", "k1", "n2", "k2", "rd", "lo", "hi", "verdict")}
out["hindawi_non2023_n"] = len(non)
if len(non) >= an.MIN_GROUP:
    r = c(non, o_in); out["C1_excluding_hindawi_2023"] = {x: r[x] for x in ("n1", "k1", "n2", "k2", "rd", "lo", "hi", "verdict")}
else:
    out["C1_excluding_hindawi_2023"] = {"n1": len(non), "k1": sum(non), "verdict": f"not assessable (fewer than {an.MIN_GROUP} files); n={len(non)}, k={sum(non)}"}
out["hindawi_2023_n"] = len(b23); out["hindawi_2023_k"] = sum(b23)
# U among RW-matched, as run and with 26 footnote cases counted (union)
def matched_U(rule):
    k = n = 0
    for key, r in ok.items():
        s = strata.get(key)
        if not s or s["publisher_group"] == "unmatched": continue
        v = an.b(r["visible"])
        if not an.b(r["second_agrees"]): v = rule(v, an.b(r["second_visible"]))
        n += 1; k += (not v)
    lo, hi = an.wilson(k, n)
    return {"k": k, "n": n, "U": k / n, "lo": lo, "hi": hi}
out["U_rw_matched_as_run"] = matched_U(lambda p, s: p)
out["U_rw_matched_union26"] = matched_U(lambda p, s: p or s)
(ROOT / "results" / "posthoc.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out, indent=1))
