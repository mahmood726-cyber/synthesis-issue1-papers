"""Writes supplement.md from the result files. Usage: python make_supplement.py ROOT"""
import json
import pathlib
import sys


def main(root):
    root = pathlib.Path(root)
    R = json.loads((root / "results/results.json").read_text(encoding="utf-8"))
    out = ["# Supplement: protocol departures, additional tables and STROBE checklist", ""]
    out += ["## S1. Departures from the protocol and readings of points it did not fix", "",
            "No frozen file was changed. All entries are dated 17 December 2026.", "",
            "- Separately posted protocol (found by the second program after the main results were seen). The frozen code counted combined protocol and SAP files as protocols. As the protocol describes the item, the figures are open-label 2025 of 6837 (frozen code: 5553); masked 5883 of 14475 (frozen code: 11984). The article reports the former. The other protocol figures are the same under both.",
            "- The protocol says every SAP-containing document is read. The AI readers read covers, version and amendment histories and further passages where unclear, not every page.",
            "- Rules added at the time of reading, before any code was recorded: a posted document that itself carries a date (cover or inner page) on or before primary completion is coded A, which is wider than the protocol wording of a stated earlier version; a dated protocol version cited by a stand-alone SAP counts for B.",
            "- The earliest stated SAP date was recorded but is not summarised, because the readers differed for combined files. Trials, not documents, were drawn for the human check.",
            "- None of the documents was unreadable. Disagreements between passes outside the 20 drawn trials are listed on a separate optional check sheet, and both passes are reported.",
            "- A combined file is one flagged as both protocol and SAP; an SAP with only a consent form counts as stand-alone. A month-only start or study completion date is taken as the last day of the month.",
            "- Added post hoc after an automated review of the draft: delay among later-dated trials; sponsor group by document form; split of code A, assigned by an AI from the readers' notes; the implied proportion without a documented SAP date; trials with results and no posted SAP."]
    def table(title, key, label):
        out.extend(["", "## " + title, "", "| %s | Open-label, n/N (%%) | Masked, n/N (%%) |" % label, "|---|---|---|"])
        keys = sorted(set(R["open"][key]) | set(R["masked"][key]))
        for k in keys:
            cells = []
            for g in ("open", "masked"):
                v = R[g][key].get(k)
                cells.append("-" if v is None else "%d/%d (%.1f)" % (v["k"], v["n"], 100 * v["p"]))
            out.append("| %s | %s |" % (k, " | ".join(cells)))

    table("S2. Primary outcome by lead sponsor class (registry codes)", "by_sponsor_class", "Sponsor class")
    table("S3. Primary outcome by year of primary completion", "by_pcd_year", "Year")
    table("S4. Primary outcome by phase (registry codes; NA not applicable, NONE not recorded)", "by_phase", "Phase")
    out += ["", "## S5. Sensitivity analyses of the primary outcome", "",
            "| Analysis | Open-label, n/N (%) | Masked, n/N (%) |", "|---|---|---|"]
    names = {"month_only_pcd_as_first_day": "Month-only completion date as first day",
             "drop_month_only_pcd": "Month-only completion dates excluded",
             "drop_date_after_upload": "Documents dated after upload excluded",
             "drop_2025": "2025 completions excluded"}
    for k, name in names.items():
        out.append("| %s | %s |" % (name, " | ".join("%d/%d (%.1f)" % (v["k"], v["n"], 100 * v["p"])
                                              for v in (R[g]["sensitivity"][k] for g in ("open", "masked")))))
    P = json.loads((root / "results/posthoc.json").read_text(encoding="utf-8"))
    out += ["", "## S6. Primary outcome by sponsor group and document form, open-label (post hoc)", "",
            "| Sponsor group | Stand-alone only, n/N (%) | Any combined file, n/N (%) |", "|---|---|---|"]
    for g, name in (("industry", "Industry"), ("OTHER", "Registry class other"), ("rest", "All remaining classes")):
        v = [P["sponsor_by_form"][g + "|" + f] for f in ("stand-alone", "combined")]
        out.append("| %s | %s |" % (name, " | ".join("%d/%d (%.1f)" % (x["k"], x["n"], 100 * x["k"] / x["n"]) for x in v)))
    ins = (root / "reading_instructions.md").read_text(encoding="utf-8").split("\n")
    out += ["", "## S7. " + ins[0].lstrip("# ")] + ins[1:]
    out += ["", "## S8. STROBE checklist (cross-sectional studies)", "", "| Item | Topic | Where |", "|---|---|---|"]
    items = [("1", "Title and abstract", "Title; Abstract"), ("2", "Background and rationale", "Background"),
             ("3", "Objectives", "Background, third paragraph"), ("4", "Study design", "Methods, Protocol and timing; title"),
             ("5", "Setting, dates of data collection", "Methods, Data source and eligibility"),
             ("6", "Eligibility and selection", "Methods, Data source and eligibility; Figure 1"),
             ("7", "Variables", "Methods, Variables and outcome"), ("8", "Data sources and measurement", "Methods, Data source; Reading of documents"),
             ("9", "Bias", "Methods, Reading of documents and Verification; Limitations"), ("10", "Study size", "All eligible trials; sample of 150 for reading"),
             ("11", "Quantitative variables", "Methods, Variables and outcome; Secondary analyses"),
             ("12", "Statistical methods; missing data; sensitivity analyses", "Methods, Statistical methods (eligibility excludes undated documents); S5"),
             ("13", "Participants", "Results; Figure 1"), ("14", "Descriptive data and missing data", "Table 1; S2 to S4. No further participant characteristics were collected"),
             ("15", "Outcome data", "Results, Primary outcome"), ("16", "Main results", "Table 1; Table 2 (unadjusted; no adjusted estimates)"),
             ("17", "Other analyses", "Results, Secondary outcomes; S2 to S5"), ("18", "Key results", "Discussion, first paragraph"),
             ("19", "Limitations", "Discussion, Limitations"), ("20", "Interpretation", "Discussion"),
             ("21", "Generalisability", "Discussion, Limitations (only trials posting results and an SAP)"),
             ("22", "Funding", "Declarations")]
    out += ["| %s | %s | %s |" % x for x in items]
    (root / "supplement.md").write_text("\n".join(out) + "\n", encoding="utf-8", newline="\n")


if __name__ == "__main__":
    main(sys.argv[1])
