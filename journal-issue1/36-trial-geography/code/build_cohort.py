"""Build the cohort (protocol section 2) from the saved snapshot. Uses locations ONLY as a yes/no
(at least one country). Prints the qualifying MeSH terms before that filter. Computes no outcome."""
import csv, gzip, hashlib, json, pathlib, xml.etree.ElementTree as ET
from collections import Counter

ROOT = pathlib.Path(__file__).resolve().parent.parent
SNAP = ROOT / "data" / "snapshot"
OUT = ROOT / "data" / "cohort"

INCLUDE = ["Heart Diseases", "Cerebrovascular Disorders", "Hypertension", "Hypertension, Pulmonary",
           "Arterial Occlusive Diseases", "Aortic Diseases", "Aneurysm", "Embolism and Thrombosis"]
EXCLUDE = ["Heart Defects, Congenital", "Hypertension, Portal", "Intracranial Hypertension", "Ocular Hypertension",
           "Hypertension, Pregnancy-Induced", "Vascular Headaches", "Dementia, Vascular", "Retinal Vascular Occlusion"]
# DEVIATIONS.md D2: names in the protocol that are not MeSH 2026 descriptor names.
ALIASES = {"Retinal Vascular Occlusion": ["Retinal Artery Occlusion", "Retinal Vein Occlusion"]}


def load_snapshot():
    manifest = json.loads((SNAP / "manifest.json").read_text(encoding="utf-8"))
    studies = {"base": [], "cond_cardiovascular": []}
    for f in manifest["responses"]:
        raw = gzip.decompress((SNAP / f["file"]).read_bytes())
        if hashlib.sha256(raw).hexdigest() != f["sha256_uncompressed"]:
            raise SystemExit("hash mismatch " + f["file"])
        studies[f["query"]] += json.loads(raw)["studies"]
    for f in manifest["other_files"]:
        if hashlib.sha256((SNAP / f["file"]).read_bytes()).hexdigest() != f["sha256"]:
            raise SystemExit("hash mismatch " + f["file"])
    return manifest, studies


def load_mesh():
    names, trees = {}, {}
    with gzip.open(SNAP / "mesh_desc2026.gz") as fh:
        for _, el in ET.iterparse(fh):
            if el.tag == "DescriptorRecord":
                ui = el.findtext("DescriptorUI")
                names[ui] = el.findtext("DescriptorName/String")
                trees[ui] = [t.text for t in el.findall("TreeNumberList/TreeNumber")]
                el.clear()
    # Supplementary concept records (C-numbers) take the tree numbers of the headings NLM maps them to (D3).
    with gzip.open(SNAP / "mesh_supp2026.gz") as fh:
        for _, el in ET.iterparse(fh):
            if el.tag == "SupplementalRecord":
                ui = el.findtext("SupplementalRecordUI")
                names[ui] = el.findtext("SupplementalRecordName/String")
                heads = [h.text.lstrip("*") for h in el.findall("HeadingMappedToList/HeadingMappedTo/DescriptorReferredTo/DescriptorUI")]
                trees[ui] = [t for h in heads for t in trees[h]]
                el.clear()
    # D3: retired record still used by the registry; a lipid disorder, so it cannot qualify a trial.
    names["C538489"], trees["C538489"] = "Familial hyperchylomicronemia syndrome", []
    return names, trees


def roots(wanted, names, trees):
    by_name = {v: k for k, v in names.items() if k.startswith("D")}
    out = []
    for w in wanted:
        for n in ALIASES.get(w, [w]):
            if n not in by_name:
                raise SystemExit(f"not a MeSH descriptor name: {n}")
            out += trees[by_name[n]]
    return out


def under(tree_numbers, root_numbers):
    return any(t == r or t.startswith(r + ".") for t in tree_numbers for r in root_numbers)


def qualifying(meshes, trees, inc, exc):
    """MeSH ids of the trial's condition terms that qualify it."""
    return [m["id"] for m in meshes if under(trees[m["id"]], inc) and not under(trees[m["id"]], exc)]


def base_fail(study):
    """First reason a record fails criteria 1-5 or the status/enrolment exclusions, else None."""
    p = study["protocolSection"]
    d, s = p.get("designModule", {}), p.get("statusModule", {})
    if d.get("studyType") != "INTERVENTIONAL":
        return "not interventional"
    if p.get("sponsorCollaboratorsModule", {}).get("leadSponsor", {}).get("class") != "INDUSTRY":
        return "lead not industry"
    if d.get("designInfo", {}).get("allocation") != "RANDOMIZED":
        return "not randomised"
    if not {"PHASE2", "PHASE3", "PHASE4"} & set(d.get("phases", [])):
        return "phase"
    if period(study) is None:
        return "start date"
    if s.get("overallStatus") in ("WITHDRAWN", "NOT_YET_RECRUITING"):
        return "withdrawn or not yet recruiting"
    e = d.get("enrollmentInfo", {})
    if e.get("type") == "ACTUAL" and e.get("count") == 0:
        return "actual enrolment 0"
    return None


