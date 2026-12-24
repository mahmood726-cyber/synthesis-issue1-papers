# Study 68: deviations and post hoc additions

17 December 2026. No frozen file was changed; fetch_main.py and analyse.py ran as published (no technical fix).

- D1. Eligibility fault found after the results (by the second implementation). core.placebo_labelled also removes
  comparators such as "Placebo + Doxorubicin": punctuation is dropped before looking for "plus", "and", "with".
  PROTOCOL.md says only a comparator that is *only* placebo or sham is excluded. The primary analysis keeps the
  frozen list; code/posthoc_comparator.py adds these trials back (108 eligible, 71 complete; 0.33, -0.14 to 0.83).
- Post hoc analyses, labelled as such: code/posthoc.py, code/posthoc_comparator.py.
- A stale comment in analyse.py mentions a proportional allocation that neither the program nor the protocol has.
- Timing: commit 59df99f 23:32:58 UTC; main download started 23:33:45 UTC (both local/host clocks).
- results/results.json sha256 5b9be96e35e75135f457bba9dd3e798c0bc9f78e78fdc33576e4b6659ab8141f;
  data/main_flow.jsonl.gz sha256 bd7cbfc537319e82888dbf9c3180a8924522af4bfa8b04cc1a455d86abe147b1.

## 23 December 2026: provenance of two PROTOCOL.sha256 entries that do not verify (F1)
`sha256sum -c PROTOCOL.sha256` reports two FAILED lines. PROTOCOL.sha256 was not edited.
- data/design.jsonl.gz. Recorded 7afb225c946f...; the file on disk hashes to 3abbe979226d.... The decompressed content
  hashes to ad4cb2aa1dd0b9f40f0f2f53dc56558b03a8ba33ba179531f3b25dbe17d3d2bc and has 13,043 lines, the design-snapshot size
  stated in the manuscript. The file's modification time (17 December, 23:30:43) is before the tag (23:32:58 UTC). The byte
  hash of a gzip file depends on header and compression settings, so a different compressed file can hold identical text,
  but we cannot show that this is the cause: no earlier copy of the file exists to compare, and the recorded hash cannot be
  tied to this file. What is checkable: data/main_ids.txt, derived from the snapshot, matches its recorded hash, and the
  analysis ran on the committed file. The snapshot is a registry text copy and is not published, so outsiders cannot check it
  either way. A person re-running fetch_main.py from the public tag does not depend on this file.
- pilot/pilot_ids.txt. Recorded 6ed66118...; the file on disk has Windows (CRLF) line endings and hashes to ebcb1b8a....
  With the carriage returns removed it hashes to exactly the recorded 6ed66118b2fb60165a800daf998578d149e9c72024c335a8b3c1fc7fca871b41.
  This is a line-ending difference only; the ids are unchanged.
- All other entries (PROTOCOL.md, frozen code, tests/test_core.py, data/main_ids.txt, pilot/pilot_counts.json) verify.

## 23 December 2026: edits to the manuscript after the fresh review (REVIEW_fresh_22dec.md)
Wording and presentation only; no analysis, frozen file or result file changed.
- The abstract was shortened (about 335 words) and now says the protocol timestamps come from our own computer and code host.
- Methods: the 1-point margin is in the protocol; its relation to the usual withdrawal rate (29.5% and 35.9% of the mean
  control-arm withdrawal) was added after the results and is labelled so.
- Discussion: relative-scale comparison added (ratio of mean control to mean experimental withdrawal 1.10 open, 1.00 masked;
  post hoc arithmetic on Table 1 means) with the risk ratio 1.79 of reference 3, with the caveat that the outcomes differ.
- Results and abstract: phase 3 and same-sponsor estimates are marked as secondary analyses without a decision rule.
- code/verify_numbers.py: three claim strings added for the new sentences, one changed to follow the abstract wording, and one
  removed because the same figures remain verified in Results (0.61 for withdrawal plus death).
