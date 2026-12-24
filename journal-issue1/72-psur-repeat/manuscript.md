# Changes to the authorisation at consecutive European Union periodic safety single assessments of nationally authorised medicines: a retrospective cohort study

**Article type:** Original research (meta-research).

**Authors:** [OWNER TO CONFIRM: names, affiliations, ORCID]

## Abstract

**Background.** In the European Union, periodic safety update reports for the same substance are assessed together, as one "list entry" (a substance or combination on the Union reference-date list). Each assessment ends in maintenance (no change to the authorisation) or a change, usually a variation (a change to its terms). Whether a no-change outcome predicts a later change appears unreported.

**Methods.** Retrospective cohort study of a European Medicines Agency file of single assessments of nationally authorised medicines. We paired consecutive assessments of one list entry and compared the proportion ending in variation after maintenance and after variation. Protocol and code were public before the analysis: a risk ratio whose whole 95% interval (bootstrap) lay below 0.60 would be called much lower, above 0.60 not much lower, and otherwise inconclusive. The margin was chosen after overall totals were seen.

**Results.** From 2,778 records we formed 1,556 pairs from 733 list entries. The next assessment ended in variation in 229 of 1,177 pairs (19.5%) after maintenance and in 145 of 379 (38.3%) after variation: risk ratio 0.51 (95% interval 0.42 to 0.62), difference -18.8 percentage points (-25.1 to -12.6). The result was inconclusive under the frozen rule. After two maintenance outcomes in a row, 80 of 491 next assessments (16.3%) ended in variation. Post hoc, shuffling outcomes within each list entry reproduced this ratio (shuffled mean 0.52, 95% range 0.47 to 0.58). A model giving each entry its own baseline put the within-entry odds ratio for variation after variation at 1.14 (95% interval 0.74 to 1.65). The file held 89% to 94% as many assessments as annual reports counted for 2015 to 2025.

**Conclusions.** Changes were about half as frequent after maintenance as after variation; whether they were at least 40% less frequent is unresolved. The association is about what entries that differ in how often they change would produce on their own, so a no-change outcome may mark a stable entry rather than make a change less likely; within-entry dependence up to about half the crude log odds association is not excluded. These are associations, not effects of lengthening report intervals.

**Keywords:** Pharmacovigilance; Product Surveillance, Postmarketing; Drug Labeling; Drug-Related Side Effects and Adverse Reactions; European Union

## Background

Holders of marketing authorisations in the European Union submit periodic safety update reports on dates set in a list of Union reference dates, and reports covering the same substance or combination are assessed together in one single assessment [1]. The assessment ends in a recommendation to maintain the marketing authorisation or to take regulatory action: a variation, suspension or revocation [1]. The list overrides the standard reporting cycle, so the interval between reports differs between substances [1].

Preparing and assessing these reports costs time. A modelling study of biological medicines up to 2009 estimated 342,110 euros per quality-adjusted life year gained for periodic reporting [2]. Work at the European Medicines Agency has proposed a statistical tool to help set how often reports are submitted [3]. One practical question for anyone weighing report frequency is how informative an earlier "no change" outcome is about the next assessment.

Related work describes outcomes of assessments rather than this question. A study of 70 reports for centrally authorised biopharmaceuticals (2008 to 2010) found that 37% led to a need to change the product characteristics, and followed new potential safety concerns into the next report for 45 products: 7 of 106 concerns led to a label change there [4]. A review of antidiabetic drugs found periodic reports to be the commonest route of safety evaluations by the Pharmacovigilance Risk Assessment Committee [5]. A study of analgesics examined how changes recommended after single assessments were carried out in Bulgaria [6]. On 17 December 2026 we searched the web, Open Science Framework registrations, SHARE and Zenodo, and a research-paper search engine (first three results only). On 23 December 2026 we ran eight PubMed queries (strings and counts in Supplement S4) and screened 89 unique records by title. None examined whether the outcome of one assessment predicts the next for the same list entry, so within these sources the question appears to be unreported. We did not search Embase, Scopus, Google Scholar or the catalogue of studies of the European medicines regulators.

We asked how often the next single assessment of a list entry ends in variation after maintenance, compared with after variation.

## Methods

### Protocol and timing

