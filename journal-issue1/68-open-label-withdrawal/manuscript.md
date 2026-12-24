# Control-arm withdrawal in open-label and masked active-comparator drug trials: a study of ClinicalTrials.gov results

Authors: [OWNER TO CONFIRM: authors]

## Abstract

**Background.** Participants who learn they were assigned the comparator may withdraw consent. Oncology studies report this in open-label trials; its size elsewhere is unclear.

**Methods.** We studied randomised ClinicalTrials.gov trials with posted results that compared one experimental drug with one active comparator. For each trial we took the control-minus-experimental difference in the percentage of participants withdrawing by their own decision, then compared open-label with participant-masked trials, adjusting for trial features. The protocol was public before the main download (timestamps from our own computer and code host). The planned rule called the result negligible if the 95% interval lay within -1 to 1 percentage points, about a third of the usual control-arm withdrawal.

**Results.** Of 3,445 eligible trials, 2,041 (1,245 open, 796 masked) gave a reason for every non-completer. The mean control-minus-experimental difference was 0.30 points in open and 0.00 in masked trials. The adjusted open-minus-masked difference was 0.29 points (95% interval -0.23 to 0.83), negligible by the planned rule (not proof of no effect). Counting all unexplained non-completion in the least favourable way gave -6.24 to 6.86. Two secondary analyses without a decision rule had upper limits above the margin: phase 3 trials 0.65 (0.00 to 1.39) and trials sharing a lead sponsor 0.58 (-0.13 to 1.30). Deaths, a negative control, showed no excess (-0.16, -0.43 to 0.07). The estimate would reach 1 point if about 21% of unexplained non-completers in open control arms, and none elsewhere, were withdrawals (post hoc). In oncology, a planned secondary analysis, the difference was 2.55 (0.95 to 4.52; 436 open, 57 masked), but deaths also differed there (-1.94, -4.09 to -0.26; post hoc).

**Conclusions.** Open labelling was not associated with a material average excess of control-arm withdrawal in absolute terms; the upper limit was about 30% of the usual rate. This assumes missing reasons are unrelated to masking, which the data cannot show. The oncology signal agrees with earlier reports but may partly reflect other differences between trials, including deaths. These are comparisons between trials, not effects of masking.

**Keywords:** blinding; open-label trials; withdrawal of consent; attrition; ClinicalTrials.gov; meta-research

## Introduction

In an open-label trial, a participant allocated to the comparator knows that they did not receive the new treatment. If some then withdraw consent, the arms can differ in who is followed, and missing data of this kind can bias the result [6].

Oncology studies have reported this. Among 81 trials supporting approvals for solid tumours, withdrawal of consent or loss to follow-up was more frequent in control than experimental arms, with a possibly larger excess in open-label trials [1]. In 396 published oncology trials, open-label trials had more withdrawal before treatment in the control arm, particularly with 2:1 allocation [2]. A review of trials that randomised patients to masked and unmasked sub-studies, mostly of complementary or alternative treatments, found more control-group attrition without masking (risk ratio 1.79) [3]. Higher control-arm attrition was associated with larger treatment effects in trials of chronic inflammatory diseases [4], whereas a sample of 100 trials in general medical journals showed no average differential attrition [5].

We asked whether, among trials comparing one drug with another, the control-minus-experimental difference in withdrawal by participant decision is larger in open-label than in participant-masked trials. We make no claim to be first to study control-arm withdrawal in open trials; our question concerns its size across disease areas in one public data source. Searches of PubMed and the web on 17 December 2026 found no comparison of this outcome between open and masked drug-versus-drug trials across disease areas, which is not evidence that none exists. Embase was not searched, and the Open Science Framework and preprint servers only by web search.

## Methods

### Design and pre-specification

This is an observational study of trial records, reported with the STROBE statement [7] adapted for records. The protocol, programs and list of eligible trials were committed to a public repository at 23:32:58 UTC on 17 December 2026 (tag v1.0, commit 59df99f); the download of participant flow for the main sample started at 23:33:45 UTC. These are times set by our own computer and code host, not by an independent registry. Before publication we had seen design records of candidate trials and participant flow of a separate 10% pilot set, chosen by a hash of the registry identifier and never analysed in the main sample. No arm or masking contrast had been computed.

### Trials

The design snapshot (17 December 2026) held 13,043 randomised parallel trials with posted results and at least one experimental and one active-comparator arm. Eligible trials had exactly two arms, one of each type; only drug or biological interventions; a comparator not labelled only as placebo or sham; and either no masking (open) or double or greater masking that included the participant (masked). The frozen program applied the placebo rule more widely than these words; see post hoc analyses. Participant flow had to contain one period, two groups counted in participants, both matching a registry arm by title or by a fixed text-similarity rule, and readable counts.

