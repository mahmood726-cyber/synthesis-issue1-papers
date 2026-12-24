# How many retracted articles in the PubMed Central open-access subset state the retraction in their title, abstract or body? A cross-sectional study

**Article type:** Original research (meta-research).

**Authors:** [OWNER TO CONFIRM: names, affiliations, ORCID]

## Abstract

**Background.** PubMed Central (PMC) marks retracted articles in metadata, but a text-mining pipeline or language model given only the title, abstract and body may see no sign of retraction. We estimated how often a retracted open-access article has no statement of retraction in that text.

**Methods.** Cross-sectional census of 19,170 PubMed records tagged "Retracted Publication" in the PMC open-access subset, read from the PMC Cloud Service on 18 to 23 December 2026. The outcome, U, was the share of retrieved files with no sentence or title prefix stating retraction or withdrawal in the title, abstract, front-matter notes or body. The protocol was frozen before reading. Three pre-specified contrasts in U (risk differences, 98.33% Newcombe intervals, 10-point margin): Hindawi versus other publishers; among non-Hindawi records, retracted within three years versus earlier; integrity-type versus error-only reason.

**Results.** Of 19,109 retrieved files, 16,910 had no statement (U 88.5%; 95% CI 88.0 to 88.9), and 88.3% carried a retraction signal in metadata only. Publisher: 6,470 of 6,471 Hindawi files (100.0%) versus 7,919 of 9,316 others (85.0%); risk difference +15.0 points (14.1 to 15.9), beyond margin. Time: 79.6% versus 90.5%; -10.9 points (-12.6 to -9.1), inconclusive. Reason: 87.3% versus 81.5%; +5.8 points (2.6 to 9.4), equivalent within margin. A plain-text rendition carried a marker line in 99.2% of files, so the headline applies to the JATS title, abstract and body only. A second parser disagreed on 27 files; in 26 the statement sat in a back-matter footnote the frozen rule does not search. Counting those gives U 88.4% and a reason contrast of +6.4 points (3.2 to 10.08), inconclusive: a marginal crossing (upper limit 10.08 against 10). Post hoc, 86.8% of Hindawi files were retracted in 2023; without them the publisher contrast was +14.9 (13.7 to 15.8).

**Conclusions.** In the PMC open-access subset on these dates, about nine in ten retracted articles had no statement of retraction in the title, abstract, notes or body, and the share differed between publishers. A tool reading only that text needs retraction status from metadata. No tool or model was tested, and no person has yet checked the classification.

**Keywords:** Retraction of Publication as Topic; PubMed Central; Data Mining; Text Mining; Meta-Research

## Background

When a journal retracts an article, the retraction is meant to reach every reader of that article. Retracted articles continue to be cited [2-6], and an audit of retraction notices asked why [7]. Resources also differ in whether they identify a retracted article and how complete its notice is [1]. PubMed and PubMed Central (PMC) mark retracted articles in their records and link them to the retraction notice.

Marking in a record is not the same as a statement in the article itself. A reader who opens the article's web page sees a label added by the repository. A text-mining pipeline, a reference manager or a language model that is given an article's title, abstract and body sees only what the file's running text says. If the retraction is recorded only in metadata elements (a link to the notice, an article-type attribute, a subject heading), that pipeline receives the full original text with no sign that it was retracted. On 18 December 2026 we searched PubMed, OSF and the web (Supplement S3) and found no census of how often this happens in the PMC open-access subset, a common source of full text for text mining. This does not show that none exists.

We therefore asked: among retracted articles in the PMC open-access subset, what share has no statement of retraction in its title, abstract, front-matter notes or body, and does that share differ by publisher, time since retraction and reason for retraction?

## Methods

### Design, reporting and timing

Cross-sectional descriptive study of one population, reported following STROBE [8] (checklist in the Supplement). The protocol, code and sample list were frozen on 18 December 2026 before any main-sample article file was read; the frozen files are listed with SHA-256 hashes in PROTOCOL.sha256, and the run program refuses to start if any has changed. The freeze was not externally time-stamped. [OWNER TO CONFIRM: date of public deposit of the protocol and code]

