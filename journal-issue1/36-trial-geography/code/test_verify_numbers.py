import pathlib
import verify_numbers as v

TEXT = (v.ROOT / "manuscript.md").read_text(encoding="utf-8")


def test_manuscript_has_zero_mismatches():
    n, mism = v.run()
    assert n >= 80 and mism == []


def test_changed_count_is_caught():
    n, mism = v.run(TEXT.replace("327 trials in 2012-2015", "328 trials in 2012-2015"))
    assert any("incl1" in m for m in mism)


def test_changed_table_cell_is_caught():
    n, mism = v.run(TEXT.replace("| Included | 327 |", "| Included | 326 |"))
    assert any("table Included" in m for m in mism)


def test_untraced_number_is_caught():
    n, mism = v.run(TEXT.replace("## Discussion\n", "## Discussion\nA total of 4,321 trials were seen.\n"))
    assert any("4,321" in m for m in mism)


def test_wrong_binomial_value_is_caught():
    n, mism = v.run(TEXT.replace("is 0.98 if true precision", "is 0.99 if true precision"))
    assert any("pp95" in m for m in mism)


def test_reference_mismatch_is_caught():
    n, mism = v.run(TEXT.replace("PMID 29489839", "PMID 29489838"))
    assert any("reference 1" in m for m in mism)


def test_flow_json_matches_csvs():
    E = v.expected()  # asserts internal consistency of flow.json and the CSVs
    assert E["incl1"] == 327 and E["incl2"] == 272
