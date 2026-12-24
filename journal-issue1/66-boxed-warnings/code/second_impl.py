"""Second, independent implementation of the main analysis (written from PROTOCOL.md sections 3-6 and 8).

It does not import boxlib, load, confirm, splxml, run or recompute. It shares only the data files and the web
service. Written after the main run had been started and before its result was read.

Usage: python second_impl.py DATA_DIR main|dev|test OUT.json [CACHE_DIR]
Output: per group: reference set ids, state, generic set ids found lacking, days stable; and the summary at
0/182/365/730 days with a numpy cluster bootstrap (own RNG, so the bootstrap interval is only comparable, not
identical, to run.py's).
"""
import datetime as dt
import gzip
import hashlib
import io
import json
import re
import sys
import time
import urllib.error
import urllib.request
import xml.etree.ElementTree as ET
import zipfile
from collections import defaultdict
from pathlib import Path

import numpy as np
from scipy.stats import binomtest

DM = "https://dailymed.nlm.nih.gov/dailymed"
HL7 = "{urn:hl7-org:v3}"
CACHE = None


def jl(path):
    with gzip.open(path, "rt", encoding="utf-8") as f:
        return [json.loads(x) for x in f]


def web(url, tag):
    """GET with a courtesy delay; no retry after 401/403/404 (raised); optional on-disk cache."""
    if CACHE:
        p = CACHE / (hashlib.sha1((tag + url).encode()).hexdigest() + ".bin")
        if p.exists():
            return p.read_bytes()
    for attempt in range(3):
        time.sleep(0.25)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "label-research-check/1.0"})
            with urllib.request.urlopen(req, timeout=120) as r:
                blob = r.read()
            if CACHE:
                p.write_bytes(blob)
            return blob
        except urllib.error.HTTPError as e:
            if e.code in (401, 403, 404) or attempt == 2:
                raise
        except urllib.error.URLError:
            if attempt == 2:
                raise
        time.sleep(3 * (attempt + 1))


# ---- sample split (section 10) -------------------------------------------------------------------------
def first_word(name):
    m = re.findall(r"[A-Z0-9\-]+", name.upper())
    return m[0] if m else None


def sample_of(ingredients):
    digits = {int(hashlib.sha256(("c66-split-v1|" + w).encode()).hexdigest(), 16) % 10
              for w in map(first_word, ingredients) if w}
    return "dev" if 0 in digits else "test" if 1 in digits else "main"


# ---- eligibility (sections 3 and 5) ----------------------------------------------------------------------
def groups_and_labels(data, which):
    as_of = json.load(open(data + "/manifest.json"))["ndc"]["export_date"].replace("-", "")
    ref_apps, gen_apps = defaultdict(set), defaultdict(set)
    for a in jl(data + "/drugsfda.jsonl.gz"):
        num = a["application_number"]
        for p in a["products"]:
            ing = tuple(sorted({i.strip().upper() for i in p["ingredients"] if i}))
            if not (ing and p["dosage_form"] and p["route"]) or sample_of(ing) != which:
                continue
            k = (ing, p["dosage_form"].strip().upper(), p["route"].strip().upper())
            if num.startswith("ANDA"):
                gen_apps[k].add(num)
            elif num.startswith("NDA") and p["reference_drug"] == "Yes":
                ref_apps[k].add(num)
    live = {}
    for r in jl(data + "/ndc.jsonl.gz"):
        if r["marketing_category"] in ("NDA", "ANDA") and r["finished"]:
            if r["marketing_end_date"] and r["marketing_end_date"] < as_of:
                continue
            if r["listing_expiration_date"] and r["listing_expiration_date"] < as_of:
                continue
            live[r["product_ndc"]] = (r["marketing_category"], r["application_number"], list(r["route"] or []))
    newest = {}
    for x in jl(data + "/labels.jsonl.gz"):
        o = newest.get(x["set_id"])
        if o is None or int(x["version"]) > int(o["version"]):
            newest[x["set_id"]] = x
    by_app = defaultdict(dict)  # (category, app) -> set_id -> (label, routes)
    for x in newest.values():
        if not x["has_pi"]:
            continue
        found = defaultdict(set)
        for code in x["product_ndc"]:
            h = live.get(code)
            if h and h[1] in x["apps"]:
                found[(h[0], h[1])].update(r.upper() for r in h[2])
        for ka, routes in found.items():
            by_app[ka][x["set_id"]] = (x, routes)
    return as_of, ref_apps, gen_apps, by_app


