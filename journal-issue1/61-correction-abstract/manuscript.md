# Numbers that stay in PubMed abstracts after a published correction: a study of correction notices, provisional pending human verification

Authors: [OWNER TO CONFIRM: names, affiliations, ORCID]

## Abstract

**Background.** A correction notice may change a number in an article's abstract. Many readers see it in PubMed. We found no study of how often the PubMed abstract still shows the old number.

**Methods.** Protocol and code were made public before the main run. In a cross-sectional study, we screened open-access correction notices in PubMed Central (published 2000 to 2025, at least 365 days old) for notices that state an old and a new number and place the change in the abstract. A program then read the linked article's PubMed abstract on 17 December 2026. The primary outcome was the proportion of articles whose abstract showed the old value and not the new one. We called this common if the lower 95% limit (bootstrap over journals) exceeded 20%. All reading was by program; a blinded human check is prepared but not done.

**Results.** Of 4,362 records screened, 204 articles from 115 journals were eligible and had a locatable value; their notices were dated 2013 to 2025. The program located only the old value in 168 PubMed abstracts (82.4%; 95% CI 73.3 to 88.5). A second, separately written program classified 178 of the 204 and agreed with the first on 165 (92.7%). A negative control, matching each value pair to another article's abstract, located a value in 2 of 204. Among the 167 of these 168 with a PubMed Central abstract, that copy showed the new value only in 80, the old value only in 79, both in 7 and neither in 1. Post hoc analyses, not in the protocol: without the journal contributing most articles (50), the proportion was 121 of 154; among 167 of these changes, 40 were under 5% of the old value and 89 were 20% or more.

**Conclusions.** In this selected set of notices, most PubMed abstracts still showed the replaced number, according to a program whose accuracy has not been checked by a person. An old number in PubMed does not mean that an article's conclusions are wrong, and the results do not show who failed to update the record or that any reader was misled.

**Keywords:** published erratum; corrections; PubMed; abstracts; research integrity; meta-research

## Introduction

Abstracts can disagree with the body of the article they summarise [1,2]. A published correction is the formal way to repair an error, but the repair has to reach the places where readers look. The National Library of Medicine links correction notices to the PubMed record of the corrected article. Its policy states that when a correction affects citation data, including the abstract, the publisher is responsible for updating the citation [3].

Earlier work found that over one third of online articles (9 of 24) had not been corrected after an erratum was published [4]. In neurosurgery, 73% of 768 corrected articles had the correction acknowledged on the original record [5]. Many scholarly platforms do not show that an article has been corrected [6], and a published letter described errors that had remained in a PubMed abstract for ten years [7]. Errata also vary in importance. A pilot study of 100 errata to randomised trials judged that about 5% mattered for the final conclusions of a systematic review [8], and in a review of 18 COVID-19 treatment studies with errata, 17 had only minor errors [9]. In searches of PubMed, OpenAlex, Crossref, Europe PMC and the web on 17 December 2026 we found no study that measured how often a PubMed abstract keeps a number that a notice has replaced. Embase and Google Scholar were not searched systematically.

In this report, the old value is the number that a correction notice says was wrong, and the new value is the number it gives in its place. A value is locatable when the program finds that number in the PubMed abstract next to the words that surround it in the notice.

We asked: among corrected articles whose notice says that a number in the abstract changes, what proportion still shows only the old number in PubMed?

## Methods

### Protocol
The protocol, code, frame and file hashes were published in a public repository (github.com/mahmood726-cyber/synthesis-correction-abstract-protocol, tag v1.0, commit c134087) on 17 December 2026, before the main run. It is not entered in a study registry. The pilot had computed only whether either value could be located, not which one the abstract showed. This report follows STROBE where it applies to a study of records [10].

