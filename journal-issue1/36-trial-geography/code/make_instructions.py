"""Write the standalone instruction files, one per human-check part (.md and .docx). No samples, no results."""
import pathlib, re
from docx import Document
from docx.shared import Pt, Inches

OUT = pathlib.Path(__file__).resolve().parent.parent / "human_checks"

CLIN_COMMON = """## Who should do this
A clinician (a doctor). Each answer is a clinical judgement. Please do not pass it to anyone else.

## Why
A computer rule chose which trials in a registry count as "cardiovascular". We need a clinician to say how good its choices are. Please give your own judgement.

## Please do not
- Do not open any other file in the study folder. In particular, never open the file whose name starts with KEY.
- Do not look the trials up on ClinicalTrials.gov or anywhere else. Judge from the sheet only. Countries are deliberately left off; if a title or summary mentions one, ignore it.
- Do not ask an AI tool to answer, to summarise a trial or to explain a row.
- Do not change the item numbers or the order of rows, and do not add or delete rows or columns.
- Do not discuss your answers with anyone until you have sent the file back.

## The rule you judge against
ICD-10 is the World Health Organization's list of disease codes. Codes I00 to I99 form the chapter "Diseases of the circulatory system":

| Codes | Contents |
|---|---|
| I00-I09 | Rheumatic fever and rheumatic heart disease |
| I10-I15 | Hypertension |
| I20-I25 | Ischaemic heart disease |
| I26-I28 | Pulmonary embolism, pulmonary hypertension |
| I30-I52 | Other heart disease, including arrhythmia and heart failure |
| I60-I69 | Cerebrovascular disease |
| I70-I79 | Arteries and capillaries, including atherosclerosis, aneurysm, peripheral arterial disease |
| I80-I89 | Veins and lymphatics, including venous thrombosis and varicose veins |
| I95-I99 | Other circulatory disorders, including hypotension |

- Preventing or treating one of these diseases as a stated aim of the trial counts (for example fewer heart attacks or strokes).
- It does not count if the only heart-related content is a risk factor (cholesterol, blood sugar, weight) or a safety measurement (for example heart rhythm testing in healthy volunteers, or a lung or diabetes drug trial that counts heart attacks only to show the drug does no harm).
- If you cannot tell from the sheet, or these rules do not cover the case, choose UNSURE and write why in the Note column.
"""

STEPS = """## How to do it
1. Open the file in Excel. If Excel shows "Protected View", click "Enable Editing".
2. Read one row: Title, Conditions, Interventions, Summary. If a summary is cut off, click the cell and read it in the bar at the top (drag that bar down to make it taller).
3. Choose YES, NO or UNSURE from the drop-down list in the yellow column. These are the only three answers accepted.
4. Write a few words in the Note column if you choose UNSURE or something is odd.
5. Save often (Ctrl+S). You can stop and come back. Every row needs an answer.

## When you finish
Save the file under the same name and send it back to the study owner with your initials, the date, how long it took, and a line saying whether you had seen any other file from this study before.
"""


def clin(part, file, n, minutes, question, extra):
    return (f"# Part {part}: {n} trials to judge (clinician)\n\nFile to fill in: **{file}**. About {minutes}, including reading this page.\n\n"
            + CLIN_COMMON + f"\n## Your question\nIn the yellow column answer: **{question}**\n\n{extra}\n\n" + STEPS)


P1 = clin(1, "1_precision_sheet.xlsx", 100, "1 hour 30 minutes", "Is the trial about preventing or treating a disease in ICD-10 I00-I99?",
          "- YES: it is.\n- NO: it is not.\n- UNSURE: you cannot tell.\n\n"
          "Made-up example (not in your file): \"A tablet to lower blood pressure in adults with hypertension\" is YES. \"A diabetes tablet; heart attacks are counted only as a safety check\" is NO.")
P2 = clin(2, "2_missed_trials_sheet.xlsx", 60, "1 hour 10 minutes", "Should this trial have been included?",
          "The computer rule left these trials out.\n\n- YES: the trial is about preventing or treating a disease in ICD-10 I00-I99 and is not only about a topic left out on purpose (below).\n"
          "- NO: it is not.\n- UNSURE: you cannot tell.\n\n"
          "**Left out of the study on purpose** (answer NO if this is all the trial is about): congenital heart defects; portal, intracranial or eye (ocular) hypertension; "
          "hypertension caused by pregnancy; vascular headaches including migraine; vascular dementia; retinal vein or artery occlusion; lipid disorders, diabetes or obesity alone.")

