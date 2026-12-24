"""Post hoc checks on the retest, labelled as such in the manuscript. Run from anywhere."""
import json, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]
sys.path[:0] = [str(ROOT / "code")]; sys.dont_write_bytecode = True
import baseline
from lib import score_triplet
from score import cluster_interval

load = lambda p: json.loads((ROOT / p).read_text(encoding="utf-8"))
T, D = load("retest/data/reference.json"), load("data/reference.json")
R = {r["pmid"]: r for r in load("retest/data/records.json")}
P = sorted({t["pmid"] for t in T}, key=int)
M = {"old": load("retest/results/outputs_old.json"), "new": load("retest/results/outputs_new.json"),
     "regex_cleaned": {p: baseline.extract(R[p]["text"]) for p in P},
     "regex_raw": {p: [{"type": None, "est": float(a), "lo": float(b), "hi": float(c)}
                       for a, b, c in baseline.PATTERN.findall(R[p]["text"])] for p in P}}
hit = {k: [int(score_triplet(t["class"], t["printed"], o[t["pmid"]])["outcome"] == "match") for t in T] for k, o in M.items()}
out = {"by_class": {}, "trial_overlap": {}}
for c in sorted({t["class"] for t in T}):
    i = [n for n, t in enumerate(T) if t["class"] == c]
    out["by_class"][c] = {"n": len(i), **{k: sum(h[n] for n in i) for k, h in hit.items()}}
dev_nct, dev_pmid = {t["nct"] for t in D}, {t["pmid"] for t in D}
keep = [n for n, t in enumerate(T) if t["nct"] not in dev_nct]
out["trial_overlap"] = {"shared_pmids": len(dev_pmid & set(P)), "shared_trials": len(dev_nct & {t["nct"] for t in T}),
                        "values_without_shared_trials": len(keep), **{k: sum(h[n] for n in keep) for k, h in hit.items()}}
d = [(T[n]["pmid"], hit["new"][n] - hit["old"][n]) for n in keep]
out["trial_overlap"]["new_minus_old"] = sum(v for _, v in d) / len(d)
out["trial_overlap"]["cluster95"] = cluster_interval(d, seed=20261219)
# values the revised version returns that the old one did not, and the reverse (per abstract)
key = lambda e: (e["est"], e["lo"], e["hi"])
full = lambda o, p: {key(e) for e in o[p] if None not in key(e)}
truth = {(t["pmid"], tuple(map(float, t["printed"]))) for t in T}
added = [(p, k) for p in P for k in full(M["new"], p) - full(M["old"], p)]
gone = [(p, k) for p in P for k in full(M["old"], p) - full(M["new"], p)]
ok = lambda L: sum((p, tuple(map(float, k))) in truth for p, k in L)
out["values_added"] = {"n": len(added), "in_reference": ok(added)}
out["values_removed"] = {"n": len(gone), "in_reference": ok(gone)}
# same interval returned with the opposite-signed estimate: a sign may have been lost or gained
out["sign_conflicts"] = {k: sum(1 for p in P for a in full(o, p) for b in full(o, p)
                                if a[0] > 0 and b == (-a[0], a[1], a[2])) for k, o in M.items() if k in ("old", "new")}
(ROOT / "results" / "retest_post_hoc.json").write_text(json.dumps(out, indent=1), encoding="utf-8")
print(json.dumps(out, indent=1))