### Records
The frame was 5,253 PubMed Central open-access records published from 2000 to 2025 with correction, corrigendum or erratum in the title and the word abstract in the body. Records used to build or test the program were excluded. A record was eligible if it was typed as a correction; was at least 365 days old on the access date; stated an old and a new number; had one PubMed link to the corrected article; and that article had a PubMed abstract. For the primary outcome the notice itself had to place the change in the abstract, and either value had to be found in the abstract next to the words that surrounded it in the notice's old wording. The same test was applied to both values, but because the context words came from the old wording, an updated abstract that had also been reworded could be missed more easily than an unchanged one. Cases showing both values were counted and excluded, as were cases showing neither. The unit was the corrected article: one value per article (the first locatable one in the notice), from the earliest eligible notice, dropping the article if a later notice moved the same value again.

### Reading rules
The program used quoted or block forms such as "should read". The two wordings had to be at least half identical, and a changed number had to be a one-to-one replacement with at least one context word. Equal or swapped values, years, dates, identifiers and table, figure, page or reference numbers were rejected. A value was located in an abstract if the same number appeared within six tokens of at least two context words (one if there was only one). Full rules are in the supplement.

### Analysis
The primary estimate is the proportion showing the old value only, with a 95% percentile bootstrap interval resampling journals (5,000 draws) and a Wilson interval [11]. The frozen rule called the proportion common if the lower limit exceeded 20%, rare if the upper limit was below 10%, and intermediate otherwise, with no decision below 150 articles. The 20% threshold was set in the protocol before any main-run data were seen; it is a low bar for calling the proportion common and is not a claim that this proportion is important in practice. Secondary descriptions were: pairs that the notice did not place in the abstract; the abstract in the PubMed Central copy of the same articles; results by number type and notice year; and a negative control in which each pair was sought in another article's abstract.

### Checks
The frozen code computed the results. A separate script recomputed the counts and intervals from the saved files. A second program, written by a separate AI agent from a prose description without access to the first program's code, reread the notices and abstracts of the 204 articles. It could check the reading of those articles but not their selection, so it did not re-derive the number of eligible articles as the protocol required. A blinded sheet of 60 articles (30 per machine answer) has been prepared for a person to judge. After that check, the proportion will be corrected for the share of each machine answer confirmed, and the decision will be reported as inconclusive if the machine and corrected intervals lead to different decisions. The frozen scorer counts every unconfirmed machine-new row as old, including rows rejected for other reasons, which can raise the estimate. Before any row was answered we therefore declared an added scoring (Amendment 1) that counts a row as old only when the checker sees the old value, counts rejected rows separately, and repeats the figures without identifiers. Both scorings will be reported, and the decision will be inconclusive if the machine, frozen and added intervals do not all agree. **The check has not been done, so every result here is provisional.**

### Deviations and post hoc analyses
The first main run saved its results and then stopped while writing the check sheet because of a text-encoding error. The same unchanged files were rerun in Python's UTF-8 mode; the results were identical. After seeing the results we added: the result without the journal contributing most articles; the result for notices dated before 2022; and a bound that counts every article with both or neither value located as not showing the old value. After an AI review of the paper we added: the size of each change, as the absolute difference between old and new values divided by the old value (signs were not kept); a count of current PubMed abstracts containing the mark "[corrected]"; a program count of notices saying that the article had been corrected; and that reviewer's reading of a random 50 of the 204 articles. The protocol also said that the novelty search would be repeated in Embase and Google Scholar before the paper; this has not been done.

## Results

### Selection
Figure 1 shows the flow of notices and articles, and Table 1 gives the counts.

**Figure 1. Flow of notices and articles.** Records move down the left column; those removed at each step are on the right. Counts above the primary analysis are of notices or records; the last two boxes count corrected articles.

![Flow chart. 5,253 records in the frame; 891 used in development or validation are removed, leaving 4,362 screened. 348 notices have an old and new number pair, 230 place a pair in the abstract, and 204 articles enter the primary analysis. Of these, the PubMed abstract shows the old value only in 168 and the new value only in 36.](figure1.png)