WORDS = """## Words you will meet
| Word | Plain meaning |
|---|---|
| Clinical trial | A study that gives people a treatment (or a comparison, such as a dummy pill) to see what happens. |
| Randomised | Chance decides who gets which treatment. |
| Cardiovascular | To do with the heart and blood vessels: for example heart attack, heart failure, stroke, high blood pressure (hypertension), blood clots. |
| Sponsor | The organisation that runs and is responsible for a trial. |
| Industry-led / industry-funded / industry-sponsored | A company (usually a drug or device maker) runs it or pays for it, not a university or government. |
| Trial site / enrolment | A hospital or clinic where the trial runs / signing people up to join. |
| Low-, middle- and high-income countries (LMIC = low- and middle-income countries) | The World Bank's grouping of countries by average income. |
| Geographic distribution | Where in the world something is. |
| Trend / over time / temporal | A comparison between two or more time periods, for example 2000-2005 against 2010-2015. |
| Cross-sectional | A look at one period only, as a single picture. |
| DALY | A way of counting years of healthy life lost to illness or early death. "Burden of disease" is often measured with it. |
| Registry, ClinicalTrials.gov | A public list where trials are recorded. |
| Abstract / full text | The short summary at the top of a paper / the whole paper. |
| Methods / results | The parts of a paper saying what was done / what was found. |
| DOI, PMID | ID numbers for a paper. Pasting a DOI after https://doi.org/ opens it. |
| Citation / "Cited by" | A mention of one paper inside another / a link under a Google Scholar result listing later papers that mention it. |
| Google Scholar | A free search engine for research papers: scholar.google.com |
| Preprint | A paper posted online before other experts have checked it. It counts too. |
"""

QUESTION = """## What we want to know
Has anyone already reported **how the spread of company-run heart and blood-vessel trials across poorer and richer countries changed over time**?

For every paper that looks close, answer four small questions. YES, NO and UNSURE are all good answers. UNSURE is never wrong.

| | Question | Answer YES when |
|---|---|---|
| A | Company money? | It looks at industry-led or industry-funded trials, on their own or reported as a separate group. |
| B | Heart or blood-vessel trials? | It looks at cardiovascular trials, on their own or as a separate group. If only ONE disease (for example only heart failure), answer YES and write "one disease only" in Note. |
| C | Which countries? | It says which countries, regions or income groups the trials, sites or participants were in. |
| D | Change over time? | It compares that (the answer to C) between two or more time periods. |

- **A, B, C and D all YES or UNSURE:** send the study owner a message with the link the same day. Then carry on.
- **Three of the four YES or UNSURE:** write it in the log. Nothing else to do.
- **Two or fewer:** you do not need to log it.

You do not decide whether the study stops. The study owner reads what you flag and decides.

## A made-up example
These three papers are invented. Do not search for them.

| Invented paper | What it says | A | B | C | D | What to do |
|---|---|---|---|---|---|---|
| Green 2001 | "We counted the countries taking part in company-funded stroke trials in the year 2000." | YES | YES (note: one disease only) | YES | NO | Log it (three of four) |
| Brown 2002 | "We compared the patients' ages in heart trials run in 1980 and 2000." | UNSURE (does not say who paid) | YES | NO | NO (it compares ages, not countries) | No need to log |
| White 2003 | "Sites of sponsored heart trials by world region, earlier years against later years." | UNSURE ("sponsored" by whom?) | YES | YES | YES | Log it and message the owner |

## Rules
- Do the reading and deciding yourself. Do not use any AI tool, including AI summaries or "AI answers" offered by a search page or website.
- Do not pay for any paper. If you cannot open it free, write "cannot open" in the log.
- Do not guess. Only write what you saw.
- Do not open any other file in the study folder.
- Stop after 2 hours even if you have not finished, and write how far you got. That is useful too.
"""


def helper(part, file, title, job, steps):
    return (f"# Part {part}: {title} (no experience needed)\n\nFile to fill in: **{file}**. About 2 hours, including about 25 minutes reading this page.\n\n{job}\n\n"
            + WORDS + "\n" + QUESTION + "\n## Steps\n" + steps +
            "\n## When you finish\nFill in the tab called **Finish**, save the file under the same name and send it to the study owner.\n")


P3 = helper(3, "3_search_log_google_scholar.xlsx", "search Google Scholar",
            "Your job is to run five searches and note any paper that may already answer our question.",
            """1. Open the file. It has tabs at the bottom: **Searches**, **Papers**, **Finish**.
2. Go to scholar.google.com. Use the ordinary search box. Do not set any date limit.
3. In the **Searches** tab, copy the words of search 1 exactly (including any quotation marks) into the search box.
4. Write the date and the number of results shown (near the top, for example "About 1,230 results").
5. Read the title and the two lines of text under each of the first 30 results (3 pages). This takes about 8 minutes per search.
6. If one might answer our question, open it, read the abstract, and if that is not enough look in the methods and results. Answer A to D.
7. Log it in the **Papers** tab, one row per paper: where you found it (search number), first author and year, title, link, A to D, how much you read, and copy one sentence that shows why.
8. Write "30" (or how many you looked at) in the Searches tab. Do the same for searches 2 to 5.
9. If you find nothing to log, that is a real result. Leave the Papers tab empty.
""")

