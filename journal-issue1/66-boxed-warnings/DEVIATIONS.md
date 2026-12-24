# Deviations from the frozen protocol (study 66)

Protocol: PROTOCOL.md (tag v1.0, commit f7b774b); files in PROTOCOL.sha256 verify OK.

Real deviations and additions, all after the main result and labelled in the manuscript:
1. Post hoc analyses (not in the protocol), computed by `code/posthoc.py` into `results/posthoc.json`: product type, content-absent proportion, label-level proportion without the largest group, discordance by group size, thresholds needed for each verdict. Labelled "post hoc" in Methods and Results.
2. Clustering illustration (23 December 2026, post hoc): about 32 groups expected under label-independent lacking at the label-level rate, against 15 observed. Value already stored in `results/posthoc.json`; sentence added to Results and checked by `code/verify_numbers.py`.
3. Classification of discordant groups by one AI reader (codes A0 to A3, B0 to B2): the protocol allowed reading discordant labels; the code scheme was written after the result was known. Stated in Methods.
4. One group (reference "box" that is not a safety warning) was removed in a sensitivity result (14 of 235) next to the frozen result (15 of 236); the frozen result stays primary.
5. Novelty search extended after the run (PubMed panel round 18 December; OpenAlex 23 December); this is not an analysis step.

No change was made to the primary outcome, decision rule, thresholds, sample or code listed in PROTOCOL.sha256. Not a deviation but a limit: the main run began 39 s after the protocol tag; no external registration yet.