**Table 1. Selection of notices and articles.**

| Step | Number |
|---|---|
| Records in the frame | 5,253 |
| Excluded as used in development or validation | 891 |
| Screened | 4,362 |
| Not typed as a correction | 864 |
| Less than 365 days old or undated | 24 |
| No old and new number pair read | 3,112 |
| Notice without a PubMed identifier | 14 |
| Notices with a number pair | 348 |
| Not linked to exactly one article | 1 |
| Article without a PubMed abstract | 1 |
| Notice has no pair that it places in the abstract (348 less 2 less 230) | 116 |
| Notices placing a pair in the abstract | 230 |
| Both values located in the abstract | 10 |
| Neither value located | 16 |
| Articles in the primary analysis | 204 |

The other notices with a number pair did not place it in the abstract.

### Primary outcome
The PubMed abstract showed the old value only in 168 of 204 articles (82.4%; journal bootstrap 95% CI 73.3 to 88.5; Wilson 76.5 to 87.0), and the new value only in 36. By the frozen rule this is common. The negative control, which pairs each value pair with another article's abstract, located a value in 2 of 204. It tests only whether the program finds matches by chance, not whether it reads notices and abstracts correctly. The median time from notice to access was 4.1 years. The eligible notices were dated from 2013 to 2025, although the frame began in 2000.

Articles came from 115 journals, and one journal contributed 50. That journal showed the old value in 47 of 50 (94.0%), against 121 of 154 (78.6%) in all other journals. For notices dated before 2022 it was 67 of 85 (78.8%). Counting all 26 articles with both or neither value as not showing the old value gives 168 of 230 (73.0%). These three figures are post hoc.

For pairs that the notice did not place in the abstract but that could be located there, the old value was shown in 73 of 101 articles (72.3%; Wilson 62.9 to 80.1). These articles may overlap with the primary set.

### Second program
The second program classified 178 of the 204 articles (old 138, new 27, both values 10, neither 3) and read no number pair for the other 26. It agreed with the first on 165 of the 178 (92.7%). In the 13 that differed, it found both values in 9 articles that the first program called old and in 1 that the first called new, and neither value in 3 that the first called old. Among the 165 that it also classed as old or new, the old value was shown in 138 (83.6%); it did not reproduce the first program's count of 168 in 204. The two programs read the same number pair in 156 of the 204. The author of the second program, an AI agent that was not blind to the first program's answers, then judged the 54 articles where the programs differed in number pair or answer: the first program was right in 38, the second in 5, both in 7, and the judgement was mixed in 4. This included at least one error by the first program (a study date read as a result). Agreement between two AI-written programs is not verification by a person. Post hoc, the second program did not confirm the old value for 30 of the 168 articles (no pair read in 18, both values in 9, neither in 3); counting all 30 as not showing the old value leaves 138 of 204 (67.6%). This bound allows for disagreement between the programs only, not for errors that both share, such as labels read as results.

### PubMed Central copy
**Table 2. Value shown in the PubMed abstract and in the abstract of the PubMed Central copy (203 articles with both).**

| PubMed shows | PMC new only | PMC old only | PMC both | PMC neither |
|---|---|---|---|---|
| Old only | 80 | 79 | 7 | 1 |
| New only | 23 | 13 | 0 | 0 |

In 79 of the 167 articles with the old value in PubMed, the PubMed Central copy also showed only the old value, so in those articles neither copy showed the new value alone. In 13 articles PubMed showed the new value and the PubMed Central copy only the old one. A program found a statement that the article, paper or publication had been corrected in at least 77 of the 168 notices for articles showing the old value (post hoc).

### Size of change, correction marks and labels (post hoc)
Among 167 articles showing the old value and with a non-zero old value, the median difference between old and new values was 21.1% of the old value; 40 differed by under 5% and 89 by 20% or more. These are arithmetic differences. They do not show whether a result, its direction or a conclusion changed.

