"""Step 2 of the frozen run: link completeness (primary estimand 1) and the prevalence-aware matcher benchmark (primary estimand 2).
usage: python -I code/analyse.py <data_dir> <results_dir> <ctg_snapshot_date YYYY-MM-DD> [--folds 10] [--seeds 3] [--boot 1000]
reads <data_dir>/ctis.parquet, candidates.parquet, gold.json ; writes <results_dir>/results.json and <data_dir>/unlinked_best.parquet
Frozen: covered by PROTOCOL.sha256."""
import json
import os
import sys

import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import roc_auc_score

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import (SEED, implied_prevalence, kfold_ids, operating_curve, operating_point, pi_star, precision_at, time_split, wilson)

PIS = (0.1, 0.2, 0.3, 0.5, 0.7, 0.9)
PRIMARY_SPEC, PRIMARY_GOLD, PI_REF = "title+sponsor+year", "gU", 0.5
SPECS = {"title_only": ["t_all"], "title_jaccard": ["t_jac"], "title_multi": ["t_all", "t_brief", "t_off", "t_main", "t_short"],
         "title+sponsor": ["t_all", "t_main", "t_short", "t_brief", "sponsor"],
         "title+sponsor+year": ["t_all", "t_main", "t_short", "t_brief", "sponsor", "ymatch", "ymiss"],
         "title+sponsor+year2": ["t_all", "t_main", "t_short", "t_brief", "sponsor", "y2", "ymiss"]}


def prop(k, n):
    lo, hi = wilson(k, n)
    return dict(k=int(k), n=int(n), p=(k / n if n else float("nan")), lo=lo, hi=hi)


# ------------------------------------------------------------------ part 1: completeness
def completeness(C, gold, snapshot):
    sets = {n: {b for a, b in gold[n]} for n in ("A", "B", "C")}
    C = C.copy()
    C["inA"] = C.ct.isin(sets["A"])
    C["inB"] = C.ct.isin(sets["B"])
    C["inC"] = C.ct.isin(sets["C"])
    C["ctg_side"] = C.inA | C.inC          # CT.gov record cites the CTIS number or the transitioned EudraCT number
    C["ctis_side"] = C.inB                  # CTIS record lists the NCT number
    C["any"] = C.ctg_side | C.ctis_side
    n = len(C)
    out = dict(n_ctis=n, primary=prop(C["any"].sum(), n), ctis_lists_nct=prop(C.ctis_side.sum(), n), ctg_cites_ctis=prop(C.ctg_side.sum(), n),
               route_A_only_cites_ctis_number=prop(C.inA.sum(), n), route_C_eudract=prop(C.inC.sum(), n),
               direction=dict(both=int((C.ctg_side & C.ctis_side).sum()), ctis_only=int((C.ctis_side & ~C.ctg_side).sum()),
                              ctg_only=int((C.ctg_side & ~C.ctis_side).sum()), none=int((~C["any"]).sum())),
               unlinked=int((~C["any"]).sum()))

    def strata(col, minn=1):
        rows = []
        for key, g in C.groupby(col, dropna=False):
            if len(g) < minn:
                continue
            rows.append(dict(level=str(key), n=len(g), any=prop(g["any"].sum(), len(g)), ctis_lists_nct=prop(g.ctis_side.sum(), len(g)), ctg_cites_ctis=prop(g.ctg_side.sum(), len(g)),
                             both=int((g.ctg_side & g.ctis_side).sum())))
        return rows
    C["multinational"] = np.where(C.n_countries > 1, "2 or more countries", "1 country")
    out["by_decision_year"] = strata("decision_year")
    out["by_sponsor_class"] = strata("sponsor_class")
    out["by_phase_group"] = strata("phase_group")
    out["by_multinational"] = strata("multinational")
    elig = C[(C.decision_date.notna()) & (C.decision_date <= snapshot)]
    pre26 = C[(C.decision_year <= 2025)]
    out["sensitivity"] = dict(authorised_on_or_before_snapshot=dict(n=len(elig), any=prop(elig["any"].sum(), len(elig))),
                              authorised_2025_or_earlier=dict(n=len(pre26), any=prop(pre26["any"].sum(), len(pre26))),
                              excluding_route_C=prop((C.inA | C.inB).sum(), n))
    out["snapshot_date"] = snapshot
    return out, C


# ------------------------------------------------------------------ part 2: matcher
def add_features(F):
    F = F.copy()
    F["ymatch"] = (F.dyear.abs() <= 1).astype(float)
    F["ymiss"] = F.dyear.isna().astype(float)
    F["y2"] = (F.dyear.abs() <= 2).astype(float)
    return F