### Population

Arm A (primary): records with the PubMed publication type "Retracted Publication" inside PubMed's PMC open-access filter, retrieved on 17 December 2026 (19,200 records), minus 30 pilot records (below), leaving 19,170. Records that are themselves retraction notices were kept. Arm B (circularity check, not part of any estimate or contrast): 474 articles that Retraction Watch lists as retracted, with a PMID and a PMCID, that PubMed does not tag as retracted.

### Source of the text

Each article's latest version was read from the PMC Cloud Service open data bucket (anonymous HTTPS, sequential requests, no retry after an HTTP 401 or 403). Each file was parsed in memory and discarded; only identifiers, version, MD5, licence code and derived flags were stored. Records were processed in a fixed order given by a hash of the arm and PMID, so an interrupted run would be a random prefix. The first 6,744 records were read on 18 December 2026; the program was then restarted and read the remaining 12,900 on 22 and 23 December (the run program is resumable and skips finished records).

### Definitions

*Statement visible* (the outcome is its absence): a sentence stating that this article is retracted or withdrawn, or a retraction prefix or suffix in the article title, found in the title, abstract, front-matter notes (notes, footnotes, author notes, boxed text) or body. Reference lists, sub-articles, responses and the titles of linked articles are not searched. Back-matter footnotes are not searched (see Results and Limitations). *Metadata only*: a retraction signal in a metadata element (related-article link, article-type attribute, subject category, processing instruction or custom metadata) with no visible statement. *Mention* (broad sensitivity definition): the word "retract" anywhere in the searched text. *Plain-text marker*: a marker line in PMC's plain-text rendition of the article, a secondary exposure. The primary quantity is **U, the share of analysed files with no visible statement**. A second, independent implementation of the visibility rule (whole-block matching rather than per-paragraph, and back-matter footnotes included) was run on every file; every file on which the two disagreed was read.

### Strata

Publisher, first retraction date and reason were taken from the Retraction Watch data hosted by Crossref, joined by PMID; author, institution and title columns were not stored. Reasons were grouped as integrity-type (paper mill, peer-review compromise or fabrication, falsification, misconduct, plagiarism, duplication, image manipulation, computer-generated content and related labels), error-only, or other (list in the code). Because the retraction dates of Hindawi records are concentrated in 2023, publisher and time overlap; the time and reason contrasts were therefore made among non-Hindawi records only.

### Pilot reuse and what was seen before freezing

Thirty records from an earlier, parked study (study 71, same population list) were read before that study was frozen. They were re-coded with the definitions used here: 26 of 30 had no visible statement; all 30 had a metadata link; 5 of 30 used the word "retract" in the searched text. The pilot exposed a coding error (titles inside related-article elements were being counted as text), which was fixed before freezing; it was not used to set any margin or threshold, and the 30 are excluded from every analysis. One of the 30 pilot files was opened by hand and showed that PMC's plain-text rendition carries a retraction marker line. Counts of records per stratum were seen before freezing; no outcome was: 15,832 of 19,170 matched to Retraction Watch (6,483 Hindawi, 9,349 other publishers, 3,338 unmatched); among other publishers 4,694 retracted within three years and 4,655 earlier, and 5,773 integrity-type, 828 error-only and 2,748 other reasons.

### Analysis

U is reported with a 95% Wilson interval [9]; a precision requirement was set (half-width at most 2 percentage points). Three contrasts in U were pre-specified, each a risk difference with a Newcombe hybrid-score interval [10] at level 98.33% (1 - 0.05/3) and a three-way rule at a margin of 10 percentage points: beyond margin if the interval lies wholly above +10 or below -10 points; equivalent if wholly inside (-10, +10); otherwise inconclusive. C1: Hindawi versus all other matched publishers. C2: among non-Hindawi records, retracted on or after 18 December 2023 versus earlier. C3: among non-Hindawi records, integrity-type versus error-only reason. A contrast was not assessed if a group had fewer than 600 analysed files. Results at margins of 5 and 20 points are also given. No direction was predicted. The 10-point margin is a judgement about when one rule for all files stops being defensible; no standard exists.

