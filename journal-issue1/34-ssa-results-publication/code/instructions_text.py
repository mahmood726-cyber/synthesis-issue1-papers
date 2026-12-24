"""Wording of the instructions for the human linkage check, written for a reader with no research experience. No study results here."""
INTRO = """# Please read this first (about 15 minutes, counted in your 2 hours)
Thank you for helping. You do not need any research or medical experience. Everything you need is explained here.
# What is a clinical trial?
A clinical trial is a research study in which people are given something (for example a medicine, a vaccine, a device, a food supplement or advice) so that researchers can measure what happens to them. The thing being tested is called the INTERVENTION. The illness or health problem it is about is called the CONDITION. The people running the study are called INVESTIGATORS.
# What is a trial registry?
A registry is a public website where a trial is listed, usually before it starts: what is being tested, on whom, where, and what will be measured. The registry we use is ClinicalTrials.gov. Each trial there has its own TRIAL NUMBER, which starts with NCT followed by 8 digits. A trial's registry page lists its OUTCOME MEASURES: the things the researchers said they would measure (for example "number of children with fever after 7 days"). Primary outcomes are the main ones; secondary outcomes are the others. You will find them on the registry page under "Outcome Measures".
# What is a published article?
When a trial is finished, researchers usually describe what they found in an ARTICLE in a JOURNAL (a regular publication for researchers), after other experts have checked it (PEER REVIEW). A RESULTS article tells you what happened to the people in the trial.
# Why this matters
People volunteer for trials expecting that what is learned will be shared. If results never appear, doctors and patients cannot use them, money is wasted, and other researchers may repeat the same study. This study asks whether results of trials run at least partly in sub-Saharan Africa (the part of Africa south of the Sahara desert) became public. To find the articles, we used a computer rule. Computer rules make mistakes. You are checking a random sample by hand, so we know how much to trust it. Every honest answer is useful, including "not found" and "unsure".
# Words you will meet
PubMed = a free website that lists medical articles. PMID = the article's number in PubMed. DOI = another permanent code for an article; it starts with "10." (for example 10.1234/abcd).
Google Scholar = a Google search for research articles only.
Abstract = the short summary at the top of an article. Full text = the whole article.
Conference abstract = a short summary of a talk or poster at a meeting. It is NOT an article.
Preprint = an article put online before peer review (for example on medRxiv or bioRxiv). It does NOT count.
Protocol or design paper = describes the PLAN of a trial. It has no results.
Baseline paper = describes what the participants were like at the START. It has no results of the intervention.
Review or meta-analysis = an article that summarises many studies.
Pooled or combined analysis = several trials mixed together.
Editorial or comment = someone's opinion about a study.
Publication date = when the article first appeared, online or in print, whichever came first.
# The one rule: what counts as a results article
All three must be true: (a) it is a journal article (not a conference abstract, preprint or registry page); (b) it is about THIS trial: same intervention, same kind of participants, same country or countries, and dates and number of people that fit (the trial number printed in the article is the strongest proof); (c) it gives results for at least one of the trial's outcome measures.
Do NOT count: protocol or design papers, baseline-only papers, reviews, meta-analyses, editorials, comments, or pooled analyses that give no separate result for this trial.
# Rules for you
1. Work alone. Do NOT use any AI tool (no ChatGPT, Claude, Gemini, Copilot, Consensus, Elicit, "AI summary" or "AI answer" boxes) to find, read, summarise, translate or judge anything. If a search page shows an AI answer, ignore it.
2. NEVER GUESS. If you cannot decide, the answer "unsure" is completely fine. It is not a failure.
3. Do not ask the study team what answer is expected.
4. Type only in the yellow columns. Do not sort, add, delete or move rows. Save often. Keep the file name and save as an Excel workbook (.xlsx).
5. Take breaks whenever you like. The minutes column is optional.
6. Plan about 2 hours in all, including this reading. The time limits for each row stop it taking longer: when the time is up, give the honest answer you have and move on.
The tabs at the bottom of the window are the different sheets of this file."""

EXAMPLE_A = """# Worked example for sheets A_trials and A_articles (MADE UP: the trial, the articles and the numbers do not exist)
A_trials row: trial number NCT-EXAMPLE-1; intervention "Vitamin X syrup"; condition "Cough in children"; countries on the registry page: Ghana; articles listed: 2.
On the registry page the outcome measure is "Days until the cough stops".
In A_articles the two rows with the same trial row are: (1) "Vitamin X syrup for cough in Ghanaian children: design of a randomised trial"; (2) "Effect of vitamin X syrup on cough duration in children in Ghana".
You open (1). It only describes the plan. It does not count. You open (2). Its abstract says the cough stopped after 5 days with the syrup and 6 days without, in Ghana, and prints the trial number. It counts.
What you type: ANSWER = yes; PMID = the PMID of article (2); notes can stay empty.
If only article (1) had been listed: ANSWER = no; notes = "plan only".
If article (2) had described Ghanaian children and vitamin X but you could not tell whether it was this trial or another one: ANSWER = unsure; notes = "cannot tell if same trial"."""

