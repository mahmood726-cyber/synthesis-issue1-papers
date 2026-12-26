"""Post hoc analyses P1 to P3 (see PROTOCOL_POSTHOC_2.md). usage: python posthoc.py <datadir> <results.json> <out.json>"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import wilson, dep_any, join_records
D, resf, out = sys.argv[1:4]
R = json.load(open(resf, encoding='utf8'))
members = [x['member'] for x in R['publishers']]; names = {x['member']: x['name'] for x in R['publishers']}
P1 = {m: {} for m in members}; overall = {}
for y in range(2016, 2026):
    pm = json.load(open(f'{D}/pm_{y}.json', encoding='utf8')); cr = json.load(open(f'{D}/cr_{y}.json', encoding='utf8'))
    found = [r for r in join_records(pm, cr) if r[2] is not None]
    for m in members:
        sub = [r for r in found if r[2]['member'] == m]; k = sum(dep_any(r[2]) for r in sub); n = len(sub); lo, hi = wilson(k, n)
        P1[m][y] = {'k': k, 'n': n, 'p': (k / n if n else None), 'lo': lo, 'hi': hi}
c = R['classes']; fnd = R['flow']['found_in_crossref']
P2 = {'records_zero_publishers': c['records_in_zero'], 'records_lt5_publishers': c['records_in_lt5'], 'found': fnd,
      'share_zero': c['records_in_zero'] / fnd, 'share_lt5': c['records_in_lt5'] / fnd}
tc22 = next(t for t in R['time_course'] if t['year'] == 2022)
P3 = {'frozen_2022_sample_overall': {k: tc22[k] for k in ('k', 'n', 'p', 'lo', 'hi')},
      'frozen_2022_sample_top4': tc22['top4'], 'pilot_2022_census_overall': {'k': 2796, 'n': 18775, 'p': 2796 / 18775},
      'pilot_2022_census_top4': {'297': {'k': 1028, 'n': 4577}, '78': {'k': 74, 'n': 3744}, '311': {'k': 22, 'n': 1331}, '276': {'k': 274, 'n': 1535}}}
json.dump({'names': names, 'P1': P1, 'P2': P2, 'P3': P3}, open(out, 'w', encoding='utf8'), indent=1)
print('ok')
