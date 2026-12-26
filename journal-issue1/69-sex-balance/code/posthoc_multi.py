"""Post hoc addendum to P2: for analysed trials with more than one fully usable Sex/Gender measure whose tables differ,
what the p<0.01 flag would be if the LAST usable measure were used instead of the first (the frozen code uses the first).
Aggregates only. Reads data/audit_parsed_private.json and data/rows_private.csv."""
import csv, json, pathlib
import posthoc_lib as L

ROOT = pathlib.Path(__file__).resolve().parents[1]
recs = json.loads((ROOT / "data" / "audit_parsed_private.json").read_text(encoding="utf-8"))
with open(ROOT / "data" / "rows_private.csv", encoding="utf-8") as f:
    frozen = {r["nct"] for r in csv.DictReader(f)}
n = flag_first = flag_last = changes = 0
e_first = e_last = 0.0
for r in recs:
    if r["nct"] not in frozen:
        continue
    ok = [c["table"] for c in r["cands"] if c["ok"]]
    if len(ok) > 1 and len({tuple(t) for t in ok}) > 1:
        n += 1
        p1, c1 = L.p_and_cum(*ok[0], [0.01])
        p2, c2 = L.p_and_cum(*ok[-1], [0.01])
        flag_first += p1 < 0.01
        flag_last += p2 < 0.01
        changes += (p1 < 0.01) != (p2 < 0.01)
        e_first += c1[0]
        e_last += c2[0]
out = {"analysed_trials_with_differing_usable_measures": n, "flagged_using_first": int(flag_first), "flagged_using_last": int(flag_last),
       "trials_whose_flag_changes": int(changes), "expected_using_first": e_first, "expected_using_last": e_last}
(ROOT / "results" / "posthoc_multi.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(out)
