# What a person must do (study 90)

Nothing here has been done. Items 1 to 6 are owner facts or decisions; items 7 to 11 are checks or reruns.

1. **Authors, affiliations, ORCID, funding, ethics wording, author contributions, dates**: fill every `[OWNER TO CONFIRM]` in manuscript.md.
2. **Competing interests and handling**: the owner is the journal's editor and works for Cochrane. Declare both. If the paper goes to the journal on whose board the owner sits, name an independent handling editor, record that the owner has no role in decisions on it, and make the owner a middle author only (see item 7 of QUALITY_GATE.md in the issue folder, one level up from this study folder, and the owner's lessons file).
3. **AI-use disclosure**: confirm the wording in manuscript.md.
4. **Status of the plan**: PROTOCOL.md is a post-hoc-disclosed plan written after the pilot numbers were seen (listed in PROTOCOL_POSTHOC.md). Confirm the owner is content to publish it as such. Do not call it a pre-registration.
5. **Licence and terms**: read the current terms of use for Crossref metadata and for NLM/PubMed data and put the exact wording in the data statement. Retraction Watch was not used in this study, so its licence question does not arise here.
6. **Archive**: create a public repository and a tagged archive (for example Zenodo), then enter the address and DOI in the availability statement. Do not add the `data/` folder; it holds third-party metadata and is re-downloadable with `code/pull.py` (SHA-256 values are in `results/data_manifest.json`).
7. **Right of reply**: offer the publishers with zero or very low deposit (at least those in Table 1 with no deposit) a short pre-publication chance to comment on how their records were counted. Record who was asked and when. Not done.
8. **Repeat the novelty search**: with an OpenAlex key held by the owner (the free anonymous budget was exhausted), with Semantic Scholar once its limit resets, and with Google Scholar; read in full the papers listed in NOVELTY.md that were read only as abstracts (Kober et al. 2026, PMID 43234281). If a direct prior study turns up, revise the Background and Discussion.
9. **Independent review**: a fresh reviewer who has not seen the drafter's notes should read manuscript.md, supplement.md, code and results and give a verdict. Fresh AI reviews are listed by filename in CHECKS.md item 4 (REVIEW_fresh_26dec*.md) and further ones are tracked in the REVIEW_* files; human independent review is still open. Gate items 4, 14 and 15 of QUALITY_GATE.md stay open until it and the two panels are done.
10. **Optional re-pull**: Crossref deposits can change. If more than a few weeks pass before submission, re-run `code/pull.py` and `code/analyse.py` as in CHECKS.md and update the numbers; the date of pull must then be changed in the text.
11. **JATS and journal build** (gate item 10): not done; needs author names first.
