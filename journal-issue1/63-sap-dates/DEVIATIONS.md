# Deviations from the frozen protocol (tag v1.0, commit 0b93977)

No frozen file was changed.

## Deviation 1, 17 December 2026 (technical fix, after the main results were seen)
Protocol section 6, S5, asks for a **separately posted** protocol dated on or before primary completion.
`code/analyse.py` counts any document flagged `hasProtocol`, which includes combined protocol and SAP files.
The difference was found by the second program (`independent/`). `code/s5_deviation.py` computes S5 as written:
open-label 2025 of 6837 (frozen code: 5553); masked 5883 of 14475 (frozen code: 11984).
The article reports S5 as written and gives the frozen code's figure beside it.
The figures "among flagged trials" and "neither an SAP nor a protocol so dated" are the same under both readings.

## Readers' rules added at the time of reading, 17 December 2026 (before any code was recorded)
- A posted document that itself carries a date on or before primary completion, although the registry date is not, is coded A.
  (Corrected 17 December after review: this entry first said "cover date". The readers also applied it to dates on inner pages.
  This is wider than protocol section 7, which speaks of a stated earlier version; the article gives the figure without these 9 trials.)
- A dated protocol version or amendment cited by a stand-alone SAP counts for B.
- Protocol section 7 asks that all unreadable documents and disagreements go to the person who checks. None was unreadable; the four disagreements not among the 20 drawn are listed in a separate optional sheet, and the article reports both passes.

## Deviation 2, 17 December 2026 (document reading)
Protocol section 7 says every SAP-containing document is read. The AI readers read covers, version and amendment histories and
further passages where unclear, not every page. The readers' instructions are in reading_instructions.md.

## Further departures, listed 17 December 2026 after a second review
- Section 7: the earliest stated SAP date was recorded but is not summarised, because the readers differed for combined files.
- Section 8: 20 trials, not 20 documents, were drawn for the human check.

## Post hoc analyses added after an AI review of the draft, 17 December 2026
code/posthoc.py: delay among later-dated trials; sponsor group by document form; split of code A, with the estimate also without the page-date-only trials (results/code_A_subtype.csv,
assigned by an AI from the readers' notes); the implied proportion without any documented SAP date; trials with results and no SAP.

## Readings of points the protocol did not fix
- "Combined file" means one flagged both `hasProtocol` and `hasSap`; an SAP with only a consent form counts as stand-alone.
- A month-only start date (S4) or study completion date (S3) is taken as the last day of the month, as for primary completion.

## Post hoc analysis added 23 December 2026
code/sensitivity_unsure.py (results/sensitivity_unsure.json): sensitivity of the implied 21.7% figure to the 30 sampled trials marked unsure by at least one reading pass (requested by an AI review, REVIEW_fresh_22dec.md, F7). Done after all results were known; no frozen file changed. No other departure from the protocol was made in the 23 December revision, which changed wording and added notes only.
