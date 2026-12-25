# What a person must do (study 82)

Nothing here has been done. Items 1 to 5 are owner facts or decisions; items 6 to 9 are checks.

1. **Authors, affiliations, ORCID, funding, competing interests, ethics statement, dates**: fill every `[OWNER TO CONFIRM]` in manuscript.md. The owner is the journal's editor: a handling editor independent of the owner must be named and the author must have no role in decisions on this paper (see QUALITY_GATE.md item 7).
2. **Author positions**: per the journal-board rule in the owner's own lessons file, the owner should be a middle author only if the paper goes to the journal on whose board he sits. Decide and record.
3. **AI-use disclosure**: confirm the wording in manuscript.md (the draft, code and analyses were produced by an AI assistant under the owner's direction).
4. **Decide status of the plan**: PROTOCOL.md is a post-hoc-disclosed plan written after the kill-test numbers were seen. Confirm the owner is content to publish it as such. Do not describe it as a pre-registration.
5. **Archive the code and results**: create a public repository and tag, or a Zenodo deposit, then put the real address and DOI in the data and code availability statement (placeholders now).
6. **Hand check of parsed z-values** (the kill-test condition, not done): run
   `python code/make_check_sample.py data/analyses.csv <your-path>/check_sample.csv 50`
   (needs `data/analyses.csv`, rebuilt by `python -I code/build.py <aact_zip> <scratch_dir> data/analyses.csv results/flow.json`). Keep the output outside the repository. For each of the 50 rows open the registry page for the study, find the analysis, and record the estimate, lower and upper limits, p-value and whether the outcome is the primary outcome. Count rows where the parsed estimate or limits differ from the page, and rows where the outcome is not primary. If more than 2 of 50 differ, the parsing needs to be revisited before submission. Report the count as a separate paragraph in the Methods; the number is not part of verify_numbers.py until entered.
7. **Independent review**: a fresh reviewer (human or an AI instance that has not seen the drafter's notes) should read manuscript.md, supplement.md, code and results, and write a verdict. Gate items 4, 14 and 15 are open until then.
8. **JATS build and check** (gate item 10): not done; needs author names first.
9. **Public-repo statements** that might contradict the paper (gate item 13): none were checked because no public repository exists for this study yet.
10. Gate item numbers cited above refer to journal-issue1/QUALITY_GATE.md (two folders above this one).
