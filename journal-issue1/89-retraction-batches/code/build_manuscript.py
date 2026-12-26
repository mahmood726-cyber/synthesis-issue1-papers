"""Build manuscript.md from results/summary.json, results/cohort_incidence.csv and references_resolved.json.
Usage: python code/build_manuscript.py"""
import json, os
import pandas as pd
R = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..')
S = json.load(open(os.path.join(R, 'results', 'summary.json'), encoding='utf-8'))
C = pd.read_csv(os.path.join(R, 'results', 'cohort_incidence.csv'))
REF = {r['key']: r['text'] for r in json.load(open(os.path.join(R, 'references_resolved.json'), encoding='utf-8'))}
n = lambda x: '{:,}'.format(int(x))
p1 = lambda x: '%.1f%%' % (100 * x)
f1 = lambda x: '%.1f' % x
f2 = lambda x: '%.2f' % x
G = S['grid']; BS = S['bootstrap_share']; BR = S['bootstrap_ratio']; RT = S['ratios']
ci = lambda k: '%s to %s' % (p1(BS[k][0]), p1(BS[k][2]))
rci = lambda k, q: '%s to %s' % (f1(BR[k][q][0]), f1(BR[k][q][2]))
def inc(y, ex, W=4): return float(C[(C.cohort == y) & (C.window == W) & (C.excl == ex)].per10k.iloc[0])
E = S['earlier']; LP = S['latency_pooled']; EV = S['event_level']; LM = S['latency_matched']; LY = S['latency_within_year']
by = {b['year']: b for b in S['by_retraction_year']}
PH = json.load(open(os.path.join(R, 'results', 'posthoc_26dec.json'), encoding='utf-8'))
phy = {b['year']: b for b in PH['by_year']}
PB = PH['publisher_bootstrap']['pc']; PRE = PH['pre2000']
MONTHS_ = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
_e = PRE['earliest'].split('-'); pre_earliest = '%d %s %s' % (int(_e[2]), MONTHS_[int(_e[1]) - 1], _e[0])
pub = S['decomp_publisher']; dc = S['decomp_conf']; nul = S['null']
wy = [v['diff'] for v in LY]
import numpy as np
wmed = float(np.median(wy)); wq1, wq3 = [float(x) for x in np.percentile(wy, [25, 75])]; wmax = max(LY, key=lambda v: v['diff'])
rng = S['rule_nonconf_range']
EXS = ('4y_JD20', '4y_PD20', '4y_JD10', '4y_JD50')
r22 = [RT[k]['2022/2012'] for k in EXS]; r20 = [RT[k]['2020/2012'] for k in EXS]
lo22, hi22, lo20, hi20 = min(r22), max(r22), min(r20), max(r20)
dt = S['retraction_date_max'].split('-'); MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December']
last_date = '%d %s %s' % (int(dt[2]), MONTHS[int(dt[1]) - 1], dt[0])
tab_grid = ''
for dn in ('journal-day', 'publisher-day', 'journal+-3d'):
    for t in (10, 20, 50):
        g = G['%s>=%d' % (dn, t)]
        tab_grid += '| %s >= %d | %s | %s | %s | %s | %s |\n' % (dn, t, p1(g['all']), p1(g['non-conference']), p1(g['conference']), p1(g['PubMed-linked']), p1(g['non-conference & >=2015']))
tab_coh = ''
for y in (2012, 2016, 2020, 2022):
    tab_coh += '| %d | %s | %s | %s | %s | %s |\n' % (y, f2(inc(y, 'none')), f2(inc(y, 'JD20')), f2(inc(y, 'PD20')), f2(inc(y, 'JD10')), f2(inc(y, 'JD50')))
