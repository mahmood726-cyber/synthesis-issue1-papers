"""Study 72: build consecutive-assessment pairs from the EMA PSUSA JSON file."""
import collections
import json
import random
import re

PROC = re.compile(r"^\s*PSUSA\D{0,3}(\d{4,9})\D{0,3}(\d{6})\s*$")
STATE = {"maintenance": "M", "variation": "V"}


def load(path):
    with open(path, encoding="utf-8-sig") as f:
        return json.load(f)["data"]


def parse(proc):
    """(entry number, data lock point 'YYYYMM') or None."""
    m = PROC.match(proc or "")
    if not m:
        return None
    dlp = m.group(2)
    if not ("2012" <= dlp[:4] <= "2026" and "01" <= dlp[4:] <= "12"):
        return None
    return int(m.group(1)), dlp


def months(a, b):
    return (int(b[:4]) - int(a[:4])) * 12 + int(b[4:]) - int(a[4:])


def chains(records):
    """entry -> list of (dlp, state, scope) sorted by DLP; state None = unresolved."""
    slot = collections.defaultdict(list)
    for r in records:
        key = parse(r.get("procedure_number"))
        if key:
            slot[key].append(r)
    out = collections.defaultdict(list)
    for (entry, dlp), rows in slot.items():
        states = {STATE.get((r.get("regulatory_outcome") or "").strip().lower()) for r in rows}
        state = states.pop() if len(states) == 1 else None
        scope = " ".join(sorted((r.get("active_substances_in_scope_of_procedure") or "").lower()
                                for r in rows)).split()
        out[entry].append((dlp, state, " ".join(scope)))
    for v in out.values():
        v.sort(key=lambda t: t[0])
    return dict(out)


def pairs(records):
    """Consecutive records of one entry, both resolved. An unresolved record is never skipped over."""
    out = []
    for entry, v in sorted(chains(records).items()):
        for i in range(1, len(v)):
            (d0, s0, c0), (d1, s1, c1) = v[i - 1], v[i]
            if s0 and s1:
                out.append(dict(entry=entry, dlp0=d0, dlp1=d1, prev=s0, next=s1,
                                gap=months(d0, d1), same_scope=c0 == c1,
                                prev2=v[i - 2][1] if i >= 2 else None))
    return out


def prop(ps, prev):
    sel = [p for p in ps if p["prev"] == prev]
    k = sum(p["next"] == "V" for p in sel)
    return k, len(sel)


def rr(ps):
    a, n = prop(ps, "M")
    c, m = prop(ps, "V")
    if not n or not m or not c:
        return None
    return (a / n) / (c / m)


def rd(ps):
    a, n = prop(ps, "M")
    c, m = prop(ps, "V")
    if not n or not m:
        return None
    return a / n - c / m


def mh_rr(ps, stratum):
    """Mantel-Haenszel risk ratio (after M versus after V)."""
    groups = collections.defaultdict(list)
    for p in ps:
        groups[stratum(p)].append(p)
    num = den = 0.0
    for g in groups.values():
        a, n1 = prop(g, "M")
        c, n0 = prop(g, "V")
        t = n1 + n0
        if t:
            num += a * n0 / t
            den += c * n1 / t
    return num / den if den else None


def boot_ci(ps, stat, reps=10000, seed=72):
    """Percentile 95% interval, resampling entries with replacement."""
    by = collections.defaultdict(list)
    for p in ps:
        by[p["entry"]].append(p)
    keys = sorted(by)
    rng = random.Random(seed)
    vals = []
    for _ in range(reps):
        sample = [p for k in rng.choices(keys, k=len(keys)) for p in by[k]]
        v = stat(sample)
        if v is not None:
            vals.append(v)
    if len(vals) < 0.99 * reps:
        return None
    vals.sort()
    return vals[int(0.025 * (len(vals) - 1))], vals[int(round(0.975 * (len(vals) - 1)))]


def decide(ci, margin=0.60):
    if ci is None:
        return "inconclusive"
    lo, hi = ci
    if hi < margin:
        return "much lower after no change"
    if lo > margin:
        return "not much lower after no change"
    return "inconclusive"
