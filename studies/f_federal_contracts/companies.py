"""The panel for the federal-contracts deep test. Fixed before any result was seen.

ticker -> dict:
  name        company name
  target      what is forecast
  terms       text searched in USAspending (matches recipient name, parent name or identifier, as a substring)
  include     regular expression: a downloaded row is kept when its recipient name or its parent name matches
  exclude     regular expression on the recipient name: rows dropped (other firms caught by the substring search)
  usa_start   first action date downloaded
  first_test  first quarter (period end) scored for this company
  customers   awarding sub-agencies (regular expression) for the "split by agency" forecaster, or None
"""
# Businesses bought later, counted for ALL years in the obligations series ("pro forma") so that a
# purchase does not look like growth. For the "share of revenue visible" check they are counted only
# from the purchase date (approximate dates, from the companies' announcements).
ACQUIRED = {
    "MMS": [(r"VETERANS EVALUATION SERVICES", "2021-05-28")],
    "GEO": [(r"COMMUNITY EDUCATION CENTERS", "2017-04-05")],
    "LDOS": [(r"^DYNETICS", "2020-01-31"), (r"GIBBS & COX", "2021-05-07"), (r"SECURITY DETECTION", "2020-05-04")],
    "CACI": [(r"LGS INNOVATIONS", "2019-03-01"), (r"MASTODON", "2019-01-29"), (r"ARCFIELD", "2024-10-30"), (r"AZURE SUMMIT", "2024-10-30")],
    "SAIC": [(r"ENGILITY", "2019-01-14"), (r"SCITOR", "2015-05-04"), (r"HALFAKER", "2021-07-02")],
    "VVX": [(r"VERTEX AEROSPACE|V2X AEROSPACE|CRESTVIEW", "2022-07-05"), (r"ZENETEX", "2020-12-31"), (r"ADVANTOR", "2019-07-08")],
}

COMPANIES = {
    "MMS": dict(name="Maximus", target="U.S. Federal Services segment revenue",
                terms=["MAXIMUS", "VETERANS EVALUATION SERVICES"],
                include=r"\bMAXIMUS\b|VETERANS EVALUATION SERVICES",
                exclude=r"LUPUS|CIRCUS|PLURIBUS|INTERIORS|FITNESS|MEDIA INC",
                usa_start="2007-10-01", first_test="2016-03-31",
                customers=r"Medicare|Veterans|Education|Centers for Disease|Internal Revenue"),
    "GEO": dict(name="GEO Group", target="total revenue",
                terms=["THE GEO GROUP", "B.I. INCORPORATED", "GEO REENTRY", "CORNELL COMPANIES", "COMMUNITY EDUCATION CENTERS"],
                include=r"GEO GROUP|^B\.I\. INCORPORATED|^GEO |CORNELL COMPANIES|COMMUNITY EDUCATION CENTERS",
                exclude=r"^$", usa_start="2007-10-01", first_test="2016-03-31",
                customers=r"Immigration and Customs|Marshals"),
    "CXW": dict(name="CoreCivic", target="total revenue",
                terms=["CORECIVIC"], include=r"CORECIVIC", exclude=r"^$",
                usa_start="2007-10-01", first_test="2016-03-31",
                customers=r"Immigration and Customs|Marshals"),
    "BAH": dict(name="Booz Allen Hamilton", target="total revenue",
                terms=["BOOZ ALLEN"], include=r"BOOZ ALLEN", exclude=r"^$",
                usa_start="2012-10-01", first_test="2016-03-31", customers=None),
    "LDOS": dict(name="Leidos", target="total revenue",
                 terms=["LEIDOS", "DYNETICS", "QTC M", "GIBBS & COX"],
                 include=r"LEIDOS|^DYNETICS|^QTC M|GIBBS & COX",
                 exclude=r"^ASRC|MISSION SUPPORT ALLIANCE|NEODYNETICS|EXTRUDEHONE|^SCIENCE APPLICATIONS",
                 usa_start="2016-10-01", first_test="2020-03-31", customers=None),
    "CACI": dict(name="CACI International", target="total revenue",
                 terms=["CACI", "LGS INNOVATIONS", "SIX3", "ARCFIELD", "AZURE SUMMIT", "MASTODON DESIGN"],
                 include=r"\bCACI\b|LGS INNOVATIONS|^SIX3|ARCFIELD|AZURE SUMMIT|MASTODON DESIGN",
                 exclude=r"ACACIA", usa_start="2013-10-01", first_test="2017-03-31", customers=None),
    "VVX": dict(name="V2X (Vectrus)", target="total revenue",
                terms=["VECTRUS", "VERTEX AEROSPACE", "V2X SYSTEMS", "V2X AEROSPACE", "EXELIS SYSTEMS", "ADVANTOR", "ZENETEX"],
                include=r"VECTRUS|VERTEX AEROSPACE|^V2X |EXELIS SYSTEMS CORP|ADVANTOR|ZENETEX|CRESTVIEW AEROSPACE",
                exclude=r"^$", usa_start="2012-10-01", first_test="2016-03-31", customers=None),
}

# Dropped after the download step: SAIC's search terms match 2.1 million contract actions (it ran a
# high-volume military supply-chain business until 2023), four times the 500,000-row limit of the
# transaction download, and three scope changes left it about 18 testable quarters.
DROPPED = {
    "SAIC": dict(name="Science Applications International (SAIC)", target="total revenue",
                 terms=["SCIENCE APPLICATIONS INTERNATIONAL", "ENGILITY", "SCITOR", "HALFAKER"],
                 include=r"SCIENCE APPLICATIONS INTERNATIONAL|ENGILITY|SCITOR|HALFAKER|FORFEITURE SUPPORT",
                 exclude=r"^LEIDOS|^L-?3 |DYNAMICS RESEARCH|^ASRC", usa_start="2014-10-01", first_test="2017-03-31", customers=None),
}
