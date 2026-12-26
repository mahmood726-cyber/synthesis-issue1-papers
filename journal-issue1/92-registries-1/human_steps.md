# What a person must do (study 92)

Nothing here has been done. Items 1 to 6 are owner facts or decisions; items 7 to 12 are checks or reruns.

1. **Authors, affiliations, ORCID, funding, ethics wording, author contributions, dates**: fill every `[OWNER TO CONFIRM]` in manuscript.md.
2. **Competing interests and handling**: the owner is the journal's editor and works for Cochrane. Declare both. If the paper goes to the journal on whose board the owner sits, name an independent handling editor, record that the owner has no role in decisions on it, and make the owner a middle author only (see item 7 of QUALITY_GATE.md in the issue folder, one level up from this study folder).
3. **AI-use disclosure**: confirm the wording in manuscript.md.
4. **Status of the plan**: PROTOCOL.md is a post-hoc-disclosed plan written after the kill-test numbers were seen (listed in PROTOCOL_POSTHOC.md); the frozen run re-uses the same raw data. Confirm the owner is content to publish it as such. Do not call it a pre-registration.
5. **Data terms**: read the current terms of use for the CTIS public portal data and for ClinicalTrials.gov/AACT, and put the exact wording in the data statement.
6. **Archive**: create a public repository and a tagged archive (for example Zenodo), then enter the address and DOI in the availability statement. Do not add the `data/` folder (third-party records; the CTIS pull is re-downloadable with the scripts in `code/killtest_scripts/`, SHA-256 values are in `results/data_manifest.json`). Do not add `human_check_PRIVATE/`.
7. **Human labelling (the main open validation step)**: two independent raters fill `human_check/label_sheet.csv` (instructions in `human_check/INSTRUCTIONS.md`). The key is in `human_check_PRIVATE/` and must stay closed until both raters have finished; an adjudicator ([OWNER TO CONFIRM] who) settles disagreements. Then compute agreement (kappa) and the share of real twins in each stratum, and add them to the paper as a new section with its own hashed plan. Until then the paper carries the statement that no independent human validation exists.
8. **Repeat the novelty search**: Embase, Scopus, Google Scholar, OpenAlex, the ctrdata documentation and issue tracker, EMA and HMA reports (NOVELTY.md lists what was not searched). If a direct prior study turns up, revise the Background and Discussion.
9. **Fresh snapshots**: re-pull CTIS and re-download AACT on the same day and re-run `code/prepare.py` and `code/analyse.py` (commands in CHECKS.md) before submission; the paper's figures are for the 25 to 26 December pull and the 17 December AACT snapshot. Change the dates in the text if re-run.
10. **Right of reply**: no sponsor is named in the paper; none needed unless the owner adds named-sponsor examples.
11. **Independent review**: a fresh human reviewer who has not seen the drafter's notes should read manuscript.md, supplement.md, code and results and give a verdict. Gate items 4, 14 and 15 of QUALITY_GATE.md stay open until it and the two panels are done.
12. **JATS and journal build** (gate item 10): not done; needs author names first.