### Human check

A set of files was prepared for a person to check against the PMC web page (Supplement). It has not been done and no result of it is reported.

## Results

### Retrieval

Of the 19,170 Arm A records, 19,109 files were retrieved and analysed. Sixty-one were not: 23 were not in the cloud bucket, 3 were not in the open-access subset and 35 returned a network error. Counting the 61 as unmarked gives 88.5%, the same to one decimal place.

### Primary result

No statement of retraction in the title, abstract, front-matter notes or body was found in 16,910 of 19,109 files: U = 88.5% (95% CI 88.0 to 88.9; half-width 0.5 points, within the 2-point requirement). A retraction signal in metadata only was present in 16,873 (88.3%) and no signal of any kind in 37. Counting the broad definition (the word "retract" anywhere in the searched text) gave 87.6% (16,746 of 19,109 files without it). Fifteen files were themselves retraction notices (root article type "retraction"); all 15 carried a statement, and excluding them gave U = 88.6% (95% CI 88.1 to 89.0).

### Pre-specified contrasts

**Table 1.** Pre-specified contrasts in U (share of files with no statement). Risk difference in percentage points with Newcombe 98.33% interval; verdicts as given by the protocol rule at a margin of 10 points, with the verdicts at 5 and 20 points.

| Contrast | Group 1 | Group 2 | Risk difference (98.33% interval) | Verdict at 10 points | At 5 points | At 20 points |
|---|---|---|---|---|---|---|
| C1 Hindawi vs other publishers | 6,470/6,471 (100.0%) | 7,919/9,316 (85.0%) | +15.0 (14.1 to 15.9) | beyond margin | beyond margin | equivalent |
| C2 retracted within 3 years vs earlier (non-Hindawi) | 3,727/4,682 (79.6%) | 4,192/4,634 (90.5%) | -10.9 (-12.6 to -9.1) | inconclusive | beyond margin | equivalent |
| C3 integrity-type vs error-only reason (non-Hindawi) | 5,024/5,753 (87.3%) | 669/821 (81.5%) | +5.8 (2.6 to 9.4) | equivalent | inconclusive | equivalent |

The headline therefore reads: U was 88.5% (95% CI 88.0 to 88.9); the publisher contrast was beyond the margin, the time contrast was inconclusive and the reason contrast was equivalent within the margin. Hindawi files lacked a statement in all but one case. The time contrast is inconclusive because its interval, -12.6 to -9.1, crosses the -10 point limit; recent retractions had a lower U point estimate (more statements) than earlier ones. In the reason contrast, the interval of 2.6 to 9.4 lies inside the 10-point margin, but the group with an error-only reason is small (821 files).

### Secondary results

**Table 2.** U by publisher (Retraction Watch label) for groups of 200 or more files, and Arm B.

| Group | No statement / files | U (%) |
|---|---|---|
| Hindawi | 6,470/6,471 | 100.0 |
| Wiley | 1,042/1,070 | 97.4 |
| Frontiers | 527/584 | 90.2 |
| Taylor and Francis | 229/254 | 90.2 |
| Springer - Biomed Central (BMC) | 554/622 | 89.1 |
| PLoS | 1,174/1,447 | 81.1 |
| Elsevier | 158/212 | 74.5 |
| MDPI | 111/278 | 39.9 |
| Springer | 96/241 | 39.8 |
| Springer - Nature Publishing Group | 269/775 | 34.7 |
| Elsevier - Cell Press | 614/614 | 100.0 |
| Taylor and Francis - Dove Press | 561/561 | 100.0 |
| Spandidos | 509/509 | 100.0 |
| Portland Press | 210/210 | 100.0 |
| Arm B (not tagged by PubMed) | 296/337 | 87.8 |

