from extract import measure_rows
from rules import (BASELINE_FRAME, NOT_AN_ARM, convert, follow_up, level_ok, listed_n, outcomes_in, pooled_sd, populations, setting, states_change,
                   value_type)


def test_outcome_matching():
    assert outcomes_in("Change in Seated Systolic Blood Pressure", "") == ["SBP"]
    assert outcomes_in("Systolic and Diastolic Blood Pressure", "") == []
    assert outcomes_in("Systolic and Diastolic Blood Pressure", "Diastolic") == ["DBP"]
    assert outcomes_in("Blood pressure (systolic and diastolic)", "Diastolic BP") == ["DBP"]
    assert outcomes_in("Pulmonary artery systolic pressure", "") == []
    assert outcomes_in("Percentage of participants with HbA1c below 7", "") == []
    assert outcomes_in("LDL particle size", "") == []
    assert outcomes_in("Distance in the 6-Minute Walk Test", "") == ["WALK"]


def test_types_units_time():
    assert value_type("Percent Change From Baseline in LDL-C", "", "percent change") == "percent change"
    assert value_type("Change From Baseline in HbA1c", "", "percentage of HbA1c") == "change"
    assert value_type("HbA1c", "Baseline", "%") == "baseline"
    assert value_type("Systolic blood pressure at week 12", "", "mmHg") == "value"
    assert convert("SBP", "value", "Millimeters of mercury (mm Hg)") == ("mmHg", 1.0)
    assert convert("LDL", "value", "mmol/L") == ("mg/dL", 38.67)
    assert convert("HBA1C", "change", "mmol/mol")[0] == "%-points"
    assert convert("WALK", "change", "minutes") is None
    assert follow_up("", "Baseline and Week 24") == "13 to 26 weeks"
    assert follow_up("Week 8", "up to 1 year") == "up to 12 weeks"


def test_population_and_pooling():
    assert populations(["Pulmonary Arterial Hypertension"]) == ["Pulmonary hypertension"]
    assert populations(["Type 2 Diabetes Mellitus", "Hypertension"]) == ["Hypertension", "Diabetes"]
    assert abs(pooled_sd([(11, 2.0), (21, 2.0)]) - 2.0) < 1e-12


def test_amendment_1():
    assert listed_n("Week 24 (n=21, 12)", [1.0, 2.0]) == [21, 12]
    assert listed_n("Week 20 (n=19,37,38)", [1.0, 2.0, 3.0, None]) == [19, 37, 38, None]
    assert listed_n("Week 20 (n=19)", [1.0, 2.0]) == []
    assert listed_n("Week 20", [1.0]) is None
    assert outcomes_in("Maximal Change From Baseline in Standing SBP", "") == []
    assert outcomes_in("Systolic Blood Pressure", "Minimum SBP: Baseline") == []
    assert value_type("Diastolic BP", "Week 0 (Baseline)", "mmHg") == "baseline"
    assert BASELINE_FRAME.search("Baseline") and not BASELINE_FRAME.search("Baseline, Week 12")
    assert NOT_AN_ARM.search("Before Nebivolol") and not NOT_AN_ARM.search("Placebo")
    assert follow_up("", "Month 3") == "up to 12 weeks"
    assert follow_up("", "at five months") == "13 to 26 weeks"
    assert populations(["High Blood Pressure"]) == ["Hypertension"]
    assert convert("SBP", "value", "mm mercury (Hg)") == ("mmHg", 1.0)
    assert convert("LDL", "value", "Millimole (MMOL)/L") == ("mg/dL", 38.67)
    assert convert("WALK", "value", "Distance (meters)") == ("m", 1.0)


def test_amendment_2():
    assert listed_n("Week 26 (n=208; n=196)", [1.0, 2.0]) == [208, 196]
    assert listed_n("Week 26 (n=208 and 196)", [1.0, 2.0]) == []
    assert outcomes_in("Change in Lipids: LDL Cholesterol and Triglycerides", "Triglycerides (24 weeks)") == []
    assert outcomes_in("Change in LDL Cholesterol", "LDL cholesterol (24 weeks)") == ["LDL"]
    assert outcomes_in("Percent Change in Very Low-density Lipoprotein Cholesterol (VLDL-C)", "") == []
    assert outcomes_in("Change in Systolic Blood Pressure", "Heart rate") == []
    assert not level_ok("WALK", "m", [5.9, -3.9]) and level_ok("SBP", "mmHg", [130.0, 128.0])
    assert states_change("Six-minute Walk Performance", "Change from baseline to six months", "")
    assert states_change("Variation Between Week -4 to Week 8", "", "")
    assert follow_up("", "Baseline to Week 52", "Change in LDL-C at Week 24") == "13 to 26 weeks"
    assert follow_up("", "Predose, 24, 48, 96 Hours Postdose") == "up to 12 weeks"
    assert setting("SBP", "Change in SBP", "24-hour ambulatory BP monitoring") == "ambulatory"
    assert setting("SBP", "Seated SBP", "ambulatory patients") == "other or unstated"
    assert populations(["Diabetic Nephropathy"]) == ["Diabetes", "Chronic kidney disease"]


def test_overlapping_groups_are_not_used():
    measure = {"title": "Systolic Blood Pressure", "unitOfMeasure": "mmHg", "paramType": "MEAN",
               "dispersionType": "Standard Deviation", "denoms": [{"units": "Participants", "counts": [
                   {"groupId": "a", "value": "20"}, {"groupId": "b", "value": "20"}]}],
               "classes": [{"categories": [{"measurements": [{"groupId": "a", "value": "130", "spread": "10"},
                                                              {"groupId": "b", "value": "131", "spread": "11"}]}]}]}
    assert len(list(measure_rows(measure, None, set(), False, limit=40))) == 1
    assert list(measure_rows(measure, None, set(), False, limit=20)) == []
    assert len(list(measure_rows(measure, None, set(), False, limit=38))) == 1  # within the margin
    measure["groups"] = [{"id": "a", "title": "Total Participants"}, {"id": "b", "title": "Placebo"}]
    assert next(measure_rows(measure, None, set(), False))[1]["n"] == 20
