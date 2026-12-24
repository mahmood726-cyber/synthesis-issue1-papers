"""Linkage of delay-record trials to Drugs@FDA approval events. Frozen rules (see PROTOCOL.md).
Pure functions; no network. Python 3.9+."""
import re, datetime as dt, collections

SALTS = set('''hydrochloride hcl dihydrochloride sodium potassium calcium magnesium mesylate maleate besylate tartrate
succinate sulfate sulphate phosphate acetate citrate fumarate bromide chloride dihydrate monohydrate hydrate disodium
hydrobromide lactate nitrate oxalate tosylate xinafoate propionate dipropionate furoate medoxomil axetil
pamoate stearate gluconate malate benzoate hemihydrate trihydrate anhydrous'''.split())
NOISE = set('''dose doses high low medium mid tablet tablets capsule capsules injection injections oral iv intravenous
subcutaneous sc infusion solution cream gel ointment extended release er xr sr er/xr arm group regimen cohort once
daily weekly monthly twice bid qd tid prefilled pen syringe vial inhaler spray suspension powder patch drops
film coated formulation form fixed treatment therapy open label blinded double single the of and or with plus
ophthalmic topical nasal otic inhalation inhaled intranasal transdermal oromucosal sublingual rectal vaginal intravitreal intrathecal intramuscular im implant lyophilized liquid concentrate emulsion lotion foam shampoo mist
vs versus mg mcg ug g ml iu units unit kg mg/kg part period stage low-dose high-dose'''.split())
CBER = re.compile(r'vaccin|immune globulin|immunoglobulin|igiv|ivig|toxoid|antivenom|plasma|albumin|'
                  r'coagulation factor|factor viii|factor ix|factor vii|fibrinogen|cell therapy|gene therapy|car-t|'
                  r'stem cell|allergen|antitoxin|blood', re.I)
PLACEBO = re.compile(r'placebo|vehicle|saline|sham|standard of care|standard care|usual care|best supportive|'
                     r'no treatment|no intervention|control|dummy|comparator', re.I)
LEGAL = set('''inc inc. ltd ltd. llc co co. corp corp. corporation company pharmaceuticals pharmaceutical pharma
therapeutics research development commercialization gmbh ag a/s sa plc usa us america americas laboratories
laboratory lp l.p. limited and of the group holdings biopharma biotech biopharmaceuticals international
biosciences sciences science global north & kg s.a. nv n.v. bv b.v. ab oy as'''.split())
# Fixed alias groups (frozen): corporate groups whose registry sponsor and FDA applicant names differ.
ALIASES = [
    {'hoffmann-la', 'roche', 'genentech', 'hoffmann'},
    {'janssen', 'johnson', 'ortho-mcneil', 'actelion'},
    {'merck', 'schering-plough', 'organon', 'msd'},
    {'sanofi', 'sanofi-aventis', 'genzyme', 'aventis'},
    {'novartis', 'sandoz', 'alcon'},
    {'glaxosmithkline', 'gsk', 'viiv', 'glaxo'},
    {'pfizer', 'wyeth', 'pharmacia', 'hospira', 'upjohn'},
    {'abbvie', 'abbott', 'allergan'},
    {'bristol-myers', 'squibb', 'celgene'},
    {'astrazeneca', 'medimmune'},
    {'takeda', 'shire', 'millennium'},
    {'daiichi', 'daiichi-sankyo'},
    {'eli', 'lilly'},
    {'boehringer', 'boehringer-ingelheim'},
    {'novo', 'novo-nordisk'},
    {'otsuka', 'otsuka-america'},
    {'astellas', 'agensys'},
    {'bayer', 'bayer-healthcare'},
]


def day(s):
    """Parse YYYY-MM-DD or YYYY-MM (month-only -> 15th, documented). Returns date or None."""
    if not s:
        return None
    s = s.strip()
    if len(s) == 7:
        s += '-15'
    try:
        return dt.date.fromisoformat(s[:10])
    except ValueError:
        return None


def fda_day(s):
    """Drugs@FDA YYYYMMDD -> date or None."""
    if len(s or '') != 8 or not s.isdigit():
        return None
    try:
        return dt.date(int(s[:4]), int(s[4:6]), int(s[6:]))
    except ValueError:
        return None


def add_years(d, n):
    try:
        return d.replace(year=d.year + n)
    except ValueError:  # 29 Feb
        return d.replace(year=d.year + n, day=28)


