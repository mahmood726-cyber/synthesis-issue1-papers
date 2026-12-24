Diagnostic scripts (22 Dec 2026) for the first/second-program disagreement. They read the extracted AACT files (RAWDIR) and write
scratch files in the current directory; run in this order from an empty scratch folder with `raw/` = extracted AACT files:
 1 python -I 1_second_stage1_with_drop_log.py raw TABLES second_diag2.csv second_diag2.json   (copy of independent/build_second.py with a drop log and trial/title columns; logic unchanged)
 2-6 as numbered; set AACT_TABLES_DIR. Steps 3 and 5 need lab.json (maps drop-line labels to rules; produced by listing the MLOG lines of script 1).
Aggregate output is committed as results/second_diagnosis.json. They are a record of what was run, not a polished pipeline.