def route_fits(group_route, routes):
    want = {w.strip() for w in re.split(r"[,;]", group_route) if w.strip()}
    have = set(routes)
    if any("INHALATION" in r for r in routes):
        have.add("INHALATION")
    if any(r.startswith(("INTRA", "SUBCUTANEOUS", "EPIDURAL", "INFILTRATION", "SUBMUCOSAL", "PARENTERAL",
                         "PERINEURAL", "SUBCONJUNCTIVAL", "IV (INFUSION)")) for r in routes):
        have.add("INJECTION")
    return not routes or bool(want & have)


def candidate_groups(data, which):
    as_of, ref_apps, gen_apps, by_app = groups_and_labels(data, which)
    out = {}
    for k in sorted(set(ref_apps) & set(gen_apps)):
        ref = {s: x for a in ref_apps[k] for s, (x, r) in by_app[("NDA", a)].items() if route_fits(k[2], r)}
        gen = {s: x for a in gen_apps[k] for s, (x, r) in by_app[("ANDA", a)].items() if route_fits(k[2], r)}
        orig = {s: x for s, x in ref.items() if x["original_packager"]}
        ref = orig or ref
        gen = {s: x for s, x in gen.items() if x["original_packager"]}
        if ref and gen:
            out[k] = (ref, gen)
    return as_of, out


def has_section(x):
    return any(t.strip() for t in x["boxed_warning"])


# ---- SPL reading (section 5, point 5) ---------------------------------------------------------------------
CAPS_HEAD = re.compile(r"^(?:BOXED\s+WARNING|WARNINGS?\s*:\s*[A-Z][A-Z\-]{2,}[\s,;]+(?:[A-Z][A-Z\-]+|AND|OF)\b)")


def read_spl(blob):
    """-> (has indications section, has box)"""
    root = ET.fromstring(blob)
    indications = False
    box = False
    in_box = set()
    for sec in root.iter(HL7 + "section"):
        c = sec.find(HL7 + "code")
        if c is None:
            continue
        if c.get("code") == "34067-9":
            indications = True
        if c.get("code") == "34066-1":
            if len(" ".join("".join(sec.itertext()).split())) > 40:
                box = True
            in_box.update(id(n) for n in sec.iter())
    if not box:
        for n in root.iter():
            if id(n) in in_box or n.tag not in {HL7 + t for t in ("title", "paragraph", "content", "caption", "td")}:
                continue
            t = " ".join("".join(n.itertext()).split())
            m = re.search(r"BOXED\s+WARNING|WARNINGS?\s*:\s*[A-Z][A-Z\-]{2,}[\s,;]+(?:[A-Z][A-Z\-]+|AND|OF)\b", t)
            if m and m.start() < 20 and "see" not in t[:m.start()].lower():
                box = True
                break
    return indications, box


def state_now(set_id):
    try:
        has_pi, box = read_spl(web(f"{DM}/services/v2/spls/{set_id}.xml", "cur"))
    except urllib.error.HTTPError as e:
        if e.code == 404:
            return "absent"
        raise
    return ("box" if box else "none") if has_pi else "no_pi"


def days_stable(set_id, state, as_of):
    hist = json.loads(web(f"{DM}/services/v2/spls/{set_id}/history.json", "hist"))["data"]["history"]
    vers = sorted(((int(h["spl_version"]), dt.datetime.strptime(h["published_date"].strip(), "%b %d, %Y").date())
                   for h in hist), reverse=True)
    since = as_of
    for number, day in vers:
        if day > as_of:
            continue
        blob = web(f"{DM}/getFile.cfm?setid={set_id}&type=zip&version={number}", "zip")
        with zipfile.ZipFile(io.BytesIO(blob)) as z:
            xml = z.read(next(n for n in z.namelist() if n.lower().endswith(".xml")))
        if ("box" if read_spl(xml)[1] else "none") != state:
            break
        since = day
        if (as_of - since).days >= 730:
            break
    return min((as_of - since).days, 730)