### Outcome

For each arm we counted participants listed as withdrawing by their own decision (the registry category Withdrawal by Subject, including parent or guardian and free-text wording of consent withdrawal), divided by the number started. Physician, investigator or sponsor decisions, loss to follow-up, adverse events and deaths were not counted. The trial outcome was the control percentage minus the experimental percentage. A trial in which either arm had non-completers without a listed reason was incomplete and left out of the primary analysis.

### Analysis

The estimand was the open-minus-masked difference in the mean within-trial difference, each trial weighted equally, adjusted by linear regression for phase, condition group, industry lead sponsor, log total size, log allocation ratio and log duration. The 95% interval was a percentile bootstrap resampling lead sponsors (2,000 replicates). The planned rule was: material excess if the estimate was at least 2 points and the lower limit above 0; material deficit for the mirror case; negligible if the interval lay within -1 to 1; otherwise inconclusive. These thresholds are a judgement: a 2-point excess is one fifth of a 10-point non-inferiority margin. The margin itself is in the protocol; relating it to the usual withdrawal rate was added after the results. In these data 1 point is 29.5% of the mean control-arm withdrawal in open trials and 35.9% in masked trials (Table 1), so a larger average excess would raise the control-arm rate by more than a third. A different margin would change the label, not the estimate. The negative control applied the same model to deaths; it was to be flagged if larger than 0.5 points with an interval excluding 0. It is weak, because deaths are uncommon in most trials and withdrawal can reduce the deaths recorded. Planned secondary analyses, listed in Figure 1 and the supplement, had no decision rule. Missing reasons were bounded by counting all unexplained non-completers as withdrawals in whichever arm moved the estimate furthest in each direction.

### Post hoc analyses and checks

After seeing the results we added: a split of unexplained non-completers in each arm's listed proportion; an analysis of all parsed trials counting listed withdrawals only; the death control within oncology; an interaction between open labelling and oncology; and a correction of an eligibility fault. The frozen rule also removed some comparators given together with a placebo, because it ignored punctuation such as a plus sign, although the protocol text excludes only comparators that are placebo or sham alone; we added these trials back. We also analysed, in trials with 40% to 60% of started participants in the control arm, the open-minus-masked difference in that percentage, to look for losses before the start of treatment. A second AI agent wrote a separate implementation from the protocol text without access to the first program.

## Results

### Trials

Of 3,445 eligible trials (2,035 open, 1,410 masked), 2,415 had usable participant flow. The main exclusions were arms that could not be matched to two flow groups (300 open, 232 masked) and more than one period (247 open, 200 masked). A further 210 open and 164 masked trials had unexplained non-completers, leaving 2,041 complete trials. Open trials were more often in oncology, smaller and longer (Table 1). The middle half of complete trials started between 2009 and 2017 among open trials and 2010 and 2017 among masked trials.

**Table 1. Trials with complete reasons, by masking.**

| Characteristic | Open-label (n = 1,245) | Participant-masked (n = 796) |
|---|---|---|
| Phase 3, % | 47.7 | 56.2 |
| Oncology, % | 35.0 | 7.2 |
| Industry lead sponsor, % | 64.3 | 65.8 |
| Median participants started | 155 | 240 |
| Median duration, months | 33.8 | 21.0 |
| Any withdrawal in either arm, % | 58.9 | 60.7 |
| Mean control-arm withdrawal, % | 3.39 | 2.79 |
| Mean experimental-arm withdrawal, % | 3.09 | 2.79 |

### Primary analysis

The adjusted open-minus-masked difference was 0.29 percentage points (95% interval -0.23 to 0.83), negligible by the planned rule; the unadjusted difference was 0.30 (-0.19 to 0.78). On a relative scale the upper limit is not trivial: 0.83 points is about 30% of the mean control-arm withdrawal in masked trials (2.79%). The death control was -0.16 (-0.43 to 0.07) and was not flagged.

### Secondary analyses

Estimates using only the preset registry category, only exact title matches, all periods, size weighting, larger trials, the same comparator drug or the same lead sponsor ranged from 0.15 to 0.58, and all their intervals included 0 (Figure 1). The same-comparator analysis was imprecise (0.44, -0.99 to 1.98; 151 open and 129 masked trials). In phase 3 trials the estimate was 0.65 (0.00 to 1.39). Phase 3 is a planned secondary analysis with no decision rule, so the primary verdict is not a claim about phase 3. Among trials sharing a lead sponsor it was 0.58 (-0.13 to 1.30; 795 open, 533 masked); these two upper limits lie above the planned margin, so the primary interval is not matched by every subgroup. Outside oncology it was 0.03 (-0.49 to 0.54).

