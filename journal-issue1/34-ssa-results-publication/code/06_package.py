"""Build deposit/ssa-results-data-and-code.zip for public posting by the owner. Holds no raw registry or PubMed responses,
no linkage-check sheets and no compiled files; publication results are stripped from results.json while the human check is pending."""
import importlib.metadata, json, pathlib, platform, re, zipfile
ROOT = pathlib.Path(__file__).resolve().parent.parent
PUBLICATION = {"S3", "S4", "linkage"}
# internal working-file names are replaced in the deposit copies only; the hashed, public originals are untouched
INTERNAL = [("an independent AI review of the draft (PANEL_16dec.md)", "an automated review of the draft"),
            ("a second panel review (PANEL2_16dec.md)", "a second automated review"), ("a third panel review (PANEL3_16dec.md)", "a third automated review"),
            ("(panel review)", "(automated review)"), ("a fourth panel review (PANEL_17dec.md)", "a fourth automated review"),
            ("a fifth panel review (PANEL4_17dec.md)", "a fifth automated review"), ("a sixth panel review (PANEL5_17dec.md)", "a sixth automated review"), ("linkage_check/superseded_not_for_use/", "a separate folder"), ("linkage_check/", "")]
DICTIONARY = """In the copies of DEVIATIONS.md and AMENDMENT_1.md here, names of internal working files are replaced by descriptions;
the originals are unchanged. The protocol and amendment as published: https://github.com/mahmood726-cyber/synthesis-ssa-results-protocol

trial_level.csv: one row per trial (cohort rows have in_ssa = True; Sudan-only trials are kept for one sensitivity analysis).
nct registry number; sponsor_key one key per registry lead-sponsor name, in the sort order of the names (names are in the registry);
group, cls sponsor group and registry class; us any United States site; outside any site outside sub-Saharan Africa;
countries, status, phase, allocation, fda (drug or device flag), enrol actual enrolment; pcd primary completion date;
submitted results first submitted; posted results first publicly posted; unposted first date of a submission recorded as not yet posted.
P True if results were first submitted within 36 calendar months of primary completion and publicly posted by the snapshot date;
S1 the same within 12 months. P and S1 date the submission, not the public posting.

other_status_trials.csv: one row per trial left out only because of its status (later snapshot): nct, status, actual (primary completion
date recorded as actual), sponsor_key (same keys as trial_level.csv), group, us, pcd, submitted, P.

Neither file holds PubMed identifiers: the publication outcomes of the protocol are not reported until a person has checked the record linkage.
To recompute (versions in VERSIONS.txt):
  python code/reproduce_from_csv.py   sponsor contrasts and the interaction estimate, with sponsor-bootstrap intervals
  python code/reproduce_tables.py     Table 1, Table 2 proportions, Poisson models, time to submission, trials with other statuses
The other scripts that read registry or PubMed responses (among them code/04_analyze.py and code/verify_numbers.py) cannot be run
from this package, which does not hold those responses.
"""

def strip(o):
    if isinstance(o, dict): return {k: strip(v) for k, v in o.items() if k not in PUBLICATION}
    return [strip(v) for v in o] if isinstance(o, list) else o

def publication_keys(o):
    if isinstance(o, dict): return bool(PUBLICATION & set(o)) or any(publication_keys(v) for v in o.values())
    return isinstance(o, list) and any(publication_keys(v) for v in o)

def main():
    R = json.loads((ROOT / "results/results.json").read_text(encoding="utf-8"))
    if R["correction"]["status"] == "pending": R = strip(R)
    files = [f for f in sorted((ROOT / "code").glob("*.py")) if f.name not in ("06_package.py", "07_jats.py")] + sorted((ROOT / "templates").glob("*.md")) + [ROOT / n for n in (
        "PROTOCOL.md", "PROTOCOL.sha256", "AMENDMENT_1.md", "DEVIATIONS.md", "references_resolved.json", "eligibility_counts.json",
        "results/trial_level.csv", "results/other_status_trials.csv", "results/km_curves.json", "data/raw_ctgov/manifest.json", "data/raw_ctgov_excluded/manifest.json")]
    content = {f.relative_to(ROOT).as_posix(): f.read_bytes() for f in files}
    content["results/results.json"] = json.dumps(R, indent=1).encode()
    for name in ("DEVIATIONS.md", "AMENDMENT_1.md"):
        text = content[name].decode("utf-8")
        for a, b in INTERNAL: text = text.replace(a, b)
        content[name] = text.encode("utf-8")
    content["README.txt"] = DICTIONARY.encode()
    content["LICENSE.txt"] = b"Licence: [OWNER TO CONFIRM]. No licence has yet been chosen for the code or the data in this package.\n"
    content["VERSIONS.txt"] = ("Versions on the computer that built this package and ran the analysis.\nPython " + platform.python_version() + "\n"
        + "".join(f"{n} {importlib.metadata.version(n)}\n" for n in ("numpy", "pandas", "lifelines", "matplotlib", "openpyxl", "python-docx"))).encode()
    header = b",".join(content[f"results/{n}.csv"].split(b"\n", 1)[0] for n in ("trial_level", "other_status_trials"))
    if re.search(rb"(?i)pmid|doi|article|S3|S4", header) or publication_keys(json.loads(content["results/results.json"])) and R["correction"]["status"] == "pending":
        raise SystemExit("publication linkage in the package")
    internal = [n for n, b in content.items() if re.search(rb"PANEL|superseded|CHECKS\.md", b)]
    if internal: raise SystemExit(f"internal file names in: {internal}")
    faults = [n for n, b in content.items() if re.search(rb"[A-Za-z0-9._%+-]+@[A-Za-z0-9-]+\.[A-Za-z]{2,}|[A-Za-z]:[\\/]+(Users|Projects)\b", b) ]
    if faults: raise SystemExit(f"e-mail address or local path in: {faults}")
    out = ROOT / "deposit"; out.mkdir(exist_ok=True)
    with zipfile.ZipFile(out / "ssa-results-data-and-code.zip", "w", zipfile.ZIP_DEFLATED) as z:
        for name, data in sorted(content.items()):
            z.writestr(zipfile.ZipInfo(name, date_time=(2026, 12, 17, 0, 0, 0)), data, zipfile.ZIP_DEFLATED)
    print(len(content), "files packaged")

if __name__ == "__main__":
    main()
