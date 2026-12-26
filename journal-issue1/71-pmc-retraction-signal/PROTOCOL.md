# Study 71 protocol: do PMC open-access XML files of retracted articles carry a retraction signal?

Status: frozen 2026-12-17 (hashes in PROTOCOL.sha256), before any article file in the main sample was read. Not yet externally timestamped.

## Question
A program that reads full text (text mining, AI retrieval) sees only the file. Does the XML that PMC distributes for a retracted article say that it is retracted, and where?

## Prior work (searched 2026-12-17)
Searched: PubMed, Europe PMC, web search, OSF registration and project titles containing "retract". No study that measured retraction signals in PMC XML files across retracted articles was found. This is not proof that none exists; Embase, Scopus and Google Scholar were not searched.
Nearest items:
- PMC policy: retracted articles are marked and linked (https://pmc.ncbi.nlm.nih.gov/about/guidelines/).
- A software issue reports that one tool's parser ignores the retraction link in PMC XML (https://github.com/cyanheads/pubmed-mcp-server/issues/337). It gives no census.
- OSF 2fvgq (registered 2026-10-25) audits correction and retraction status in Crossref, OpenAlex and Europe PMC records, not PMC files.
- OSF grnv8 (2026-09-22): propagation from Retraction Watch to Crossref and OpenAlex. OSF 2zcy7 (2026-11-16): tests automated detection of retracted sources in a constructed retrieval corpus.
- PMID 38880438 (DOI 10.1016/j.jclinepi.2024.111427): retraction flags missing across resources.

## Population
- Arm A (primary): PubMed records with publication type "Retracted Publication" in the PubMed filter "pubmed pmc open access" on 2026-12-17, minus 30 pilot records. Census: 19,170 (from 19,200).
- Arm B (independent check): Retraction Watch entries with nature "Retraction" and a PubMed ID that PubMed does not tag as retracted (1,764), of which 474 have a PMCID. Those whose PMC record is in the open-access subset are analysed.
- The list is fixed in data/sample.csv. Every PubMed-tagged record stays in, including any that is itself a retraction notice; these are counted separately (root article-type) in a sensitivity analysis.
- Pilot records: the 30 PMIDs with the smallest SHA-256 of "study71-pilot:"+PMID. Excluded from both arms.

## Access
PMC Cloud Service (bucket pmc-oa-opendata, anonymous HTTPS), one of the services PMC permits for automated retrieval. Latest version of each article; sequential requests; default client; stop on HTTP 401 or 403. Each file is read in memory and discarded. Only identifiers, version, MD5, licence code and derived flags are kept. No names or e-mail addresses are stored.

## Signals (fixed list; code/signals.py is authoritative)
Based on JATS elements and PMC tagging practice (related-article types; article-type; titles), extended by wording a reader would recognise. Reference lists, sub-articles and responses are never searched.
1. link: related-article or related-object whose type or title contains "retract" or "withdr".
2. article_type: root article-type contains "retract" or "withdr".
3. title: a retraction or withdrawal prefix or bracketed suffix in a title.
4. subject: article category saying retracted or withdrawn.
5. front_notice: a sentence in front matter stating that this article is retracted or withdrawn.
6. body_notice: the same in the body.
7. pi_or_meta: a processing instruction or custom-meta naming retraction.

The list is deliberately generous, which lowers the chance of calling a file unmarked.

## Primary estimand and decision rule
Proportion of analysed Arm A files with none of signals 1-7. It is a census at one date, so the proportion is reported without a sampling interval.
- Above 5%: "unsafe for automated reuse" (more than 1 in 20 retracted files would pass as ordinary).
- Below 1%: "largely safe" (fewer than about 190 files of 19,170).
- Otherwise: intermediate.
The 5% and 1% limits are judgements. They were written in the study shortlist on 2026-12-17 before any article file was retrieved. No accepted standard exists.
Unretrieved files are reported by reason; a sensitivity analysis counts them all as unmarked.

## Secondary (descriptive)
1. Count of files with each signal, and files where the link is the only signal.
2. Proportion with no signal in title, abstract or body text, that is, what an extraction that keeps only those parts would lose. This was added after the pilot, which suggested it is high; it is not a test of a new hypothesis.
3. The same primary proportion in Arm B. PMC's link and PubMed's tag may come from the same NLM processing, so agreement in Arm A could be partly built in; Arm B does not depend on the PubMed tag.
4. Agreement with the is_retracted field of the Cloud Service metadata, and presence of a marker line in PMC's plain-text file.
5. Primary proportion by year of publication (added at analysis from PubMed metadata).

## Checks
- code/signals2.py re-derives the link, title and article-type signals with a different parser; disagreements are reported and each is read.
- Human check (owner, about 20 minutes): results/human_check.csv lists up to 20 unmarked and 10 marked files (random seed 71). Open the web page, record whether it shows the retraction, and whether the file says so.

## What was seen before freezing
- PubMed counts: 36,291 retracted; 21,671 in PMC; 19,200 in the open-access subset. PMC's own is_retracted search filter: 21,366 records (all PMC, not the files).
- Pilot, 30 held-out records: 30 had the link signal; 4 a title signal; 2 a subject signal; 1 article-type "retraction" (that record is itself a notice); 0 a body or front-matter sentence; 30 had is_retracted true and a marker in the plain-text file. One disagreement between the two parsers (bracketed title suffix) was fixed before freezing.
- So a "largely safe" primary result is expected. It will be reported under the same title whatever it is.

## Limits
- One date and the current file version only. Says nothing about copies downloaded before retraction.
- PMC open-access subset only; not publisher sites, other aggregators, or author manuscripts outside it.
- A signal being present does not mean any particular program reads it. Secondary 2 describes extraction by parts, not tested software.
- The retracted set depends on PubMed and Retraction Watch indexing, and either may be incomplete or wrong.
- Retraction Watch entries without a PubMed ID are not in Arm B.
- English wording rules; a notice in another language is found only through elements.
- Expressions of concern and corrections are out of scope.

## Deviations
Any change after freezing goes in DEVIATIONS.md.