def best_rows(df, gcol):
    """Per trial: best-scoring candidate (positive) and best-scoring candidate with all known twins removed (negative)."""
    d = df.sort_values(["ct", "s"], ascending=[True, False], kind="mergesort")
    pos = d.groupby("ct", sort=True).head(1).set_index("ct")
    neg = d[~d[gcol]].groupby("ct", sort=True).head(1).set_index("ct")
    return pos, neg


def fit(F, trials, gcol, cols):
    tr = F[F.ct.isin(trials)]
    return LogisticRegression(C=10, max_iter=3000).fit(tr[cols].fillna(0).values, tr[gcol].values)


def score_trials(F, m, cols, trials, gcol):
    d = F[F.ct.isin(trials)].copy()
    d["s"] = m.decision_function(d[cols].fillna(0).values)
    pos, neg = best_rows(d, gcol)
    ids = sorted(trials)
    # trials without any candidate row in the block (cannot happen with top-50) or with all candidates gold: negative = -inf (no false positive possible)
    P = pos.reindex(ids)
    N = neg.reindex(ids)
    if P.s.isna().any():
        raise ValueError("trials without candidate rows: %d" % int(P.s.isna().sum()))
    return pd.DataFrame(dict(ct=ids, pos_s=P.s.values, pos_ok=P[gcol].fillna(False).astype(bool).values, neg_s=N.s.fillna(-1e9).values))


def crossfit(F, gold_trials, gcol, cols, seed, k):
    fold = kfold_ids(gold_trials, k, SEED + seed)
    parts = []
    for f in range(k):
        test = {t for t, v in fold.items() if v == f}
        train = set(gold_trials) - test
        m = fit(F, train, gcol, cols)
        parts.append(score_trials(F, m, cols, test, gcol))
    return pd.concat(parts, ignore_index=True)


def summarise(S, pis=PIS, recall_target=0.8):
    ths, tpr, wrong, fpr = operating_curve(S.pos_s.values, S.pos_ok.values, S.neg_s.values)
    op = operating_point(ths, tpr, wrong, fpr, recall_target)
    out = dict(n=len(S), top1_correct=float(S.pos_ok.mean()))
    eff = np.where(S.pos_ok.values, S.pos_s.values, -1e9)
    out["auc_pos_vs_removed"] = float(roc_auc_score(np.r_[np.ones(len(S)), np.zeros(len(S))], np.r_[eff, S.neg_s.values]))
    if op is None:
        out.update(reached=False)
        return out, (ths, tpr, wrong, fpr)
    out.update(reached=True, threshold=op["threshold"], recall=op["tpr"], wrong_rate=op["wrong"], removal_fpr=op["fpr"],
               precision_at_pi={str(p): float(precision_at(p, op["tpr"], op["wrong"], op["fpr"])) for p in pis},
               pi_star_090=pi_star(op["tpr"], op["wrong"], op["fpr"], 0.9), pi_star_080=pi_star(op["tpr"], op["wrong"], op["fpr"], 0.8))
    # recall at precision >= 0.9 for each pi
    r90 = {}
    for p in pis:
        P = precision_at(p, tpr, wrong, fpr)
        ok = np.where(P >= 0.9)[0]
        r90[str(p)] = float(tpr[ok.max()]) if len(ok) else 0.0      # lowest threshold still meeting precision 0.9 gives the highest recall
    out["recall_at_precision_090_by_pi"] = r90
    # literal (prevalence 1, no removal): precision of top-1 among all trials ranked by score at recall >= 0.8
    order = np.argsort(-S.pos_s.values, kind="mergesort")
    cs = np.cumsum(S.pos_ok.values[order])
    kk = np.where(cs >= recall_target * len(S))[0]
    out["literal_precision_at_recall_080"] = float(cs[kk.min()] / (kk.min() + 1)) if len(kk) else float("nan")
    return out, (ths, tpr, wrong, fpr)


def boot_ci(S, B, seed, stat, **kw):
    rng = np.random.default_rng(SEED + seed)
    n = len(S)
    pos_s, pos_ok, neg_s = S.pos_s.values, S.pos_ok.values, S.neg_s.values
    vals = []
    for _ in range(B):
        i = rng.integers(0, n, n)
        ths, tpr, wrong, fpr = operating_curve(pos_s[i], pos_ok[i], neg_s[i])
        op = operating_point(ths, tpr, wrong, fpr, 0.8)
        vals.append(stat(op, ths, tpr, wrong, fpr) if op else np.nan)
    v = np.array(vals, float)
    return [float(np.nanpercentile(v, 2.5)), float(np.nanpercentile(v, 97.5))]


