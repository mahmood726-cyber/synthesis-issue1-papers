# Deviations from the frozen protocol

## D1. 17 December 2026: main run repeated in Python UTF-8 mode
The first main run (started 20:42 UTC) computed and saved `primary.json` and `records.csv`, then stopped while writing
the human-check sheet: the Windows default text encoding (cp1252) cannot write the character "≥" found in a context
word (`UnicodeEncodeError`, `src/run_main.py`, check-sheet writer). The fix is the interpreter option `-X utf8`
(`python -X utf8 src/run_main.py`, and the same for `src/score_check.py`). No frozen file was edited, so the hashes in
`PROTOCOL.sha256` are unchanged and still match the public tag v1.0 (commit c134087). No rule, threshold or seed changed.
The whole run was repeated; the first attempt's outputs are kept in `results/first_attempt/` for comparison.

## D2. 17 December 2026: the second implementation did not re-derive k and n
Protocol section 5 says a second, independently written implementation must re-derive k and n from the same PMIDs
before any write-up. The second program reread the articles the first program had selected, so n was not re-derived,
and it did not reproduce k. The paper was drafted anyway. The figures are reported in the paper.

## D3. 17 December 2026: novelty search incomplete
The protocol (section 6) says the novelty check would be repeated, including Google Scholar, Embase and OpenAlex,
before the paper. OpenAlex, Crossref, Europe PMC, PubMed and the web were searched. Google Scholar and Embase were not.

## Amendment 1
An added scoring of the human check, declared before any row was answered: see `AMENDMENT_1.md`.

## 24 December 2026: wording only
One Results sentence was reworded for clarity (review F8). No number, rule, threshold or frozen file changed.

## 25 December 2026: wording only
One Methods sentence in the abstract was shortened to meet the 350-word limit under a strict whitespace count (review F1). No number, rule, threshold or frozen file changed.