A_TEXT = """# Sheets A_trials and A_articles: 40 trials, about 50 minutes (aim for 1 minute a trial, never more than 2)
The question for each trial: is AT LEAST ONE of the listed articles a results article for this trial?
Step 1. In sheet A_trials, take one row. Click the blue trial number to open its registry page. Look at the intervention, who took part, the countries and the "Outcome Measures".
Step 2. Go to sheet A_articles. The rows with the same "trial row" number are that trial's articles (one or several). Click the blue PMID to open the article's PubMed page. Read the title and the abstract. Only if you still cannot tell, open the full text (links at the top right of the PubMed page).
Step 3. Stop as soon as one article clearly counts.
Step 4. In sheet A_trials, choose ANSWER from the list:
   yes = at least one listed article counts. Put its PMID in the next column.
   no = you looked at the listed articles and none counts. Say why in notes, in a few words.
   unsure = one might count but you cannot decide in the time. Say why in notes.
Judge only the listed articles, even if you happen to see another one.
Columns in A_trials: trial row (a number for matching); trial number; title; conditions; interventions; articles listed (how many); then yellow: ANSWER; PMID of the article that convinced you; minutes; notes.
Columns in A_articles: trial row; PMID; article title; journal; date (when it was published)."""

EXAMPLE_B = """# Worked example for sheet B_search (MADE UP: the trial, the article and the numbers do not exist)
Row: trial number NCT-EXAMPLE-2; intervention "Bed net Y"; condition "Malaria"; countries "Uganda"; investigators "Dr A. Sample"; window from 2015-03-01; window to 2018-03-01.
You search PubMed and Google Scholar for NCT-EXAMPLE-2: nothing. You click "PubMed search": several malaria articles. You add the word Sample: one article, "Bed net Y and malaria in Ugandan households", first published online in 2016-07-12. Same net, same country, it gives the number of malaria cases (an outcome measure of the trial).
What you type: ANSWER = found; PMID or DOI = the article's PMID; publication date = 2016-07-12.
If that article had been published in 2019 (after "window to"): ANSWER = not found; notes = "article 2019, outside dates" plus its PMID.
If you only found a Ugandan bed net article that does not say which net or which trial: ANSWER = unsure; give its PMID and notes = "may be another trial".
If 3 minutes pass and you have no likely article at all: ANSWER = not found. That is a normal answer."""

B_TEXT = """# Sheet B_search: ROWS (at most 3 minutes a row)
The question for each trial: can YOU find a results article that was published within the two dates shown?
Step 1. Click the blue trial number to open its registry page. Note the intervention, who took part, the countries, the investigators' names and the "Outcome Measures".
Step 2. Search for the trial number (NCT and 8 digits) in PubMed (https://pubmed.ncbi.nlm.nih.gov) and in Google Scholar (https://scholar.google.com).
Step 3. Click "PubMed search". It is only a starting point and may show too many or the wrong papers: then add or remove words, or try the intervention plus the country, or an investigator's family name plus the intervention.
Step 4. Click "Google Scholar search" (it searches the trial's title). If Google Scholar asks you to show you are human, do so, or type the search yourself.
Step 5. Check the date. The article's first publication date (on its PubMed or journal page; online or print, whichever is earlier) must be from "window from" to "window to", both days included. If only a month is shown, use the last day of that month. Dates are written year-month-day.
Step 6. When you have found one, or after 3 minutes, choose ANSWER from the list:
   found = you found a results article inside the dates. Fill PMID or DOI and publication date, copied from the article page (never from memory).
   unsure = you have one particular article that might count but you cannot confirm it. Give its PMID or DOI and say why in notes.
   not found = you have no such article (also when time runs out with no likely article, or the article is outside the dates: then put it in notes).
"not found" is a normal and useful answer. Do not stretch to find something, and never guess.
Columns: row; trial number; title; conditions; interventions; countries; investigators; window from; window to; PubMed search; Google Scholar search; then yellow: ANSWER; PMID or DOI; publication date; minutes; notes."""

END = """# When you have finished
Check that every yellow ANSWER cell has an answer, save the file, and send it back to the person who sent it to you. Do not send it anywhere else. Thank you."""
