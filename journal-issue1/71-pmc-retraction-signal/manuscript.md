# Do the open-access XML files that PMC distributes for retracted articles say that the article is retracted? A census of 19,170 listed records (19,146 files analysed)

**Article type:** Original research (meta-research, descriptive audit).

**Authors:** [OWNER TO CONFIRM: names, affiliations, ORCID]

## Abstract

**Background.** Text-mining and retrieval programs read the article file, not the web page. If the file of a retracted article has no retraction signal, such a program cannot tell.

**Methods.** Census of the PubMed records tagged "Retracted Publication" in the PubMed filter for the PMC open-access subset on 17 December 2026 (Arm A, 19,170 records after removing 30 pilot records). The latest version of each JATS XML file was read from the PMC Cloud Service on 25 December 2026 and checked for seven fixed signals (related-article link, root article type, title wording, subject category, front-matter notice, body notice, processing instruction or custom metadata). The primary outcome was the proportion of analysed Arm A files with none of the seven signals; the decision limits (above 5% unsafe, below 1% largely safe) were fixed before any main-sample file was read. A second population (Arm B, not tagged retracted) used 474 Retraction Watch entries that PubMed does not tag as retracted and that have a PMCID.

**Results.** 19,146 Arm A files were analysed (24 were not retrievable). 35 had no signal (0.18%); counting the 24 unretrieved files as unmarked gave 0.31%. By the frozen rule the result is "largely safe". The related-article link was present in 18,919 files (98.8%) and was the only signal in 16,885 (88.2%). A program that keeps only title, abstract and body text would find no signal in 16,938 files (88.5%). None of the 35 unmarked files was published before 2015, and in all 35 the PMC metadata flag was also not set. In Arm B, 339 of 474 entries were analysed; 218 (64.3%) had no signal, but all 218 also lacked the PMC metadata flag, and all 77 entries with the flag had a signal.

**Conclusions.** At one date, the PMC open-access XML of PubMed-tagged retracted articles is almost always marked, but mostly only through a link element that text-only extraction discards. Agreement with the PubMed tag may be partly built in, and the Arm B result describes records that PMC itself does not treat as retracted. The planned check by a person has not been done.

**Keywords:** retraction; PubMed Central; JATS XML; text mining; research integrity; meta-research

## Background

Retracted articles stay in the literature. Studies that looked at whether retractions are visible have mostly looked at web pages, bibliographic databases or the contexts in which later papers cite retracted work [1,2,3]. A different route matters for automated reading: PMC distributes the full text of its open-access subset as XML, and text-mining pipelines and language-model retrieval systems consume those files directly. A file that does not itself say that the article is retracted would pass through such a pipeline as ordinary evidence.

PMC states that retracted articles are marked and linked (policy page: pmc.ncbi.nlm.nih.gov/about/guidelines/, which returned HTTP 200 on 25 December 2026; the page is not a numbered reference because it is not a published item). We asked how often that marking is present in the file, and in which part of the file it sits.

On 17 December 2026 we searched PubMed, Europe PMC, the web and OSF for work that measured retraction signals in PMC XML files across retracted articles and found none; on 25 December a field-tagged PubMed search (retracted, PMC, XML or full text) returned three records, of which the nearest [2,3] measure other resources or citing contexts. Embase, Scopus and Google Scholar were not searched, so absence of prior work is not established. A project-level report that one tool's parser ignores the retraction link in PMC XML exists as a software issue and gives no census (listed in the study plan).

## Methods

### Timing and what was fixed when

The plan and the code that produces the main results were frozen on 17 December 2026, with SHA-256 hashes, after a pilot of 30 held-out records and before any article file of the main sample was read. The pilot is described in the plan: all 30 had the related-article link, 4 had a title signal, 2 a subject signal, and one parser disagreement was fixed before freezing. The hashes are not externally time-stamped, so the date of freezing rests on file dates and our statement. After freezing and before the main run, a kill test on 25 December retrieved 80 random files with the frozen code; it showed that all 40 Arm A files were marked and that about 27% of Arm B files could not be retrieved (11 of 40), and it raised the possibility that many Arm B files are not flagged as retracted in PMC metadata. Those results were seen before the main run. The Arm B breakdown by the PMC metadata flag below is therefore a post hoc addition, as are the year table and the root-type sensitivity analysis (deviations log). Everything else follows the frozen plan.

