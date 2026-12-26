"""Amendment 1 to the frozen code (see PROTOCOL_POSTHOC_2.md): deterministic mapping of a 3-part CTIS-style number cited in a CT.gov record.
The frozen code/common.py kept one CTIS number per 3-part prefix, chosen by Python set iteration order (hash-randomised), so a citation such as
2022-502043-35 was attached to either the -00 or the -01 trial depending on the run. Here it is attached to every listed trial with that prefix.
Nothing else changes: apply() replaces common.build_gold; code/common.py itself is untouched."""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import common
from common import RE_EU3, RE_EU4, RE_EUDRACT, RE_NCT


def cited_ctis_numbers(value, ctis_set, ctis_by_3part):
    v = (value or "").strip()
    if RE_EU4.fullmatch(v):
        return [v] if v in ctis_set else []
    if RE_EU3.fullmatch(v):
        return list(ctis_by_3part.get(v, []))
    return []


def build_gold(idi_pairs, ctis_nct_field, eudract_of, nct_pool):
    ctis_set = set(ctis_nct_field)
    by3 = {}
    for c in sorted(ctis_set):
        if len(c) > 3:
            by3.setdefault(c[:-3], []).append(c)
    inv = {}
    for c, e in eudract_of.items():
        if e:
            inv.setdefault(e.strip(), []).append(c)
    A, C = set(), set()
    A_out_of_pool, A_not_in_list, C_out_of_pool = set(), set(), set()
    for n, v in idi_pairs:
        v = (v or "").strip()
        if RE_EU4.fullmatch(v) or RE_EU3.fullmatch(v):
            cs = cited_ctis_numbers(v, ctis_set, by3)
            if not cs:
                A_not_in_list.add((n, v))
            for c in cs:
                (A if n in nct_pool else A_out_of_pool).add((n, c))
        if RE_EUDRACT.fullmatch(v) and v in inv:
            for c in inv[v]:
                (C if n in nct_pool else C_out_of_pool).add((n, c))
    B, B_out_of_pool = set(), set()
    for c, n in ctis_nct_field.items():
        if n and RE_NCT.fullmatch(n):
            (B if n in nct_pool else B_out_of_pool).add((n, c))
    return dict(A=A, B=B, C=C, A_out_of_pool=A_out_of_pool, A_not_in_list=A_not_in_list, B_out_of_pool=B_out_of_pool, C_out_of_pool=C_out_of_pool)


def apply():
    common.build_gold = build_gold
