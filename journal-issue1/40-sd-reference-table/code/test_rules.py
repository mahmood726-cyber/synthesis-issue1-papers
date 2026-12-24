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


def measure(groups, counts, values, rows="", param="MEAN", spread="Standard Deviation", title="Systolic Blood Pressure"):
    return {"title": title, "unitOfMeasure": "mmHg", "paramType": param, "dispersionType": spread,
            "groups": [{"id": str(i), "title": g} for i, g in enumerate(groups)],
            "denoms": [{"units": "Participants", "counts": [{"groupId": str(i), "value": str(n)} for i, n in enumerate(counts)]}],
            "classes": [{"title": rows, "categories": [{"measurements": [
                {"groupId": str(i), "value": str(v), "spread": str(s)} for i, (v, s) in enumerate(values)]}]}]}


def one(m, baseline=False):
    return [r for _, r in measure_rows(m, None, set(), baseline)]


def test_amendment_3_outcomes():
    assert outcomes_in("Lipids in Small Dense Low Density Lipoprotein (sdLDL) Fraction", "Cholesterol at Week 8") == []
    assert outcomes_in("Change in LDL", "Phospholipid at Week 8") == []
    assert outcomes_in("Personalized A1C Goals", "") == []
    assert outcomes_in("Change in LDL Cholesterol", "LDL-C") == ["LDL"]


def test_amendment_3_listed_numbers():
    assert listed_n("Week 156, n=14, 30, 32", [1.0, 2.0, 3.0]) == [14, 30, 32]
    assert listed_n("Week 24 (N=91,108)", [1.0, 2.0]) == [91, 108]
    assert listed_n("Week 24 (N=1,024)", [1.0, 2.0]) == []
    assert listed_n("Week 26 (n=208 and 196)", [1.0, 2.0]) == []


def test_amendment_3_total_columns():
    values = [(130, 10)] * 4
    assert one(measure(["A", "B", "C", "All Groups"], [20, 30, 40, 90], values))[0]["n"] == 90
    assert one(measure(["A", "B", "C", "Combined"], [20, 30, 40, 90], values))[0]["n"] == 90
    assert one(measure(["A", "B", "C", "Combined therapy"], [20, 30, 40, 25], values))[0]["n"] == 115  # an arm, not a total


def test_amendment_3_model_baselines_and_early_withdrawal():
    same = [(130.9, 0.62), (130.9, 0.62)]
    assert one(measure(["A", "B"], [150, 150], same, "Baseline", "LEAST_SQUARES_MEAN", "Standard Error")) == []
    assert one(measure(["A", "B"], [150, 150], same, "Week 12", "MEAN", "Standard Error")) == []
    assert len(one(measure(["A", "B"], [150, 150], [(130, 10), (130, 10)], "Week 12"))) == 1  # posted SDs may coincide
    assert one(measure(["A", "B"], [20, 20], [(130, 10), (131, 11)], "Early Withdrawal visit")) == []


def test_amendment_3_secondary():
    assert populations(["Non-diabetic Nephropathy"]) == ["Chronic kidney disease"]
    assert populations(["Diabetes Mellitus Risk"]) == []
    assert populations(["Type 2 Diabetes Mellitus"]) == ["Diabetes"]
    assert follow_up("", "10th minute") == "up to 12 weeks"
    assert follow_up("", "6-minute walk test") == "unclear"


def test_amendment_3_rows_of_a_listed_title():
    title = "Change From Baseline in Sodium, Chloride, LDL Cholesterol and Urea"
    assert outcomes_in(title, "Sodium, Week 12") == []
    assert outcomes_in(title, "Urea/BUN, 48 hours") == []
    assert outcomes_in(title, "LDL, Week 12") == ["LDL"]
    assert outcomes_in(title, "Week 12, n=14, 16") == ["LDL"]
    assert outcomes_in("Change in LDL Cholesterol and Triglycerides", "TG; n=35, 37") == []
