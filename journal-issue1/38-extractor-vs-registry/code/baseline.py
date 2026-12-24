"""The comparator of PROTOCOL.md section 4: one short regular expression. Hashed before any run."""
import re

from lib import normalise

N = r"(-?(?:\d+(?:\.\d+)?|\.\d+))"
PATTERN = re.compile(
    N + r"\s*%?\s*[;,(\[]?\s*(?:95\s*%\s*)?(?:CI|confidence interval(?:\s*[\[(]CI[\])])?)"
    r"[,:=\s\[(]{0,6}" + N + r"\s*%?\s*(?:to|-|,|;)\s*" + N, re.IGNORECASE)


def extract(text):
    return [{"type": None, "est": float(a), "lo": float(b), "hi": float(c)}
            for a, b, c in PATTERN.findall(normalise(text))]