The mark "[corrected]" appeared in 8 of the 36 PubMed abstracts that showed the new value and in 0 of the 168 that showed the old value. PubMed abstracts are therefore sometimes updated after a correction.

Some number pairs are labels rather than results. In a reading of a random 50 of the 204 articles, a separate AI reviewer (not a person) judged about 3 to be labels (a variant identifier, an age bracket and a nomenclature term) and 1 or 2 more to be borderline. Without the 3, the old value was shown in 39 of 47 (83.0%).

### Number type and year
**Table 3. Old value shown, by type of number.**

| Type | Old shown / articles | Percentage (Wilson 95% CI) |
|---|---|---|
| Integer | 65/76 | 85.5 (75.9 to 91.7) |
| Other decimal | 41/54 | 75.9 (63.1 to 85.4) |
| Percentage | 42/49 | 85.7 (73.3 to 92.9) |
| Effect estimate | 14/18 | 77.8 (54.8 to 91.0) |
| P value | 6/7 | 85.7 (48.7 to 97.4) |

**Table 4. Old value shown, by year of the notice.**

| Year | Old shown / articles |
|---|---|
| 2013 | 2/2 |
| 2014 | 1/1 |
| 2015 | 1/3 |
| 2016 | 8/11 |
| 2017 | 3/6 |
| 2018 | 10/12 |
| 2019 | 8/11 |
| 2020 | 20/23 |
| 2021 | 14/16 |
| 2022 | 21/24 |
| 2023 | 18/20 |
| 2024 | 26/35 |
| 2025 | 36/40 |

## Discussion

In notices that say a number in the abstract changes, the program found the replaced number still showing in PubMed for most articles, typically years after the notice. This is a statement about the record, not about the findings: some changes were very small or were labels, and an old number does not by itself make a conclusion wrong. Counting every article that the second program did not confirm as not showing the old value still leaves a majority (67.6%), but that does not cover errors shared by both programs. If the human check confirms this, a reader or an automated tool that takes numbers from a PubMed abstract should follow the linked erratum before using them. Among the 167 articles with the old value in PubMed and a PubMed Central abstract, the PubMed Central copy showed only the new value in 80 (47.9%), so the two records of the same article often disagreed. It showed only the old value in 79 (47.3%), so neither record showed only the new value. One possible remedy is to send the corrected abstract to PubMed when the notice is deposited. We did not test it.

This study extends the finding that online articles are often left uncorrected [4] to the abstract record in PubMed, although the samples and measures differ and the proportions should not be compared.

### Limitations
The results have not been verified by a person. The program's precision was judged in the pilot only by the AI that wrote it (22 of 25 cases real result changes placed in the abstract), and its recall was not measured. Some changed numbers are identifiers rather than results (3 of those 25), and review of the second program's disagreements found at least one study date read as a result, and the AI reading of 50 articles found further labels. These stay in the counts. The programs compare numbers without their signs, so a change of sign alone is not detected. The size of a change was measured only arithmetically, and no one judged whether it mattered. One journal contributed about a quarter of the articles and showed the old value more often than the others. Only open-access records in PubMed Central were screened, and only notices stating both old and new wording could be read, which is a minority of the records screened. The findings do not extend to other corrections. Journals that write such notices may differ from others in either direction. Abstracts that were rewritten may drop out as not located. Each abstract was read on one date, so we do not know when or whether it was changed for other values. We did not examine publisher websites, and we did not check whether the journal that contributed most articles reflects a systematic cause, such as a publisher feed that never updates abstracts. The data do not show whether the publisher or the library failed to update a record, or whether anyone was misled. The interval treats these notices as a sample of correction practice and will not include the uncertainty of the human check.

### Conclusion
Provisionally, most abstracts in this selected set still showed the old number in PubMed. The claim depends on the pending human check.

## Declarations

