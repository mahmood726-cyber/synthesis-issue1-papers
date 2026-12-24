"""POST HOC analyses for study 66 (added 18 Dec 2026 after the frozen main run; none was in the protocol).
Usage: python -B code/posthoc.py data results/main.json adjudication/adjudication.json results/posthoc.json
Reads only committed inputs and results; no network. Every figure it writes is labelled post hoc in the paper.
"""
import collections
import json
import sys

import boxlib as B
from load import load

data, main_json, adj_json, out = sys.argv[1:5]
res = json.load(open(main_json, encoding="utf-8"))
adj = json.load(open(adj_json, encoding="utf-8"))
groups, index, as_of = load(data, ("main",))
rows = res["rows"]
A = [r for r in rows if r.get("ref_state") == "box" and r["result"] in ("concordant", "generic lacks")]
L = [r for r in A if r["result"] == "generic lacks"]
assert len(A) == 236 and len(L) == 15


def wil(k, n):
    lo, hi = B.wilson(k, n)
    return [round(lo, 6), round(hi, 6)]


def key_of(r):
    return (tuple(r["group"][0]), r["group"][1], r["group"][2])


# 1. product type of reference and generic labels in the 236 groups
ptype = {}
for r in A:
    ref, gen = B.group_labels(key_of(r), groups[key_of(r)], index)
    ref, gen = B.original_only(ref) or ref, B.original_only(gen)
    rt = collections.Counter(t for x in ref for t in (x.get("product_type") or ["?"]))
    gt = collections.Counter(t for x in gen for t in (x.get("product_type") or ["?"]))
    ptype[key_of(r)] = (rt, gt)
nonrx_ref = [k for k, (rt, gt) in ptype.items() if any(t != "HUMAN PRESCRIPTION DRUG" for t in rt)]
nonrx_gen = [k for k, (rt, gt) in ptype.items() if any(t != "HUMAN PRESCRIPTION DRUG" for t in gt)]
allrx = [r for r in A if key_of(r) not in set(nonrx_ref) | set(nonrx_gen)]
allrx_k = sum(r["result"] == "generic lacks" for r in allrx)

# 2. map first-direction adjudication codes to the 15 groups through the lacking labels' set ids
lack_sets = {}
for r in L:
    ids = set(r["discordant"])
    lack_sets[key_of(r)] = ids
sid_by_id = {}
for r in L:
    ref, gen = B.group_labels(key_of(r), groups[key_of(r)], index)
    for x in gen:
        sid_by_id[x["id"]] = x["set_id"]
        sid_by_id[x["set_id"]] = x["set_id"]
code_of = {}
for a in adj:
    if a["direction"] != "A":
        continue
    for k, ids in lack_sets.items():
        sids = {sid_by_id.get(i, i) for i in ids}
        if sids & set(a["set_ids"]):
            code_of[k] = a["reason"]
codes = collections.Counter(code_of.values())
assert sum(codes.values()) == 15, codes
# 3. alternative outcome definitions (post hoc)
n_valid = 235  # without the A0 group
k_content = codes["A3"]               # neither box nor content present
k_nobox_text_elsewhere = codes["A1"]

# 4. sensitivity to single groups / label level without the biggest group
big = max(L, key=lambda r: len(r["discordant"]))
lab_all = (sum(len(r["discordant"]) for r in L), sum(r["n_generic"] for r in A))
lab_wo = (lab_all[0] - len(big["discordant"]), lab_all[1] - big["n_generic"])

# 5. group size and discordance (more labels, more chances)
size_bins = [(1, 1), (2, 5), (6, 10), (11, 100)]
bins = []
for lo, hi in size_bins:
    g = [r for r in A if lo <= r["n_generic"] <= hi]
    kk = sum(r["result"] == "generic lacks" for r in g)
    bins.append({"generic_labels_in_group": f"{lo}-{hi}" if hi < 100 else f"{lo}+", "groups": len(g), "lacking": kk,
                 "wilson": wil(kk, len(g)) if g else None})
# label-level share of lacking per group among discordant: mean fraction
frac = sorted(round(len(r["discordant"]) / r["n_generic"], 3) for r in L)
# expected probability if each label lacked independently at the label rate (illustration only)
p_lab = lab_all[0] / lab_all[1]
exp_k = sum(1 - (1 - p_lab) ** r["n_generic"] for r in A)

# 6. thresholds around the observed rate: k needed for each verdict at n=236 and n=235
def kneed(n):
    common = next(k for k in range(n + 1) if B.verdict(k, n) == "common")
    rare_max = max((k for k in range(n + 1) if B.verdict(k, n) == "rare"), default=None)
    return common, rare_max

doc = {
    "label": "POST HOC (not in the frozen protocol)",
    "product_type": {"groups_with_non_prescription_reference_label": len(nonrx_ref),
                     "groups_with_non_prescription_original_generic_label": len(nonrx_gen),
                     "all_prescription_groups": len(allrx), "all_prescription_lacking": allrx_k,
                     "all_prescription_wilson": wil(allrx_k, len(allrx)) if allrx else None,
                     "all_prescription_verdict": B.verdict(allrx_k, len(allrx)) if allrx else None},
    "codes_first_direction": dict(codes),
    "content_absent": {"k_A3": k_content, "n": n_valid, "p": k_content / n_valid, "wilson": wil(k_content, n_valid),
                       "verdict": B.verdict(k_content, n_valid)},
    "text_present_without_box_section": {"k_A1_A2": codes["A1"] + codes["A2"], "n": n_valid, "p": (codes["A1"] + codes["A2"]) / n_valid,
                                          "wilson": wil(codes["A1"] + codes["A2"], n_valid)},
    "text_elsewhere_only": {"k_A1": k_nobox_text_elsewhere, "n": n_valid, "p": k_nobox_text_elsewhere / n_valid,
                            "wilson": wil(k_nobox_text_elsewhere, n_valid)},
    "label_level_all": {"lacking": lab_all[0], "labels": lab_all[1], "p": lab_all[0] / lab_all[1], "wilson": wil(*lab_all)},
    "label_level_without_largest_group": {"lacking": lab_wo[0], "labels": lab_wo[1], "p": lab_wo[0] / lab_wo[1], "wilson": wil(*lab_wo),
                                          "largest_group_lacking": len(big["discordant"]), "largest_group_labels": big["n_generic"]},
    "group_size_bins": bins,
    "fraction_lacking_within_discordant_groups": frac,
    "expected_discordant_groups_if_labels_lacked_independently_at_label_rate": round(exp_k, 2),
    "k_for_common_and_max_k_for_rare": {"n236": kneed(236), "n235": kneed(235)},
    "leave_one_group_out_range": [wil(14, 235), wil(15, 235)],
    "verdict_14_of_235": B.verdict(14, 235), "verdict_11_of_235": B.verdict(11, 235),
    "wilson_0_of_236": wil(0, 236), "wilson_1_of_236": wil(1, 236), "wilson_1_of_235": wil(1, 235),
}
json.dump(doc, open(out, "w", encoding="utf-8"), indent=1)
print(json.dumps(doc, indent=1))