tab_rat = ''
for lab, ex in (('none removed', 'none'), ('journal-day >= 20', 'JD20'), ('publisher-day >= 20', 'PD20'), ('journal-day >= 10', 'JD10'), ('journal-day >= 50', 'JD50')):
    k = '4y_' + ex
    tab_rat += '| %s | %s (%s) | %s (%s) |\n' % (lab, f1(RT[k]['2022/2012']), rci(k, '2022/2012'), f1(RT[k]['2020/2012']), rci(k, '2020/2012'))
tab_pub = ''
for q in pub[:5]:
    tab_pub += '| %s | %s | %s | %s |\n' % (q['publisher'], n(q['batch_notices']), p1(q['share_of_all']), p1(q['share_of_batch']))
tab_year = ''
for y in range(2010, 2027):
    b = by[y]; q = phy[y]
    tab_year += '| %s | %s | %s | %s | %s | %s |\n' % (str(y) + (' (partial, to %s)' % last_date if y == 2026 else ''), n(b['all']), n(b['excl_JD20']), p1(b['batch_share']), p1(q['share_ge10']), format(q['largest_journal_day'], ','))
two_pub = pub[0]['share_of_batch'] + pub[1]['share_of_batch']

ABSTRACT = f"""**Background.** Retractions are often issued in bulk. As far as we found, the share of all retraction notices that come in same-day clusters from one journal, and how much of the recent rise per published article disappears without them, has not been quantified.

**Methods.** Descriptive analysis of the Retraction Watch database as distributed by Crossref (snapshot of 25 December 2026; {n(S['N_retractions'])} retraction notices). The primary outcome was the share of notices in same-journal same-day clusters of at least 20 notices ("batches"), across a grid of definitions and strata. Secondary outcomes were four-year retraction incidence per 10,000 OpenAlex articles by publication cohort (non-conference notices), with and without batch notices, and time to retraction. Definitions were fixed before the final run, after exploratory numbers were seen.

**Results.** {n(S['batch_notices_20'])} notices ({p1(G['journal-day>=20']['all'])}; 95% interval {ci('journal-day>=20|all')}, resampling journals with the flags fixed) fell in {S['batch_journal_days_20']} journal-days of at least 20 notices, from {S['batch_journals_20']} journals and {S['batch_publishers_20']} publishers; resampling publishers instead gave {p1(PB['all'][0])} to {p1(PB['all'][2])} (post hoc). The share was {p1(G['journal-day>=20']['conference'])} among conference papers and {p1(G['journal-day>=20']['non-conference'])} otherwise ({ci('journal-day>=20|non-conference')}); across six non-conference definitions it ranged from {p1(rng['min'])} to {p1(rng['max'])}. Date-redrawing nulls gave {p1(nul['uniform']['20'][0])} (uniform) and {p1(nul['weekday']['20'][0])} (same weekday). The four-year retraction incidence of the 2022 cohort was {f1(RT['4y_none']['2022/2012'])} times that of the 2012 cohort; after removing batch notices the ratio was between {f1(lo22)} and {f1(hi22)}, depending on the definition. The 2020 cohort remained {f1(lo20)} to {f1(hi20)} times the 2012 cohort. Batch notices were retracted sooner overall (median {f2(LP['all|journal-day>=20']['batch_median'])} versus {f2(LP['all|journal-day>=20']['other_median'])} years), but not consistently across retraction years ({S['latency_years_negative']} of {S['latency_years_n']} negative) or within publisher and publication year.

**Conclusions.** A large minority of notices, and a majority of those dated 2023, come in same-day clusters, so yearly counts partly track clean-up events. The batch share and the residual rise depend strongly on the definition and on conference papers. A smaller rise, {f1(lo20)} to {f1(hi20)}-fold between the 2012 and 2020 cohorts, remains after removing clusters under four definitions, but smaller clusters were not removed. The latency comparison is not a finding. The database is not a census, and a batch does not imply misconduct."""

