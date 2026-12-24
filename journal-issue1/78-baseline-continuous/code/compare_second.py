"""Compare results/results.json (first program) with results/second_results.json (independent second program).
Writes results/second_agreement.json and prints a markdown table. No numbers are typed in: all read from the two files."""
import json, pathlib
R = pathlib.Path(__file__).resolve().parent.parent / "results"
a = json.load(open(R / "results.json")); b = json.load(open(R / "second_results.json"))
rows = []


def add(label, x, y, tol=None):
    rows.append({"quantity": label, "first": x, "second": y,
                 "abs_diff": None if x is None or y is None else abs(x - y)})


for name, ka, kb in (("main", a["main"], b["strata"]["main"]), ("positive control", a["pos"], b["strata"]["positive_control"]),
                     ("negative control", a["neg"], b["strata"]["negative_control"])):
    t1 = ka["by_threshold"]["0.0001"]; t2 = kb["tail"]
    add(f"{name}: measures", ka.get("measures", None) or None, t2["measures"])
    add(f"{name}: gross (p<1e-4) observed", t1["O"], t2["O"])
    add(f"{name}: gross expected", t1["E"], t2["E"])
    b1 = ka["body"]; b2 = kb["body"]
    add(f"{name}: body observed", b1["O"], b2["O"])
    add(f"{name}: body expected", b1["E"], b2["E"])
    add(f"{name}: body ratio", b1["ratio"], b2["ratio"])
    add(f"{name}: body ratio CI low", b1["lo"], b2["ci_lo"])
    add(f"{name}: body ratio CI high", b1["hi"], b2["ci_hi"])
m = a["main"]
add("main: gross excess per 1,000 (first: delta*1000)", m["tail"]["delta"] * 1000, b["strata"]["main"]["tail"]["delta_tail"] * 1000)
add("main: gross excess CI low per 1,000", m["tail"]["lo"] * 1000, b["strata"]["main"]["tail"]["ci_lo"] * 1000)
add("main: gross excess CI high per 1,000", m["tail"]["hi"] * 1000, b["strata"]["main"]["tail"]["ci_hi"] * 1000)
thr = {"1e-06": "p<0.000001", "0.0001": "p<0.0001", "0.001": "p<0.001", "0.01": "p<0.01", "0.05": "p<0.05"}
for k, kk in thr.items():
    add(f"main: observed {kk}", m["by_threshold"][k]["O"], b["main_thresholds"][kk]["observed"])
sy = a["synthetic_null_main"]
add("synthetic null: gross observed (first: 1 draw; second: pooled 4 draws)", sy["by_threshold"]["0.0001"]["O"], b["synthetic_null"]["pooled"]["tail_O"])
add("synthetic null: body ratio (first: 1 draw; second: pooled 4 draws)", sy["body"]["ratio"], b["synthetic_null"]["pooled"]["body_ratio"])
mo = b["strata"]["main"]
verdicts = {"main tail": (a["main"]["tail_verdict"], mo["tail"]["verdict"]), "main body": (a["main"]["body_verdict"], mo["body"]["verdict"]),
            "positive control tail": (a["controls"]["positive_control_tail"], b["strata"]["positive_control"]["tail"]["verdict"]),
            "positive control body": (a["controls"]["positive_control_body"], b["strata"]["positive_control"]["body"]["verdict"]),
            "negative control tail": (a["controls"]["negative_control_tail"], b["strata"]["negative_control"]["tail"]["verdict"]),
            "negative control body": (a["controls"]["negative_control_body"], b["strata"]["negative_control"]["body"]["verdict"])}
out = {"rows": rows, "verdicts": {k: {"first": v[0], "second": v[1], "same": v[0] == v[1]} for k, v in verdicts.items()},
       "second_validation_all_pass": all(v["pass"] for v in b["validation"]), "second_validation_n": len(b["validation"])}
(R / "second_agreement.json").write_text(json.dumps(out, indent=1), encoding="utf-8")


def f(x):
    if x is None: return "n/a"
    return f"{x:,.0f}" if float(x).is_integer() else f"{x:,.4g}"


print("| Quantity | First program | Second program |\n|---|---|---|")
for r in rows:
    print(f"| {r['quantity']} | {f(r['first'])} | {f(r['second'])} |")
print()
for k, v in out["verdicts"].items(): print(k, v)
