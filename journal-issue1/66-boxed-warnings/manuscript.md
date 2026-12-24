# Boxed-warning sections on US generic prescription drug labels compared with the reference label: a cross-sectional study

**DRAFT. THE HUMAN CHECK OF 40 LABELS HAS NOT BEEN DONE. Results are automated and read by one AI reader; the agreement with a person is not yet known.**

Authors: [OWNER TO CONFIRM: names, affiliations, ORCID]

## Abstract

**Background.** Generic prescription drug labels must match the reference label, including any boxed warning. How often they carry the box has not been measured across drugs.

**Methods.** Cross-sectional study of public US labels (openFDA, DailyMed; 16 December 2026). Units were groups sharing ingredient, dosage form and route, eligible if the marketed reference label had a boxed warning and a marketed generic label existed. The primary outcome was the proportion of eligible groups in which at least one generic label lacked a boxed-warning section, confirmed on the label file, among groups whose reference label was stable for a year; it measures the box, not the text. Protocol, code and decision rule (common if the lower 95% limit exceeded 5%, rare if the upper was below 2%) preceded the main run. A second implementation reproduced it; one AI reader classified discordant groups.

**Results.** Of 3,064 groups, 236 were eligible, with 1,832 generic labels. In 15 groups (6.4%; 95% confidence interval 3.9 to 10.2) at least one generic label lacked the box (36 labels, 2.0%): intermediate by the decision rule. In 10 of the 15 the warning appeared elsewhere in the label, in 3 at its head in an uncoded section, in 1 neither box nor content was present, and in 1 the reference "box" was not a safety warning; without that group the proportion was 14 of 235 (6.0%; 3.6 to 9.8). Post hoc, the warning content was absent from a generic label in 1 of 235 groups (0.4%; 0.1 to 2.4). In 16 further groups a generic label had a box-coded section and the reference did not; 8 held no safety warning and 5 had over-the-counter references.

**Limitations.** One snapshot; thresholds are judgements; implementations and classification were by one AI assistant; the human check of 40 labels is not done.

**Conclusions.** Almost all generic labels carry the reference box. In about one eligible group in sixteen at least one generic label has no box, but nearly always the warning text is present unboxed; the text was absent in about one group in 235. The finding concerns prominence more than missing warnings.

**Keywords:** generic drugs; drug labelling; boxed warning; DailyMed; pharmacovigilance; cross-sectional study

## Introduction

The US Food and Drug Administration (FDA) may require certain serious warnings, particularly those that may lead to death or serious injury, to be presented in a box at the top of a prescription label, and the format of the box is set by regulation [1]. A generic drug is approved on an abbreviated application whose labelling must be the same as that of the reference listed drug, apart from differences that the regulation allows, such as those arising because the products are made by different manufacturers [2]. The boxed warning is therefore expected to appear on every generic label whose reference label carries one. A prescriber or pharmacist who reads a generic label expects to find it.

Earlier work suggests the expectation is not always met in other parts of the label. A study of 9,105 structured product labels found discrepancies in the listed adverse reactions for 68% of drugs with more than one manufacturer [3]. A study of 31 drugs in the United Kingdom compared originator and generic summaries of product characteristics and found critical differences for 13 drugs [4]. A registered protocol examines how quickly US generic capecitabine labels adopted one boxed-warning change [5], and a public dataset follows the time from FDA drug safety communications to the appearance of their text in generic and repackager labels [6]. Neither measures, across drugs, whether the box itself is present on generic labels at one point in time. Searches of PubMed on 17 and 18 December 2026 for studies of boxed warnings on generic labels and of brand-generic label discrepancies found no such study. A later search of OpenAlex (23 December 2026) found one related preprint, not peer reviewed, which asks a different question: whether the structured boxed-warning section tag is missing from the label files of single products, and whether openFDA indexing explains it [11]. It does not compare generic with reference labels. Embase and Google Scholar were not searched.

