"""Post hoc analysis P4 (see PROTOCOL_POSTHOC_3.md). usage: python posthoc3.py <datadir> <primary_year> <out.json>"""
import sys, os, json, random, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import dep_any, join_records, SEED
D, py, out = sys.argv[1], int(sys.argv[2]), sys.argv[3]
pm = json.load(open(f'{D}/pm_{py}.json', encoding='utf8')); cr = json.load(open(f'{D}/cr_{py}.json', encoding='utf8'))
cl = collections.defaultdict(lambda: [0, 0])
for pmid, v, c in join_records(pm, cr):
    if c is None:
        continue
    b = cl[(c['member'], v.get('journal') or '')]; b[0] += 1; b[1] += int(dep_any(c))
cl = list(cl.values()); G = len(cl); N = sum(b[0] for b in cl); K = sum(b[1] for b in cl)
if G == 0 or N == 0:
    raise SystemExit('no records')
rng = random.Random(SEED); B = 2000; ests = []
for _ in range(B):
    n = k = 0
    for _ in range(G):
        b = cl[rng.randrange(G)]; n += b[0]; k += b[1]
    ests.append(k / n)
ests.sort(); lo = ests[int(0.025 * B)]; hi = ests[int(0.975 * B) - 1]
m = sum(ests) / B; var = sum((e - m) ** 2 for e in ests) / (B - 1); p = K / N
deff = var / (p * (1 - p) / N)
json.dump({'clusters': G, 'n': N, 'k': K, 'p': p, 'lo': lo, 'hi': hi, 'resamples': B, 'seed': SEED, 'design_effect': deff,
           'clusters_with_deposit': sum(1 for b in cl if b[1] > 0)}, open(out, 'w', encoding='utf8'), indent=1)
print('ok')
