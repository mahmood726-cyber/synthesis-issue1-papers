"""Agreement between the third checker and the first two (AMENDMENT_3).

The third checker's verdicts never change the primary result. They give agreement figures and two
sensitivity results: a double-judged item counts as confirmed only if both confirm, or if either does.
"""
from analysis_a1 import analyse, clopper_pearson
from rules import TIER_A

THRESHOLD = 0.80  # binary agreement on double-judged Tier A items below this: verdicts not reproducible


def kappa(pairs, categories):
    """Cohen's kappa; None when chance agreement is 1 (both raters used one category only)."""
    n = len(pairs)
    po = sum(a == b for a, b in pairs) / n
    pe = sum((sum(a == c for a, _ in pairs) / n) * (sum(b == c for _, b in pairs) / n) for c in categories)
    return None if abs(1 - pe) < 1e-12 else (po - pe) / (1 - pe)


def summary(pairs):
    """pairs: [(first verdict, third verdict)]."""
    n = len(pairs)
    if not n:
        return {"n": 0}
    binary = [(a == 1, b == 1) for a, b in pairs]
    same = sum(a == b for a, b in binary)
    same4 = sum(a == b for a, b in pairs)
    return {"n": n, "agree_confirmed_or_not": same, "share": same / n, "interval95": clopper_pearson(same, n),
            "kappa_confirmed_or_not": kappa(binary, (True, False)),
            "agree_four_categories": same4, "share_four_categories": same4 / n,
            "kappa_four_categories": kappa(pairs, (1, 2, 3, 4)),
            "both_confirmed": sum(a and b for a, b in binary),
            "neither_confirmed": sum(not a and not b for a, b in binary),
            "first_only": sum(a and not b for a, b in binary),
            "third_only": sum(b and not a for a, b in binary),
            "table_first_by_third": [[sum((a, b) == (i, j) for a, b in pairs) for j in (1, 2, 3, 4)]
                                     for i in (1, 2, 3, 4)]}


def agreement(trials, key, verdicts, third_items, third):
    """verdicts: joined first-checker verdicts; third: {item: verdict or None} from the third sheet."""
    extra = sorted(set(i for i, v in third.items() if v is not None) - set(third_items))
    if extra:
        raise ValueError(f"third sheet holds verdicts for items that were not drawn: {extra}")
    missing = [i for i in third_items if third.get(i) is None]
    waiting = [i for i in (k["item"] for k in key) if i not in verdicts]
    if missing or waiting:
        return {"status": "PENDING", "third_items_without_verdict": missing, "first_items_without_verdict": len(waiting)}
    tier = {k["item"]: "A" if k["rule"] in TIER_A else "B" for k in key}
    pairs = lambda keep: [(verdicts[i], third[i]) for i in third_items if keep(i)]
    out = {"status": "complete", "all": summary(pairs(lambda i: True)),
           "tierA": summary(pairs(lambda i: tier[i] == "A")), "tierB": summary(pairs(lambda i: tier[i] == "B")),
           "with_checker1": summary(pairs(lambda i: i <= 57)), "with_checker2": summary(pairs(lambda i: i > 57))}
    out["reproducible"] = out["tierA"]["n"] > 0 and out["tierA"]["share"] >= THRESHOLD
    both, either = dict(verdicts), dict(verdicts)
    for i in third_items:
        a, b = verdicts[i], third[i]
        if (a == 1) != (b == 1):
            both[i] = b if a == 1 else a  # the verdict that did not confirm
            either[i] = 1
    for name, v in (("both_must_confirm", both), ("either_confirms", either)):
        res = analyse(trials, key, v)["main"]
        out[name] = {"tierA": res["tierA"], "reliable": res["automatic_flags_reliable"],
                     "tierB_confirmed": {r: x["confirmed"] for r, x in res["tierB_per_rule"].items()}}
    return out