We asked: for US prescription drugs whose reference label carries a boxed warning, in what proportion of drug groups does at least one current generic label lack the box? The outcome is the presence of the boxed section, which is what the regulation prescribes; whether the warning text is also missing is a separate question that we answered by reading the discordant labels. We fixed the protocol, the code and a decision rule before the main analysis was run.

## Methods

### Protocol and order of work

The protocol, the code and the checksums of the label extracts were published on GitHub as tag v1.0, commit f7b774b, at 02:29:06 UTC on 18 December 2026 (time read back from the repository). The main sample was run on this unchanged code at 02:29:45 UTC the same day. The local protocol and code files had the same checksums as the files in the repository. The commit date is the one recorded by git, which a committer can set; the protocol has not yet been registered with an external service [OWNER TO CONFIRM: registration]. The code refuses to run the main sample without a flag stating that the protocol is frozen. No technical change to the frozen code was made; the departures from the protocol are listed in the supplement (S2).

The protocol was drafted and piloted on two other parts of the label universe. Ingredients were assigned to a development part (digit 0), a held-out part (digit 1) or the main sample (digits 2 to 9) by the last digit of a SHA-256 hash of the first word of the ingredient name. The pilot, which used 356 and 499 groups, changed the rules for route vocabulary, labels with no prescribing information, non-warning text in the box section and combination products. About the main sample, only structural counts, including how many groups had a reference label with a boxed-warning section, had been seen before the protocol was frozen; no generic label's state had been computed.

### Data

We used three public openFDA files in the export of 16 December 2026: drug labels (266,000 records), the National Drug Code directory (138,961 products) and Drugs@FDA (29,518 applications) [7]. Compact extracts and the checksum of each downloaded part are in the protocol repository. The label files themselves were read live from DailyMed on 18 December 2026.

### Groups and eligibility

A group is a set of ingredient names, a dosage form and a route, as written in Drugs@FDA. Its reference labels are the marketed labels of new drug applications with a product flagged as the reference drug in that group; its generic labels are the marketed labels of abbreviated applications with a product in that group. Biologics and authorised-generic listings were outside the study. A label counted only if it was the latest version of its set, matched a finished product listed as current in the National Drug Code directory, had a route that fitted the group, and contained an indications section (this removes carton-only listings). Only labels from the original manufacturer or packager counted; repackager labels were a sensitivity analysis. An eligible group had at least one reference label, all with a boxed-warning section on openFDA, and at least one generic label. Groups whose reference labels disagreed with each other, or showed only a text signal of a box, were set aside and counted.

### Confirmation on the label file and the timing rule

openFDA gave the candidate state. Every reference label, and every generic label whose candidate state differed from the reference, was then read again on the DailyMed XML file. A label carried a box if it had a section coded as boxed warning with text, or a heading of the form "WARNING:" followed by capitals, or "BOXED WARNING". Labels missing from DailyMed were dropped, and a group left with no generic label was dropped and counted. FDA sets no deadline by which a generic must follow a change in the reference label. We therefore counted a group as discordant for the primary outcome only if the reference label had shown its current state for at least 365 days, taken from the DailyMed version history and capped at 730 days; windows of 0, 182 and 730 days were sensitivity analyses.

### Outcome, decision rule and statistics

The primary outcome was the proportion of eligible groups in which at least one generic label lacked the box (a box-coded section or a boxed-form heading, as defined above), with a Wilson 95% interval [10]. The outcome measures the presence of the box, not of the warning text. A cluster bootstrap by ingredient set (5,000 resamples, seed 66) is reported alongside. The label-level proportion (lacking labels over generic labels in eligible groups) is co-reported. The decision rule, written on 17 December 2026 before any label data were opened, called the frequency common if the lower limit exceeded 5%, rare if the upper limit was below 2%, and intermediate otherwise. FDA requires the same boxed warning on generic and reference labels, so the expected value is 0%; the thresholds are judgements and not standards. They were set near the pilot rate, so the verdict is sensitive to them: at 236 groups the "rare" verdict needs no lacking group at all and the "common" verdict needs 19.