**Data and code availability.** The protocol, code and frame are at github.com/mahmood726-cyber/synthesis-correction-abstract-protocol (tag v1.0). The second program, the scripts that recompute and check the numbers, the added scoring and its amendment, the record of deviations and the results (identifiers, numbers and counts; no abstract text) are not yet in that repository or otherwise released [OWNER TO CONFIRM: repository and DOI]. Source records are from PubMed and PubMed Central, National Library of Medicine; abstracts remain the property of their owners and were not saved. Records change over time, so a later run may differ.

**Ethics.** The study used published records and involved no human participants. [OWNER TO CONFIRM: ethics statement]

**Use of AI.** An AI assistant (Claude, Anthropic) drafted the protocol, wrote the programs, judged the pilot samples, ran the analysis, prepared the check sheet and drafted this manuscript. Separate AI agents wrote the second program and reviewed the paper. No AI is to answer the human check. No person has yet checked the code or the results. [OWNER TO CONFIRM: authors have reviewed and take responsibility]

**Funding.** [OWNER TO CONFIRM]

**Competing interests.** [OWNER TO CONFIRM.] If submitted to the journal of which the owner is editor: the owner is the journal's editor, has no role in editorial decisions on this manuscript, and an independent editor must handle it.

## References

1. Pitkin RM, Branagan MA, Burmeister LF. Accuracy of data in abstracts of published research articles. JAMA. 1999;281(12):1110-1111. doi:10.1001/jama.281.12.1110. PMID: 10188662.
2. Li G, Abbade LPF, Nwosu I, Jin Y, Leenus A, Maaz M, et al. A scoping review of comparisons between abstracts and full reports in primary biomedical research. BMC Med Res Methodol. 2017;17(1):181. doi:10.1186/s12874-017-0459-5. PMID: 29287585.
3. National Library of Medicine. Errata, retractions, and other linked citations in PubMed. https://www.nlm.nih.gov/bsd/policy/errata.html (accessed 17 December 2026).
4. Farrah K, Rabb D. Errata for trial publications are not uncommon, are frequently not trivial, and can be challenging to access: a retrospective review. J Med Libr Assoc. 2019;107(2):187-193. doi:10.5195/jmla.2019.629. PMID: 31019387.
5. Liu J, Kaliaperumal C. Errata and corrigenda in neurosurgical publications: an in-depth analysis and inference. World Neurosurg. 2022;160:e549-e565. doi:10.1016/j.wneu.2022.01.070. PMID: 35085807.
6. Hepkema WM, Bordignon F, Halffman W. The limited communication of corrections to users of scholarly platforms. Learn Publ. 2026;39(4):e2103. doi:10.1002/leap.2103. (DOI only; no PMID found.)
7. Das N, Das S. Fixing errors in the PubMed entry of the abstract of an article. Indian J Med Ethics. 2024;9(3):257-258. doi:10.20529/IJME.2024.037. PMID: 39183610.
8. Royle P, Waugh N. Should systematic reviews include searches for published errata? Health Info Libr J. 2004;21(1):14-20. doi:10.1111/j.1471-1842.2004.00459.x. PMID: 15023205.
9. Chatterton B, Ascher SB, Duan N, Kravitz RL. Does haste make waste? Prevalence and types of errors reported after publication of studies of COVID-19 therapeutics. Syst Rev. 2023;12(1):216. doi:10.1186/s13643-023-02381-4. PMID: 37968691.
10. von Elm E, Altman DG, Egger M, Pocock SJ, Gøtzsche PC, Vandenbroucke JP. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. Lancet. 2007;370(9596):1453-1457. doi:10.1016/S0140-6736(07)61602-X. PMID: 18064739.
11. Wilson EB. Probable inference, the law of succession, and statistical inference. J Am Stat Assoc. 1927;22(158):209-212. doi:10.1080/01621459.1927.10502953. (DOI only; no PMID found.)
