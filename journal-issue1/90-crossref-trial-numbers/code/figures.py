"""Figures for study 90 (post-freeze, reads results/results.json only). usage: python figures.py <results.json> <outdir>"""
import sys, json, os
import matplotlib; matplotlib.use('Agg')
import matplotlib.pyplot as plt
R = json.load(open(sys.argv[1], encoding='utf8')); out = sys.argv[2]; os.makedirs(out, exist_ok=True)
short = lambda n: n if len(n) <= 30 else ' '.join(n.split(' ')[:2])
pubs = sorted(R['publishers'], key=lambda x: x['p'])
fig, ax = plt.subplots(figsize=(7.5, 0.34 * len(pubs) + 1.6))
for i, x in enumerate(pubs):
    ax.plot([100 * x['lo'], 100 * x['hi']], [i, i], color='#444444', lw=1.4)
    ax.plot(100 * x['p'], i, 'o', color='#1b6ca8', ms=5)
ax.set_yticks(range(len(pubs))); ax.set_yticklabels(['%s (n=%d)' % (short(x['name']), x['n']) for x in pubs], fontsize=8)
ax.set_xlabel('Deposited trial number in Crossref (%), Wilson 95% interval', fontsize=9); ax.set_xlim(-2, 102); ax.grid(axis='x', alpha=.3)
fig.tight_layout(); fig.savefig(os.path.join(out, 'fig1_publishers.png'), dpi=200); plt.close(fig)
tc = R['time_course']; yrs = [t['year'] for t in tc]
fig, ax = plt.subplots(figsize=(7, 4))
ax.errorbar(yrs, [100 * t['p'] for t in tc], yerr=[[100 * (t['p'] - t['lo']) for t in tc], [100 * (t['hi'] - t['p']) for t in tc]], fmt='o-', color='black', capsize=3, label='all publishers')
cols = ['#1b6ca8', '#c0392b', '#2e8b57', '#b8860b']
short = lambda n: n if len(n) <= 22 else ' '.join(n.split(' ')[:2])
names = {x['member']: short(x['name']) for x in R['publishers']}
for m, c in zip(R['top4_members'], cols):
    ys = [(t['year'], t['top4'][m]) for t in tc if t['top4'].get(m) and t['top4'][m]['n'] >= 20]
    ax.plot([a for a, b in ys], [100 * b['p'] for a, b in ys], 's--', color=c, ms=4, lw=1, label=names[m])
ax.set_xlabel('Publication year'); ax.set_ylabel('Deposited trial number (%)'); ax.set_xticks(yrs); ax.legend(fontsize=8); ax.grid(alpha=.3)
fig.tight_layout(); fig.savefig(os.path.join(out, 'fig2_time.png'), dpi=200); plt.close(fig)
print('figures written')