By year of first retraction (Figure 1B), U was 97.9% in 2023 (6,612 of 6,754), 89.2% in 2024 (1,948 of 2,185), 85.1% in 2025 (1,686 of 1,982) and 54.6% in 2026 (501 of 917). Among records matched to Retraction Watch U was 91.1% (14,389 of 15,787); among the 3,322 unmatched and retrieved it was 75.9% (2,521 of 3,322); these unmatched records are outside the contrasts.

![Two charts. Panel A is a dot-and-interval plot with 14 publishers sorted from 34.7% (Springer - Nature Publishing Group) to 100.0% (Hindawi and four others, Wiley at 97.4%). Panel B is a line with a shaded band: values between 89.6% and 99.1% from 2012 to 2022, 97.9% in 2023, then 89.2% in 2024, 85.1% in 2025 and 54.6% in 2026.](figures/figure1.png)

**Figure 1. Share of retracted PMC open-access files with no statement of retraction in title, abstract, front-matter notes or body, by publisher (A) and by year of first retraction (B).** U (percentage of files with no statement) with 95% Wilson intervals. Panel A: publisher label from Retraction Watch, groups of 200 or more retrieved files (14 labels); the dashed line is U over all retrieved files (88.5%). Panel B: year of first retraction, years with 50 or more files (15 years). Source: results/results.json.

### Plain-text marker

A marker line was present in PMC's plain-text rendition for 18,952 of 19,109 files (99.2%); 157 files had none. The headline therefore applies to tools that read the JATS title, abstract and body; a tool that reads the plain-text rendition is told of the retraction in nearly all files, and this study does not show how any tool reads either form.

### Arm B

Of 474 Arm B records, 337 were retrieved (108 not in the cloud bucket, 27 not in the open-access subset, 2 network errors). U was 87.8% (296 of 337; 95% CI 83.9 to 90.9), which differed from Arm A by +0.7 points (95% interval -2.4 to 4.6; no verdict was specified).

### Agreement of the two parsers

The two implementations disagreed on 27 of 19,109 files (0.14%); each was read (Supplement S1 and results/disagreements_classified.md). In 26 files the original article carries a back-matter footnote ("Change history") stating that the article has been retracted. The second parser counted it and the frozen rule did not, because the protocol definition lists front-matter notes and body but not back-matter footnotes. In one file the primary parser matched an English "WITHDRAWN:" prefix in a translated title that the second parser did not read. If the 26 were counted as statements, U would be 88.4% (95% CI 87.9 to 88.8; 16,884 of 19,109); the publisher and time verdicts would not change, but the reason contrast would become +6.4 points (3.2 to 10.1), inconclusive, because its upper limit passes 10. The as-run results above are the pre-specified result; this is a sensitivity analysis.

### Post hoc sensitivity analyses

These were computed after the results were seen, by code/posthoc_batch_sensitivity.py (results/posthoc.json); they are not in the protocol (Supplement S1, D4).

**Table 3.** Post hoc sensitivity rows (share of files with no statement).

| Row | No statement / files | U (%) | Note |
|---|---|---|---|
| Retraction Watch-matched records, as run | 14,389/15,787 | 91.1 | 95% CI 90.7 to 91.6 |
| Retraction Watch-matched records, 26 footnote cases counted | 14,368/15,787 | 91.0 | 95% CI 90.6 to 91.4 |
| Unmatched records, as run | 2,521/3,322 | 75.9 | outside the contrasts |
| All retrieved files, as run | 16,910/19,109 | 88.5 | primary result |
| Hindawi files retracted in 2023 | 5,617/5,617 | 100.0 | 86.8% of the 6,471 Hindawi files |
| Hindawi files retracted in other years | 853/854 | 99.9 | 2013 to 2022 and 2024 |

