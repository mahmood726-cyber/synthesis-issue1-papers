"""Data-integrity check (not a frozen analysis; see DEVIATIONS.md). Compares the frozen 2022 sample pull with the pre-freeze pilot census pull
of the same year (pilot files kept in data/pilot_2022/, git-ignored): (a) is the deposit status of every sampled DOI identical in both pulls;
(b) why does the sample cell for Elsevier differ from the pilot census (journal clustering of deposits).
usage: python integrity_check.py <datadir> <out.json>"""
import sys, os, json, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import dep_any
D, out = sys.argv[1:3]
ld = lambda f: json.load(open(f'{D}/{f}', encoding='utf8'))
cn, co, pmn, pmo = ld('cr_2022.json'), ld('pilot_2022/cr_2022.json'), ld('pm_2022.json'), ld('pilot_2022/pm_2022.json')
sample = [d for d in cn]
both = [(cn[d], co.get(d)) for d in sample]
R = {'sample_dois': len(sample), 'same_pmids_as_pilot': set(pmn) == set(pmo),
     'found_in_both': sum(1 for a, b in both if a is not None and b is not None),
     'not_found_in_both': sum(1 for a, b in both if a is None and b is None), 'found_in_one_only': sum(1 for a, b in both if (a is None) != (b is None)),
     'status_same_deposited': sum(1 for a, b in both if a and b and dep_any(a) and dep_any(b)),
     'status_same_not_deposited': sum(1 for a, b in both if a and b and not dep_any(a) and not dep_any(b)),
     'status_changed': sum(1 for a, b in both if a and b and dep_any(a) != dep_any(b)), 'member_changed': sum(1 for a, b in both if a and b and a['member'] != b['member'])}
doi2j = {v['doi']: v['journal'] for v in pmo.values() if v['doi']}
j = collections.Counter(doi2j[d] for d, c in co.items() if c and c['member'] == '78' and dep_any(c) and d in doi2j)
el_all = [d for d, c in co.items() if c and c['member'] == '78']
R['pilot_elsevier'] = {'records': len(el_all), 'deposits': sum(j.values()), 'top_journal_deposits': j.most_common(1)[0][1] if j else 0,
                       'journals_with_deposit': len(j)}
el_s = [d for d in sample if cn[d] and cn[d]['member'] == '78']
R['sample_elsevier'] = {'records': len(el_s), 'deposits': sum(dep_any(cn[d]) for d in el_s)}
json.dump(R, open(out, 'w'), indent=1); print(R)
