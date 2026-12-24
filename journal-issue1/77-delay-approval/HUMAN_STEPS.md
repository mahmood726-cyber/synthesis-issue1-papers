# Study 77: human steps (nothing sent or published by this folder)
1. Give ONE person only check_sheet/check_sheet.csv and check_sheet/INSTRUCTIONS.md (not the manuscript, not check_private/). About 1 hour. No names or e-mails in the file.
2. Save their file; run:
   python analysis_extra/apply_check.py CHECKED.csv check_private/KEY_do_not_give_to_checker.csv results/aggregates_main.json results/check_result.json
   Verdict "linkage insufficient; bounds only" if precision < 80% or weighted miss rate > 25%.
3. Add C, precision, miss rate and verdict to templates/manuscript.template.md (Results and Abstract), extend build_paper.py/verify_numbers.py for the new file, rebuild.
4. Optional: second checker on the same sheet for agreement.
5. Keep out of any public repo: data/ (raw registry records), results/trial_level_LOCAL_NOT_FOR_PUBLICATION.csv, check_private/.