In oncology it was 2.55 (0.95 to 4.52), with only 57 masked trials. The unadjusted mean within-trial differences there were 0.59 points in open and -0.90 in masked trials. Post hoc, the death control in oncology was -1.94 (-4.09 to -0.26), which meets the protocol's flagging criterion had it been applied to this subgroup, and the difference between oncology and other trials was 1.39 (-0.11 to 3.24). Adjusting the oncology estimate for the death difference left it at 2.43, but counting withdrawals and deaths together (post hoc) gave 0.61 (-1.02 to 2.29), so the oncology excess cannot be separated from earlier deaths in these data. Within the same sponsors (post hoc) the oncology estimate was 2.17 (0.70 to 4.01; 178 open, 35 masked).

**Figure 1. Open-label minus masked difference in control-minus-experimental withdrawal.** Points are estimates and lines 95% sponsor-bootstrap intervals, in percentage points; the numbers of open and masked trials are in brackets. Dotted lines mark -1 and 1, dashed lines -2 and 2. The last two rows concern deaths, not withdrawal.

![Forest plot of estimates. The primary estimate is 0.29 with an interval inside -1 to 1; most secondary estimates are near zero; oncology is 2.55, and the death control in oncology is below zero.](figure1.png)

### Incomplete reasons and earlier losses

The planned extreme bounds were -6.24 and 6.86, so the primary conclusion does not hold for every possible reading of the missing reasons. Unexplained non-completion in incomplete trials was large, on average 23.6% of the open control arm and 22.3% of the open experimental arm, against 16.0% and 16.4% in masked trials. Two post hoc analyses including all 2,415 parsed trials gave 0.25 (-0.19 to 0.70) counting listed withdrawals only and 0.27 (-0.17 to 0.73) sharing unexplained losses in listed proportions. Both assume that unrecorded reasons behave like recorded ones or do not matter. In 2,075 trials with near-equal group sizes, the control arm's share of started participants was 50.03% in open and 50.02% in masked trials (adjusted difference 0.00 points, -0.18 to 0.18).

### Sensitivity to unexplained non-completion (post hoc)

Complete trials were 85.6% of parsed open trials and 82.9% of parsed masked trials. Weighting complete trials by the inverse of their modelled probability of being complete, using the same covariates and open labelling, gave 0.27, close to the primary 0.29. Weights cannot correct for reasons that are missing because of the outcome itself. To show how far the conclusion depends on that, we assumed that none of the unexplained non-completers in the other three arm types were withdrawals and asked what share of those in open control arms would have to be. A share of 21% moved the point estimate to 1 point, and 100% moved it to 3.81 (interval not computed). Across the listed reasons in parsed trials, 18% were withdrawals by participant decision, so a share of this size is not far-fetched. The negligible verdict therefore holds only if unexplained non-completion is not more often a withdrawal in open control arms than elsewhere.

### Wrongly excluded comparators

Adding back comparators given with a placebo (post hoc) added 108 eligible trials, of which 71 were complete (2 open, 69 masked). The primary estimate became 0.33 (-0.14 to 0.83) and the oncology estimate 2.42 (1.14 to 4.18); the verdict did not change.

### Second implementation

The second program, written from the protocol text, matched arms more strictly and parsed 2,247 trials against 2,415, with 1,884 complete (1,145 open, 739 masked). Among the 2,233 trials parsed by both, started counts and completeness were identical and withdrawal counts were identical in 2,207 (98.8%). Its primary estimate was 0.25 (-0.27 to 0.85), with the same verdict, and its oncology estimate 3.35 (1.38 to 5.39). Its same-comparator estimate differed in sign (-0.63, -3.93 to 1.39) on a similar set of 145 open and 123 masked trials; both intervals were wide and included 0, so that comparison does not settle whether within-comparator contrasts differ from the main result. The second program also counted some free-text wordings of a participant's decision that the frozen rule left out.

## Discussion

Among drug-versus-drug trials with posted results and complete reasons, open labelling was associated with at most a small average increase in control-arm withdrawal relative to the experimental arm. Both arms received a treatment, which may limit disappointment compared with trials whose control is no treatment. In absolute terms the open-trial control-minus-experimental difference is small. On a relative scale, the ratio of mean control-arm to mean experimental-arm withdrawal is 1.10 in open trials (3.39% and 3.09%) and 1.00 in masked trials (2.79% and 2.79%; post hoc arithmetic on the Table 1 means, not a trial-level risk ratio). The review of blinded and non-blinded sub-studies reported a risk ratio of 1.79 for attrition without masking [3]. That review concerned all attrition, mostly in trials of complementary or alternative treatments, so the figures are not directly comparable. Our relative excess is much smaller, and because withdrawal by decision is rare here, even a large relative excess would be small in absolute terms. An average near zero does not exclude a large excess in particular trials, for example where the experimental drug is widely sought.