### Populations

Arm A: PubMed records with publication type "Retracted Publication" in the PubMed filter "pubmed pmc open access" on 17 December 2026 (36,291 tagged in PubMed, 21,671 in PMC, 19,200 in the open-access subset), minus the 30 pilot records (the 30 PMIDs with the smallest SHA-256 of a fixed salt plus the PMID), leaving 19,170. The 30 pilot records are not in the denominator (their results are in the plan). This is a census of that list, which was fixed on 17 December and read eight days later (see Limitations). Records that are themselves retraction notices stay in and are counted separately in a sensitivity analysis.

Arm B: a second population, not tagged retracted in PubMed. Source: the Retraction Watch database as distributed by Crossref (file retraction_watch.csv in the public Crossref "retraction-watch-data" repository on GitLab), downloaded on 17 December 2026 [OWNER TO CONFIRM: licence and version of the Retraction Watch data file]. Entries with nature "Retraction" and a PubMed ID (31,066) that PubMed does not tag as retracted (1,764), of which 474 have a PMCID. Those whose record is in the open-access subset are analysed. Arm B does not depend on the PubMed tag, but it cannot check Arm A: it is a different population, and Arm A counts are not validated by it.

### Access

Files were read from the PMC Cloud Service bucket (anonymous HTTPS), latest version of each article, one of the services PMC permits for automated retrieval. Each file was read in memory and discarded; only identifiers, version, checksum, licence code and derived flags were kept. The frozen script reads files one at a time; to finish in hours rather than about 13 we ran the same per-file code in six parallel threads with the frozen pause between requests (a departure from the word "sequential" in the plan, DEVIATIONS.md). No HTTP 401 or 403 was received.

### Signals

Seven signals, defined in the study code: (1) a related-article or related-object element whose type or title contains "retract" or "withdr"; (2) a root article type containing those stems; (3) a retraction or withdrawal prefix or bracketed suffix in a title; (4) an article category saying retracted or withdrawn; (5) a sentence in the front matter stating that the article is retracted or withdrawn; (6) the same in the body; (7) a processing instruction or custom-meta element naming retraction. Reference lists, sub-articles and responses are never searched. The list is deliberately generous, which lowers the chance of calling a file unmarked. A second parser re-derives signals 1 to 3 independently, and each disagreement was read.

### Outcomes

Primary: the proportion of analysed Arm A files with none of signals 1 to 7. It is a census at one date, so no sampling interval is reported. Rule fixed in advance: above 5% "unsafe for automated reuse", below 1% "largely safe", otherwise "intermediate"; the limits are judgements, written down on 17 December before any file was read, and no accepted standard exists. Unretrieved files are reported by reason, and a sensitivity analysis counts all of them as unmarked.

Secondary (descriptive): counts per signal and files where the link is the only signal; the proportion with no signal in title, abstract or body text (what an extraction keeping only those parts would lose; added after the pilot); the same primary proportion in Arm B; agreement with the "is_retracted" field of the Cloud Service metadata and with a marker line in PMC's plain-text file; the primary proportion by publication year (PubMed esummary).

### Reporting

No reporting guideline is written for an audit of file contents. We followed the items of STROBE [4] that apply to a descriptive cross-sectional study (setting, data sources, variables, bias, study size, limitations); the other items do not apply.

## Results

### Flow

**Table 1.** Retrieval of the files.

| | Arm A | Arm B |
|---|---|---|
| Listed | 19,170 | 474 |
| Analysed | 19,146 | 339 |
| Not in the Cloud Service | 21 | 108 |
| In the Cloud Service but not open access | 3 | 27 |