Hindawi retractions were concentrated in one year: 5,617 of 6,471 analysed Hindawi files (86.8%) had a first retraction date in 2023, against 204 (3.2%) in 2022 and 447 (6.9%) in 2024. The records carry a retraction year but no batch identifier, so a single mass-retraction batch cannot be isolated; only the year can. Excluding the Hindawi files retracted in 2023, the publisher contrast was 853 of 854 (99.9%) versus 7,919 of 9,316 (85.0%), +14.9 points (13.7 to 15.8, 98.33% interval), still beyond the margin. The publisher contrast was therefore not produced by the 2023 year alone. The high U in the 2023 retraction year (Figure 1B) is mostly Hindawi files, so the publisher and year descriptions overlap and cannot be separated here beyond this row.

## Discussion

In this census of retracted articles in the PMC open-access subset, about nine in ten files had no statement of retraction in the title, abstract, front-matter notes or body, although nearly all carried a signal in metadata or in the plain-text rendition. A pipeline that passes only the title, abstract and body to a reader or a model is therefore, for most retracted open-access articles, passing text that does not say the article is retracted. Any such pipeline would need to obtain retraction status from metadata or from an external list.

The share was not uniform. Among publishers with 200 or more files it ranged from 34.7% to 100.0%, and among records matched to Retraction Watch the Hindawi files differed from the rest by 15.0 points, a difference beyond the 10-point margin we had set. The time contrast did not reach a verdict, and the reason contrast was within the margin, but only marginally: counting the 26 back-matter footnotes puts its upper limit at 10.08 against the 10-point margin, so that verdict rests on how footnotes are searched. Publishers differ descriptively in U: Wiley, which owns the Hindawi imprint, was at 97.4%, and four other publisher labels had every retrieved file without a statement (Table 2). These are descriptions of the files on these dates; the data do not show why publishers differ, and we offer no explanation.

The result is narrower than "retractions are invisible". Almost every file had a signal somewhere, and where the signal sat depended on the element searched, not on whether PMC knew of the retraction. The unmatched records, which are outside the contrasts, had lower U than the matched ones (75.9% against 91.1%), so the population-wide figure would differ if only matched records were counted (Table 3: 91.1% among matched records).

### Limitations

Each item is classed F (fixed or disclosed with a recomputation), H (a short human step prepared, not done) or X (fundamental, stated).

- **H.** No person has yet checked the classification: the rules and both parsers were written by an AI system and may share mistakes, and the planned human check has not been done.
- **F.** The frozen rule does not search back-matter footnotes. Both parsers were applied and the 26 cases are recomputed (Results, Table 3); the C3 verdict depends on this choice, with an upper limit of 10.08 against a 10-point margin. The as-run result is kept as primary.
- **X.** The statement rule searches English wording and specified JATS elements; a statement in another language (one file in the disagreement set carried only a Spanish title prefix "RETIRADO" and was classified through its English translated title), in a back-matter section other than a footnote, or in wording the rules do not contain is not counted.
- **X.** We read one version of each file on dates between 18 and 23 December 2026; versions or marking may change.
- **H.** Sixty-one Arm A records were not retrieved, 35 because of network errors that were not retried; a resumable restart would retry them but would change the results.
- **X.** The population is defined by PubMed's tag and so by the same processing that may produce the PMC marker; Arm B addresses this only partly, as it is small and its retrieval was incomplete.
- **X.** Publisher, date and reason are Retraction Watch labels. Of the records, 17.4% were unmatched and are outside the contrasts (U 75.9% against 91.1% among matched), and the time and reason contrasts hold within non-Hindawi records only.
- **X.** Hindawi retractions are concentrated in 2023 and the data hold no batch identifier, so the publisher and year descriptions overlap; they are not separated causally.
- **X.** The 10-point margin is a judgement.
- **X.** The plain-text marker is probably derived from metadata and is not independent evidence about the text.
- **X.** We tested no software or model, and the title, abstract and body as parsed here are not any particular tool's input. Expressions of concern and corrections are out of scope.
- **H.** The pilot of 30 records and the stratum counts were seen before the protocol was frozen; the freeze was not externally time-stamped.

