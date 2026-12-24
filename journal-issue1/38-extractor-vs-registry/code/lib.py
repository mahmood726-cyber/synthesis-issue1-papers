"""Shared rules of PROTOCOL.md sections 2-4. No network, no extractor."""
import re
from decimal import Decimal, InvalidOperation, ROUND_DOWN, ROUND_HALF_UP

DASHES = "−‒–—‐‑"
# A minus is a sign only when it does not follow a digit (with or without a space): "0.45-0.85" is a range.
NUMBER = re.compile(r"(?:(?<!\d)(?<!\d )-)?(?<![\d.])(?:\d+(?:\.\d+)?|\.\d+)")


def normalise(text):
    """One character stays one character, so positions are unchanged."""
    for d in DASHES:
        text = text.replace(d, "-")
    return re.sub(r"(?<=\d)·(?=\d)", ".", text)


def numbers(text):
    return [(m.start(), m.end(), m.group()) for m in NUMBER.finditer(normalise(text))]


def classify(param_type):
    """Registry paramType -> HR, OR, RR, RATE, MD, RD or None (excluded)."""
    t = " ".join((param_type or "").lower().replace("-", " ").split())
    if not t or re.search(r"\blog|\bln\b|reduction|efficacy|1 (minus )?(hazard|risk|rate|odds)|percent(age)? change|"
                          r"standardi|geometric|median", t):
        return None
    ratio, diff = "ratio" in t, "diff" in t
    if ratio and diff:
        return None
    if "hazard ratio" in t or t == "hr":
        return "HR"
    if "odds ratio" in t or t == "or":
        return "OR"
    if "rate ratio" in t:
        return "RATE"
    if "risk ratio" in t or "relative risk" in t or t == "rr":
        return "RR"
    if not diff:
        return None
    if re.search(r"risk diff|diff\w* in (the )?(proportion|percentage|response rate|risk)|(proportion|percentage) diff", t):
        return "RD"
    if re.search(r"mean|\bls ?m", t):
        return "MD"
    return None


EXTRACTOR_CLASS = {"HR": {"HR"}, "OR": {"OR"}, "RR": {"RR"}, "RATE": {"IRR", "RR"}, "MD": {"MD"}, "RD": {"ARD", "RD"}}
RATIO = {"HR", "OR", "RR", "RATE"}


def to_decimal(value):
    try:
        d = Decimal(str(value).replace(",", "").strip())
    except InvalidOperation:
        return None
    return d if d.is_finite() else None


def places(token):
    return len(token.split(".")[1]) if "." in token else 0


def printed_matches(token, value):
    """True when the registry value, rounded half-up or truncated to the printed decimals, equals the printed number."""
    q = Decimal(1).scaleb(-places(token))
    printed = Decimal(token)
    try:
        return printed in (value.quantize(q, ROUND_HALF_UP), value.quantize(q, ROUND_DOWN))
    except InvalidOperation:
        return False


def orientations(cls, est, lo, hi):
    yield "as_posted", (est, lo, hi)
    if cls in RATIO:
        if min(est, lo, hi) > 0:
            yield "reciprocal", (1 / est, 1 / hi, 1 / lo)
    else:
        yield "negated", (-est, -hi, -lo)


def find_printed(text, cls, est, lo, hi, window=160):
    """Return the first printed triplet confirmed by the registry values, or None."""
    low = text.lower()
    if not re.search(r"\bci\b|\bcis\b|confidence interval", low):
        return None
    toks = numbers(text)
    for name, values in orientations(cls, est, lo, hi):
        hits = []
        for i, (s, _, a) in enumerate(toks):
            if not printed_matches(a, values[0]):
                continue
            for j in range(i + 1, len(toks)):
                sb, eb, b = toks[j]
                if eb - s > window:
                    break
                if not printed_matches(b, values[1]):
                    continue
                for k in range(j + 1, len(toks)):
                    _, ec, c = toks[k]
                    if ec - s > window:
                        break
                    if not printed_matches(c, values[2]):
                        continue
                    trip = (a, b, c)
                    if not float(b) <= float(a) <= float(c):
                        continue
                    if cls in RATIO and min(places(x) for x in trip) < 2:
                        continue
                    if cls not in RATIO and min(places(x) for x in trip) < 1:
                        continue
                    hits.append({"orientation": name, "start": s, "printed": list(trip)})
        if hits:
            return min(hits, key=lambda h: h["start"])
    return None


def close(a, b):
    return a is not None and b is not None and abs(float(a) - float(b)) <= 1e-9


def score_triplet(cls, printed, effects):
    """Outcome of one reference triplet against the effects returned for its abstract."""
    est, lo, hi = (float(x) for x in printed)
    exact = [e for e in effects if close(e.get("est"), est) and close(e.get("lo"), lo) and close(e.get("hi"), hi)]
    if exact:
        return {"outcome": "match", "class_ok": any(e.get("type") in EXTRACTOR_CLASS[cls] for e in exact)}
    dec = [places(x) for x in printed]
    for e in effects:
        v = (e.get("est"), e.get("lo"), e.get("hi"))
        if None in v:
            continue
        v = tuple(Decimal(str(x)) for x in v)
        p = tuple(Decimal(x) for x in printed)
        if cls in RATIO:
            if min(p) <= 0 or min(v) <= 0:
                continue
            flipped = (1 / p[0], 1 / p[2], 1 / p[1])
        else:
            flipped = (-p[0], -p[2], -p[1])
        if all(abs(x - y) <= Decimal(5).scaleb(-d - 1) for x, y, d in zip(v, flipped, (dec[0], dec[2], dec[1]))):
            return {"outcome": "reversed", "class_ok": None}
    if any(close(e.get("est"), est) for e in effects):
        return {"outcome": "limits_wrong", "class_ok": None}
    return {"outcome": "not_returned", "class_ok": None}


def traceable(effect, text):
    """All three numbers of an effect occur in the abstract, sign included."""
    have = {float(t) for _, _, t in numbers(text)}
    return all(any(close(x, h) for h in have) for x in (effect["est"], effect["lo"], effect["hi"]))