def period(study):
    year = study["protocolSection"].get("statusModule", {}).get("startDateStruct", {}).get("date", "")[:4]
    if not year.isdigit() or not 2012 <= int(year) <= 2024:
        return None
    return "P1" if int(year) <= 2015 else "P2" if int(year) >= 2021 else "figure_only"


def has_country(study):
    return any(l.get("country") for l in study["protocolSection"].get("contactsLocationsModule", {}).get("locations", []))


def nct(study):
    return study["protocolSection"]["identificationModule"]["nctId"]


def meshes_of(study):
    return study.get("derivedSection", {}).get("conditionBrowseModule", {}).get("meshes", [])


def main():
    manifest, studies = load_snapshot()
    names, trees = load_mesh()
    inc, exc = roots(INCLUDE, names, trees), roots(EXCLUDE, names, trees)
    base = sorted(studies["base"], key=nct)
    if len({nct(s) for s in base}) != len(base):
        raise SystemExit("duplicate NCT ids in snapshot")
    unknown = {m["id"] for s in base for m in meshes_of(s)} - set(trees)
    if unknown:
        raise SystemExit(f"registry MeSH ids missing from MeSH 2026: {sorted(unknown)}")
    OUT.mkdir(parents=True, exist_ok=True)

    flow, eligible = Counter(), []
    for s in base:
        why = base_fail(s)
        if why:
            flow[why] += 1
        else:
            eligible.append((s, qualifying(meshes_of(s), trees, inc, exc)))

    # Term lists first, before the location criterion (section 2).
    q_terms, x_terms = Counter(), Counter()
    for s, q in eligible:
        per = period(s)
        for m in {m["id"] for m in meshes_of(s)}:
            if m in q:
                q_terms[(m, per)] += 1
            elif under(trees[m], inc):
                x_terms[(m, per)] += 1
    for fname, c in (("qualifying_terms.csv", q_terms), ("excluded_list_terms.csv", x_terms)):
        ids = sorted({m for m, _ in c}, key=lambda m: (-sum(c[(m, p)] for p in ("P1", "P2", "figure_only")), names[m]))
        with open(OUT / fname, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(["mesh_id", "term", "trials_P1", "trials_P2", "trials_2016_2020"])
            w.writerows([m, names[m], c[(m, "P1")], c[(m, "P2")], c[(m, "figure_only")]] for m in ids)
        print(f"\n== {fname}: {len(ids)} terms (before the location criterion) ==")
        for m in ids:
            print(f"{names[m]}\t{c[(m, 'P1')]}\t{c[(m, 'P2')]}\t{c[(m, 'figure_only')]}")

    included, counts = [], Counter()
    for s, q in eligible:
        per = period(s)
        counts[(per, "eligible_before_condition")] += 1
        if not meshes_of(s):
            counts[(per, "no_derived_mesh_term_not_included")] += 1
        if not q:
            continue
        counts[(per, "cardiovascular")] += 1
        if not has_country(s):
            counts[(per, "cardiovascular_no_country_not_included")] += 1
            continue
        counts[(per, "included")] += 1
        included.append((nct(s), per, ";".join(names[m] for m in q)))

    # Excluded-sample frame: condition query "cardiovascular", all criteria met except the condition rule.
    done = {i for i, _, _ in included}
    cardio_q = {nct(s) for s in studies["cond_cardiovascular"]}
    missed = [(nct(s), period(s)) for s, q in eligible if not q and nct(s) in cardio_q and has_country(s)
              and period(s) in ("P1", "P2")]
    assert not done & {i for i, _ in missed}

    for fname, header, rows in (("included.csv", ["nct_id", "period", "qualifying_terms"], included),
                                ("excluded_frame.csv", ["nct_id", "period"], missed)):
        with open(OUT / fname, "w", newline="", encoding="utf-8") as fh:
            w = csv.writer(fh)
            w.writerow(header)
            w.writerows(rows)
    summary = {"data_timestamp": manifest["api"]["dataTimestamp"], "snapshot_records": len(base),
               "fail_criteria_1_to_5_or_exclusions": dict(flow),
               "by_period": {p: {k: v for (pp, k), v in counts.items() if pp == p} for p in ("P1", "figure_only", "P2")},
               "excluded_frame": dict(Counter(p for _, p in missed))}
    (OUT / "flow.json").write_text(json.dumps(summary, indent=1), encoding="utf-8")
    print("\n" + json.dumps(summary, indent=1))


if __name__ == "__main__":
    main()