# ---- analysis ---------------------------------------------------------------------------------------------
def analyse(data, which):
    as_of_s, cands = candidate_groups(data, which)
    as_of = dt.datetime.strptime(as_of_s, "%Y%m%d").date()
    rows = []
    for k, (ref, gen) in cands.items():
        # structural eligibility: a box-coded section on some side (section 5.4 "no boxed warning on either side")
        if not any(has_section(x) for x in list(ref.values()) + list(gen.values())):
            continue
        ref_openfda_box = [has_section(x) for x in ref.values()]
        if not all(ref_openfda_box):
            if any(ref_openfda_box) or any(x["signals"] for x in ref.values()):
                rows.append({"group": k, "result": "reference ambiguous"})
            else:
                # reference without a section: direction B candidates
                adds = [s for s, x in gen.items() if has_section(x)]
                if adds:
                    rows.append({"group": k, "result": "direction B candidate", "generic": adds})
            continue
        rs = {s: state_now(s) for s in ref}
        usable = {s: v for s, v in rs.items() if v in ("box", "none")}
        if not usable:
            continue
        if len(set(usable.values())) > 1:
            rows.append({"group": k, "result": "reference ambiguous"})
            continue
        refstate = next(iter(usable.values()))
        if refstate != "box":
            rows.append({"group": k, "result": "ref box not confirmed on XML", "ref": rs})
            continue
        lacking, dropped = [], 0
        for s, x in gen.items():
            if has_section(x):
                continue
            st = state_now(s)
            if st not in ("box", "none"):
                dropped += 1
            elif st == "none":
                lacking.append(s)
        n_gen = len(gen) - dropped
        if n_gen <= 0:
            continue
        row = {"group": k, "result": "generic lacks" if lacking else "concordant", "ref": sorted(usable),
               "lacking": lacking, "n_generic": n_gen}
        if lacking:
            row["days"] = max(days_stable(s, "box", as_of) for s in usable)
        rows.append(row)
        print(len(rows), k[0], row["result"], file=sys.stderr)
    return as_of_s, rows


def summarise(rows, reps=5000, seed=66):
    in_a = [r for r in rows if r["result"] in ("concordant", "generic lacks")]
    out = {"n": len(in_a), "direction_B_candidates": sum(r["result"] == "direction B candidate" for r in rows)}
    clusters = defaultdict(list)
    for r in in_a:
        clusters[r["group"][0]].append(r)
    keys = sorted(clusters)
    rng = np.random.default_rng(seed)
    for w in (0, 182, 365, 730):
        flags = {k: np.array([r["result"] == "generic lacks" and r["days"] >= w for r in clusters[k]]) for k in keys}
        k_ = int(sum(f.sum() for f in flags.values()))
        n = len(in_a)
        ci = binomtest(k_, n).proportion_ci(0.95, method="wilson") if n else None
        stats = []
        for _ in range(reps):
            pick = rng.integers(0, len(keys), len(keys))
            tot = sum(len(flags[keys[i]]) for i in pick)
            stats.append(sum(flags[keys[i]].sum() for i in pick) / tot)
        lo, hi = np.percentile(stats, [2.5, 97.5])
        out[f"stable_{w}"] = {"k": k_, "n": n, "wilson": [ci.low, ci.high] if ci else None,
                              "bootstrap_numpy": [float(lo), float(hi)]}
    out["label_level"] = {"lacking": sum(len(r["lacking"]) for r in in_a if r["result"] == "generic lacks"),
                          "generic_labels": sum(r["n_generic"] for r in in_a)}
    return out


if __name__ == "__main__":
    data, which, outp = sys.argv[1:4]
    if len(sys.argv) > 4:
        CACHE = Path(sys.argv[4])
        CACHE.mkdir(parents=True, exist_ok=True)
    as_of, rows = analyse(data, which)
    res = {"sample": which, "as_of": as_of, "summary": summarise(rows),
           "rows": [dict(r, group=[list(r["group"][0]), r["group"][1], r["group"][2]]) for r in rows]}
    Path(outp).write_text(json.dumps(res, indent=1), encoding="utf-8")
    print(json.dumps(res["summary"], indent=1))