The protocol, analysis code and tests are at https://github.com/mahmood726-cyber/synthesis-psur-repeat-protocol (tag v1.0). The repository was created at 23:38:49 and received the files at 23:38:56 Coordinated Universal Time on 17 December 2026; the analysis was started at 23:39:19 by the computer's clock. The code had been tested on made-up records only. A public time stamp shows that the rules existed before this run; it cannot exclude an earlier unrecorded run on the same downloaded file.

The study was not blind. When the idea was checked, the overall counts in the file had been displayed (2,079 maintenance and 685 variation, about 25% variation), and the margin was chosen knowing them. A pilot listed the outcome values and compared eight web pages with the file, using only list entries with a single assessment. No outcome had been tabulated by previous outcome.

### Data

We used the file of periodic safety update report single assessments on the European Medicines Agency website [7], downloaded on 17 December 2026 (2,778 records; SHA-256 bf31cb59d90582c1f1e10ec4485cb49a46a3c05ead54d7622ab240d36aca664d). According to the Agency, outcomes of single assessments involving only nationally authorised medicines are published through this download, whereas those involving centrally authorised medicines are published elsewhere [1]. The protocol had wrongly expected some procedures with centrally authorised medicines to be included.

Each record has a procedure number made of a list entry number (an entry is a substance or combination on the list of Union reference dates) and a data lock point (the date up to which the report's data run, as year and month), and a regulatory outcome. We excluded records whose procedure number could not be read with a data lock point from 2012 to 2026. Records with the same entry and data lock point were merged and treated as unresolved if their outcomes differed. An outcome other than maintenance or variation, including a blank, was unresolved. A pair was two consecutive assessments of one entry, ordered by data lock point, both resolved; we never joined records across an unresolved one.

### Analysis

The primary estimate was the risk ratio P(next is variation, previous maintenance) / P(next is variation, previous variation), over all pairs. Percentile 95% intervals came from 10,000 bootstrap samples of list entries (seed 72). Adjacent pairs of one entry overlap, because each assessment except the first and last is both the "next" of one pair and the "previous" of another; resampling whole entries keeps these shared assessments together, so the bootstrap accounts for the overlap. The margin of 0.60 (a yield at least 40% lower after maintenance) was a judgement, chosen after the overall totals were seen, with no formal link to any interval policy. The rule was not a recommendation about any interval.

Frozen secondary analyses, all descriptive, were Mantel-Haenszel risk ratios [8] stratified by months between data lock points (under 24, 24 to 47, 48 or more) and by year of the later data lock point; the primary ratio within each gap band; four restrictions (data lock points at least 12 months apart, identical substance description, first pair of each entry, and earlier data lock point from 2016); and the proportion of variation after two maintenance outcomes in a row. A second implementation reproduced the four primary counts.

After the run, we asked whether the association merely reflects list entries that differ in how often they change. Post hoc, we (i) computed a risk ratio with each entry as its own stratum, which uses only entries with pairs of both kinds, and (ii) shuffled the order of the resolved outcomes within each unbroken run of assessments of an entry 5,000 times (seed 72), rebuilding the pairs each time and recomputing the pooled and the entry-stratified ratios. If the previous outcome carried information beyond an entry's own tendency to change, the observed ratios would fall outside the shuffled ones. Because shuffling has little power when runs are short, we also (iii) fitted a logistic model with a random intercept for each entry and a term for a previous variation, which gives the within-entry odds ratio and a profile-likelihood interval; the first outcome of each run was modelled with the same entry intercept, because conditioning on it instead biased the estimate upwards in simulation. We checked that simulated data with no within-entry dependence gave a mean log odds ratio of -0.01 and data with a true log odds ratio of 0.6 gave 0.60 (30 simulated data sets each); this shows bias only, not interval coverage. Because months since the previous assessment and calendar year both relate to outcome and to previous outcome, we also fitted the model with these two covariates added (first outcomes were given their own year and the median gap of 36 months), and repeated the simulation under that model with 200 data sets per true value, recording the share of approximate 95% Wald intervals that contained the truth. Finally, we (iv) repeated the bootstrap with eight other seeds, resampled clusters of list entries that share an active substance instead of single entries, and deleted 6% or 11% of assessments at random before forming pairs.

After the run, and therefore post hoc, we counted the record flow and the months between assessments, and compared the file with the numbers of single assessments finalised each year in the Agency's annual reports [9-11]. The file gives no finalisation date, so we estimated each year as the data lock point plus 6 to 12 months. We transcribed the report figures on 17 December 2026 and, on 23 December 2026, re-read the 2024 and 2025 report web pages and compared 30 transcribed values with them; all agreed, and the page hashes equalled those recorded at transcription (Supplement S5). The 2015 to 2019 values were checked against the 2019 report PDF in an earlier review. Reporting follows the STROBE statement [12].

## Results

### Records and pairs

Of 2,778 records, 22 had no usable procedure number. The remaining 2,756 gave 2,739 assessments of 1,169 list entries, after merging 17 extra records; three of the merged assessments had conflicting outcomes. Thirteen assessments were unresolved, including these three. A single assessment was on file for 432 entries and two or more for 737. Of 1,570 adjacent pairs, 14 involved an unresolved assessment, which left 1,556 pairs from 733 entries.

The median time between data lock points was 36 months (quartiles 24 and 60) both after maintenance and after variation.

### Primary result

Variation at the next assessment was about half as frequent after maintenance as after variation (Table 1). The interval of the risk ratio, 0.42 to 0.62, included the margin of 0.60, so the result was inconclusive.

**Table 1. Outcome of the next single assessment, by outcome of the previous one.**

| Previous outcome | Pairs | Next: variation | Next: maintenance |
|---|---|---|---|
| Maintenance | 1,177 | 229 (19.5%) | 948 (80.5%) |
| Variation | 379 | 145 (38.3%) | 234 (61.7%) |

Risk ratio 0.51 (95% interval 0.42 to 0.62); risk difference -18.8 percentage points (-25.1 to -12.6).

### Secondary analyses

The stratified ratios were close to the unstratified one (Table 2, Figure 1). Among the restrictions, the interval lay wholly below 0.60 when the earlier data lock point was 2016 or later; the other three included 0.60. These analyses had no decision rule. After two maintenance outcomes in a row, the next assessment ended in variation in 80 of 491 cases (16.3%; 95% interval 13.1% to 19.9%).

**Table 2. Frozen secondary analyses. Counts are next assessments ending in variation / pairs.**

| Analysis | After maintenance | After variation | Risk ratio (95% interval) |
|---|---|---|---|
| Stratified by months apart | - | - | 0.51 (0.43 to 0.63) |
| Stratified by year | - | - | 0.51 (0.42 to 0.63) |
| 12 or more months apart | 224/1,093 | 142/368 | 0.53 (0.44 to 0.65) |
| Same substance description | 205/1,027 | 128/336 | 0.52 (0.43 to 0.64) |
| First pair of each entry | 105/550 | 61/183 | 0.57 (0.44 to 0.75) |
| Earlier data lock point 2016 or later | 180/976 | 126/307 | 0.45 (0.36 to 0.56) |
| Under 24 months apart | 57/293 | 27/73 | 0.53 (0.34 to 0.82) |
| 24 to 47 months apart | 109/535 | 88/205 | 0.47 (0.37 to 0.61) |
| 48 or more months apart | 63/349 | 30/101 | 0.61 (0.42 to 0.91) |

![Forest plot of risk ratios for variation at the next assessment, after maintenance compared with after variation. All ten estimates lie between 0.45 and 0.61, below 1. A dashed line marks the margin of 0.60; the primary interval, 0.42 to 0.62, crosses it.](figures/figure1.png)

**Figure 1. Risk ratios for variation at the next assessment (after maintenance compared with after variation), with 95% intervals. The dashed line is the frozen margin of 0.60; the solid line is no difference.**

### Do differences between list entries explain the association? (post hoc)

Shuffling outcomes within entries gave pooled risk ratios with a mean of 0.52 (2.5th to 97.5th percentile 0.47 to 0.58); the observed 0.51 lay inside this range, and 28.7% of the shuffled ratios were at or below it. A risk ratio with each entry as its own stratum, which can use only entries that have pairs of both kinds, runs in the opposite direction to the primary result; selecting such entries forces this, shuffled outcomes reproduced it, and it carries no information on dependence (Supplement S3). The shuffling therefore found no association between previous and next outcome beyond what each entry's own tendency to change would produce, although with runs this short it has little power to find one.

The random-intercept model, which does not depend on short runs in the same way, gave a within-entry odds ratio of 1.14 (95% interval 0.74 to 1.65) for variation after variation compared with variation after maintenance, with a standard deviation of 1.09 on the log odds scale between entries. The data are thus compatible with no dependence, but not with a dependence as large as an odds ratio of 1.8; a moderate persistence cannot be excluded. Adding months since the previous assessment and calendar year of the later data lock point left this almost unchanged: odds ratio 1.13 (95% interval 0.74 to 1.65 on a grid of 0.05 log units; the limits equal those of the model without covariates at that resolution). In the 200-data-set simulation under this model the mean log odds ratio was -0.03 when the true value was 0 and 0.60 when it was 0.6, but approximate Wald intervals contained the truth in 87.5% and 83.0% of data sets, below the nominal 95%. Coverage of the profile intervals reported here was not evaluated, so they should be read as approximate.

### Checks on the interval (post hoc)

The upper limit of the primary interval was 0.62 to 0.63 in eight other bootstrap seeds, and never below 0.60. Resampling 491 clusters of entries that share a substance, instead of 733 entries, gave 0.41 to 0.62. Deleting 6% or 11% of assessments at random left the pooled ratio at 0.51 (95% range 0.47 to 0.54 and 0.46 to 0.56).

### Comparison with annual reports (post hoc)

The annual reports counted 2,714 single assessments of nationally authorised medicines only as finalised from 2015 to 2025 [9-11]. The file held 2,415 to 2,561 assessments with an estimated finalisation year in that period, depending on the assumed lag: 89% to 94% of the report count. Counting also the 450 assessments of centrally with nationally authorised medicines, which the file is not expected to hold, the share was 76% to 81%. For 2017 to 2024, variation was 22.6% of national-only outcomes in the reports (465 of 2,058); in the file, with a nine-month lag, it was 24.4% (456 of 1,868).

## Discussion

The next single assessment changed the authorisation less often after a no-change outcome than after a change, in every frozen analysis. The size of the difference was close to the margin we had set, and the data do not settle on which side of it the ratio lies. The post hoc analyses suggest this question matters less than it seemed: the ratio is about what one gets when each list entry has its own tendency to change and outcomes are otherwise unrelated in order. On this reading, a no-change outcome tells us mainly which entries are stable, not that the next assessment of any given entry is less likely to change it. The evidence for this is limited. Most runs of assessments are short and leave little room for order to matter, and the within-entry odds ratio of 1.14 has an interval running to 1.65, so a dependence on the previous outcome cannot be ruled out: on the log odds scale, 1.65 is about half of the crude association (odds ratio 2.6).

The absolute figures may matter more than the ratio: about one in five assessments after maintenance, and about one in six after two maintenance outcomes, still ended in variation. A no-change outcome is therefore a weak guarantee about the next one.

The association does not show that the earlier outcome affects the later one. Substances differ in how much new safety information accrues, and report intervals are set partly according to perceived risk, so substance, interval and previous outcome are entangled; the shuffling analysis addresses the substance part only. Nor do the results show what would happen if intervals were lengthened: an assessment postponed for longer would cover more data.

### Limitations

"Variation" means a change to the terms of the authorisation. It is usually, but not necessarily, a change to product information, and the file says nothing about its clinical importance. Changes made through safety signals, referrals or company variations between assessments were not seen, and a maintenance outcome may follow useful review.

The file covers procedures for nationally authorised medicines only, so the results do not apply to assessments involving centrally authorised medicines. It appears to be incomplete: it held fewer assessments than the annual reports counted. If an assessment is missing, two records that we treated as consecutive were not. We could not identify missing assessments or tell whether they relate to outcomes. The comparison itself is rough, because the finalisation year had to be estimated and the file and reports may define procedures differently.

No person has yet checked any web page against the file or confirmed that pairs are consecutive; a check of 40 sampled pairs is prepared. List entries that were split, merged or renumbered lose their history. Entries assessed more often contribute more pairs. The bootstrap treats list entries as independent; resampling clusters of entries that share a substance gave a similar interval, but substances can also be related through class. The margin was chosen after overall totals had been seen. The search for earlier work was limited to the sources named above, and the protocol and code were written and run by an AI system. Supplement S6 classes each limitation as fixed, needing a person, or fundamental.

## Declarations

**Ethics.** The study used published regulatory outcomes about medicines, with no data on individuals. [OWNER TO CONFIRM: whether an ethics statement or exemption is required]

**Funding.** [OWNER TO CONFIRM: funding, or none]

**Competing interests.** [OWNER TO CONFIRM: the owner of this study is the editor of the intended journal; an independent editor must handle the manuscript and the owner must take no part in decisions on it. The owner also works for Cochrane. State any other interests.]

**Data availability.** The input is the European Medicines Agency file [7]; source: European Medicines Agency. It is updated by the Agency, so the version used is identified by the checksum above. The annual-report extracts used are identified by SHA-256 hashes: 2019 report PDF 04a0fb72c4fa9e54fe5b3c9c60cc8f2e5517dc9b1d144d5ad0d228a49f2f9272; 2024 report page de03934a58004a78e2311730cd81cae7376942817e6b4ff88465e816cb0c5aac; 2025 report page b364e2335f728e0a7f4e1e2f246520cb8b242c0928c0be01da1bd76d9e35e446. The web references are pages that change; the nearest existing Internet Archive snapshots, with their dates, are listed in Supplement S5, and our own copies are to be deposited with the data [OWNER TO CONFIRM: deposit]. The frozen protocol and code are at https://github.com/mahmood726-cyber/synthesis-psur-repeat-protocol. [OWNER TO CONFIRM: public deposit of the data snapshot, results, post hoc code and human-check sheet]

**Use of artificial intelligence.** An AI assistant (Claude, Anthropic) searched the literature, wrote the protocol and code, ran the analysis and drafted this manuscript. [OWNER TO CONFIRM: the named authors have checked the work and take responsibility for it]

**Author contributions.** [OWNER TO CONFIRM]

## References

1. European Medicines Agency. Periodic safety update reports (PSURs). https://www.ema.europa.eu/en/human-regulatory-overview/post-authorisation/pharmacovigilance-post-authorisation/periodic-safety-update-reports-psurs (accessed 17 December 2026).
2. Bouvy JC, Ebbers HC, Schellekens H, Koopmanschap MA. The cost-effectiveness of periodic safety update reports for biologicals in Europe. Clin Pharmacol Ther. 2013;93(5):433-42. PMID: 23549148. doi:10.1038/clpt.2013.13
3. Gordillo-Marañón M, Candore G, López-Fauqued M, Deli KC, Piccolo L, Alcini P, et al. Predicting the submission frequency of periodic safety update reports: development and application of the EURD tool. Front Med (Lausanne). 2024;11:1299190. PMID: 38390565. doi:10.3389/fmed.2024.1299190
4. Ebbers HC, Mantel-Teeuwisse AK, Sayed-Tabatabaei FA, Moors EH, Schellekens H, Leufkens HG. The role of Periodic Safety Update Reports in the safety management of biopharmaceuticals. Eur J Clin Pharmacol. 2013;69(2):217-26. PMID: 22706615. doi:10.1007/s00228-012-1317-3
5. Le H, Sindahl P, Andersen M, Hallgreen CE. Understanding the Work of the Pharmacovigilance Risk Assessment Committee (PRAC): A Quantitative Review of the Post-Authorisation Safety Evaluation of Antidiabetic Drugs from 2012 to 2022. Drug Saf. 2025;48(7):781-794. PMID: 40024970. doi:10.1007/s40264-025-01536-7
6. Koleva K, Todorova L, Marchev S, Vlaskovska M, Nikolov R. Pharmacovigilance: procedures for uniform assessment of periodic safety update reports and their implementation in national settings. Focus on analgesics. Pharmacia. 2020;67(4):283-288. doi:10.3897/pharmacia.67.e57134
7. European Medicines Agency. Periodic safety update report single assessments: data file in JSON format. https://www.ema.europa.eu/en/documents/report/medicines-output-periodic_safety_update_report_single_assessments-output-json-report_en.json (accessed 17 December 2026).
8. Mantel N, Haenszel W. Statistical aspects of the analysis of data from retrospective studies of disease. J Natl Cancer Inst. 1959;22(4):719-48. PMID: 13655060.
9. European Medicines Agency. Annual report 2019. https://www.ema.europa.eu/en/documents/annual-report/2019-annual-report-european-medicines-agency_en.pdf (accessed 17 December 2026).
10. European Medicines Agency. Annual report 2024: human medicines. https://www.ema.europa.eu/assets/en/annual-report/2024/human-medicines/index.html (accessed 17 December 2026).
11. European Medicines Agency. Annual report 2025: human medicines. https://www.ema.europa.eu/assets/en/annual-report/2025/human-medicines/index.html (accessed 17 December 2026).
12. von Elm E, Altman DG, Egger M, Pocock SJ, Gøtzsche PC, Vandenbroucke JP. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. PLoS Med. 2007;4(10):e296. PMID: 17941714. doi:10.1371/journal.pmed.0040296