def norm_drug(name):
    """Normalised core of a drug/ingredient name. Returns '' when nothing usable."""
    s = (name or '').lower()
    s = re.sub(r'^(drug|biological|combination product|other)\s*:\s*', '', s)
    s = re.sub(r'\([^)]*\)', ' ', s)
    s = re.sub(r'\[[^\]]*\]', ' ', s)
    s = re.sub(r'\d+(\.\d+)?\s*(mg|mcg|µg|ug|g|ml|iu|units?|%|mg/kg|mg/ml)\b', ' ', s)
    s = re.sub(r'[^a-z0-9\- ]', ' ', s)
    toks = [t for t in s.split() if t not in NOISE and t not in SALTS and not t.isdigit()]
    return ' '.join(toks).strip()


def _alternates(name):
    """The name itself plus the content of any (...) or [...] in it."""
    alts = [name or '']
    for m in re.finditer(r'[\(\[]([^)\]]{3,60})[\)\]]', name or ''):
        alts.append(m.group(1))
    return alts


def drug_keys(name):
    """Match keys for a name (and its bracketed alternates): normalised core, and (for biologics)
    the core with a 4-letter biosimilar suffix removed."""
    keys = set()
    for a in _alternates(name):
        keys |= _keys1(a)
    return keys


def _keys1(name):
    c = norm_drug(name)
    if not c:
        return set()
    keys = {c}
    m = re.match(r'^(.*\S)-[a-z]{4}$', c)
    if m:
        keys.add(m.group(1))
    return keys


def sponsor_tokens(name):
    s = re.sub(r'[^a-z0-9\-/& ]', ' ', (name or '').lower())
    return [t for t in s.split() if t not in LEGAL and not t.isdigit()]


def sponsor_match(trial_sponsor, applicant):
    a, b = sponsor_tokens(trial_sponsor), sponsor_tokens(applicant)
    if not a or not b:
        return False
    if a[0] == b[0]:
        return True
    ta, tb = set(a), set(b)
    for g in ALIASES:
        if ta & g and tb & g:
            return True
    return False


def experimental_products(study):
    """Distinct product names from DRUG/BIOLOGICAL interventions used in EXPERIMENTAL arms
    (all arms if no arm has type EXPERIMENTAL), placebo-like names removed, plus other names.
    Returns list of name-lists, one per intervention (name + synonyms)."""
    m = study['protocolSection'].get('armsInterventionsModule', {})
    ivs = [i for i in m.get('interventions', []) if i.get('type') in ('DRUG', 'BIOLOGICAL')]
    arms = m.get('armGroups', [])
    exp = [a for a in arms if a.get('type') == 'EXPERIMENTAL']
    use = exp if exp else arms
    used = set()
    for a in use:
        used.update(a.get('interventionNames', []))
    out = []
    n_arms = len(arms)
    for i in ivs:
        names = [i['name']] + list(i.get('otherNames', []) or [])
        in_exp = (not arms) or any(_arm_has(a, i) for a in use)
        n_in = sum(_arm_has(a, i) for a in arms)
        in_noexp = any(_arm_has(a, i) for a in arms if a.get('type') != 'EXPERIMENTAL')
        if in_exp and not PLACEBO.search(i['name']):
            out.append({'names': names, 'in_noexp': in_noexp, 'in_all': n_arms >= 2 and n_in == n_arms})
    return out


def _arm_has(arm, iv):
    nm = iv['name'].lower()
    for u in arm.get('interventionNames', []):
        u = u.lower()
        if u.endswith(': ' + nm) or u == nm:
            return True
    return False


def distinct_products(prods):
    """Merge intervention entries whose key sets overlap (e.g. 'X 10 mg' and 'X 20 mg').
    Returns list of dict(keys, in_noexp, in_all)."""
    groups = []
    for p in prods:
        ks = set()
        for n in p['names']:
            ks |= drug_keys(n)
        if not ks:
            continue
        g = {'keys': ks, 'in_noexp': p['in_noexp'], 'in_all': p['in_all']}
        for h in [h for h in groups if h['keys'] & ks]:
            groups.remove(h)
            g['keys'] |= h['keys']
            g['in_noexp'] |= h['in_noexp']
            g['in_all'] |= h['in_all']
        groups.append(g)
    return groups


def study_product(groups):
    """The single studied product, or None if ambiguous. Products also given in a non-experimental arm
    (active comparator) or in every arm (background) are not the studied product."""
    if len(groups) == 1:
        return groups[0]
    cand = [g for g in groups if not (g['in_noexp'] or g['in_all'])]
    return cand[0] if len(cand) == 1 else None