The oncology result points the same way as earlier oncology reports [1,2]. It should be read cautiously: it rests on few masked trials, its difference from other specialties is uncertain, and the death control suggests that open and masked oncology trials differ in other ways. Our outcome also differs from withdrawal before treatment [2].

### Limitations

The comparison is between trials. Why a trial was run open, its route and burden, how attractive the experimental drug appeared and how sites coded reasons were not measured. Reasons are coded by sites and summarised by sponsors, and the category includes people who withdrew because of side effects. People who refuse after allocation may never be recorded as started. The post hoc check of started counts speaks only against a sizeable average imbalance in trials with near-equal groups: it cannot see losses that moved a trial outside 40% to 60%, or records that do not separate allocation from the start of treatment. About 30% of eligible trials were excluded for matching, period or count structure, and 15% of parsed trials for missing reasons. Arm types are chosen by registrants, and only trials with posted results are seen. The arm-matching rule was checked by AI reading in the pilot and no person has checked it or the classification of reasons; restricting to exact title matches and to the preset category gave similar estimates (0.23 and 0.23), so the conclusion does not rest on either step. Four limits cannot be removed with these data: the comparison between trials, the restriction to trials with posted results, the unexplained non-completion, and the overlap of the oncology signal with deaths. Three checks by a person have not been done: re-running the programs from the public tag, reading a sample of arm matches and reason wordings, and repeating the literature search with Embase.

## Declarations

**Data and code availability.** The protocol, frozen programs and eligible-trial list are at github.com/mahmood726-cyber/synthesis-open-label-withdrawal-protocol (tag v1.0). The data are public ClinicalTrials.gov records. Result files and the later programs (post hoc analysis, second implementation, checks) are not yet public. [OWNER TO CONFIRM: repository and archive DOI for results]

**Ethics.** The study used public aggregate trial records. [OWNER TO CONFIRM: ethics statement]

**Use of AI.** An AI assistant (Claude, Anthropic) drafted the protocol, wrote the programs, ran the analysis and drafted this manuscript. A separate AI agent wrote the second implementation. No person has checked the code or the results. [OWNER TO CONFIRM: authors have reviewed and take responsibility]

**Funding.** [OWNER TO CONFIRM]

**Competing interests.** [OWNER TO CONFIRM.] If submitted to the journal of which the owner is editor: the owner is the journal's editor, has no role in editorial decisions on this manuscript, and an independent editor must handle it.

## References

1. Wilson BE, Nadler MB, Desnoyers A, Amir E. Quantifying withdrawal of consent, loss to follow-up, early drug discontinuation, and censoring in oncology trials. J Natl Compr Canc Netw. 2021;19(12):1433-1440. doi:10.6004/jnccn.2021.7015. PMID: 34479210.
2. Freidlin B, Korn EL. Two-to-one randomization is associated with increased control-arm patient withdrawal. J Natl Cancer Inst. 2026;118(12):2492-2494. doi:10.1093/jnci/djag351. PMID: 42813972.
3. Hróbjartsson A, Emanuelsson F, Skou Thomsen AS, Hilden J, Brorson S. Bias due to lack of patient blinding in clinical trials. A systematic review of trials randomizing patients to blind and nonblind sub-studies. Int J Epidemiol. 2014;43(4):1272-1283. doi:10.1093/ije/dyu115. PMID: 24881045.
4. Overgaard SH, Moos CM, Ioannidis JPA, Luta G, Berg JI, Nielsen SM, et al. Impact of trial attrition rates on treatment effect estimates in chronic inflammatory diseases: a meta-epidemiological study. Res Synth Methods. 2024;15(4):561-575. doi:10.1002/jrsm.1708. PMID: 38351627.
5. Crutzen R, Viechtbauer W, Kotz D, Spigt M. No differential attrition was found in randomized controlled trials published in general medical journals: a meta-analysis. J Clin Epidemiol. 2013;66(9):948-954. doi:10.1016/j.jclinepi.2013.03.019. PMID: 23790724.
6. Little RJ, D'Agostino R, Cohen ML, Dickersin K, Emerson SS, Farrar JT, et al. The prevention and treatment of missing data in clinical trials. N Engl J Med. 2012;367(14):1355-1360. doi:10.1056/NEJMsr1203730. PMID: 23034025.
7. von Elm E, Altman DG, Egger M, Pocock SJ, Gøtzsche PC, Vandenbroucke JP, et al. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. Lancet. 2007;370(9596):1453-1457. doi:10.1016/S0140-6736(07)61602-X. PMID: 18064739.
