"""Shared constants: sub-Saharan country list (UN M49 sovereign states) and eligibility query."""
# Each entry: ISO3 -> country strings as ClinicalTrials.gov may write them.
SSA = {
 "AGO":["Angola"], "BEN":["Benin"], "BWA":["Botswana"], "BFA":["Burkina Faso"], "BDI":["Burundi"],
 "CPV":["Cabo Verde","Cape Verde"], "CMR":["Cameroon"], "CAF":["Central African Republic"], "TCD":["Chad"],
 "COM":["Comoros"], "COG":["Congo","Republic of the Congo","Congo Republic"],
 "COD":["Democratic Republic of the Congo","Congo, The Democratic Republic of the"],
 "CIV":["Côte d'Ivoire","Côte D'Ivoire","Cote d'Ivoire","Cote D'Ivoire","C\u00f4te d\u2019Ivoire"], "DJI":["Djibouti"],
 "GNQ":["Equatorial Guinea"], "ERI":["Eritrea"], "SWZ":["Eswatini","Swaziland"], "ETH":["Ethiopia"],
 "GAB":["Gabon"], "GMB":["Gambia","The Gambia"], "GHA":["Ghana"], "GIN":["Guinea"], "GNB":["Guinea-Bissau"],
 "KEN":["Kenya"], "LSO":["Lesotho"], "LBR":["Liberia"], "MDG":["Madagascar"], "MWI":["Malawi"], "MLI":["Mali"],
 "MRT":["Mauritania"], "MUS":["Mauritius"], "MOZ":["Mozambique"], "NAM":["Namibia"], "NER":["Niger"],
 "NGA":["Nigeria"], "RWA":["Rwanda"], "STP":["Sao Tome and Principe"], "SEN":["Senegal"],
 "SYC":["Seychelles"], "SLE":["Sierra Leone"], "SOM":["Somalia"], "ZAF":["South Africa"],
 "SSD":["South Sudan"], "TZA":["Tanzania","United Republic of Tanzania"], "TGO":["Togo"], "UGA":["Uganda"],
 "ZMB":["Zambia"], "ZWE":["Zimbabwe"],
}
NAMES = {n: iso for iso, ns in SSA.items() for n in ns}
ADVANCED = ("AREA[StudyType]INTERVENTIONAL AND AREA[OverallStatus](COMPLETED OR TERMINATED) "
            "AND AREA[StartDate]RANGE[2008-01-01,2021-12-31] "
            "AND AREA[PrimaryCompletionDate]RANGE[2008-01-01,2022-12-31]")
assert len(SSA) == 48