def build_index(fda_results):
    """name key -> list of application dicts (NDA/BLA only, single-ingredient products only)."""
    idx = collections.defaultdict(list)
    for app in fda_results:
        num = app.get('application_number', '')
        if not (num.startswith('NDA') or num.startswith('BLA')):
            continue
        prods = app.get('products', [])
        ings = set()
        names = set()
        for p in prods:
            ai = p.get('active_ingredients', [])
            ings.add(tuple(sorted(norm_drug(x.get('name', '')) for x in ai)))
            if len(ai) == 1:
                names |= drug_keys(ai[0].get('name', ''))
                names |= drug_keys(p.get('brand_name', ''))
        # single-ingredient application only: every product has exactly one ingredient
        if not prods or any(len(t) != 1 for t in ings):
            continue
        events = []
        for s in app.get('submissions', []):
            if s.get('submission_status') != 'AP':
                continue
            d = fda_day(s.get('submission_status_date', ''))
            if not d:
                continue
            t = s.get('submission_type')
            if t == 'ORIG':
                events.append(('ORIG', d))
            elif t == 'SUPPL' and s.get('submission_class_code') == 'EFFICACY':
                events.append(('EFFICACY', d))
        rec = {'app': num, 'sponsor': app.get('sponsor_name', ''), 'events': events}
        for k in names:
            idx[k].append(rec)
    return idx


def link_trial(study, idx, window_years=2, require_flag=False):
    """Returns dict(category, ...). Categories (mutually exclusive, in this order):
    NOT_ELIGIBLE (not industry / no drug-biological experimental product / no cert date /
    flag not true when require_flag),
    CBER_OUT_OF_SCOPE (vaccine, immune globulin, plasma-derived, cell/gene product: not in Drugs@FDA),
    AMBIGUOUS_PRODUCT (>1 distinct experimental product),
    NO_NAME_MATCH (product name found in no NDA/BLA single-ingredient application),
    NO_SPONSOR_MATCH (name found but no applicant matches the trial sponsor),
    APPROVED_IN_WINDOW, APPROVED_OUTSIDE_WINDOW (matched application, no qualifying event in window)."""
    st = study['protocolSection']['statusModule']
    sp = study['protocolSection']['sponsorCollaboratorsModule']['leadSponsor']
    cert = day(st.get('dispFirstSubmitDate'))
    flag = study['protocolSection'].get('oversightModule', {}).get('isFdaRegulatedDrug')
    if sp.get('class') != 'INDUSTRY' or cert is None or (require_flag and flag is not True):
        return {'category': 'NOT_ELIGIBLE'}
    prods = experimental_products(study)
    groups = distinct_products(prods)
    if not groups:
        return {'category': 'NOT_ELIGIBLE'}
    if any(CBER.search(n) for p in prods for n in p['names']):
        return {'category': 'CBER_OUT_OF_SCOPE'}
    prod = study_product(groups)
    if prod is None:
        return {'category': 'AMBIGUOUS_PRODUCT'}
    apps = {}
    for k in prod['keys']:
        for r in idx.get(k, []):
            apps[r['app']] = r
    if not apps:
        return {'category': 'NO_NAME_MATCH'}
    matched = [r for r in apps.values() if sponsor_match(sp.get('name', ''), r['sponsor'])]
    if not matched:
        return {'category': 'NO_SPONSOR_MATCH'}
    end = add_years(cert, window_years)
    ev = [(t, d) for r in matched for (t, d) in r['events']]
    in_win = [(t, d) for (t, d) in ev if cert <= d <= end]
    prior_orig = any(t == 'ORIG' and d < cert for (t, d) in ev)
    return {'category': 'APPROVED_IN_WINDOW' if in_win else 'APPROVED_OUTSIDE_WINDOW',
            'prior_orig': prior_orig,
            'orig_in_window': any(t == 'ORIG' for (t, d) in in_win),
            'first_in_window_type': sorted(in_win, key=lambda x: x[1])[0][0] if in_win else None}


def results_posted(study):
    return bool(study['protocolSection']['statusModule'].get('resultsFirstSubmitDate'))


def results_within(study, years=2, grace_days=30):
    """Results first submitted no later than certification + `years` + grace_days."""
    st = study['protocolSection']['statusModule']
    cert, res = day(st.get('dispFirstSubmitDate')), day(st.get('resultsFirstSubmitDate'))
    if cert is None or res is None:
        return False
    return res <= add_years(cert, years) + dt.timedelta(days=grace_days)
