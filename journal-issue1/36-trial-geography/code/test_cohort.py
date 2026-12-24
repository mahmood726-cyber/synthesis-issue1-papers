"""Run: python -m pytest code -q  (uses the saved snapshot)."""
import copy
import build_cohort as b

NAMES, TREES = b.load_mesh()
INC, EXC = b.roots(b.INCLUDE, NAMES, TREES), b.roots(b.EXCLUDE, NAMES, TREES)
ID = {v: k for k, v in NAMES.items() if k.startswith("D")}


def q(*terms):
    return bool(b.qualifying([{"id": ID[t]} for t in terms], TREES, INC, EXC))


def test_condition_rule():
    assert q("Heart Failure") and q("Ischemic Stroke") and q("Pulmonary Arterial Hypertension") and q("Venous Thrombosis")
    for t in ("Pre-Eclampsia", "Retinal Vein Occlusion", "Retinal Artery Occlusion", "Migraine Disorders",
              "Heart Septal Defects", "Hypercholesterolemia", "Diabetes Mellitus, Type 2", "Varicose Veins"):
        assert not q(t), t
    assert q("Pre-Eclampsia", "Heart Failure")


def test_eligibility():
    s = {"protocolSection": {"identificationModule": {"nctId": "x"},
         "designModule": {"studyType": "INTERVENTIONAL", "phases": ["PHASE3"], "designInfo": {"allocation": "RANDOMIZED"},
                          "enrollmentInfo": {"type": "ACTUAL", "count": 5}},
         "sponsorCollaboratorsModule": {"leadSponsor": {"class": "INDUSTRY"}},
         "statusModule": {"overallStatus": "COMPLETED", "startDateStruct": {"date": "2015-12"}}}}
    assert b.base_fail(s) is None and b.period(s) == "P1" and not b.has_country(s)
    t = copy.deepcopy(s)
    t["protocolSection"]["designModule"]["enrollmentInfo"]["count"] = 0
    assert b.base_fail(t) == "actual enrolment 0"
    t["protocolSection"]["designModule"]["enrollmentInfo"]["type"] = "ESTIMATED"
    assert b.base_fail(t) is None
    for date, per in (("2021-01-01", "P2"), ("2018-06", "figure_only"), ("2025-01", None), ("", None)):
        t["protocolSection"]["statusModule"]["startDateStruct"]["date"] = date
        assert b.period(t) == per