TEXT = f"""# Same-day clusters of notices in the Retraction Watch database: their share of all retractions and their effect on retraction trends

**Article type:** Original research (meta-research, descriptive analysis).

**Authors:** [OWNER TO CONFIRM: names, affiliations, ORCID]

## Abstract

{ABSTRACT}

**Keywords:** retraction; Retraction Watch; research integrity; meta-research; bibliometrics; OpenAlex

## Background

The number of retracted publications rose sharply up to 2012, and it was unclear whether this reflected more flawed articles being published or more of them being withdrawn [{{steen2013}}] (statement based on the abstract of that paper, which covers retractions indexed in PubMed up to 2012). Retractions are also issued in bulk: a publisher may withdraw the contents of conference proceedings, and a news item reports more than 10,000 retractions in 2023 [{{nature2023}}] (cited from its title and bibliographic record; we did not read its full text). If a large share of notices comes from a few events, a yearly count of retractions describes those events more than a steady process, and any rate calculated from it inherits the same dependence.

Recent preprints have examined this dependence for parts of the record; we describe them from their abstracts only, without reading the full texts. One applies a diagnostic of publisher concentration and date clustering to the notices carrying one reason tag [{{cgc_event}}]; a second shows that the apparent difference in timing dispersion for the same tag is largely compositional [{{cgc_timing}}]; a third replays 39 snapshots to show that the database revises its own past, mostly by late cataloguing of one publisher's retractions [{{rw_twice}}]; and a fourth finds that retractions in construction research come partly as whole conference volumes [{{bim}}]. We did not find a study that estimates, for all notices, the share issued in same-journal same-day clusters, nor one that removes such clusters from a cohort-aligned incidence measured against an independent count of published articles (search record in NOVELTY.md; the OpenAlex works search could not be completed, and Google Scholar, Embase and other sources were not searched, so this is not proof of absence).

We therefore asked three questions of the whole Retraction Watch record: (1) what share of notices sits in same-journal same-day clusters of at least 20 notices, and how sensitive is that share to the definition; (2) how much of the rise in four-year retraction incidence per published article, by original-publication cohort, remains after the cluster notices are removed; and (3) whether cluster notices differ in time to retraction.

## Methods

**Design and registration.** Descriptive analysis of a public database. A written protocol (PROTOCOL.md, SHA-256 in PROTOCOL.sha256) was frozen locally on 26 December 2026 before the final run of the frozen code; it is not externally time-stamped. An exploratory analysis of the same file on 25 and 26 December (KILL_TEST_25dec.md) preceded the freeze: its headline numbers were seen, so the protocol fixes definitions, code and decision rules rather than blind predictions. Changes after the freeze are in DEVIATIONS.md. No reporting guideline fits a descriptive analysis of a database; STROBE items on sources, variables, bias and limitations were followed where applicable.

**Data.** The Retraction Watch database as distributed by Crossref (file retraction_watch.csv in the public Crossref "retraction-watch-data" repository), downloaded on 25 December 2026 ({n(S['N_rows_total_file'])} rows; Crossref generated it on 24 December). We kept rows with nature "Retraction" ({n(S['N_retractions'])}); expressions of concern, corrections and reinstatements were excluded. Retraction dates run to {last_date}; {n(PRE['n'])} notices have retraction dates before 2000 (earliest {pre_earliest}) and are kept in all analyses; the primary share without them is {p1(PRE['primary_share_excluding_pre2000'])} (post hoc). Crossref states that its metadata may be reused without a licence and asks for citation of the source [{{crossrefblog}}]; the licence of the Retraction Watch data itself is [OWNER TO CONFIRM: licence and required citation of the Retraction Watch database]. The raw file is not redistributed; a re-download script and the SHA-256 of the file are provided, and a fresh download will differ because of late cataloguing [{{rw_twice}}]. An earlier download (29 November 2026) was used for a stability check. Article counts by publication year came from OpenAlex [{{openalex}}] (group-by counts of works of type "article", fetched on 25 and 26 December 2026), and OpenAlex counts of works flagged as retracted were used only to check the denominator.

**Definitions.** A journal-day is the set of notices with the same lower-cased, trimmed journal name and the same retraction date. A batch is a journal-day with at least 20 notices (primary definition). We also report journal-day thresholds of 10 and 50, publisher-day thresholds of 10, 20 and 50, a window of 3 days either side for the same journal, name-cleaned journal and publisher keys, and the share after dropping notices dated on the first day of a month (possible month-level dates). Strata were conference (database article type contains "Conference") and non-conference, notices with an original PubMed identifier, retraction year 2015 or later, and non-conference with retraction year 2015 or later; batches were always defined on the full file and then subset. Time to retraction is the retraction date minus the original-paper date, in years, for non-negative values. We describe batches as same-day notice clusters; the construct says nothing about why notices were issued together.

**Estimands.** Primary: the share of all {n(S['N_retractions'])} notices that fall in batches. Secondary 1: the number of non-conference notices with original-publication year Y issued within 2 or 4 years of publication, per 10,000 OpenAlex articles published in Y (cohorts 2010 to 2022; later cohorts are incomplete), for all notices and after removing notices in batches under four definitions (journal-day of at least 10, 20 and 50, and publisher-day of at least 20); the ratios of the 2022 and 2020 cohorts to the 2012 cohort summarise the rise. Secondary 2 (descriptive): median time to retraction in batches versus other notices overall, by retraction year, and matched within publisher and original-publication year.

**Statistics and controls.** Intervals are 95% percentile intervals from a journal-cluster bootstrap with {n(S['B'])} replicates (seed {S['seed']}); the batch flags are fixed from the full file and journals are resampled, with the OpenAlex denominators treated as fixed. Two null models redraw each notice's date within its retraction year, either uniformly or among days with the same weekday, 50 replicates each; they test whether same-day coincidence alone could produce the clusters, and do not model editorial scheduling. A code check added 19 (and 18) synthetic notices to random single-notice journal-days to confirm that the threshold of 20 flags the former and not the latter. The denominator was checked by dividing Retraction Watch notices by original year by OpenAlex counts of retracted works, 2010 to 2022 (stop rule: ratio outside 0.5 to 2). Pre-set decision rules: if the non-conference share ranges by a factor above 3 across six journal-day and publisher-day definitions, no single headline is given; latency is called sign-stable only if at least 80% of within-year differences share a sign.

**Software.** Python with pandas and numpy; code, tests and the SHA-256 of every input are in the study folder.

## Results

**Data.** {n(S['N_retractions'])} notices were analysed; {n(S['latency_usable'])} had a non-negative time to retraction. {p1(S['frac_conf'])} were conference papers and {p1(S['frac_pm'])} had a PubMed identifier. {p1(S['frac_day1'])} of retraction dates fell on the first day of a month, so some dates are month-level. The earlier snapshot ({n(E['N_retractions'])} notices) gave a primary share of {p1(E['share_JD20'])} against {p1(G['journal-day>=20']['all'])}; {n(E['records_added_by_Record_ID'])} records were added and {E['records_dropped_by_Record_ID']} dropped between the two downloads.

**Primary estimand.** {n(S['batch_notices_20'])} of {n(S['N_retractions'])} notices ({p1(G['journal-day>=20']['all'])}; 95% interval {ci('journal-day>=20|all')}) were in {S['batch_journal_days_20']} batches, from {S['batch_journals_20']} journals and {S['batch_publishers_20']} publishers. Dropping notices dated on the first of a month and defining batches within the rest gave {p1(S['excl_day1']['20'][0])}. Table 1 shows the grid. The share was {p1(G['journal-day>=20']['conference'])} among conference papers and {p1(G['journal-day>=20']['non-conference'])} among the {n(S['n_strata']['non-conference'])} non-conference notices ({ci('journal-day>=20|non-conference')}); {p1(G['journal-day>=20']['PubMed-linked'])} among PubMed-linked notices; {p1(G['journal-day>=20']['retraction year >=2015'])} for retraction year 2015 or later. The lowest value in the grid of definitions and main strata was {p1(S['rule_grid_min'])} (PubMed-linked, journal-day of at least 50). The pre-set rule for a definition-dependent finding was not triggered: across the six non-conference definitions the share ranged from {p1(rng['min'])} to {p1(rng['max'])}, a factor of {f1(rng['factor'])} (limit 3). The range is nevertheless wide, and the share is a function of the definition. Name-cleaned keys (journal: parenthetical text and anything after " - " dropped; publisher: only the part before " - ", " (" or a colon kept) gave {p1(G['journal-day(clean names)>=20']['all'])} for the journal key and {p1(G['publisher-day(clean names)>=20']['all'])} for the publisher key, against {p1(G['publisher-day>=20']['all'])} for the uncleaned publisher key (the journal-key value equals the uncleaned {p1(G['journal-day>=20']['all'])}); the share was {p1(G['journal-day(clean names)>=20']['non-conference'])} and {p1(G['publisher-day(clean names)>=20']['non-conference'])} among non-conference notices (uncleaned {p1(G['journal-day>=20']['non-conference'])} and {p1(G['publisher-day>=20']['non-conference'])}). The {n(S['n_strata']['Meta-Analysis type'])} notices whose article type contains "Meta-Analysis" (a small stratum listed in the protocol for completeness) had a batch share of {p1(G['journal-day>=20']['Meta-Analysis type'])} at journal-day of at least 20; we do not interpret it.

*Table 1. Share of retraction notices in same-day clusters, by definition and stratum (batch defined on the full file).*

| Definition | All | Non-conference | Conference | PubMed-linked | Non-conference, retraction year 2015 or later |
|---|---|---|---|---|---|
{tab_grid}
**Composition.** The batches are not a few events: the largest single journal-day holds {p1(S['largest_batch_day_share'])} of all notices and the 20 largest {p1(S['top20_batch_days_share'])}. {n(dc['batch_notices_conference'])} of the {n(S['batch_notices_20'])} batch notices ({p1(dc['batch_notices_conference']/S['batch_notices_20'])}) are conference papers. By the publisher label in the database, two publishers account for {p1(two_pub)} of batch notices (Table 2). A large 2023 clean-up of one publisher is visible: {n(S['hindawi_2023']['retractions_2023'])} notices labelled Hindawi are dated 2023 (we did not check against the full text of the news item [{{nature2023}}] whether it describes this event), of which {n(S['hindawi_2023']['in_JD20'])} ({p1(S['hindawi_2023']['in_JD20']/S['hindawi_2023']['retractions_2023'])}) lie in batches. The batch share by retraction year was {p1(by[2023]['batch_share'])} in 2023 and, in 2010 and 2011, about {p1(by[2010]['batch_share'])}, mainly conference proceedings (Table 3, which lists every year from 2010). The 0.0% in 2019 is a threshold effect, not an absence of clusters: the largest journal-day of that year held {phy[2019]['largest_journal_day']} notices, and at a threshold of 10 the 2019 share was {p1(phy[2019]['share_ge10'])} ({phy[2019]['journal_days_ge10']} journal-days; post hoc).

*Table 2. Batch notices (journal-day of at least 20) by publisher label in the database; top five. Publisher labels are those of the database and imply nothing about misconduct. [OWNER TO CONFIRM: whether publishers may be named.]*

| Publisher label | Batch notices | Share of all notices | Share of batch notices |
|---|---|---|---|
{tab_pub}
*Table 3. Notices by retraction year, all and after removing batch notices (journal-day of at least 20), for every year from 2010. The last two columns are post-hoc (PROTOCOL_POSTHOC_2.md): the share at the lower threshold of 10, and the size of the largest journal-day in the year.*

| Retraction year | All notices | Excluding batch notices | Batch share (>= 20) | Share at threshold 10 | Largest journal-day |
|---|---|---|---|---|---|
{tab_year}
**Controls.** Redrawing dates uniformly within journal-years gave a share of {p1(nul['uniform']['20'][0])} in batches of at least 20 (and {p1(nul['uniform']['10'][0])} at 10). Redrawing among days with the same weekday gave {p1(nul['weekday']['20'][0])} (range {p1(nul['weekday']['20'][1])} to {p1(nul['weekday']['20'][2])}) at 20 and {p1(nul['weekday']['10'][0])} at 10, against observed {p1(G['journal-day>=20']['all'])} and {p1(G['journal-day>=10']['all'])}. So same-day coincidence at the observed journal volumes, including a journal's weekday habit, explains a small part of the clusters, but neither null models editorial scheduling. Adding 19 synthetic notices to single-notice journal-days flagged {p1(S['injection']['extra_19_flagged_at_20'])} and adding 18 flagged {p1(S['injection']['extra_18_flagged_at_20'])}. The ratio of Retraction Watch notices by original year to OpenAlex counts of retracted works was {f2(S['denominator_ratio_range_2010_2022'][0])} to {f2(S['denominator_ratio_range_2010_2022'][1])} for 2010 to 2022, inside the 0.5 to 2 limit. Matching the largest batch days to public statements by the publishers was not done.

**Cohort incidence.** Table 4 shows four-year retraction incidence per 10,000 articles for non-conference notices. The 2022 cohort has {f1(RT['4y_none']['2022/2012'])} times the incidence of the 2012 cohort (interval {rci('4y_none','2022/2012')}). Removing batch notices reduces this to between {f1(RT['4y_PD20']['2022/2012'])} (publisher-day of at least 20) and {f1(RT['4y_JD50']['2022/2012'])} (journal-day of at least 50), with {f1(RT['4y_JD20']['2022/2012'])} for the primary definition (Table 5). The rise from the 2012 to the 2020 cohort is smaller and much less definition-dependent: {f1(RT['4y_none']['2020/2012'])} with all notices and {f1(lo20)} to {f1(hi20)} after removal. Two-year windows gave the same pattern (ratio 2022 to 2012 of {f1(RT['2y_none']['2022/2012'])} with all notices; {f1(RT['2y_PD20']['2022/2012'])} to {f1(RT['2y_JD50']['2022/2012'])} after removal). Each article's four-year window runs from its own publication date, so the window is complete for 2022 articles published up to 17 December 2022 and truncated by at most two weeks for the rest (the last date in the file is {last_date}); the effect is small and not quantified.

*Table 4. Four-year retraction incidence per 10,000 OpenAlex articles, by original-publication cohort, non-conference notices; columns give the notices removed.*

| Cohort | None removed | Journal-day >= 20 | Publisher-day >= 20 | Journal-day >= 10 | Journal-day >= 50 |
|---|---|---|---|---|---|
{tab_coh}
*Table 5. Ratio of cohort incidence to the 2012 cohort (four-year window), with journal-cluster bootstrap 95% interval.*

| Notices removed | 2022 cohort / 2012 cohort | 2020 cohort / 2012 cohort |
|---|---|---|
{tab_rat}
**Time to retraction.** Overall, batch notices were retracted sooner than other notices (median {f2(LP['all|journal-day>=20']['batch_median'])} versus {f2(LP['all|journal-day>=20']['other_median'])} years; bootstrap difference {f2(S['latency_bootstrap_diff_all'][1])} years, interval {f2(S['latency_bootstrap_diff_all'][0])} to {f2(S['latency_bootstrap_diff_all'][2])}). Among non-conference notices the medians were {f2(LP['non-conference|journal-day>=20']['batch_median'])} and {f2(LP['non-conference|journal-day>=20']['other_median'])} years (difference {f2(S['latency_bootstrap_diff_nonconf'][1])}, interval {f2(S['latency_bootstrap_diff_nonconf'][0])} to {f2(S['latency_bootstrap_diff_nonconf'][2])}). This does not hold up. Within retraction years with at least 20 non-conference notices in both groups, the difference was negative in {S['latency_years_negative']} of {S['latency_years_n']} years with a median of {f2(wmed)} years (interquartile range {f2(wq1)} to {f2(wq3)}) and a range of {f2(min(wy))} to {f2(max(wy))} years; the maximum is for retraction year {wmax['year']}, which has only {wmax['n_batch']} batch notices against {n(wmax['n_other'])} others, so the 80% sign-stability rule was not met. Matched within publisher and original-publication year ({LM['strata']} strata with at least 5 notices in each group), the batch notices were not faster: the weighted mean difference was {f2(LM['weighted_mean_diff'])} years and the median stratum difference {f2(LM['median_diff'])}, with {LM['negative']} of {LM['strata']} strata negative. At the level of journal-days, the median of the medians was {f2(EV['batch_days_ge20']['median_of_medians'])} years for batch days ({n(EV['batch_days_ge20']['n'])}), {f2(EV['days_2_19']['median_of_medians'])} for days with 2 to 19 notices ({n(EV['days_2_19']['n'])}) and {f2(EV['singletons']['median_of_medians'])} for single-notice days ({n(EV['singletons']['n'])}), which is not monotone in batch size. We therefore report no finding on latency.

## Discussion

**Principal findings.** About {p1(G['journal-day>=20']['all'])} of Retraction Watch retraction notices sit in same-journal same-day clusters of at least 20; the figure is {p1(G['journal-day>=20']['non-conference'])} when conference papers are excluded, and between {p1(rng['min'])} and {p1(rng['max'])} across six non-conference definitions. The clusters come from many journals ({S['batch_journals_20']}), but two publishers contribute {p1(two_pub)} of the notices in them, and conference proceedings contribute {p1(dc['batch_notices_conference']/S['batch_notices_20'])}. The yearly count of retractions is correspondingly lumpy: the batch share was {p1(by[2023]['batch_share'])} in 2023 ({p1(phy[2023]['share_ge10'])} at a threshold of 10) against {p1(phy[2019]['share_ge10'])} in 2019 at a threshold of 10 (post hoc; 0.0% at 20 because no 2019 journal-day reached 20). Clusters of 2 to 19 same-day notices from one journal hold a further {p1(PH['share_in_days_2_19'])} of all notices.

**Trend.** Measured against published articles, the incidence of retraction within four years of publication was {f1(RT['4y_none']['2022/2012'])} times higher for the 2022 cohort than the 2012 cohort, but a large part of that is batch-driven; the residual factor, {f1(RT['4y_PD20']['2022/2012'])} to {f1(RT['4y_JD50']['2022/2012'])}, depends on how batches are defined and we do not offer one value. The more modest rise to the 2020 cohort ({f1(lo20)} to {f1(hi20)} times the 2012 cohort) remains under the four removal definitions we used (journal-day of at least 10, 20 and 50 and publisher-day of at least 20). We cannot say that clean-up events do not explain it: clusters of 2 to 19 same-day notices, the journal-and-neighbouring-days rule and cleaned-name keys were not used for removal, and a threshold effect like that of 2019 cannot be excluded. Whether it reflects more problem papers, more detection or more cataloguing cannot be separated here.

**Relation to earlier work.** The compositional pattern seen for one reason tag [{{cgc_event}},{{cgc_timing}}] and for construction research [{{bim}}] is here estimated for the whole record, with an explicit definition grid. The warning that the database revises its own past [{{rw_twice}}] applies to our snapshot; our two snapshots, about four weeks apart, differ by {n(E['records_added_by_Record_ID'])} added records and the primary share differs by {f1(100 * (E['share_JD20'] - G['journal-day>=20']['all']))} percentage points.

**Limitations.** (1) The database is not a census of retractions; coverage differs by publisher and period, and late cataloguing changes counts. Only two snapshots were compared, one of them earlier, and no later snapshot was available. (2) "Batch" is a definition based on notice dates; the nulls do not model editorial scheduling, and a cluster does not imply misconduct or a common cause. Month-level dates inflate day-1 clusters; the share without them was {p1(S['excl_day1']['20'][0])}, so this does not drive the result. (3) The conference flag is the database's article type. (4) OpenAlex counts of articles are an imperfect denominator and differ from the database's notion of article; the denominator check was within the preset limit but is coarse, and OpenAlex marks notices as well as papers as retracted [{{rw_twice}}]. (5) Cohorts after 2022 are incomplete and were excluded; the four-year window for the 2022 cohort is truncated by at most two weeks for articles published after 17 December 2022. (6) The primary estimate was known from the exploratory run before the freeze, so the protocol does not give blind confirmation; the journal-cluster interval is conditional on fixed batch flags and ignores dependence between journals of the same publisher; two publisher labels hold {p1(two_pub)} of batch notices, and a post-hoc bootstrap resampling publishers gave a much wider interval ({p1(PB['all'][0])} to {p1(PB['all'][2])} for all notices, {p1(PB['non_conference'][0])} to {p1(PB['non_conference'][2])} for non-conference notices), which is the safer description of the uncertainty. The cohort-incidence intervals were not resampled by publisher and are likely too narrow. (7) The novelty search is incomplete (OpenAlex works search not done; Google Scholar and other sources not searched), so the absence of a prior study is not established. (8) Publisher names in Table 2 are the database's labels; matching the largest batch days to public statements was not done. (9) Latency is descriptive only and unstable. (10) The news item [{{nature2023}}] was not read in full, and the preprints [{{cgc_event}}] to [{{bim}}] were read as abstracts only, so statements about them are limited to what the abstracts say. (11) The removal definitions leave smaller same-day clusters in the data, and removal at a threshold changes the residual trend in a definition-dependent way, as the 2022 cohort shows.

## Conclusions

In the Retraction Watch database as downloaded on 25 December 2026, roughly two fifths of retraction notices belong to same-day clusters of at least 20 from one journal; the share depends strongly on definition and on conference papers. Yearly counts of retractions, and incidence per article for recent publication cohorts, should be reported with and without such clusters. A rise of {f1(lo20)} to {f1(hi20)} times in four-year retraction incidence between the 2012 and 2020 publication cohorts remains after removing same-day clusters under four definitions; smaller clusters were not removed, so this does not show that clusters play no part in it. No stable difference in time to retraction between clusters and other notices was found.

## Declarations

**Competing interests.** The corresponding author is an editor of the journal to which this paper is submitted; handling by an independent editor is required: [OWNER TO CONFIRM: name of independent handling editor and exact wording].

**Funding.** [OWNER TO CONFIRM]

**Ethics.** Public database of retraction notices; no human participants. [OWNER TO CONFIRM: ethics statement wording]

**Use of AI.** [OWNER TO CONFIRM: wording on AI assistance in code and drafting]

**Author contributions.** [OWNER TO CONFIRM]

**Data and code availability.** Code, plan, hashes, derived result files and the OpenAlex year counts are in the study folder; the Retraction Watch file is not redistributed and is re-downloaded with the supplied script (file hash and date given). [OWNER TO CONFIRM: public repository address and archive DOI; Retraction Watch licence]

## References

"""
order = ['steen2013', 'nature2023', 'cgc_event', 'cgc_timing', 'rw_twice', 'bim', 'crossrefblog', 'openalex']
num = {k: i + 1 for i, k in enumerate(order)}
for k, i in num.items():
    TEXT = TEXT.replace('{' + k + '}', str(i))
TEXT += '\n'.join('%d. %s' % (i, REF[k]) for k, i in num.items()) + '\n'
open(os.path.join(R, 'manuscript.md'), 'w', encoding='utf-8', newline='\n').write(TEXT)
print(len(ABSTRACT.split()), 'abstract words')
