# Protocol: where industry-led cardiovascular trials are placed, relative to cardiovascular burden, 2012-2015 vs 2021-2024

Study 19-I of SCREEN_16_19.md. Fixed 16 December 2026, before any location share, DALY share or other outcome was computed. Hash in PROTOCOL.sha256. The folder is not under version control and nothing is registered, so the hash has no independent timestamp.

## 0. What was known when this was written
- Literature and a loose cohort count (1,866) from the screen. Prior work covers trials versus burden in general, so the study is not blind to the likely level or direction of the result.
- No trial record or location field was requested while writing this protocol (only the ClinicalTrials.gov API version endpoint).
- The WHO 2023 DALY file was opened to check its structure. Cause labels, country codes and numeric-cell counts were listed. The first values of the header block were displayed (population and some all-cause or infectious-disease DALYs for Afghanistan, Albania and Algeria). No cardiovascular value was displayed and nothing was summed.

## 1. Question and estimand
Among randomised, industry-led, phase 2-4 cardiovascular trials on ClinicalTrials.gov, how did the low- and middle-income (LMIC) share of country placements, relative to the LMIC share of cardiovascular DALYs, change between trials started in 2012-2015 (P1) and in 2021-2024 (P2)?

- **Country placement:** one unique trial-country pair (a trial with any number of facilities in one country counts once there).
- s(p) = LMIC placements / all placements in period p.
- d(p) = LMIC cardiovascular DALYs / all cardiovascular DALYs.
- R(p) = s(p) / d(p). **Primary estimand: R(P2) / R(P1).**
- Always reported with it: s, d and R in each period, so a change in trial placement can be told apart from a change in burden.

LMIC means World Bank low, lower-middle and upper-middle income.

## 2. Cohort
ClinicalTrials.gov API v2, one snapshot. Record `dataTimestamp`; save raw responses with SHA-256.

Include all of:
1. Study type interventional.
2. Lead sponsor class INDUSTRY.
3. Allocation RANDOMIZED.
4. Phases include PHASE2, PHASE3 or PHASE4 (so trials with phase "not applicable", including most device trials, are out).
5. Start date within P1 (2012-01-01 to 2015-12-31) or P2 (2021-01-01 to 2024-12-31).
6. Cardiovascular condition (below).
7. At least one location with a country.

Exclude: status WITHDRAWN or NOT_YET_RECRUITING; actual enrolment 0.

**Cardiovascular condition.** Uses the registry's derived MeSH terms and ancestors (`conditionBrowseModule`). A trial qualifies if at least one condition term is, or descends from: Heart Diseases; Cerebrovascular Disorders; Hypertension; Hypertension, Pulmonary; Arterial Occlusive Diseases; Aortic Diseases; Aneurysm; Embolism and Thrombosis.

A term does not qualify a trial if it is, or descends from: Heart Defects, Congenital; Hypertension, Portal; Intracranial Hypertension; Ocular Hypertension; Hypertension, Pregnancy-Induced; Vascular Headaches; Dementia, Vascular; Retinal Vascular Occlusion. Lipid disorders, diabetes and obesity alone do not qualify.

The script must print the list of qualifying MeSH terms with trial counts before any location field is tabulated. A change to the term lists after that is a deviation.

Trials with no derived MeSH term are counted and not included.

## 3. Burden and income data
**DALYs.** WHO Global Health Estimates 2023, DALYs by country, "All ages" sheet, sex "Persons", GHE cause "Cardiovascular diseases".
- Primary: the 2015 file for P1 and the 2022 file for P2.
- Sensitivities: 2010 then 2021 and 2023 in place of these; the 2023 file for both periods (burden held fixed).

**Income group.** One classification for both periods, so that reclassification does not create a change: the World Bank list in force at the snapshot (record it). A country unclassified in that list takes its latest earlier group. Sensitivity: the calendar-year 2013 classification (World Bank historical table) for both periods.

**Country set.** Numerator and denominator use the same set: countries in the WHO file with an income group. Placements elsewhere (for example Taiwan, Hong Kong, Puerto Rico) are counted, listed and left out. Sensitivity: add them to the numerator as high income. Country names are matched to ISO-3 by a committed table; any unmatched name stops the run.

## 4. Data sources and licences
| Source | Use | Terms |
|---|---|---|
| ClinicalTrials.gov API v2 | trials, countries | No account. Attribute and record access date. |
| World Bank country API and historical classification | income group | Licence page not checked for this protocol; check before publication. |
| WHO GHE 2023 | denominator | WHO dataset terms, below. |

