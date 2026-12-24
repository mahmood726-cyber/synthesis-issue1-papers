# Protocol: do control-arm participants withdraw consent more often when they know their arm?

Study 68 (shortlist A1). Written 2026-12-17, before the withdrawal difference was computed for any eligible
trial. No results section of any eligible trial has been downloaded. Not yet publicly timestamped: that must
happen before code/fetch_main.py is run.

## Question
In randomised trials with one experimental and one active-comparator arm, is the control-minus-experimental
difference in "Withdrawal by Subject" larger when participants know their arm (open) than when they are
masked?

## Prior work (searched 2026-12-17; abstracts and search summaries only)
Sources: PubMed connector and web search. No study was found that compares open and masked trials across
disease areas on this outcome. "Not found" is not evidence of absence. The question is partly answered in
oncology:
- Wilson 2021, PMID 34479210, doi 10.6004/jnccn.2021.7015: 81 trials behind FDA solid-tumour approvals.
  Withdrawal of consent or loss to follow-up 3.9% control v 2.5% experimental; excess in the control arm
  more likely in open-label studies (odds ratio 3.00, P=0.08).
- Freidlin and Korn 2026, PMID 42813972, doi 10.1093/jnci/djag351: 396 oncology trials; withdrawal before
  treatment in open-label trials, control v experimental relative risk 1.99 (1:1) and 3.72 (2:1).
- Overgaard 2024, PMID 38351627, doi 10.1002/jrsm.1708: chronic inflammatory diseases; more withdrawal in
  comparator groups; not an open-versus-masked comparison.
- Crutzen 2013, PMID 23790724, doi 10.1016/j.jclinepi.2013.03.019: 100 trials in general medical journals;
  no average differential attrition (all causes).
- A registered oncology meta-research plan (CENSOR-OL, osf.io/edmxz) was seen in search summaries only; no
  results were found.
The paper must not claim to be first to report control-arm withdrawal in open trials.

## Data
ClinicalTrials.gov API v2. A design-only snapshot (code/fetch_design.py, 2026-12-17; no results section) of
13,043 interventional, randomised, parallel trials with results that have at least one experimental and one
active-comparator arm. Sponsor names are replaced by a hash and e-mail addresses removed before saving.
Participant flow for the main sample is downloaded once, after publication of this protocol.

## Eligibility (core.eligible_design, core.parse)
Design level (list frozen in data/main_ids.txt: 3,445 trials, 2,035 open and 1,410 masked):
- exactly two arms, one EXPERIMENTAL and one ACTIVE_COMPARATOR;
- every listed intervention in both arms is a drug or biological;
- comparator label is not only "placebo" or "sham";
- masking NONE (open), or DOUBLE/TRIPLE/QUADRUPLE with the participant masked (masked). Single masking and
  double masking without the participant are excluded;
- not in the pilot hold-out (SHA-256 of the NCT id mod 10 == 0).
Results level:
- one participant-flow period, two flow groups, participants as the unit;
- both arms map to a flow group: exact title match, else similarity of arm label/description to group
  title/description (threshold 0.5, margin 0.3); otherwise excluded;
- readable counts with started > 0.
Exclusions are counted by reason and by open/masked.

## Outcome
For each arm: participants listed as "Withdrawal by Subject", including "Withdrawal by Parent/Guardian" and
free-text variants that name consent withdrawal or a participant's own request or decision
(core.is_withdrawal; physician, investigator, sponsor, discontinuation-of-drug and loss-to-follow-up wording
is excluded), divided by participants started. Trial outcome: control minus experimental, percentage points.
A trial with no non-completers scores zero. A trial in which either arm has non-completers without a listed
reason is **incomplete**: left out of the primary analysis, counted, and bounded.

## Estimand and primary analysis
The open-minus-masked difference in the mean within-trial difference, each trial weighted equally, among
complete trials, adjusted by linear regression for phase, condition group (from registry condition terms),
industry lead sponsor, log total size, log allocation ratio (control/experimental started) and log
start-to-completion months. 95% interval: percentile bootstrap resampling lead sponsors (2,000 replicates,
seed 68). The unadjusted difference and the mean arm percentages are reported beside it.

