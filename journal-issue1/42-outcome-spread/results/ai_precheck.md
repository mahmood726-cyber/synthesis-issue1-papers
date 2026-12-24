# AI pre-check of sampled rows (17 December 2026). Not the planned human check.
Method: each sampled row's number analysed, mean and SD matched against a fresh registry request; role of the row
judged from titles and descriptions by an AI system.

- First sample (frozen rules), `human_check_80.csv`: 80/80 numbers matched. At least 10 trials wrong in kind: NCT04036110,
  NCT02690194, NCT00638027, NCT00663858, NCT03112681, NCT03300570, NCT00223080, NCT03106740, NCT01528787, NCT04436497.
  Limit was 4, so the rules were revised (DEVIATIONS.md).
- Second sample (revised rules), `human_check_80_v2.csv`: 80/80 numbers matched. Clearly wrong: NCT02022670 (level classed
  as change), NCT02584686 (pre-treatment measurement), NCT00808470 (threshold shift classed as final value). Doubtful:
  NCT00313313 (mean adjusted for baseline), NCT02490371 and NCT02539823 (level or change unclear).
