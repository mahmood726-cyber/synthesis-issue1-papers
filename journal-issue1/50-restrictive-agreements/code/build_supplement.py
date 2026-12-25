"""Write supplement.md from results/*.json (idempotent; numbers formatted here, checked again by verify_numbers.py)."""
import json
import pathlib

ROOT = pathlib.Path(__file__).resolve().parents[1]
R = json.loads((ROOT / "results" / "results.json").read_text(encoding="utf-8"))
H = json.loads((ROOT / "results" / "posthoc.json").read_text(encoding="utf-8"))
f1 = lambda x: "%.1f" % (100 * x)
c = lambda n: "{:,}".format(int(n))
rd = lambda r: "%s (%s to %s)" % (f1(r["est"]), f1(r["lo"]), f1(r["hi"]))

yr_rows = []
for y in sorted(R["prevalence"]["by_year"], key=int):
    v = R["prevalence"]["by_year"][y]
    st = H["standardised_prevalence"]["by_year"][y]
    yr_rows.append("| %s | %s | %s | %s (%s to %s) | %s | %s | %s | %s |" % (
        y, c(v["n"]), c(v["restricted"]), f1(v["restricted"] / v["n"]), f1(v["lo"]), f1(v["hi"]),
        f1(v["restricted_industry"] / v["n_industry"]), f1(v["restricted_non_industry"] / v["n_non_industry"]),
        f1(v["gt60_or_other"] / v["n"]), f1(st["standardised_to_2009_mix"])))
yr_table = "\n".join(yr_rows)
T = R["prevalence"]["trend_logit_cluster_robust"]
tr = lambda k: "%.2f (%.2f to %.2f)" % (T[k]["or_per_year"], T[k]["lo"], T[k]["hi"])
H2 = json.loads((ROOT / "results" / "posthoc2.json").read_text(encoding="utf-8"))
HT, NN, LC = H2["heterogeneity_industry_vs_non_industry"], H2["normalised_names"], H2["logit_cluster_robust"]
S12 = H["s12_sponsor_indicator_logit"]
sg = R["sign_counts_mixed_sponsors"]
pm = R["permutation"]

H3 = json.loads((ROOT / "results" / "posthoc3.json").read_text(encoding="utf-8"))
_p = lambda v: "%.1f" % (100 * v)
rr_table = "\n".join("| %d | %s | %s to %s | %s to %s | %s to %s | %.3f |" % (
    x["seed"], _p(x["primary_est"]), _p(x["primary_lo"]), _p(x["primary_hi"]), _p(x["crude_lo"]), _p(x["crude_hi"]),
    _p(x["perm_lo"]), _p(x["perm_hi"]), x["perm_p"]) for x in H3["per_seed"])
rr_rng = lambda k: "%s to %s" % (_p(H3[k][0]), _p(H3[k][1]))