P4 = helper(4, "4_known_papers_log.xlsx", "check five known papers and the papers that cite them",
            "We already know of five related papers, but only their short summaries have been read. Your job is to read more of them, then look through later papers that mention them.",
            """1. Open the file. The tabs are **Known papers**, **Cited by searches**, **Papers from Cited by** and **Finish**.
2. **First half (about 50 minutes, 10 per paper).** For each of the five rows in **Known papers**, open https://doi.org/ followed by the DOI. Find the free full text if there is one (also try the DOI in Google Scholar and look for a [PDF] link on the right).
3. Read the abstract, then the methods, then the headings, tables and figures. Look for years being compared. You do not need to understand the statistics.
4. Fill in the title and A to D, and write "full text", "abstract only" or "cannot open". Copy the sentence or table title that decided D. Fill in all five rows, even if the answer is NO. If you could not open the full text, tell the owner, who may be able to send it.
5. **Second half (about 40 minutes).** In Google Scholar, paste one DOI into the search box. Under the result, click **Cited by**.
6. On the new page tick the box **Search within citing articles**, type **cardiovascular trend** and press enter.
7. Read the title and two lines of the first 20 results. Open any that may answer our question, answer A to D, and log those with three or four YES or UNSURE in **Papers from Cited by**.
8. Fill in the matching row of **Cited by searches**. Repeat for the other four DOIs.
9. If you cannot find "Cited by" or the tick box, write that in the Finish tab.
""")

P5 = """# Part 5: search Embase (needs institutional access)

File to fill in: **5_embase_log.xlsx**. About 45 minutes to 1 hour. No clinical training needed, but you need access to Embase through a university, hospital or library. If you do not have it, tell the study owner; do not use another database instead without the owner agreeing.

## The question
Has anyone already reported how the spread of company-run heart and blood-vessel trials across low-, middle- and high-income countries changed over time?

## The search (Embase.com)
```
('clinical trial (topic)'/exp OR 'randomized controlled trial (topic)'/exp OR (trial* NEAR/3 (site* OR enrol* OR recruit* OR location* OR distribution OR globali*)):ti,ab)
AND ('cardiovascular disease'/exp OR cardiovascular:ti,ab OR 'heart failure':ti,ab OR stroke:ti,ab OR hypertension:ti,ab)
AND ('low income country'/exp OR 'middle income country'/exp OR 'developing country'/exp OR 'low and middle income':ti,ab OR 'country income':ti,ab OR geograph*:ti,ab OR globali*:ti,ab)
AND (industry:ti,ab OR 'pharmaceutical industry'/exp OR sponsor*:ti,ab)
AND (trend*:ti,ab OR 'over time':ti,ab OR temporal:ti,ab OR chang*:ti,ab)
```
If you only have Ovid Embase, type the same five concept groups as five lines (use .ti,ab. and exp) and combine them with AND.

These strings have not been test-run. If one gives an error or thousands of hits, adjust it and write down every change and the number of hits.

## What to do
1. Run the search. In the **Searches** tab write the exact words run, the date and the number of results.
2. Read the titles, then abstracts of any possible ones.
3. For each paper answer: A industry-led or industry-funded trials (alone or separately)? B cardiovascular trials (note "one disease only" if so)? C country, region or income-group placement or participation? D compared between time periods?
4. Log papers with three or four YES or UNSURE in the **Papers** tab. If all four are YES or UNSURE, message the study owner with the link the same day. The owner decides whether the study stops.
5. Fill in the **Finish** tab, save, and send the file back. Do not use any AI tool to search or to judge. Do not open any other file in the study folder.
"""


def docx(text, path):
    d = Document()
    d.styles["Normal"].font.size = Pt(11)
    for s in d.sections:
        s.left_margin = s.right_margin = Inches(0.8)

    def runs(p, t):
        for i, piece in enumerate(t.split("**")):
            p.add_run(piece).bold = i % 2 == 1

    lines, i = text.split("\n"), 0
    while i < len(lines):
        line = lines[i]
        if line.startswith("```"):
            i += 1
            while not lines[i].startswith("```"):
                d.add_paragraph().add_run(lines[i]).font.name = "Consolas"
                i += 1
        elif line.startswith("|"):
            rows = []
            while i < len(lines) and lines[i].startswith("|"):
                if not re.fullmatch(r"[|\-: ]+", lines[i]):
                    rows.append([c.strip() for c in lines[i].strip("|").split("|")])
                i += 1
            t = d.add_table(rows=len(rows), cols=len(rows[0]))
            t.style = "Table Grid"
            for r, row in enumerate(rows):
                for c, v in enumerate(row):
                    runs(t.cell(r, c).paragraphs[0], v)
            continue
        elif line.startswith("## "):
            d.add_heading(line[3:], 2)
        elif line.startswith("# "):
            d.add_heading(line[2:], 1)
        elif line.startswith("- "):
            runs(d.add_paragraph(style="List Bullet"), line[2:])
        elif line.strip():
            runs(d.add_paragraph(), line)  # numbered steps keep their typed numbers
        i += 1
    d.save(path)


for name, text in (("PART1_instructions_clinician", P1), ("PART2_instructions_clinician", P2), ("PART3_instructions_beginner", P3),
                   ("PART4_instructions_beginner", P4), ("PART5_instructions_embase", P5)):
    (OUT / f"{name}.md").write_text(text, encoding="utf-8")
    docx(text, OUT / f"{name}.docx")
    print(name, len(text.split()), "words")