A second direction cannot be a proportion: groups in which a generic label carried a box-coded section and the reference label did not. They were counted and classified.

### Second implementation and classification of discordant groups

A second implementation of the main analysis was written from the protocol text. It shares the data files and the web service with the first but no code: it builds the groups, applies the eligibility rules, reads the label files with its own parser, dates the reference state from the version history and computes the interval with a different library. Its output was compared with the first group by group. It was written after the main run had started, and the first result was read only after both had finished.

Every discordant group was then classified by reading the reference box text and the generic label text of its first lacking label; a text-matching script located the reference box text in every lacking label to confirm that the others in the group fell in the same class. The codes were fixed in advance for the two directions (Table 3 and supplement S3) and recorded by code and label identifier without drug names. One AI reader did the classification; a person has not checked it.

### Secondary analyses

Text similarity was computed for the generic and reference box texts after masking product and ingredient names, removing numbers and cross-references and spaces, using a character-level ratio. We also report the age of lacking labels from their effective date, repackager labels, and groups whose reference brand is no longer marketed. The last two used the openFDA state only and were not confirmed on the label files.

### Post hoc analyses

After the main result and the classification were known, and not in the protocol, we added the following, computed from the committed result files by `code/posthoc.py` (results/posthoc.json): the product type of the labels in the eligible groups; the number of groups in which the warning content, not only the box, was absent (reason A3); the label-level proportion without the largest group; and the proportion of discordant groups by number of generic labels in the group.

### Human check

A sheet of 40 label pairs was prepared with the frozen sheet code: all discordant groups of the first direction, all groups of the second, and random concordant groups. A person is asked whether the reference label has a real boxed warning and whether the generic label has it, without being shown the automated call. This has not been done; the planned use of the answers is in the supplement.

### Reporting

The report follows STROBE [8] and RECORD [9] (supplement S1).

## Results

### Groups

The main sample held 3,064 groups (Table 1). After exclusions, 236 groups were eligible, with 1,832 original-manufacturer generic labels (median 6 per group; maximum 46).

**Table 1. Flow of groups in the main sample.**

| Step | Groups |
|---|---|
| Groups in the main sample | 3,064 |
| No abbreviated application in Drugs@FDA | 1,023 |
| No new-drug reference product | 484 |
| No marketed reference label (brand discontinued) | 717 |
| No marketed generic label | 115 |
| No box-coded section on any reference or generic label | 463 |
| Reference labels disagree or show a text signal only | 7 |
| Generic label with a box-coded section, reference without (second direction) | 16 |
| Box-coded section on a generic by openFDA, not confirmed on the label file | 3 |
| Eligible: reference carries a box, at least one generic label | 236 |

The row "No abbreviated application in Drugs@FDA" is not stored in the `excluded` block of `results/main.json`; it is the number of groups in the main sample minus the four stored exclusion counts (484, 717, 115 and 463) minus the groups that reached classification, and `code/verify_numbers.py` recomputes it from those fields and checks it against the table.

### Primary outcome

In 15 of the 236 eligible groups (6.4%; Wilson 95% interval 3.9 to 10.2; cluster bootstrap 3.3 to 9.9) at least one generic label lacked the boxed warning of the reference label. The reference label had shown its state for at least 730 days in all 15, so the estimate was the same for every timing window (Table 2). The lower limit was below 5% and the upper limit above 2%: the prespecified rule classes the result as intermediate. A "common" verdict needed 19 groups.

**Table 2. Primary outcome and timing windows.**

| Reference state stable for at least | Groups lacking (k) | Eligible groups (n) | Proportion (%) | Wilson 95% interval (%) |
|---|---|---|---|---|
| 0 days | 15 | 236 | 6.4 | 3.9 to 10.2 |
| 182 days | 15 | 236 | 6.4 | 3.9 to 10.2 |
| 365 days (primary) | 15 | 236 | 6.4 | 3.9 to 10.2 |
| 730 days | 15 | 236 | 6.4 | 3.9 to 10.2 |