**WHO file check (16 December 2026).**
- URL: https://cdn.who.int/media/docs/default-source/gho-documents/global-health-estimates/daly_bycountry_age_sex_2023_2026-10-01.xlsx
- 12,311,236 bytes, server date 6 October 2026, SHA-256 `6b8b44810f10a07b86954996ed036e1159e09baf588085b15756adda402658ac`. No account or click-through.
- Usable: 185 country columns with ISO-3 codes; rows for Cardiovascular diseases, Rheumatic heart disease, Hypertensive heart disease, Ischaemic heart disease, Stroke, and Cardiomyopathy, myocarditis, endocarditis, each with 185 numeric cells, for Persons, Males and Females. Point estimates only, no uncertainty intervals.
- The WHO download page also lists by-country files for 2000, 2010, 2015, 2019, 2020, 2021 and 2022. Only the 2023 file was opened. If the 2015 or 2022 file differs in structure, stop.
- WHO's note: these estimates are not comparable with earlier WHO releases, and country data quality varies (colour codes in the file).
- Recommended citation in the file: Global Health Estimates 2023: Disease burden by Cause, Age, Sex, by Country and by Region, 2000-2023. Geneva, World Health Organization; 2026.

**WHO terms** (https://www.who.int/about/policies/publishing/data-policy/terms-and-conditions, read 16 December 2026; a custom licence, no version date, amendable by WHO):
- "By using the Datasets or any presentations of data derived from them, you agree to be bound by" the terms.
- Royalty-free use, extraction, copying and distribution "in other products for public health purposes".
- "you may minimally alter or adapt figures and tables in the Datasets to match the style of your publication. Any other alteration or modification [...] may be made only with the prior written authorization of WHO."
- Attribution format: "WHO, title of dataset, year, date of access, acknowledgement of the country or countries having provided the underlying data."
- No sale or transfer outside the licensed use; no use to promote a commercial enterprise; no implied endorsement; no use of the WHO name or emblem without written approval (beyond the required attribution, this needs care); user indemnifies WHO; disputes go to arbitration.

Open points, for the owner:
- Because use implies agreement, **the analysis must not start until the owner has decided to accept these terms.** The structure check above already opened the file.
- The terms do not say whether computing and publishing derived shares is an "alteration", or whether that suits a CC BY article. WHO publications are CC BY-NC-SA 3.0 IGO; no page read says that this covers the data files. Ask WHO in writing if in doubt.
- The WHO file is not stored in this folder and is not to be redistributed.

## 5. Analysis
**Uncertainty.** Bootstrap resampling lead sponsors (by name) within period, 10,000 replicates, seed 20261216, percentile 95% intervals for s, R and R(P2)/R(P1). DALYs and income groups are treated as fixed. No significance claim beyond the primary interval.

**Secondary (descriptive, counts and shares with intervals).**
- Upper-middle, lower-middle and low income separately, each against its own DALY share.
- Ischaemic heart disease, stroke, hypertensive disease, rheumatic heart disease: trials whose MeSH terms fall under Myocardial Ischemia; Stroke; Hypertension (excluding the types above and pulmonary); Rheumatic Heart Disease. Each against the matching WHO row. A trial may count in more than one. Fewer than 10 trials in a period: counts only. Hypertension trials do not match the WHO "hypertensive heart disease" row well (much of the burden of high blood pressure is coded as ischaemic disease or stroke); say so beside the result.
- Yearly s for 2012-2024, as a figure.
- The ten countries with most placements in each period.

**Sensitivity analyses of the primary estimand.**
1. Trial-weighted: each trial has total weight 1, split equally over its countries.
2. Facility-weighted: each listed facility counts.
3. China removed from numerator and denominator.
4. Multinational trials only (two or more countries).
5. Phase 3 only.
6. Completed or terminated trials only (recent trials may still be adding sites).
7. Add countries the registry lists as removed (`removedCountries`).
8. Add lipid disorder trials to the cohort.
9. The DALY year, income classification and country set sensitivities of section 3.

## 6. Human checks (one person, about 2.5 hours; no AI fills the judgement fields)
Scripts draw the samples (seed 20261217) and write sheets with empty judgement fields. Sheets show title, conditions, interventions and summary, not countries.

1. **Precision** (about 75 min): 50 included trials per period. Is the trial about preventing or treating a disease in ICD-10 I00-I99?
2. **Missed trials** (about 45 min): 60 excluded trials (30 per period) that otherwise meet the criteria and are returned by the registry condition query "cardiovascular". Should any have been included?
3. **Literature** (about 30 min or more): a second reader searches Google Scholar and Embase for the same change-over-time analysis.

## 7. Stop rules and deviations
- Stop if the literature check finds a study reporting this change for industry-led cardiovascular trials.
- Stop if precision is below 85% in either period or differs by more than 10 points between periods. A revised cohort rule then needs a new dated, hashed version.
- The missed-trial proportion is reported; above 20%, the cohort is revised in the same way.
- Checks 1 to 3 come before any placement share is computed.
- Any other change after hashing goes in a dated DEVIATIONS.md.

## 8. Limits to state in the paper
- A registry listing is not evidence that a site enrolled anyone; participant numbers by country are not available.
- Trials registered only elsewhere are missed, which may include locally run industry trials in China, India, Japan or Iran. This could differ between periods and would bias s.
- Lead sponsor class does not identify industry funding of academically led trials.
- Location lists are sponsor-entered and can change after the start date.
- DALY share is one yardstick, not the right level of trial placement. Regulatory, market and infrastructure reasons for placement are not studied, and no causal claim is made.
- The MeSH terms are machine-assigned by the registry and do not match GHE categories exactly.
