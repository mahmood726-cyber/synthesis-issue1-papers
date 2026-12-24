# Study 75: deviations and post hoc items

Frozen files (PROTOCOL.sha256) verified unchanged on 23 December 2026 (`sha256sum -c PROTOCOL.sha256`, all OK). The main run finished with no HTTP 401 or 403 stop and no technical fix. No frozen code, rule or result was changed after the results were seen. Items below are the real departures or post hoc additions; each is also in Supplement S1.

## D1. Rule-versus-intent gap: back-matter footnotes are not searched (found after the run)
The protocol defines the searched text as title, abstract, front-matter notes (notes, footnotes, author notes, boxed text) and body. The frozen primary parser (`code/signals71.py`, `code/signals75.py`) therefore ignores a footnote in the back matter. Publishers of 26 files (Springer Nature family and one other) put a "Change history" footnote there stating that the article has been retracted; the second parser, which reads footnotes anywhere outside reference lists, counted it. The primary parser applied the written rule correctly, but the rule is narrower than the question ("statement of retraction in the article's own running text") and the code could arguably have been written to include back-matter footnotes.
- Not corrected. The as-run result is reported as primary.
- Size: U 88.49% as run; 88.36% if the 26 were counted (k 16,910 to 16,884 of 19,109). C1 and C2 verdicts unchanged; C3 changes from equivalent within margin to inconclusive (upper limit 10.08 points). Reported in the manuscript Results and Abstract.
- Evidence: results/disagreements_classified.md, results/flip_effects.json (docs_code/flip_effects.py).
- Not known: whether any file has a statement in another back-matter location that neither parser reads; the human check samples this only partly.

## D2. Secondary quantities computed by a separate script (post hoc in implementation, not in specification)
The frozen analysis does not write: U excluding records that are themselves retraction notices (protocol: "counted by root article-type in a sensitivity analysis"), U by Retraction Watch match, the Arm A minus Arm B difference (protocol: "compared by difference, no verdict"), and the plain-text marker share. `docs_code/extra_results.py` computes them from the frozen results inputs (results/extra.json). U by Retraction Watch match is not in the protocol and is post hoc.

## D3. Year threshold in the figure
The protocol's secondary analysis 1 (U by year and publisher) is reported for years with 50 or more files in the figure (the protocol sets no year threshold; groups of 200 or more for publishers as specified). The year threshold of 50 is post hoc and affects only the figure.

## D4. Post hoc batch and matched-record sensitivity rows
Added 23 December 2026 after the fresh review: `code/posthoc_batch_sensitivity.py` writes `results/posthoc.json` (labelled POST HOC). Contents: U among Retraction Watch-matched records (as run 91.1%; 26 footnote cases counted 91.0%), Hindawi files by retraction year (86.8% in 2023), and C1 excluding Hindawi 2023 (+14.9, 13.7 to 15.8, still beyond margin). The data hold a retraction year, not a batch identifier, so a batch cannot be isolated. Not in the protocol; frozen files and results.json unchanged.

## Not deviations, recorded for transparency
- The run took far longer than the protocol's estimate of 5 to 6 hours and was restarted (6,744 records on 18 December, 12,900 on 22 and 23 December); the program is resumable by design.
- 35 Arm A and 2 Arm B records returned a network error and were not retried; they are counted as unretrieved. A restart of `code/run75.py` would retry them, but would change results.json, so it was not done.
- The draft Methods text (draft_static.md) said the protocol had been made public (tag v1.0). Nothing has been published (PUBLISH_LIST.md); the manuscript says the freeze was not externally time-stamped and marks the deposit as an owner step.