At label level, 36 of 1,832 generic labels (2.0%) lacked the box. Ten of the 15 groups had a single lacking label; one group had 16 lacking labels of 23; in two groups every generic label lacked the box. The median age of the lacking labels, from their effective date to the snapshot, was 750 days (2.1 years; range 7 to 4,426 days); 20 of the 36 were older than 730 days.

### Second implementation

The second implementation found the same 236 eligible groups and the same call for every group, the same 36 lacking labels and the same intervals (Wilson limits agreed to the tenth decimal place). Its bootstrap interval, from a different random number generator, was 3.3 to 10.0. For the second direction it listed 19 candidate groups before reading the label files, against 16 after.

### Classification of discordant groups

**Table 3. Reasons for the 15 discordant groups (first direction) and the 16 groups of the second direction.**

| Code | Reason | Groups | Lacking labels |
|---|---|---|---|
| A0 | The reference "box" is not a safety warning | 1 | 1 |
| A1 | The warning, or its core statement, is in the warnings section of the generic label but not boxed | 10 | 31 |
| A2 | The box text stands at the head of the generic label in an uncoded section | 3 | 3 |
| A3 | Neither the box nor its content is in the generic label | 1 | 1 |
| B0 | Second direction: the box-coded section holds no safety warning (bulk-package, dispensing or skin-use notes) | 8 | not applicable |
| B1 | Second direction: real box on prescription generics; the reference labels of the group are over-the-counter labels | 5 | not applicable |
| B2 | Second direction: real box on prescription generics; the prescription reference label has no box section | 3 | not applicable |

One reference "box" read as a pointer to the doctor and not as a safety warning; the group does not belong in the study. With it removed, 14 of 235 groups (6.0%; 3.6 to 9.8) lacked the box, still intermediate. If the three groups with box text at the head of the generic label, which may appear boxed on screen, are also counted as not lacking, the figure is 11 of 235 (4.7%; 2.6 to 8.2), still intermediate. One group, the last updated in 2018, carried neither the box nor its content.

In the second direction (16 groups), 8 held no safety warning in the box-coded section, 5 paired prescription generics with over-the-counter reference labels, and 3 were prescription pairs in which the reference label had no box section while generics did. For those 3 we cannot say from the labels which side is current.

### Post hoc analyses

All labels of the 236 eligible groups, reference and generic, were prescription labels; the primary estimate therefore does not mix over-the-counter and prescription labels (the second direction, which does, is described above). The warning content was absent from the generic label in 1 of 235 groups (0.4%; 0.1 to 2.4), against 13 of 235 (5.5%; 3.3 to 9.2) in which the text was present without a box section (reasons A1 and A2). Without the group with 16 lacking labels, 20 of 1,809 generic labels (1.1%; 0.7 to 1.7) lacked the box. Groups with 11 or more generic labels were more often discordant (7 of 62, 11.3%) than groups with one generic label (1 of 32, 3.1%), as expected when one lacking label is enough. Within the 15 discordant groups the share of lacking labels ranged from 4.3% to 100%. If each label lacked the box independently at the label-level rate of 2.0%, about 32 groups would be expected to have at least one lacking label, against 15 observed; lacking labels therefore cluster within groups (a descriptive illustration, post hoc).

### Secondary analyses

Where both labels had a box (1,792 generic-reference pairs), the text was identical in 19 (1.1%) and identical after normalisation in 346 (19.3%); the median character-level ratio was 0.98, and 337 pairs (18.8%) were below 0.90.

Adding repackager labels (3,306 in the 236 groups), 135 (4.1%) had no box-coded section on openFDA, which would add 25 groups with at least one such label; these were not confirmed on the label files. Among 602 groups with a discontinued reference brand and original-manufacturer generic labels, 510 had two or more labels; in 36 of those (7.1%) the labels disagreed on whether a box was present (openFDA state only).

