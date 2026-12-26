# What a person must do (study 93)

Nothing here has been done. Items 1 to 3 are owner facts or decisions; items 4 to 8 are checks.

1. **Authors, affiliations, ORCID, funding, ethics wording, author contributions, dates, repository address and archive DOI**: fill every `[OWNER TO CONFIRM]` in manuscript.md.
2. **Competing interests and handling**: the owner is the journal's editor and works for Cochrane. Declare both. If the paper goes to the journal on whose board the owner sits, name an independent handling editor, record that the owner has no role in decisions on it, and make the owner a middle author only (QUALITY_GATE.md in the issue folder, item 7).
3. **AI-use disclosure and status of the plan**: confirm the wording. PROTOCOL.md is a post-hoc-disclosed plan written after an exploratory first run (PROTOCOL_POSTHOC.md). Do not call it a pre-registration.
4. **Repeat the novelty search** with databases not searched (Embase, Scopus, Web of Science, Google Scholar), and read in full the 2025 and 2026 items listed in NOVELTY.md. If a registry-anchored simulation or a neutral comparison with known truth turns up, revise the Background and Discussion.
5. **Independent review**: a fresh reviewer who has not seen the drafter's notes reads manuscript.md, supplement.md, code and results and gives a verdict. Fresh reviews are listed by filename in CHECKS.md (REVIEW_*.md in this folder). Gate items 4, 14 and 15 of QUALITY_GATE.md stay open until it and the two panels are done.
6. **Re-run check**: on a machine with R 4.6 and metafor 5.2.1, run the commands in CHECKS.md and compare `results/summary.json` with the committed file. The simulation takes several hours.
7. **Optional extension** (not in the frozen plan): the random-effects exact conditional likelihood (about 16 seconds per fit in the timing test), a zero-inflated or beta-binomial model, and the risk-difference estimand. Each needs its own plan and validation to 1e-6.
8. **JATS and journal build** (gate item 10): not done; needs author names first.
