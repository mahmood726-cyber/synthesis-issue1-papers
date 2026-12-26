"""Step 1 of the frozen run: build the CTIS table, the CT.gov candidate pool, the gold links (routes A, B, C) and the top-50 candidate
features for every CTIS trial. No labels are used as features.
usage: python -I code/prepare.py <ctis_raw_dir> <aact_tables_dir> <out_dir> <results_dir> [--limit N]
  ctis_raw_dir : ctis_list.json and ctis_ret*.jsonl (public CTIS API pulls, see code/killtest_scripts/ctis_*.py)
  aact_tables_dir : folder holding AACT flat files studies.txt, sponsors.txt, id_information.txt (pipe-delimited, quoted)
Frozen: covered by PROTOCOL.sha256."""
import glob
import json
import os
import sys

import numpy as np
import pandas as pd

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (RE_EU3, RE_EU4, TOPK, build_gold, jaccard, norm, parse_dmy, phase_group, sponsor_class, sponsor_norm, typo_candidates)


def load_ctis(raw_dir, limit=None):
    L = {r["ctNumber"]: r for r in json.load(open(os.path.join(raw_dir, "ctis_list.json"), encoding="utf-8"))}
    R = {}
    for fn in sorted(glob.glob(os.path.join(raw_dir, "ctis_ret*.jsonl"))):
        for line in open(fn, encoding="utf-8"):
            try:
                r = json.loads(line)
            except Exception:
                continue
            R[r["ct"]] = r
    missing = [c for c in L if c not in R]
    if missing:
        raise SystemExit("CTIS trials listed but not retrieved: %d (first: %s)" % (len(missing), missing[:3]))
    cts = sorted(L)
    if limit:
        cts = cts[:limit]
    rows, nct_field, eudract_of = [], {}, {}
    for c in cts:
        l, r = L[c], R[c]
        titles = []
        for t in (r.get("full"), r.get("pub"), r.get("short"), l.get("ctTitle")):
            if t and t not in titles:
                titles.append(t)
        sec = r.get("addreg") or {}
        nct = ((sec.get("nctNumber") or {}).get("number")) if isinstance(sec, dict) else None
        nct = nct.strip() if isinstance(nct, str) and nct.strip() else None
        st = r.get("start") or ""
        try:
            sy = int(st[:4])
        except ValueError:
            sy = None
        dd = parse_dmy(l.get("decisionDateOverall"))
        if sy is None and dd is not None:
            sy = dd.year
        eu = r.get("eudract") or {}
        nct_field[c] = nct
        eudract_of[c] = (eu.get("eudraCtCode") or "").strip() or None
        rows.append(dict(ct=c, titles_full=" ".join(titles), title_main=norm(r.get("full") or r.get("pub") or l.get("ctTitle")), title_short=norm(r.get("short")),
                         sponsor=sponsor_norm(l.get("sponsor")), sponsor_raw=l.get("sponsor"), sponsor_type=l.get("sponsorType"), sponsor_class=sponsor_class(l.get("sponsorType")),
                         phase_raw=l.get("trialPhase"), phase_group=phase_group(l.get("trialPhase")), enrol=l.get("totalNumberEnrolled"), start_year=sy,
                         decision_date=dd.isoformat() if dd else None, decision_year=dd.year if dd else None, n_countries=len(l.get("trialCountries") or []),
                         ctis_nct=nct, eudract=eudract_of[c]))
    C = pd.DataFrame(rows)
    C["title_all"] = [norm(t) for t in C.titles_full]
    return C, nct_field, eudract_of


def load_aact(aact_dir):
    import duckdb
    con = duckdb.connect()
    q = lambda f: "read_csv('%s', delim='|', header=true, quote='\"', escape='\"', all_varchar=true)" % os.path.join(aact_dir, f).replace("\\", "/")
    G = con.execute("""with lead as (select nct_id, min(name) as lead from %s where lead_or_collaborator = 'lead' group by nct_id)
        select s.nct_id, s.brief_title, s.official_title, s.start_date, s.study_type, s.enrollment, s.phase, l.lead
        from %s s left join lead l using (nct_id) where s.study_type = 'INTERVENTIONAL'""" % (q("sponsors.txt"), q("studies.txt"))).df()
    all_n = con.execute("select count(*) from %s" % q("studies.txt")).fetchone()[0]
    idi = con.execute("""select nct_id, trim(id_value) as id_value from %s
        where regexp_matches(trim(id_value), '^20[0-9]{2}-[0-9]{6}-[0-9]{2}(-[0-9]{2})?$')""" % q("id_information.txt")).df()
    return G, idi, all_n


