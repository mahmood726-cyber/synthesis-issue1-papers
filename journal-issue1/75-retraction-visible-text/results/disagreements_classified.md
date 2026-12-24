# Classification of the 27 parser disagreements (protocol check 1)

Source: `results/disagreements.txt` (printed by `docs_code/read_disagreements.py`; 27 of 19,109 analysed files, 0.14%).
Each file was classified from the matched sentences printed there, plus one read-only re-fetch of each file to see which XML element held the sentence (element paths below come from that re-fetch; nothing was stored from the files except what is written here). Frozen code and `results/results.json` were not changed.

## Summary

| Class | Files | Primary (`signals75.py`) | Second (`signals75b.py`) | Which was right | Effect if flipped |
|---|---|---|---|---|---|
| 1. Retraction sentence in a back-matter footnote ("Change history") | 26 | not visible | visible | Second found a real statement in the article's own text; primary followed the written rule, which names front-matter notes and body only | U falls from 88.49% to 88.36% (k 16,910 to 16,884 of 19,109); see below |
| 2. English "WITHDRAWN:" prefix in a translated title | 1 | visible | not visible | Primary | U rises by one file (k 16,910 to 16,911) if the primary were set to the second's value |
| Total | 27 | | | | |

## Class 1 (26 files): sentence in `back/fn-group/fn/p`

What the files show. All 26 are original articles (article-type research-article, brief-report or review-article) whose back matter holds a footnote group with a change-history entry. Three wordings occur: "This article has been retracted. Please see the Retraction Notice for more detail: [DOI]" (20 files); "This paper has been retracted at the request of the authors." (5 files: PMC5603768, PMC5603724, PMC5603726, PMC5567161, PMC4354271); and "This article has been retracted. You may access the details of retraction via DOI: [DOI]" (1 file, PMC8133888).

The printout line `[article-title] primary: S=True T=True` that appears first for each file is the title of the linked retraction notice, held in `front/article-meta/related-article/article-title`. That is metadata about the notice, not the article's own title, and the primary parser correctly does not count it (this was the coding error found in the pilot and fixed before freezing). It is not what the second parser matched either: the second parser matched only the `back/fn-group/fn/p` sentence. So the disagreement is solely about the back-matter footnote.

Which parser was right. The statement is genuine and is in the article's own text (not a reference list, sub-article or response), so the second parser's value reflects what a reader of the full file would see. The primary parser did not search it because `signals71.py` looks at title, abstract, front-matter notes/footnotes/author notes/boxed text and body, and the footnote sits in `back`. This is the rule as written in the protocol ("front-matter notes ... or body"), so the primary applied the frozen rule correctly; the rule did not cover a place where publishers put the statement.

Rule-versus-intent finding. The protocol question is framed around "the title, abstract and body" that a pipeline receives, and the definition adds front-matter notes. A back-matter footnote is outside both lists, so for a pipeline that takes exactly title, abstract and body the primary value is right; for a tool that reads all running text of the file, the second is right. The protocol did not decide this and the frozen code applies the narrower reading. It is recorded as D1 in `DEVIATIONS.md` as a scope gap in the definition, not as a code error, and not corrected.

Who they are. All 26 are non-Hindawi: 21 matched to Retraction Watch (6 error-only reason, 8 integrity-type, 7 other; 17 retracted before 2023-12-18, 4 on or after) and 5 unmatched to Retraction Watch. By Retraction Watch publisher label they are Springer Nature family (Nature Publishing Group, Springer, BMC and Springer - Nature Publishing Group) except one (AVES Yayincilik Ltd). No claim is made about why.

Effect on results if all 26 were counted as visible (`results/flip_effects.json`, `docs_code/flip_effects.py`; the figures for C1 to C3 below are the union scenario, which differs from "second parser on all 27" by one file):
- U 88.36% (95% CI 87.89 to 88.80), k 16,884 of 19,109 (this is the "union" row of the table below).
- C1 risk difference +15.2 pp (98.33% interval +14.3 to +16.1): same verdict, beyond margin.
- C2 -10.6 pp (-12.3 to -8.8): same verdict, inconclusive.
- C3 +6.4 pp (+3.2 to +10.1): the verdict changes from equivalent within margin to inconclusive, because the upper limit (10.08) crosses the 10-point margin. This is the only verdict that depends on the choice, and it is reported as a sensitivity result in the paper.

## Class 2 (1 file): PMC7931683, Spanish-language withdrawn article

The article-title reads "RETIRADO: Enfermedad de Niemann-Pick tipo C de inicio neonatal asociada a COVID-19"; the translated title (`trans-title`) reads "WITHDRAWN: Neonatal-onset Niemann-Pick type C disease with COVID-19 infection". The primary parser tests every element whose name ends in "title" in the title group, so it matched the English prefix in the `trans-title`. The second parser reads only `article-title`, where the Spanish word "RETIRADO" is not in its English pattern, so it found nothing. Nobody searched the body (no sentence matched in either walk; the printout shows "no sentence matched ... check element placement" because the walk helper only prints p/title/article-title elements, not `trans-title`).

Which was right. The primary: the file does carry a withdrawal prefix in a title element of the title group, in English. Its match is partly by luck (Spanish wording alone would have been missed by both parsers; the rules are English-only, a limitation already stated in the protocol).

Effect if flipped to the second parser's value: k rises by one (16,911), U changes by 0.005 pp. No contrast changes (the file is unmatched to Retraction Watch).

## Combined scenarios (`results/flip_effects.json`)

| Scenario | k of 19,109 | U | C1 | C2 | C3 |
|---|---|---|---|---|---|
| As run (primary) | 16,910 | 88.49% | beyond margin | inconclusive | equivalent |
| Second parser's value on all 27 | 16,885 | 88.36% | beyond margin | inconclusive | inconclusive |
| Union (visible if either says so) | 16,884 | 88.36% | beyond margin | inconclusive | inconclusive |

Conclusion. The headline level of U moves by at most 0.13 pp across the resolutions; C1 and C2 are unaffected; C3 is the only verdict that depends on whether back-matter footnotes are searched. The as-run values stand as the pre-specified result.

Not covered by this check. A file where both parsers miss a statement (for example in a back-matter section other than a footnote or note, or in a non-English wording) is not among the 27; the human check addresses it for a sample.