def main(argv):
    opts = {"--folds": 10, "--seeds": 3, "--boot": 1000}
    for o in list(opts):
        if o in argv:
            i = argv.index(o)
            opts[o] = int(argv[i + 1])
            del argv[i:i + 2]
    data_dir, res_dir, snapshot = argv[:3]
    K, NS, B = opts["--folds"], opts["--seeds"], opts["--boot"]
    C = pd.read_parquet(os.path.join(data_dir, "ctis.parquet"))
    F = add_features(pd.read_parquet(os.path.join(data_dir, "candidates.parquet")))
    gold = {k: [tuple(x) for x in v] for k, v in json.load(open(os.path.join(data_dir, "gold.json"))).items()}
    res = dict(settings=dict(folds=K, seeds=NS, boot=B, pis=list(PIS), seed=SEED, primary_spec=PRIMARY_SPEC, primary_gold=PRIMARY_GOLD, pi_reference=PI_REF))
    comp, Cc = completeness(C, gold, snapshot)
    res["completeness"] = comp
    print("completeness done", comp["primary"], flush=True)
    gsets = {"gA": {b for a, b in gold["A"]}, "gB": {b for a, b in gold["B"]}, "gC": {b for a, b in gold["C"]}}
    gsets["gU"] = gsets["gA"] | gsets["gB"] | gsets["gC"]
    res["matcher"] = dict(n_gold_trials=len(gsets["gU"]), n_unlinked=len(set(C.ct) - gsets["gU"]),
                          gold_trials_with_twin_in_block=int(F[F.gU].ct.nunique()), gold_trials_without_twin_in_block=int(len(gsets["gU"] - set(F[F.gU].ct))))
    # ---- main grid: specs x seeds on union gold
    grid = {}
    primary_S = None
    for spec, cols in SPECS.items():
        per_seed = []
        for sd in range(NS):
            S = crossfit(F, sorted(gsets[PRIMARY_GOLD]), PRIMARY_GOLD, cols, sd, K)
            sm, _ = summarise(S)
            per_seed.append(sm)
            if spec == PRIMARY_SPEC and sd == 0:
                primary_S = S
        grid[spec] = dict(seeds=per_seed)
        print("spec", spec, "done", flush=True)
    res["matcher"]["grid_union_gold"] = grid
    # ---- primary with bootstrap
    sm, (ths, tpr, wrong, fpr) = summarise(primary_S)
    pr = dict(summary=sm)
    pr["ci_precision_at_pi_ref"] = boot_ci(primary_S, B, 1, lambda op, *a: float(precision_at(PI_REF, op["tpr"], op["wrong"], op["fpr"])))
    pr["ci_precision_at_pi_0.2"] = boot_ci(primary_S, B, 2, lambda op, *a: float(precision_at(0.2, op["tpr"], op["wrong"], op["fpr"])))
    pr["ci_pi_star_090"] = boot_ci(primary_S, B, 3, lambda op, *a: pi_star(op["tpr"], op["wrong"], op["fpr"], 0.9))
    pr["ci_removal_fpr"] = boot_ci(primary_S, B, 4, lambda op, *a: op["fpr"])
    res["matcher"]["primary"] = pr
    # ---- other gold definitions (primary spec and title_only, seed 0)
    gd = {}
    for gc in ("gA", "gB", "gC"):
        for spec in ("title_only", PRIMARY_SPEC):
            S = crossfit(F, sorted(gsets[gc]), gc, SPECS[spec], 0, K)
            gd["%s|%s" % (gc, spec)] = summarise(S)[0]
    res["matcher"]["other_gold_definitions"] = gd
    # ---- strata at the global operating threshold
    thr = sm["threshold"]
    S = primary_S.merge(C[["ct", "sponsor_class", "phase_group"]], on="ct")
    strata = []
    for col in ("sponsor_class", "phase_group"):
        for key, g in S.groupby(col):
            if len(g) < 200:
                continue
            ok = g.pos_ok.values
            t = float(((g.pos_s.values >= thr) & ok).mean()); w = float(((g.pos_s.values >= thr) & ~ok).mean()); f = float((g.neg_s.values >= thr).mean())
            eff = np.where(ok, g.pos_s.values, -1e9)
            auc = float(roc_auc_score(np.r_[np.ones(len(g)), np.zeros(len(g))], np.r_[eff, g.neg_s.values]))
            strata.append(dict(by=col, level=str(key), n=len(g), recall=t, wrong_rate=w, removal_fpr=f, auc=auc,
                               precision_at_pi={str(p): float(precision_at(p, t, w, f)) for p in (0.2, 0.5)}))
    res["matcher"]["strata_at_global_threshold"] = strata
    # ---- time-based split (train on earlier decision dates, threshold fixed on training scores)
    dates = {r.ct: r.decision_date for r in C.itertuples() if r.ct in gsets["gU"] and r.decision_date}
    cut, tr_ids, te_ids = time_split(dates, 0.7)
    cols = SPECS[PRIMARY_SPEC]
    m = fit(F, tr_ids, PRIMARY_GOLD, cols)
    Str = score_trials(F, m, cols, tr_ids, PRIMARY_GOLD)
    Ste = score_trials(F, m, cols, te_ids, PRIMARY_GOLD)
    th_tr, tp_tr, wr_tr, fp_tr = operating_curve(Str.pos_s.values, Str.pos_ok.values, Str.neg_s.values)
    op_tr = operating_point(th_tr, tp_tr, wr_tr, fp_tr, 0.8)
    sm_te, _ = summarise(Ste)
    t_fixed = op_tr["threshold"]
    t = float(((Ste.pos_s.values >= t_fixed) & Ste.pos_ok.values).mean()); w = float(((Ste.pos_s.values >= t_fixed) & ~Ste.pos_ok.values).mean()); f = float((Ste.neg_s.values >= t_fixed).mean())
    res["matcher"]["time_split"] = dict(cutoff_date=cut, n_train=len(tr_ids), n_test=len(te_ids), test_oracle=sm_te,
                                        train_threshold_fixed=dict(threshold=t_fixed, train_recall=op_tr["tpr"], test_recall=t, test_wrong_rate=w, test_removal_fpr=f,
                                                                   precision_at_pi={str(p): float(precision_at(p, t, w, f)) for p in PIS}))
    # ---- implied prevalence among unlinked trials (final model on all gold trials; threshold from the cross-fitted primary run)
    unl = sorted(set(C.ct) - gsets["gU"])
    mfin = fit(F, gsets["gU"], PRIMARY_GOLD, cols)
    U = F[F.ct.isin(unl)].copy()
    U["s"] = mfin.decision_function(U[cols].fillna(0).values)
    ub = U.sort_values(["ct", "s"], ascending=[True, False], kind="mergesort").groupby("ct").head(1)
    ub[["ct", "nct", "s"]].to_parquet(os.path.join(data_dir, "unlinked_best.parquet"))
    q = float((ub.s.values >= thr).mean())
    pi_hat = implied_prevalence(q, sm["recall"], sm["removal_fpr"])
    rng = np.random.default_rng(SEED + 9)
    us = ub.s.values
    bs = []
    for _ in range(B):
        i = rng.integers(0, len(primary_S), len(primary_S))
        Sb = primary_S.iloc[i]
        ths_b, tp_b, wr_b, fp_b = operating_curve(Sb.pos_s.values, Sb.pos_ok.values, Sb.neg_s.values)
        op = operating_point(ths_b, tp_b, wr_b, fp_b, 0.8)
        if not op:
            continue
        qb = float((us[rng.integers(0, len(us), len(us))] >= op["threshold"]).mean())
        bs.append(implied_prevalence(qb, op["tpr"], op["fpr"]))
    bs = np.array(bs, float)
    res["matcher"]["implied_prevalence"] = dict(n_unlinked=len(unl), n_above_threshold=int((ub.s.values >= thr).sum()), share_above=q, threshold=thr,
                                                recall=sm["recall"], removal_fpr=sm["removal_fpr"], pi_hat=pi_hat, ci=[float(np.nanpercentile(bs, 2.5)), float(np.nanpercentile(bs, 97.5))],
                                                precision_at_pi_hat=float(precision_at(pi_hat, sm["recall"], sm["wrong_rate"], sm["removal_fpr"])) if np.isfinite(pi_hat) else None)
    os.makedirs(res_dir, exist_ok=True)
    with open(os.path.join(res_dir, "results.json"), "w", encoding="utf-8") as fh:
        json.dump(res, fh, indent=1, default=lambda o: float(o) if isinstance(o, (np.floating, np.integer)) else str(o))
    print("written results.json")


if __name__ == "__main__":
    main(sys.argv[1:])
