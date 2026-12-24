"""Merge the two AI reading passes. Usage: python merge_reading.py PASS1.csv PASS2.csv RESULTDIR
Writes reading_pass1.csv, reading_pass2.csv, reading_merged.csv and reading.json.
A code stays undecided ("") where the two passes differ; no AI adjudication.
"""
import collections
import csv
import json
import math
import re
import sys

COLS = ["nct", "code", "cover_date_matches", "earliest_stated_date", "states_before_lock", "basis", "unsure"]
CODES = "ABCU"


def wilson(k, n, z=1.959963984540054):
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * math.sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / d
    return {"k": k, "n": n, "p": p, "lo": max(0, c - h), "hi": min(1, c + h)}


def read(path, expected):
    with open(path, encoding="utf-8-sig", newline="") as f:
        rows = {r["nct"].strip(): {c: (r[c] or "").strip() for c in COLS} for r in csv.DictReader(f)}
    if set(rows) != expected:
        raise SystemExit("%s: trials do not match the sample (%d rows)" % (path, len(rows)))
    for r in rows.values():
        r["code"] = r["code"].upper()
        for c in ("cover_date_matches", "states_before_lock", "unsure"):
            r[c] = r[c].lower()
        r["basis"] = re.sub(r"\S+@\S+", "[address removed]", r["basis"])
        if r["code"] not in CODES or not r["code"]:
            raise SystemExit("bad code " + r["nct"])
    return rows


def write(path, cols, rows):
    with open(path, "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        w.writerows(rows)


def main(path1, path2, resultdir):
    with open(resultdir + "/sample_coding.csv", encoding="utf-8") as f:
        sample = {r["nct"] for r in csv.DictReader(f)}
    a, b = read(path1, sample), read(path2, sample)
    ids = sorted(sample)
    n = len(ids)
    for name, rows in (("reading_pass1.csv", a), ("reading_pass2.csv", b)):
        write(resultdir + "/" + name, COLS, [rows[i] for i in ids])
    merged, out = [], {"n": n}
    for i in ids:
        x, y = a[i], b[i]
        row = {"nct": i}
        for c in ("code", "cover_date_matches", "earliest_stated_date", "states_before_lock"):
            row[c + "_1"], row[c + "_2"] = x[c], y[c]
        row["code_agreed"] = x["code"] if x["code"] == y["code"] else ""
        row["for_human"] = x["code"] != y["code"] or "U" in (x["code"], y["code"])
        merged.append(row)
    write(resultdir + "/reading_merged.csv", list(merged[0]), merged)
    for label, rows in (("pass1", a), ("pass2", b)):
        c = collections.Counter(rows[i]["code"] for i in ids)
        out[label] = {k: wilson(c[k], n) for k in CODES}
        out[label]["cover_date_matches_yes"] = wilson(sum(rows[i]["cover_date_matches"] == "yes" for i in ids), n)
        out[label]["cover_date_matches_no"] = sum(rows[i]["cover_date_matches"] == "no" for i in ids)
        out[label]["states_before_lock_yes"] = wilson(sum(rows[i]["states_before_lock"] == "yes" for i in ids), n)
    both = collections.Counter(r["code_agreed"] for r in merged if r["code_agreed"])
    out["both"] = {k: wilson(both[k], n) for k in CODES}
    agree = sum(both.values())
    pe = sum(out["pass1"][k]["k"] * out["pass2"][k]["k"] for k in CODES) / n / n
    out["agreement"] = {"agree": agree, "n": n, "disagree": n - agree, "kappa": (agree / n - pe) / (1 - pe) if pe < 1 else None}
    out["for_human"] = sum(r["for_human"] for r in merged)
    out["cross"] = {"%s%s" % k: v for k, v in sorted(collections.Counter((a[i]["code"], b[i]["code"]) for i in ids).items())}
    with open(resultdir + "/reading.json", "w", encoding="utf-8") as f:
        json.dump(out, f, indent=1)
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3])