def main(argv):
    limit = None
    if "--limit" in argv:
        i = argv.index("--limit")
        limit = int(argv[i + 1])
        del argv[i:i + 2]
    raw_dir, aact_dir, out_dir, res_dir = argv[:4]
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(res_dir, exist_ok=True)
    C, nct_field, eudract_of = load_ctis(raw_dir, limit)
    print("ctis trials", len(C), flush=True)
    G, idi, n_studies_all = load_aact(aact_dir)
    G["sy"] = pd.to_numeric(G.start_date.str[:4], errors="coerce")
    G["t_all"] = [norm((a or "") + " " + (b or "")) for a, b in zip(G.brief_title, G.official_title)]
    G["t_brief"] = [norm(a) for a in G.brief_title]
    G["t_off"] = [norm(a) for a in G.official_title]
    G["sp"] = [sponsor_norm(x) for x in G.lead]
    print("ctg interventional", len(G), "of", n_studies_all, "records", flush=True)
    pool = set(G.nct_id)
    gold = build_gold(zip(idi.nct_id, idi.id_value), nct_field, eudract_of, pool)
    U = gold["A"] | gold["B"] | gold["C"]
    ctis_set = set(C.ct)
    mult = pd.Series([b for a, b in U]).value_counts()
    summary = dict(n_ctis=len(C), n_ctg_interventional=len(G), n_ctg_all=int(n_studies_all), limit=limit,
                   pairs=dict(A=len(gold["A"]), B=len(gold["B"]), C=len(gold["C"]), union=len(U)),
                   trials=dict(A=len({b for a, b in gold["A"]}), B=len({b for a, b in gold["B"]}), C=len({b for a, b in gold["C"]}), union=len({b for a, b in U})),
                   A_cited_not_in_ctis_list=len(gold["A_not_in_list"]), A_cited_not_in_ctis_list_distinct_numbers=len({v for a, v in gold["A_not_in_list"]}),
                   typo_candidates_same_tail_other_year=typo_candidates(gold["A_not_in_list"], ctis_set),
                   pairs_outside_interventional_pool=dict(A=len(gold["A_out_of_pool"]), B=len(gold["B_out_of_pool"]), C=len(gold["C_out_of_pool"])),
                   ctis_trials_with_more_than_one_ctg_record=int((mult > 1).sum()),
                   ctis_declared_nct_any=int(C.ctis_nct.notna().sum()))
    # ---- candidates
    from sklearn.feature_extraction.text import TfidfVectorizer
    from sklearn.preprocessing import normalize
    tv = TfidfVectorizer(ngram_range=(1, 2), sublinear_tf=True, min_df=2, max_df=0.05, dtype=np.float32)
    tv.fit(list(G.t_all) + list(C.title_all))
    Xg = normalize(tv.transform(G.t_all)).tocsr()
    Xc = normalize(tv.transform(C.title_all)).tocsr()
    Xg_b = normalize(tv.transform(G.t_brief)).tocsr()
    Xg_o = normalize(tv.transform(G.t_off)).tocsr()
    Xc_m = normalize(tv.transform(C.title_main)).tocsr()
    Xc_s = normalize(tv.transform(C.title_short)).tocsr()
    sv = TfidfVectorizer(analyzer="char_wb", ngram_range=(3, 4), sublinear_tf=True, dtype=np.float32)
    sv.fit(list(G.sp.fillna("")) + list(C.sponsor))
    Sg = normalize(sv.transform(G.sp.fillna(""))).tocsr()
    Sc = normalize(sv.transform(C.sponsor)).tocsr()
    nct_arr, gsy = G.nct_id.values, G.sy.values
    TG = [set(t.split()) for t in G.t_all]
    TC = [set(t.split()) for t in C.title_all]
    k = min(TOPK, len(G) - 1)
    out = []
    for i0 in range(0, len(C), 100):
        i1 = min(i0 + 100, len(C))
        M = (Xc[i0:i1] @ Xg.T).toarray()
        top = np.argpartition(-M, k, axis=1)[:, :k]
        for r in range(i1 - i0):
            i, idx = i0 + r, top[r]
            sp = (Sc[i] @ Sg[idx].T).toarray().ravel()
            tb = (Xc[i] @ Xg_b[idx].T).toarray().ravel()
            to = (Xc[i] @ Xg_o[idx].T).toarray().ravel()
            tm = (Xc_m[i] @ Xg[idx].T).toarray().ravel()
            ts = (Xc_s[i] @ Xg_b[idx].T).toarray().ravel()
            for j, ix in enumerate(idx):
                dy = (C.start_year[i] - gsy[ix]) if (C.start_year[i] is not None and not pd.isna(C.start_year[i]) and not np.isnan(gsy[ix])) else np.nan
                out.append((C.ct[i], nct_arr[ix], float(M[r, ix]), float(tb[j]), float(to[j]), float(tm[j]), float(ts[j]), float(sp[j]), jaccard(TC[i], TG[ix]), dy))
        if (i0 // 100) % 20 == 0:
            print("candidates", i0, flush=True)
    F = pd.DataFrame(out, columns=["ct", "nct", "t_all", "t_brief", "t_off", "t_main", "t_short", "sponsor", "t_jac", "dyear"])
    for name in ("A", "B", "C"):
        F["g" + name] = [(a, b) in gold[name] for a, b in zip(F.nct, F.ct)]
    F["gU"] = F.gA | F.gB | F.gC
    summary["union_pairs_inside_top%d" % TOPK] = int(F.gU.sum())
    summary["union_trials_with_gold_inside_top%d" % TOPK] = int(F[F.gU].ct.nunique())
    F.to_parquet(os.path.join(out_dir, "candidates.parquet"))
    C.drop(columns=["title_all"]).to_parquet(os.path.join(out_dir, "ctis.parquet"))
    G.drop(columns=["t_all", "t_brief", "t_off", "sp"]).to_parquet(os.path.join(out_dir, "ctg.parquet"))
    with open(os.path.join(out_dir, "gold.json"), "w", encoding="utf-8") as fh:
        json.dump({n: sorted(gold[n]) for n in ("A", "B", "C")}, fh)
    with open(os.path.join(res_dir, "prep.json"), "w", encoding="utf-8") as fh:
        json.dump(summary, fh, indent=1)
    print(json.dumps(summary, indent=1))


if __name__ == "__main__":
    main(sys.argv[1:])
