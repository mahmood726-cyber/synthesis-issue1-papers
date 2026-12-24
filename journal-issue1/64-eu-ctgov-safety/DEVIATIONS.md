# Study 64: deviations and declarations

The frozen files (PROTOCOL.sha256) are unchanged. Public copy before the main run: tag v1.0, commit 3504416 (commit time 2026-12-17T22:16:19Z); main run started 2026-12-17T22:17:25Z.

## Declaration H1: the human-check scoring can bias the estimate
Written 17 December 2026, while the main run was still fetching and before any result file existed and before anyone had answered the human check.

The protocol (section 8) examines each disagreement between the checker and the program, fixes program errors and re-runs. This can move the estimate in one direction:

1. **Unequal checking.** Up to 30 of the trials the program calls differing are checked, but only 10 of the many it calls agreeing. A false difference is much more likely to be sampled, found and removed than a false agreement is to be found and added. Fixing only what is found therefore tends to lower the estimate.
2. **Adjudication is not blind.** Whoever examines a disagreement can see the program's numbers. In this project that is an AI model.
3. **Different reading dates.** The checker reads the live pages; the program read them on the access date. A later change to a record looks like a disagreement.
4. **The checker only compares totals.** A wrongly matched pair (different trial, stage or population) is not detected by adding up columns, so the rule "more than 3 of 30 are program or matching errors" mostly detects program errors.
5. **Fixed threshold.** The number 3 is not scaled if fewer than 30 differing trials exist.

Handling, declared now (none of it changes a frozen rule):

- The frozen-code result is reported as the primary result. If a fix follows the check, both the value before and the value after are reported.
- A fix must be a general rule applied to every trial by the program. No single trial's value is edited by hand.
- A disagreement is judged against the stored page section from the access date. A difference caused by a later record change is counted as such, not as a program error.
- A secondary, post hoc figure weights the check results by sampling fraction: (D/N) x (share of checked differing trials confirmed) + (A/N) x (share of checked agreeing trials found to differ), where D and A are the numbers of differing and agreeing trials. With only 10 agreeing trials checked it is imprecise, and the paper says so.
- The checker is not shown the program's answer for any trial and is asked to do the check before reading the paper.

## After the results were seen (17 December 2026)

No frozen file was changed and no technical fix was needed: the frozen run finished without error.

- **D1. Reporting script.** The frozen analysis does not write three items listed in protocol section 6 (size of difference, which register is larger, share of structure differences). `docs_code/posthoc.py` computes them with the frozen rules. It also gives the sample description and a post hoc bound that counts every structure or denominator exclusion as differing.
- **D2. Code departs from the protocol text (found by the independent program).** Protocol section 4 says rules 8 and 9 use no group names. The frozen code also removes a column whose title starts "Total", "Overall" or "All (treated) subjects/participants/patients". This removed columns on both registers in 5 comparable trials, at least one of which was a study phase and not a total, and excluded one trial where the title matched on one register only. The code also treats a group with nobody at risk but with recorded deaths as not empty, which excluded two trials. The code was not changed. The independent program, which uses no titles and drops such groups, finds the same number of differing trials (5 of 300).
- **D3. Independent program versus pilot.** On the 150 pilot trials the independent program counts 73 comparable (pilot report: 72), for the same reason. It also compared numerators on the pilot trials (after the freeze); no pilot result is used in the paper.

## Declaration H2: what the human check can and cannot show
Written after the results, before anyone answered. Only 5 trials differ, so the sheet has 15 rows (5 differing, 10 agreeing). Three more differing trials would remove the verdict "rare" (7 is the most that keeps it), and only 10 of 295 agreeing trials are checked. The check can confirm the 5 differences; it cannot confirm "rare". H1 applies unchanged.

## Declaration H3: total-column rule in the human check (18 December 2026, before anyone answered; no sheet opened or changed)
The check sheet's instructions recognise a total column by its heading and its denominator together. The frozen code also removes a column by its heading alone (D2; 5 comparable trials). If the checker and the program disagree in a trial where the two rules differ, that disagreement is reported as a rule difference, with both sums, and is not counted as a program error towards the "more than 3" stopping rule. The rule is judged from the stored page section, as in H1. The check also does not examine deaths, where the registers differed most (9 of 207); a person reading the paper before the check can identify the differing trials from Table 3.

## Edits after the fresh review of 22 December 2026 (written 23 December 2026)
No frozen file was changed (PROTOCOL.sha256 verified). No new deviation from the protocol. Manuscript and supplement wording was revised (caveat placement, short Verification paragraphs, threshold sentence, Table 3 note, reference-resolution note, sponsor-independence limitation). The sponsor count asked for in review point F5 was not computed because sponsors are not in the stored records and fetching them would be a new online access made after the main run; it remains an open human step.