All retrieved files parsed. Arm B is smaller than its nominal size because 135 of 474 entries (28.5%) are not in the open-access subset of the Cloud Service.

### Primary result

Of 19,146 analysed Arm A files, 35 had none of the seven signals: 0.18%. This is below the 1% limit, so the frozen rule gives "largely safe". Counting the 24 unretrieved files as unmarked gives 59 of 19,170, 0.31%, which is still below 1%. Removing the 15 files whose root article type is itself a retraction or withdrawal gave 35 of 19,131 (0.18%).

### Which signals

**Table 2.** Signals in the 19,146 analysed Arm A files (a file can have several).

| Signal | Files | Share |
|---|---|---|
| Related-article link | 18,919 | 98.8% |
| Title | 2,192 | 11.4% |
| Front-matter notice | 158 | 0.8% |
| Subject category | 123 | 0.6% |
| Body notice | 41 | 0.2% |
| Root article type | 15 | 0.1% |
| Processing instruction or custom meta | 8 | 0.0% |

The link was the only signal in 16,885 files (88.2%). If a program keeps only the title, abstract and body text, 16,938 files (88.5%) would show no signal in what it keeps. The PMC metadata field "is_retracted" was not true for 235 files (1.2%), including all 35 unmarked files. The other 200 of the 235 had at least one signal although the flag was not true (200 files, 1.0%). The plain-text file lacked a marker line for 155 files (0.8%). The second parser disagreed with the first for 3 files, which we read. One has the single-word title "Withdrawn" (the second parser requires punctuation) and also the link; one has the title "Retraction notice for:" and the root type of a retraction; one has a Spanish title "RETIRADO:" and an English translated title "WITHDRAWN:" in the title group, and this translated title is its only signal. The second parser reads only the article title, so under its reading that third file would be unmarked and the count of unmarked files would be 36 (0.19%) instead of 35; the result category does not change. The first two files stay marked under either parser.

### By year of publication

**Table 3.** Unmarked Arm A files by publication year (PubMed).

| Year | Analysed | Unmarked | Share |
|---|---|---|---|
| 2009 or earlier | 235 | 0 | 0.00% |
| 2010 to 2014 | 1,452 | 0 | 0.00% |
| 2015 to 2019 | 3,539 | 18 | 0.51% |
| 2020 to 2025 | 13,755 | 15 | 0.11% |
| 2026 | 165 | 2 | 1.21% |

The 35 unmarked files are of root type research article (23), letter (2), review article (2), case report (2), other (4), discussion (1) and expression of concern (1). In all 35 the PMC metadata flag was also not set.

### Arm B

Of 474 Retraction Watch entries without a PubMed retraction tag, 339 were analysed. 218 (64.3%) had none of the seven signals. This proportion is not an error rate of PMC: the PMC metadata flag "is_retracted" was true for 77 of the 339 and not true for 262. All 77 files with the flag had at least one signal (0 unmarked), whereas 218 of the 262 without the flag (83.2%) had none, and 44 of the 262 had a signal. The decision rule was not applied to Arm B. By part, 298 of 339 (87.9%) had no signal in title, abstract or body.

**Table 4.** Arm B files by PMC metadata flag.

| PMC "is_retracted" | Analysed | No signal | Share |
|---|---|---|---|
| True | 77 | 0 | 0.0% |
| Not true | 262 | 218 | 83.2% |

## Discussion

For the PubMed-tagged retracted articles in the PMC open-access subset, the XML file almost always contains some retraction signal (99.82% of 19,146 files). The signal is mostly a single related-article link, which a pipeline that extracts only title, abstract and body text will not see. Whether any particular program reads the link is not tested here; the 88.5% figure describes extraction by parts, not tested software.

The result was expected before the main run (pilot and kill test) and is reported under the title chosen then. Agreement in Arm A may be partly built in, because the PubMed tag and the PMC link probably come from the same NLM process. Arm B does not depend on the PubMed tag but turned out to measure something else: the files where we find no signal are those that PMC's own metadata also does not flag. Our data show that the file signals agree with PMC's flag (no file with the flag lacked a signal in either arm), not whether those 218 articles are in fact retracted; Retraction Watch could be wrong or ahead of PMC, or the article could be a different version. We did not check.

