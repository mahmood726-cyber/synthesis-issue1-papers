"""Post hoc checks added after the run (DEVIATIONS.md E8). The frozen rules are not changed.

    python -B code/posthoc_checks.py    writes results/posthoc.json (counts only)
"""
import collections
import gzip
import json
import re

import rules
from common import LOCAL, RESULTS, iter_studies, nct_of, verify_snapshot, write_json


def whole_word_type(param_type):
    """rules.analysis_type with 'ratio' matched only as a whole word."""
    s = str(param_type or "").lower()
    if re.search(r"\bratios?\b", s) or "relative risk" in s or "gmr" in s or s.strip() in ("hr", "or", "rr"):
        return "ratio"
    return "difference" if "diff" in s else "unknown"


def main():
    verify_snapshot()
    with gzip.open(LOCAL / "trials.jsonl.gz", "rt", encoding="utf-8") as fh:
        stratum = {t["nct"]: t["stratum"] for t in map(json.loads, fh)}
    status, changed = collections.Counter(), collections.Counter()
    frozen = rules.analysis_type
    for s in iter_studies():
        first = rules.primary_outcomes(s)[0]
        status[first.get("reportingStatus") or "NOT_GIVEN"] += 1
        rules.analysis_type = whole_word_type
        a, b = rules.outcome_routes(first, rules.is_crossover(s))
        rules.analysis_type = frozen
        new, old = rules.stratum(bool(a), bool(b)), stratum[nct_of(s)]
        if new != old:
            changed[f"{old}->{new}"] += 1
    write_json(RESULTS / "posthoc.json", {"first_primary_reporting_status": dict(status),
                                          "whole_word_ratio_strata_changed": dict(changed)})
    print(dict(status), dict(changed))


if __name__ == "__main__":
    main()