## Discussion

In this snapshot of US prescription labels, 6.4% of drug groups with a boxed warning on the reference label had at least one generic label without it (95% interval 3.9 to 10.2), and 2.0% of generic labels lacked it. The decision rule that we fixed beforehand called this intermediate, because the interval includes values both below and above the 5% line that we had set for "common" and lies well above the 2% line for "rare". Because FDA requires the same boxed warning on generic and reference labels, any positive value is non-conformance with that expectation, but the rule was meant to show how often a reader of generic labels would meet it, and the answer is: not often, but not rarely either.

The primary estimate measures the box, not the warning. Most lacking labels did not leave the reader without the warning. In 10 of 15 groups the warning, or its main statement, is present in the warnings section of the generic label, and in 3 more it stands at the head of the label in a section that carries no box code. The finding is then about the prominence and format of the warning, which the regulation prescribes, and not about its absence. In one group neither the box nor its content was present in the generic label, which was last updated in 2018. We did not test why labels lack the box. The lacking labels were old (median 2.1 years), which fits labels not being updated; this is a description and not a tested explanation. One group accounted for 16 of the 36 lacking labels, so the label-level figure depends strongly on a few drugs (1.1% without it, post hoc).

The second direction showed that the boxed-warning section code is also used for text that is not a warning, and that groups defined by ingredient, form and route can pair prescription generics with over-the-counter reference labels. This is a reason to use the code with a check on the label file and not alone. For a reader of a generic label, the absence of a box is not by itself evidence that the reference label lacks one; for a regulator or a labeller, the checks used here can be repeated automatically on each label release.

The result adds to earlier work on discrepancies in the adverse-reaction lists [3] and in the safety sections of generic and originator labels outside the United States [4] a single, specific, binary measure of one of the most prominent elements. It does not address the timing of changes [5,6].

### Limitations

The labels describe the current state; a label found lacking may be mid-update. The 365-day rule reduces this and cannot remove it. Only original-manufacturer labels were counted. Groups with a discontinued brand (717 of 3,064, about a quarter) are outside the primary estimate, because the protocol required a marketed reference label, and for them the descriptive figures are unconfirmed; the estimate applies to drugs whose brand is still marketed, which may be better maintained. Groups follow Drugs@FDA, so a generic may differ in strengths or presentation from the reference label within one group; reference labels may carry a box for a narrow population only. A group is discordant when any one label lacks the box, so groups with many generic labels are more likely to be discordant; the label-level proportion is given for this reason. One snapshot and one country were studied. The decision rule has little room around the pilot rate: the thresholds of 2% and 5% sit on either side of the observed 6.4% interval, the "rare" verdict was reachable only with zero lacking groups, and the verdict depends on a handful of groups. The primary unit is a group defined by Drugs@FDA, so the estimate is a proportion of drug groups and not of drugs or of prescriptions, and it gives no weight to how often a label is used. The state of a label (box or no box) depends on how the labeller coded the section in the label file.

The two implementations were written by the same AI assistant and share its reading of the protocol; they test the code and not the protocol, and the same assistant also wrote the protocol, so an error of interpretation would be shared by both. The classification of discordant groups and the reading of one reference box were done by one AI reader and not by a person; the split between "warning elsewhere" (10 groups) and "warning absent" (1 group) rests on that single reading. Embase and Google Scholar were not searched for earlier work. The prepared check of 40 labels by a person has not been done; until it is, the agreement of the automated calls with a person's reading is not known. The thresholds of the decision rule are judgements. Open items, by class (H: a person must do it; X: cannot be fixed within this study): the human check of labels (H), a person's reading of the 15 discordant groups, for which a sheet is prepared (H), external registration of the protocol (H), independent review of the code (X), the discontinued-brand groups confirmed on openFDA state only (X), and the single-snapshot, single-country, group-level design (X). A single missed box on a label read as "none" would be counted as a lack; in the held-out part of the protocol's pilot, none of 149 sampled labels from groups with no box on either side had a box on its label file, which bounds missed boxes in those groups but not in the groups studied here.