The 35 unmarked Arm A files are the cases of interest. All 35 are from 2015 or later, but they are not concentrated among the most recent years: 18 are from 2015 to 2019 (0.51%), 15 from 2020 to 2025 (0.11%) and 2 from 2026. A lag between PubMed tagging and PMC marking would predict the opposite, so the pattern is not explained, and the numbers are small. Of the 235 Arm A files for which the PMC flag was not true, 200 do carry a file signal, so in Arm A the signals are not simply a copy of the flag. The planned human check of a sample of unmarked and marked files (a list is prepared) has not been done.

### Limitations

One date and the latest file version only: nothing is said about copies downloaded before a retraction or about earlier versions. Only the PMC open-access subset is covered, not publisher sites or other aggregators. The retracted set depends on PubMed and Retraction Watch indexing, either of which may be incomplete; Retraction Watch entries without a PubMed ID are not in Arm B. The 1% and 5% limits are judgements. English wording rules were used, so a notice in another language is found only through elements. Expressions of concern and corrections were out of scope. A signal being present does not mean that a program reads it. Arm B lost 28.5% of entries to retrieval, and those lost may differ from those retained. The list was fixed on 17 December and the files were read on 25 December, so the status of a record may have changed in the eight days between. The signal rules are deliberately generous (for example, a body notice may match text about another article), so a file counted as having a signal has no verified precision; only the planned human check could test it, and it has not been done. Whether the 35 unmarked files are truly retracted was not checked by a person. The freezing date is not externally time-stamped.

## Conclusions

On 25 December 2026, 99.82% of the PMC open-access XML files of PubMed-tagged retracted articles carried at least one retraction signal, and 0.18% (35 files) carried none. The signal is usually a link element only. These findings describe PMC's files and not software behaviour.

## Declarations

**Competing interests.** The corresponding author is an editor of the journal to which this paper is submitted; handling by an independent editor is required: [OWNER TO CONFIRM: name of independent handling editor and exact wording].

**Funding.** [OWNER TO CONFIRM]

**Ethics.** The study used published article files and public registry records only; no human participants. [OWNER TO CONFIRM: ethics statement wording]

**Use of AI.** [OWNER TO CONFIRM: wording on AI assistance in code and drafting]

**Author contributions.** [OWNER TO CONFIRM]

**Data and code availability.** The sample list (identifiers), derived flags per file (flags.csv), code, plan and hashes are in the study folder. No article text is stored. [OWNER TO CONFIRM: public repository address and archive DOI]

## References

1. Bakker CJ, Reardon EE, Brown SJ, Theis-Mahon N, Schroter S, Bouter L, et al. Identification of retracted publications and completeness of retraction notices in public health. J Clin Epidemiol. 2024;173:111427. PMID: 38880438. doi:10.1016/j.jclinepi.2024.111427
2. Frampton G, Woods L, Scott DA. Inconsistent and incomplete retraction of published research: A cross-sectional study on Covid-19 retractions and recommendations to mitigate risks for research, policy and practice. PLoS One. 2021;16(10):e0258935. PMID: 34705841. doi:10.1371/journal.pone.0258935
3. Hsiao TK, Schneider J. Continued use of retracted papers: Temporal trends in citations and (lack of) awareness of retractions shown in citation contexts in biomedicine. Quant Sci Stud. 2022;2(4):1144-1169. PMID: 36186715. doi:10.1162/qss_a_00155
4. von Elm E, Altman DG, Egger M, Pocock SJ, Gøtzsche PC, Vandenbroucke JP. The Strengthening the Reporting of Observational Studies in Epidemiology (STROBE) statement: guidelines for reporting observational studies. PLoS Med. 2007;4(10):e296. PMID: 17941714. doi:10.1371/journal.pmed.0040296
