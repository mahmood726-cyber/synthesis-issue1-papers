# results/ guide

- `results.json` is the output of the frozen `code/analyse.py`. Its `protocol_dated_by_pcd` figures (open-label 5553 of 6837; masked 11984 of 14475) count any document flagged as a protocol, including combined protocol and SAP files.
- The article reports the quantity the protocol (section 6, S5) asks for, a separately posted protocol dated on or before primary completion: open-label 2025 of 6837 (Table 1) and masked 5883 of 14475. Those figures are in `s5_deviation.json`, computed by `code/s5_deviation.py` (see DEVIATIONS.md, deviation 1). The two sets differ by design; neither is an error.
- `posthoc.json`, `code_A_subtype.csv`: post hoc analyses (17 December 2026).
- `sensitivity_unsure.json`: post hoc sensitivity to trials marked unsure, written 23 December 2026 by `code/sensitivity_unsure.py`.
- `reading_pass1.csv`, `reading_pass2.csv`, `reading_merged.csv`: AI document readings; not checked by a person.