## Declarations

**Ethics.** The study used public records and article files, not data on individual participants. [OWNER TO CONFIRM: whether an ethics statement or exemption is required]

**Funding.** [OWNER TO CONFIRM: funding, or none]

**Competing interests.** [OWNER TO CONFIRM: the owner of this study is the editor of the intended journal. The manuscript must be handled by an independent editor, and the owner must take no part in editorial decisions on it. State any other interests.]

**Data availability.** PubMed, the PMC Cloud Service and the Retraction Watch data hosted by Crossref are public. The frozen protocol, code, sample list, stratum file, pilot files, and the file-level flags (identifiers and derived flags only, no article text) are in the project folder. [OWNER TO CONFIRM: public deposit of the protocol, code, flags and results, with a repository address]

**Use of artificial intelligence.** An AI assistant (Claude, Anthropic) wrote the protocol and code, ran the analysis, wrote the second parser, classified the parser disagreements and drafted this manuscript. [OWNER TO CONFIRM: the named authors have checked the work and take responsibility for it]

**Author contributions.** [OWNER TO CONFIRM]

## References

1. Bakker CJ, Reardon EE, Brown SJ, Theis-Mahon N, Schroter S, Bouter L, et al. Identification of retracted publications and completeness of retraction notices in public health. J Clin Epidemiol. 2024;173:111427. PMID: 38880438. doi:10.1016/j.jclinepi.2024.111427
2. Frasco PE, Smith BB, Murray AW, Khurmi N, Mueller JT, Poterack KA. Context Analysis of Continued Citation of Retracted Manuscripts Published in Anesthesiology Journals. Anesth Analg. 2022;135(5):1011-1020. PMID: 36269987. doi:10.1213/ANE.0000000000006195
3. Theis-Mahon NR, Bakker CJ. The continued citation of retracted publications in dentistry. J Med Libr Assoc. 2020;108(3):389-397. PMID: 32843870. doi:10.5195/jmla.2020.824
4. Wang Z, Shi Q, Zhou Q, Zhao S, Hou R, Lu S, et al. Retracted systematic reviews continued to be frequently cited: a citation analysis. J Clin Epidemiol. 2022;149:137-145. PMID: 35636592. doi:10.1016/j.jclinepi.2022.05.013
5. Zhu H, Jia Y, Leung SW. Citations of microRNA Biomarker Articles That Were Retracted: A Systematic Review. JAMA Netw Open. 2024;7(3):e243173. PMID: 38512253. doi:10.1001/jamanetworkopen.2024.3173
6. Tang G, Cai H. Citation Contamination by Paper Mill Articles in Systematic Reviews of the Life Sciences. JAMA Netw Open. 2025;8(6):e2515160. PMID: 40504528. doi:10.1001/jamanetworkopen.2025.15160
7. Gray R, Al-Ghareeb A, McKenna L. Why articles continue to be cited after they have been retracted: An audit of retraction notices. Int J Nurs Stud. 2019;90:11-12. PMID: 30476725. doi:10.1016/j.ijnurstu.2018.10.003
8. von Elm E, Altman DG, Egger M, Pocock SJ, Gøtzsche PC, Vandenbroucke JP. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. PLoS Med. 2007;4(10):e296. PMID: 17941714. doi:10.1371/journal.pmed.0040296
9. Wilson EB. Probable Inference, the Law of Succession, and Statistical Inference. Journal of the American Statistical Association. 1927;22(158):209-212. doi:10.1080/01621459.1927.10502953
10. Newcombe RG. Interval estimation for the difference between independent proportions: comparison of eleven methods. Stat Med. 1998;17(8):873-90. PMID: 9595617. doi:10.1002/(sici)1097-0258(19980430)17:8<873::aid-sim779>3.0.co;2-i