TEXT = """# Supplement: departures, additional results, search log and reporting checklists

## A. What was fixed when, departures and post hoc additions

- 18 December 2026: Draft 1 of the plan (PROTOCOL.md). No hash; no data tabulated. Left unchanged.
- 24 December 2026: a read-only preliminary check on the 17 December 2026 snapshot (cohort sizes, crude proportions with a linked results reference by arm and sponsor class, a rough within-sponsor estimate, prevalence by posting year). The main run reproduced its cohort counts exactly (36,943 records; 22,457 and 14,486 by arm; 2,565 and 2,161 linked; 4,564 lead sponsors, 727 with both kinds of record; 2,934 minority-arm records). Its rough within-sponsor estimate (-1.9 points, interval -5.3 to 1.3, 500 replicates; its script is not in this folder) is close to the main run's, which used 2,000 replicates and a fixed resampling rule. The match is a consistency check on one author's pipeline on the same data, not an independent validation. Before the plan was written we had therefore seen the cohort sizes, the crude proportions with a linked results reference by arm and sponsor class, a rough within-sponsor estimate and the prevalence by posting year; the choice of a within-sponsor primary estimate followed from seeing that the crude contrast is confounded by sponsor class.
- 24 December 2026, 23:58 UTC (local file time, results/freeze_time_utc.txt): PROTOCOL_POSTHOC_V2.md, code/common.py, code/analyse.py, code/run.py and tests/test_all.py were hashed (PROTOCOL_POSTHOC_V2.sha256), then the main run was made once. The hash has not been deposited with a third party.
- Main run: `python code/run.py --zip PATH`; 13 tests passed before the run (synthetic data only).

Departure from the frozen code. S12 (conditional logistic regression) failed with a software recursion error on the largest sponsors; the failure is recorded in results/results.json. Post hoc (code/posthoc.py), a logistic regression with sponsor indicator variables on the sponsors in which the outcome varied replaced it: odds ratio %(or)s (95%% interval %(lo)s to %(hi)s; %(spons)s sponsors, %(stud)s records; model-based interval, not cluster-robust). No other frozen analysis changed.

Not done. Draft 1 of the plan (18 December 2026) also named inverse-probability weighting, matching, an E-value, a publication-window analysis, bias correction, a text-rule exposure and a blinded PubMed validation; none was done (DEVIATIONS.md). The manuscript therefore does not claim that every planned analysis was reported.

Post hoc additions after the fresh review of 25 December 2026 (code/posthoc2.py, results/posthoc2.json; no frozen file changed): (1) the difference between the sponsor-stratified estimates for industry and non-industry sponsors, with the same sponsor-cluster bootstrap (seed 50, 2,000 replicates; two-sided p is the doubled smaller tail of the bootstrap distribution): %(h_est)s points (95%% interval %(h_lo)s to %(h_hi)s; p = %(h_p)s); (2) the primary estimate with sponsor names normalised (lower case, punctuation removed, and the words inc, incorporated, llc, ltd, limited, corp, corporation, co, company, gmbh, ag, sa, plc, lp, bv, nv, kk, pty, the and and dropped): %(n_est)s (%(n_lo)s to %(n_hi)s), %(n_mixed)s sponsors with both kinds of record among %(n_sp)s sponsors (exact names: %(n_spx)s sponsors), %(n_rec)s records contributing; (3) the sponsor-indicator logistic model with sponsor-cluster-robust standard errors: odds ratio %(l_or)s (95%% interval %(l_lo)s to %(l_hi)s; %(l_sp)s sponsors, %(l_st)s records). These were added because the review found the primary estimate pools classes of opposite sign, the model-based logistic interval ignores sponsor clustering, and exact-name matching may split one sponsor into several. They are exploratory.

Monte Carlo variation of the bootstrap and permutation results (code/posthoc3.py, results/posthoc3.json; post hoc, 25 December 2026, after the second fresh review; no frozen file changed). Re-running the frozen code from the raw snapshot reproduced every count and every point estimate but not the bootstrap limits or the permutation summary. The sponsor list that the bootstrap resamples, and the order of records within a sponsor that the permutation shuffles, come from the row order of a database query, which is not fixed, so the same seed can draw different sponsors. The frozen files were not edited and the results reported in the main text are those of the frozen run (results/results.json). To measure the variation, code/posthoc3.py sorts the records by sponsor key and registry identifier and repeats the primary estimate, the crude estimate and the permutation check with seeds 50 to 59 (2,000 bootstrap replicates and 1,000 permutations each). Over the ten seeds the lower limit of the primary interval ranged from %(rr_plo)s and the upper limit from %(rr_phi)s; the crude lower limit from %(rr_clo)s and the crude upper limit from %(rr_chi)s; the permutation p from %(rr_pp)s. All point estimates were identical (%(rr_est)s). Intervals quoted to one decimal in the main text can therefore differ by up to about 0.5 points on a re-run; no conclusion changes. The sorted order makes a run with a given seed repeatable in principle, but the repeatability of the sorted run was not itself tested by a second run.

| Seed | Primary estimate | Primary interval | Crude interval | Permutation 95%% range | Permutation p |
|---|---|---|---|---|---|
%(rr_table)s

Post hoc additions (none changes a frozen result): the sponsor-indicator model; the prevalence standardised to the 2009 industry share (%(sh)s%% industry in 2009); the within-sponsor gap in posting year (restricted minus not, %(gap)s years); the negative-control outcome and the primary outcome by sponsor and era split by industry and non-industry; figures; reference resolution; the document builders.

## B. Prevalence by year results were first posted

Wilson interval for the all-records share. "Standardised" = all-records share re-weighted to the 2009 industry share. GT60 or OTHER = restriction type GT60 or OTHER as a share of all records. 2026 is a part year (snapshot of 17 December).

| Year | Records | Restricted | All (%%) (95%% interval) | Industry lead (%%) | Non-industry lead (%%) | GT60 or OTHER (%%) | Standardised (%%) |
|---|---|---|---|---|---|---|---|
%(yr)s

Logistic trend in the odds of the flag per year of posting, sponsor-cluster-robust: all records %(t_all)s; industry %(t_ind)s; non-industry sponsors %(t_non)s.

## C. Additional results

- Permutation check (restriction label shuffled within sponsor, 1,000 shuffles): mean of the shuffled estimates %(pmean)s points; 95%% range %(plo)s to %(phi)s; two-sided permutation p = %(pp)s.
- Among the 727 sponsors with both kinds of record: negative difference in %(neg)s, zero in %(zero)s, positive in %(pos)s.
- Records with a linked reference of any of the other types: RESULT or DERIVED in %(any_r)s%% of restricted and %(any_n)s%% of unrestricted records; BACKGROUND in %(bg_r)s%% and %(bg_n)s%%; RESULT with a PubMed identifier in %(pm_r)s and %(pm_n)s records.
- Restriction type in all-years records: %(types)s.

## D. STROBE checklist (cross-sectional study)

| Item | Recommendation | Where |
|---|---|---|
| 1 | Design in title or abstract; informative abstract | Title, Abstract |
| 2 | Scientific background and rationale | Background |
| 3 | Objectives | Background (last paragraph) |
| 4 | Key elements of design | Methods, first subsection |
| 5 | Setting, dates | Methods (snapshot of 17 December 2026) |
| 6 | Eligibility criteria, sources, selection | Methods, Data and cohort; Table 1 |
| 7 | Variables defined | Methods, Exposure and outcome |
| 8 | Data sources and measurement | Methods; limitations 2 and 3 |
| 9 | Efforts to address bias | Within-sponsor design; negative control; Limitations |
| 10 | Study size | Table 1 (all eligible records; no sample size calculation) |
| 11 | Quantitative variables | Methods (enrollment as log2, year) |
| 12 | Statistical methods, subgroups, missing data, sensitivity | Methods, Analysis; Table 3; S1 |
| 13 | Numbers at each stage | Results, Cohort; Table 1 |
| 14 | Descriptive data | Tables 1, 2, 4 |
| 15 | Outcome data | Table 2 |
| 16 | Main results with precision | Results, Primary estimate; Table 3 |
| 17 | Other analyses | Sensitivity, Controls; S2, S3 |
| 18 | Key results | Discussion, Principal findings |
| 19 | Limitations | Discussion, Limitations |
| 20 | Interpretation | Discussion, Interpretation |
| 21 | Generalisability | Limitations 4 and 6 (records with posted results only) |
| 22 | Funding | Declarations (to be supplied) |

## E. RECORD items (routinely collected data)

| Item | Status |
|---|---|
| R1.1 Type of data | Registry records (AACT flat files), Methods |
| R6.1 Codes and algorithms for selection | Methods and code/common.py; the flag and reference types are taken as exported |
| R6.2 Validation of the flag and the reference types | **Not done**; provenance unverified (Limitations 2 and 3) |
| R6.3 Linkage between databases | None beyond joining tables on the study identifier |
| R7.1 Codes for exposures, outcomes, confounders | Methods; code/run.py |
| R12.1 Extent of access to the database | Full public snapshot |
| R12.2 Data cleaning | Cohort steps in Table 1; no records otherwise dropped, two of the adjusted-model records lacked enrollment |
| R13.1 Selection flow | Table 1 |
| R19.1 Data-quality limitations | Limitations 2, 3, 7 |
| R22.1 Data and code availability | Declarations |

## F. Search log (PubMed, 24 December 2026)

Queries were run through a PubMed search tool and through the NCBI E-utilities. Titles were screened; abstracts were read only for the works named below. Not searched: Embase, Google Scholar, preprint servers, forward citations. The 2009 conference analysis of agreement restrictions by Williams, Tse and Zarin, known from earlier notes, was not found in PubMed and is not cited.

| Query | Hits | Result |
|---|---|---|
| ClinicalTrials.gov sponsor restrictions publication principal investigator agreements results | 0 | none |
| restrictive agreements trial publication sponsor disclosure registry (2016 onward) | 1 | PMID 30115112, a feasibility-trial protocol; not relevant |
| industry sponsor publication rights contract trials investigators restrictions | 0 | none |
| sponsor-imposed publication restrictions ClinicalTrials.gov | 1 | Stretton 2016 (cited) |
| publication restrictions industry-sponsored trials ClinicalTrials.gov results publication (2012 onward) | 6 | Stretton 2016 and five off-topic records |
| publication agreements principal investigators sponsor trials ClinicalTrials.gov (2017 onward) | 26 | first 8 screened by title: trial reports, none relevant; the other 18 were not screened |
| Williams Tse Zarin sponsor restrictions disclosure results ClinicalTrials.gov | 0 | none |
| title search: sponsor restriction publish trial results, or publication restrictions, or publication rights | 8 | Kasenda 2016, Stretton 2016, Gotzsche 2006 (cited); five off-topic |
| title search: publication of trial results registered ClinicalTrials.gov results database | 1 | a breast-cancer publication-proportion study; not cited |
| Ross JS author search, trial publication after registration | 9 | Ross 2009 (cited); others off-topic |
| reference look-ups | - | Mantel 1959, Lipsitch 2010, STROBE, RECORD, Tse 2018, Zarin 2011, Mello 2005 resolved by identifier |

Every cited reference was resolved by its PubMed identifier with code/resolve_references.py (title word and first author checked; references_resolved.json). The 18 December notes gave Schulman as first author of the 2005 article on clinical-trial agreements at academic centres; PubMed gives Mello MM, which is what is cited.

## G. Hardcode disclosure

| Item | Static or dynamic |
|---|---|
| Cut-off 31 December 2021, eras, 2,000 bootstrap replicates, 1,000 permutations, seed 50 (seeds 50 to 59 in the re-run check), top-ten and five-per-arm thresholds | static, author choice, fixed in the plan |
| All counts and estimates | dynamic, from the snapshot by code/run.py, code/posthoc.py, code/posthoc2.py and code/posthoc3.py |
| AACT location | dynamic (command line or AACT_ZIP) |
| Quoted literature numbers (70.5%%, 80.7%%, 92.5%%, 388) | static, from the abstracts of references 1 and 2 |
""" % dict(
    **{"or": "%.2f" % S12["or"], "lo": "%.2f" % S12["lo"], "hi": "%.2f" % S12["hi"], "spons": c(S12["sponsors"]), "stud": c(S12["studies"])},
    sh=f1(H["standardised_prevalence"]["industry_share_2009"]), gap="%.1f" % abs(H["timing_year_gap_restricted_minus_not"]),
    h_est=f1(HT["diff"]), h_lo=f1(HT["lo"]), h_hi=f1(HT["hi"]), h_p="%.3f" % HT["p_two_sided_bootstrap"],
    n_est=f1(NN["est"]), n_lo=f1(NN["lo"]), n_hi=f1(NN["hi"]), n_mixed=c(NN["mixed_sponsors"]), n_sp=c(NN["sponsors_normalised"]),
    n_spx=c(NN["sponsors_exact"]), n_rec=c(NN["records_in_mixed"]),
    l_or="%.2f" % LC["or"], l_lo="%.2f" % LC["lo"], l_hi="%.2f" % LC["hi"], l_sp=c(LC["sponsors"]), l_st=c(LC["studies"]),
    rr_table=rr_table, rr_plo=rr_rng("primary_lo_range"), rr_phi=rr_rng("primary_hi_range"), rr_clo=rr_rng("crude_lo_range"),
    rr_chi=rr_rng("crude_hi_range"), rr_pp="%.3f to %.3f" % tuple(H3["perm_p_range"]), rr_est=_p(H3["per_seed"][0]["primary_est"]),
    yr=yr_table, t_all=tr("all"), t_ind=tr("industry"), t_non=tr("non_industry"),
    pmean="%.1f" % (100 * pm["null_mean"]), plo="%.1f" % (100 * pm["null_lo"]), phi="%.1f" % (100 * pm["null_hi"]), pp="%.3f" % pm["p_two_sided"],
    neg=sg["negative"], zero=sg["zero"], pos=sg["positive"],
    any_r=f1(R["main"]["linked_any_restricted"] / R["main"]["restricted"]), any_n=f1(R["main"]["linked_any_not_restricted"] / R["main"]["not_restricted"]),
    bg_r=f1(R["main"]["has_background_restricted"] / R["main"]["restricted"]), bg_n=f1(R["main"]["has_background_not_restricted"] / R["main"]["not_restricted"]),
    pm_r=c(R["main"]["linked_result_pmid_restricted"]), pm_n=c(R["main"]["linked_result_pmid_not_restricted"]),
    types="; ".join("%s %s" % (k.split("|")[0] if k.split("|")[0] != "blank" else "no type (%s)" % ("flag true" if k.endswith("t") else "flag false"), c(v))
                    for k, v in sorted(R["rtype_by_flag_all_years"].items())))
(ROOT / "supplement.md").write_text(TEXT, encoding="utf-8", newline="\n")
print("supplement.md written")
