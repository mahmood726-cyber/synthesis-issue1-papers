"""Synthetic fixtures only. No real registry or WHO number is used."""
import math, pytest
import outcomes as o

WB = [{}, [
    {"id": "AAA", "name": "Aland", "region": {"value": "X"}, "incomeLevel": {"id": "HIC"}},
    {"id": "BBB", "name": "Bland", "region": {"value": "X"}, "incomeLevel": {"id": "UMC"}},
    {"id": "CCC", "name": "Cland", "region": {"value": "X"}, "incomeLevel": {"id": "LIC"}},
    {"id": "NNN", "name": "Nland", "region": {"value": "X"}, "incomeLevel": {"id": "INX"}},
    {"id": "ZZZ", "name": "World", "region": {"value": "Aggregates"}, "incomeLevel": {"id": ""}},
]]
INC = o.income_map(WB)
DAL = {"AAA": 50.0, "BBB": 30.0, "CCC": 20.0}


def study(nct, sponsor, countries, enrol=100):
    return {"protocolSection": {"identificationModule": {"nctId": nct},
            "sponsorCollaboratorsModule": {"leadSponsor": {"name": sponsor}},
            "designModule": {"enrollmentInfo": {"count": enrol}},
            "contactsLocationsModule": {"locations": [{"country": c} for c in countries]}}}


def rows():
    st = [study("T1", "S1", ["Aland", "Bland", "Bland"], 100), study("T2", "S2", ["Cland"], 10),
          study("T3", "S3", ["Aland"], 50), study("T4", "S3", ["Aland", "Cland"], 20)]
    return o.placements(st, {s["protocolSection"]["identificationModule"]["nctId"]: "P1" for s in st},
                        o.name_map(WB))


def test_income_and_dedup():
    assert "NNN" not in INC and "ZZZ" not in INC and INC["BBB"] == "UMC"  # UMC counts as LMIC
    r = rows()
    assert len(r) == 6  # T1 lists Bland twice -> one placement


def test_unmatched_country_stops():
    with pytest.raises(SystemExit):
        o.placements([study("T9", "S", ["Nowhere"])], {"T9": "P1"}, o.name_map(WB))
    assert o.resolve_country("Old name", o.name_map(WB), {"Old name": "Aland"}) == "AAA"


def test_shares_hand_computed():
    arr, left = o.by_sponsor(rows(), INC, DAL)
    assert left == [] and arr.sum(axis=0).tolist() == [3.0, 6.0]  # Bland, Cland, Cland-in-T4 = 3 LMIC of 6
    assert o.daly_share(DAL, INC) == pytest.approx(0.5)
    r = o.estimate({"P1": rows(), "P2": rows()}, INC, {"P1": DAL, "P2": DAL}, boot=200)
    assert r["P1"]["s"] == pytest.approx(0.5) and r["P1"]["R"] == pytest.approx(1.0)
    assert r["primary"] == pytest.approx(1.0)


def test_weighted_modes():
    a, _ = o.by_sponsor(rows(), INC, DAL, "trial")
    assert a.sum(axis=0).tolist() == pytest.approx([0.5 + 1 + 0 + 0.5, 4.0])  # each trial totals 1; T1 and T4 split over two countries
    e, _ = o.by_sponsor(rows(), INC, DAL, "enrolment")
    assert e.sum(axis=0).tolist() == pytest.approx([50 + 10 + 10, 180])


def test_missing_enrolment_counts_zero():
    r = [{"nct": "T", "period": "P1", "sponsor": "S", "iso3": "BBB", "enrol": None}]
    e, _ = o.by_sponsor(r, INC, DAL, "enrolment")
    assert e.tolist() == [[0.0, 0.0]]


def test_zero_daly_and_empty_stop():
    with pytest.raises(ValueError):
        o.daly_share({"AAA": 0.0, "BBB": 0.0}, INC)
    with pytest.raises(ValueError):
        o.daly_share({"QQQ": 5.0}, INC)  # no country in both files
    with pytest.raises(ValueError):
        o.ratio(1, 2, 0.0)


def test_left_out_countries_listed():
    r = rows() + [{"nct": "T5", "period": "P1", "sponsor": "S1", "iso3": "NNN", "enrol": 5}]
    _, left = o.by_sponsor(r, INC, DAL)
    assert left == ["NNN"]


def test_bootstrap_deterministic_and_bounds():
    a = o.estimate({"P1": rows(), "P2": rows()}, INC, {"P1": DAL, "P2": DAL}, boot=500)
    b = o.estimate({"P1": rows(), "P2": rows()}, INC, {"P1": DAL, "P2": DAL}, boot=500)
    assert a["bootstrap"] == b["bootstrap"]
    c = a["bootstrap"]["s1"]
    assert 0 <= c["lo"] <= c["hi"] <= 1 and a["P1"]["n_sponsors"] == 3


def test_few_sponsors_flagged_and_empty_replicates():
    one = [{"nct": "T", "period": "P1", "sponsor": "S", "iso3": "BBB", "enrol": 1}]
    r = o.estimate({"P1": one, "P2": one}, INC, {"P1": DAL, "P2": DAL}, boot=50)
    assert r["P1"]["n_sponsors"] == 1 and r["P1"]["top_sponsor_share"] == 1.0
    assert r["bootstrap"]["s1"]["lo"] == r["bootstrap"]["s1"]["hi"] == 1.0  # degenerate interval
    nothing = [{"nct": "T", "period": "P1", "sponsor": "S", "iso3": "NNN", "enrol": 1}]
    r = o.estimate({"P1": nothing, "P2": one}, INC, {"P1": DAL, "P2": DAL}, boot=20)
    assert math.isnan(r["P1"]["s"]) and math.isnan(r["primary"])
    assert r["bootstrap"]["s1"]["failed_replicates"] == 20


def test_who_loader_fails_closed(tmp_path):
    with pytest.raises(SystemExit):
        o.load_dalys(tmp_path / "missing.csv", 2015)
    f = tmp_path / "w.csv"
    f.write_text("iso3,year,dalys\nAAA,2015,5\n", encoding="utf-8")
    assert o.load_dalys(f, 2015) == {"AAA": 5.0}
    with pytest.raises(SystemExit):
        o.load_dalys(f, 2022)
