"""Draw a seeded random sample of parsed analyses for a person to check against the registry pages.
Usage: python code/make_check_sample.py <analyses_csv> <out_csv> [n=50] [seed=20261224]
The output (registry identifiers, the values parsed here) is meant for the checker only; keep it out of the repository."""
import sys
import pandas as pd

csv, out = sys.argv[1], sys.argv[2]
n = int(sys.argv[3]) if len(sys.argv) > 3 else 50
seed = int(sys.argv[4]) if len(sys.argv) > 4 else 20261224
df = pd.read_csv(csv, low_memory=False)
df = df[(df.outcome_type == "PRIMARY") & (df.scale == "ratio")]
if len(df) < n:
    raise SystemExit("FAIL CLOSED: fewer analyses than requested")
s = df.sample(n=n, random_state=seed)[["nct_id", "aid", "param_type", "est", "lo", "hi", "ci_pct", "p", "pmod", "nit"]].copy()
for c in ("registry_page_estimate", "registry_page_lower", "registry_page_upper", "registry_page_p", "primary_outcome_confirmed_yes_no", "notes"):
    s[c] = ""
s.to_csv(out, index=False)
print("wrote", len(s), "rows")
