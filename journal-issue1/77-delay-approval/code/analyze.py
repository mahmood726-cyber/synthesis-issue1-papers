"""Usage: python analyze.py RECORDS.jsonl DRUGSFDA.json [--mode pilot|main] > aggregates.json
Aggregates only. Reports linkage categories, and (eligible-set) share approved in window, share with results.
Refuses mode=main unless PROTOCOL.sha256 verifies (frozen)."""
import json, sys, hashlib, os, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import link


def wilson(k, n, z=1.959964):
    if n == 0:
        return [None, None]
    p = k / n
    d = 1 + z * z / n
    c = (p + z * z / (2 * n)) / d
    h = z * ((p * (1 - p) / n + z * z / (4 * n * n)) ** .5) / d
    return [round(c - h, 4), round(c + h, 4)]


def run(records, fda_path, require_flag=False):
    fda = json.load(open(fda_path, encoding='utf-8'))['results']
    idx = link.build_index(fda)
    cats = collections.Counter()
    elig = []
    for line in open(records, encoding='utf-8'):
        s = json.loads(line)
        r = link.link_trial(s, idx, require_flag=require_flag)
        cats[r['category']] += 1
        cats['_all'] += 1
        if r['category'] not in ('NOT_ELIGIBLE', 'CBER_OUT_OF_SCOPE'):
            elig.append((s, r))
    n = len(elig)
    # eligible set = industry, one drug/biological experimental product or several (ambiguous kept in denominator)
    lower = sum(r['category'] == 'APPROVED_IN_WINDOW' for _, r in elig)
    unlinked = sum(r['category'] in ('NO_NAME_MATCH', 'NO_SPONSOR_MATCH', 'AMBIGUOUS_PRODUCT') for _, r in elig)
    res = sum(link.results_posted(s) for s, _ in elig)
    res2 = sum(link.results_within(s) for s, _ in elig)
    sing = [(s, r) for s, r in elig if r['category'] in ('APPROVED_IN_WINDOW', 'APPROVED_OUTSIDE_WINDOW')]
    out = {'categories': dict(cats), 'eligible': n,
           'approved_in_window_lower': lower, 'lower_share': round(lower / n, 4) if n else None,
           'lower_ci': wilson(lower, n),
           'upper_share': round((lower + unlinked) / n, 4) if n else None,
           'results_posted': res, 'results_posted_share': round(res / n, 4) if n else None,
           'results_within_2y30d': res2, 'results_within_share': round(res2 / n, 4) if n else None,
           'linked': len(sing),
           'linked_approved_in_window': lower,
           'linked_results_posted': sum(link.results_posted(s) for s, _ in sing),
           'strict_orig_in_window_lower': sum(bool(r.get('orig_in_window')) for _, r in elig),
           'linked_prior_orig': sum(bool(r.get('prior_orig')) for _, r in sing),
           'cross_linked': {
               'approved_and_results': sum(r['category'] == 'APPROVED_IN_WINDOW' and link.results_posted(s) for s, r in sing),
               'approved_no_results': sum(r['category'] == 'APPROVED_IN_WINDOW' and not link.results_posted(s) for s, r in sing),
               'not_approved_results': sum(r['category'] != 'APPROVED_IN_WINDOW' and link.results_posted(s) for s, r in sing),
               'not_approved_no_results': sum(r['category'] != 'APPROVED_IN_WINDOW' and not link.results_posted(s) for s, r in sing)}}
    return out


if __name__ == '__main__':
    mode = 'pilot'
    if '--mode' in sys.argv:
        mode = sys.argv[sys.argv.index('--mode') + 1]
    if mode == 'main':
        here = os.path.dirname(os.path.abspath(__file__))
        root = os.path.dirname(here)
        sums = {}
        for line in open(os.path.join(root, 'PROTOCOL.sha256'), encoding='utf-8'):
            h, f = line.split()
            sums[f.lstrip('*')] = h
        for f, h in sums.items():
            got = hashlib.sha256(open(os.path.join(root, f), 'rb').read()).hexdigest()
            if got != h:
                sys.exit(f'FROZEN FILE CHANGED: {f}')
    json.dump(run(sys.argv[1], sys.argv[2], require_flag=(mode == 'main')), sys.stdout, indent=1)