This is an observational comparison between trials. It estimates an association with open labelling, not the
effect of telling a participant their arm.

## Decision rule
| Result | Statement |
|---|---|
| estimate >= 2 points and lower limit > 0 | material excess |
| estimate <= -2 points and upper limit < 0 | material deficit |
| whole interval inside -1 to 1 | negligible |
| otherwise | inconclusive |

Why 2 and 1 points (a judgement, not a standard): if those missing from the control arm differ entirely from
those who stay, a 2-point excess can move a binary risk difference by up to 2 points, which is one fifth of
a 10-point non-inferiority margin and 4 participants per 200 in the control arm. 1 point is half of that. The
pilot's mean withdrawal (both arms pooled) was 3.0%, so 2 points is large against the usual rate. The values
were set in the shortlist before the pilot.

A "material excess" or "material deficit" statement applies to the primary population only. If the
missing-reasons bounds cross the threshold used, the statement must say so in the same sentence.

## Negative control
The same adjusted contrast for "Death", which knowledge of allocation should not change much in the short
term. If its estimate exceeds 0.5 points in size with an interval excluding 0, the primary result is reported
as possibly due to differences between open and masked trials, not to knowledge of allocation. It is a weak
control: deaths are rare in most trials (22% of parsed pilot trials had any), and withdrawal can reduce the
number of deaths recorded.

## Confounding: handled and not handled
Open trials are more often in oncology (36% v 9% of eligible designs), and differ in route, burden and
comparator. Handled by: drugs and biologicals only; within-trial differences; regression above; and two
tighter secondary analyses: (a) fixed effects for comparator drug, among drugs used as comparator in both
open and masked trials (design level: 362 open, 258 masked, 122 drugs); (b) fixed effects for lead sponsor,
among sponsors with both (1,379 open, 1,014 masked, 194 sponsors). Not handled: why a trial was run open
(e.g. injection against tablet), how attractive the experimental drug appeared, and how sites code reasons.

## Secondary analyses (descriptive; no decision rule)
Unadjusted; preset "Withdrawal by Subject" only; same comparator drug; same sponsor; weighted by trial size
(capped); at least 50 per arm; phase 3; oncology; not oncology; exact title mapping only; first period of
multi-period trials; all periods; bounds for incomplete trials (all unlisted non-completers counted as
withdrawals in whichever arm moves the estimate furthest up, then furthest down).

## Pilot (947 candidates chosen by hash; never analysed in the main sample)
Numbers in pilot/pilot_counts.json. Among 401 pilot trials with drug-only arms and eligible masking:
265 parsed (220 exact titles, 45 by similarity), 69 arms not mapped, 47 more than one period, 14 placebo
comparators, 5 unreadable, 1 non-participant unit; 231 of 265 had a listed reason for every non-completer.
Hand reading of 60 similarity mappings found no wrong pairing (read by the AI that wrote the code, not by a
person). Matching on descriptions alone agreed with all 127 exact-title mappings it could decide.
No arm or masking contrast of any outcome was computed. Pooled over arms: mean withdrawal 3.0% (SD 6.1).
Expected complete main trials, applying pilot retention: about 2,000.

## Departure from the shortlist
The shortlist's secondary contrast (no-intervention v masked placebo) is dropped: it compares different
kinds of control arm, and "withdrawal" there mixes disappointment with the absence of any treatment. The
drug-or-biological restriction and the single-period restriction are added.

## Limits
Registry reasons are site-coded and sponsor-summarised; "Withdrawal by Subject" includes withdrawal for side
effects. Participants who refuse after allocation may never be counted as started, which would hide the
effect being studied. Single-period and title-mapping restrictions drop about a third of pilot trials. Arm
types are chosen by registrants. Only trials with posted results are seen, mostly from 2008 on and subject to
US reporting rules. Trials withdrawn from the registry cannot be seen.

## Reporting
STROBE, adapted for a study of trial records. No individual trial or sponsor is named as at fault.