## Declarations

**Data and code availability.** Source: public openFDA files (export of 16 December 2026) and DailyMed label files read on 18 December 2026; both are in the public domain. The protocol, code, checksums and the extracts used are in a public repository (tag v1.0, commit f7b774b) [OWNER TO CONFIRM: repository link and archive DOI]. The result files, the classification by code and the second implementation are to be added to it. The data hold no patient information.

**Ethics.** The study used public labels and no patient data. [OWNER TO CONFIRM: ethics statement]

**Use of AI.** An AI assistant (Claude, Anthropic; Claude Sonnet 5.5) helped design the study, wrote the code and the second implementation, ran the analysis, classified the discordant groups, prepared the check sheet and drafted this manuscript. No AI gives a verdict in the human check. [OWNER TO CONFIRM: authors have reviewed the work and take responsibility]

**Funding.** [OWNER TO CONFIRM]

**Competing interests.** [OWNER TO CONFIRM.] If submitted to the journal of which the owner is editor: the owner is the journal's editor, has no role in editorial decisions on this manuscript, and an independent editor must handle it.

## References

1. Requirements on content and format of labeling for human prescription drug and biological products, 21 CFR 201.57(c)(1). https://www.ecfr.gov/current/title-21/chapter-I/subchapter-C/part-201/subpart-B/section-201.57
2. Abbreviated applications: content and format, 21 CFR 314.94(a)(8). https://www.ecfr.gov/current/title-21/chapter-I/subchapter-D/part-314/subpart-C/section-314.94
3. Duke J, Friedlin J, Li X. Consistency in the safety labeling of bioequivalent medications. Pharmacoepidemiol Drug Saf. 2013;22:294-301 (first published online 2012). PMID: 23042584. doi:10.1002/pds.3351
4. Thoenes A, Cariolato L, Spierings I, et al. Discrepancies between the labels of originator and generic pharmaceutical products: implications for patient safety. Drugs Real World Outcomes. 2020;7:131-139. PMID: 32323200. doi:10.1007/s40801-020-00187-7
5. Registered protocol: time to adoption of the FDA DPYD testing boxed warning in US generic capecitabine labels. Open Science Framework registration (not peer reviewed), 23 November 2026. doi:10.17605/OSF.IO/VFK84
6. Generic and repackager drug labels after FDA safety communications: a retrospective DailyMed cohort study (data, code and validation files). Zenodo dataset (not peer reviewed), 10 December 2026. doi:10.5281/zenodo.25049643
7. Kass-Hout TA, Xu Z, Mohebbi M, et al. OpenFDA: an innovative platform providing access to a wealth of FDA's publicly available data. J Am Med Inform Assoc. 2016;23:596-600. doi:10.1093/jamia/ocv153
8. von Elm E, Altman DG, Egger M, Pocock SJ, Gøtzsche PC, Vandenbroucke JP. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. Lancet. 2007;370:1453-1457. doi:10.1016/S0140-6736(07)61602-X
9. Benchimol EI, Smeeth L, Guttmann A, et al. The REporting of studies Conducted using Observational Routinely-collected health Data (RECORD) statement. PLoS Med. 2015;12:e1001885. doi:10.1371/journal.pmed.1001885
10. Wilson EB. Probable inference, the law of succession, and statistical inference. J Am Stat Assoc. 1927;22:209-212. doi:10.1080/01621459.1927.10502953
11. Kamhed J. Omission of Structured Boxed Warning Tags (LOINC 34066-1) in Live DailyMed HL7 SPL XML Files Across U.S. Prescription Drug Labels. Zenodo preprint (not peer reviewed), 18 December 2026. doi:10.5281/zenodo.25405436
