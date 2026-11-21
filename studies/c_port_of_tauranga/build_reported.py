"""Write reported.csv: Port of Tauranga's own container volume (TEU) and total trade (tonnes).

Every value below was read from the company's own releases, presentations or annual reports
(downloaded by get_data.py into data/pot_posts.json and data/pot_reports/), except Q1 FY2017,
which comes from press coverage of the 20 Oct 2016 annual meeting (the company page is missing).

note column: "metric=<teu|kt|teu_growth|kt_growth>; span=<H1|FY|Q1>; ..." so that analyse.py
can read it. H1 = six months to 31 December; FY = year to 30 June; Q1 = three months to 30 Sept.
Growth values are the company's stated year-on-year percentage, used where no exact level is given.
Run: .venv/Scripts/python -I studies/c_port_of_tauranga/build_reported.py
"""
import csv
import os

HERE = os.path.dirname(os.path.abspath(__file__))
W = "https://www.port-tauranga.co.nz/"
U = W + "wp-content/uploads/"
AR23 = U + "POT-Integrated-Annual-Report-2023-ID-9233.pdf"
AR22 = U + "POTJ200323-Integrated-Report-2022_-WEB-FA2.pdf"
AR16 = U + "dlm_uploads/2019/03/2016-Annual-Report.pdf"
AR17 = U + "dlm_uploads/2019/03/2017-Annual-Report.pdf"
AR25 = U + "POT-Integrated-Annual-Report-2025.pdf"
AR26 = U + "POT-2026-Integrated-Annual-Report-ID-15046.pdf"
N = W + "news/"

# Full years: exact values from the annual reports' five-year summaries; release date = results day.
FY = [  # fy, kt, teu, release, source, note
    (2013, 19065, 848384, "2013-08-22", AR16, "five-year summary"),
    (2014, 19737, 759587, "2014-08-21", AR16, "five-year summary"),
    (2015, 20179, 851106, "2015-08-20", AR16, "five-year summary"),
    (2016, 20120, 954006, "2016-08-22", AR16, "five-year summary"),
    (2017, 22194, 1085987, "2017-08-25", AR17, "five-year summary"),
    (2018, 24458, 1182147, "2018-08-24", AR22, "five-year summary; release said 'almost 24.5 Mt', 'nearly 1.2 million TEU'"),
    (2019, 26946, 1233177, "2019-08-28", AR22, "five-year summary; release said 'more than 1.2 million TEU'"),
    (2020, 24808, 1251741, "2020-08-28", AR22, "five-year summary"),
    (2021, 25738, 1200831, "2021-08-27", AR22, "five-year summary"),
    (2022, 25615, 1241061, "2022-08-26", AR23, "five-year summary"),
    (2023, 24698, 1177350, "2023-08-24", AR23, "five-year summary; release said '1.18 million TEU'"),
    (2024, 23649, 1147350, "2024-08-23", AR25, "five-year summary"),
    (2025, 25307, 1208252, "2025-08-29", AR26, "five-year summary; release said '1.2 million TEU'"),
    (2026, 24560, 1213494, "2026-08-28", AR26, "five-year summary"),
]

# Half years to 31 December. kt exact where the February analyst presentation charts it,
# otherwise the release's rounded million tonnes (flagged 'rounded'). growth = stated %.
H1 = [  # fy, kt, kt_exact?, kt_growth_stated, teu, release, source
    (2013, 9400, False, 10.0, 431840, "2013-02-21", N + "port-of-tauranga-delivers-another-record-half-year-result/"),
    (2014, 9900, False, 5.8, 381038, "2014-02-20", N + "pot-position-as-pre-eminent-nz-freight-gateway-reinforced/"),
    (2015, 10000, False, 1.2, 426512, "2015-02-19", N + "interim-results-to-31-december-2014/"),
    (2016, 10100, False, 1.1, 470928, "2016-02-18", N + "hub-port-strategy-builds-tauranga-freight-volumes-2/"),
    (2017, 11000, False, 8.0, 510074, "2017-02-23", N + "port-of-tauranga-on-track-for-one-million-containers-teus/"),
    (2018, 12500, False, 13.4, 590803, "2018-02-23", N + "port-of-tauranga-hub-port-role-intensifies/"),
    (2019, 13573, True, 8.8, 621117, "2019-02-18", U + "Analysts-Presentation-February-2021.pdf"),
    (2020, 13260, True, -4.2, 642209, "2020-02-28", U + "Analysts-Presentation-February-2021.pdf"),
    (2021, 13084, True, -1.3, 612988, "2021-02-26", U + "Analysts-Presentation-February-2021.pdf"),
    (2022, 13050, True, -0.3, 622271, "2022-02-25", U + "Analysts-presentation-February-2022.pdf"),
    (2023, 12722, True, -2.5, 637728, "2023-02-24", U + "Analysts-Presentation-February-2023.pdf"),
    (2024, 11634, True, -8.5, 536930, "2024-02-23", U + "Analysts-Presentation-February-2024.pdf"),
    (2025, 12440, True, 6.9, 591934, "2025-02-28", U + "Analysts-Presentation-February-2025.pdf"),
    (2026, 12590, True, 1.2, 607114, "2026-02-27", U + "Analyst-Presentation-February-2026.pdf"),
]

# First-quarter trading updates (three months to 30 Sept), given at the October annual meeting.
Q1 = [  # fy, kt_growth, teu_growth, release, source, note
    (2017, 5.0, 3.0, "2016-10-20", "https://www.nzherald.co.nz/bay-of-plenty-times/news/tauranga-port-expects-improved-earnings/VNHJYLT3MEGNWO63MNO3AAAFZY",
     "press report of the annual meeting (company page not found); outside source"),
    (2018, 15.0, 26.0, "2017-10-19", N + "port-of-tauranga-sees-strong-quarterly-growth-on-back-of-increase-in-trade/", ""),
    (2019, 8.3, 0.7, "2018-10-17", N + "new-zealands-international-hub-port-sees-strong-cargo-growth-in-first-quarter-of-financial-year/",
     "levels: more than 6.6 Mt; just under 296,000 TEU"),
    (2020, -1.1, 5.8, "2019-10-25", N + "cargo-volumes-flat-at-port-of-tauranga-in-first-quarter-of-financial-year/",
     "levels: nearly 6.8 Mt; more than 312,000 TEU"),
    (2021, -5.0, -8.0, "2020-10-30", N + "first-quarter-cargo-volumes-impacted-by-covid-19/", "levels: nearly 6.4 Mt; 287,670 TEU"),
    (2022, 6.9, 8.1, "2021-10-29", N + "port-of-tauranga-sees-strong-growth-in-first-quarter-despite-covid-disruption/",
     "levels: 6.8 Mt; 310,997 TEU"),
    (2023, -7.0, 1.8, "2022-10-28", N + "port-of-tauranga-shares-first-quarter-update-at-annual-meeting/", "levels: 6.4 Mt"),
    (2024, -9.0, -20.9, "2023-10-27", N + "port-of-tauranga-reports-lower-cargo-volumes-in-first-quarter/",
     "levels: 5.8 Mt; just over 250,000 TEU"),
    (2025, 7.6, 17.0, "2024-10-25", N + "port-of-tauranga-reports-increase-in-cargo-volumes-in-first-quarter/",
     "levels: 6.2 Mt; 292,860 TEU"),
    (2026, 5.9, 9.0, "2025-10-31", N + "port-of-tauranga-reports-strong-start-to-financial-year-with-increased-cargo-volumes-in-first-quarter/",
     "levels: 6.6 Mt; 319,649 TEU"),
    (2027, -4.8, -2.6, "2026-10-29", N + "port-of-tauranga-provides-first-quarter-trading-update-and-earnings-guidance/",
     "levels: 6.25 Mt; 311,000 TEU"),
]

rows = []
for fy, kt, teu, rel, src, note in FY:
    pe = f"{fy}-06-30"
    rows.append([pe, kt, rel, src, f"metric=kt; span=FY; {note}"])
    rows.append([pe, teu, rel, src, f"metric=teu; span=FY; {note}"])
for fy, kt, exact, g, teu, rel, src in H1:
    pe = f"{fy - 1}-12-31"
    rows.append([pe, kt, rel, src, "metric=kt; span=H1; " + ("exact (analyst presentation chart)" if exact else "rounded to 0.1 Mt in release")])
    rows.append([pe, g, rel, src, "metric=kt_growth; span=H1; stated % change on a year earlier"])
    rows.append([pe, teu, rel, src, "metric=teu; span=H1"])
for fy, gk, gt, rel, src, note in Q1:
    pe = f"{fy - 1}-09-30"
    rows.append([pe, gk, rel, src, f"metric=kt_growth; span=Q1; {note}".rstrip("; ")])
    rows.append([pe, gt, rel, src, f"metric=teu_growth; span=Q1; {note}".rstrip("; ")])

rows.sort(key=lambda r: (r[0], r[4]))
with open(os.path.join(HERE, "reported.csv"), "w", newline="", encoding="utf-8") as fh:
    w = csv.writer(fh)
    w.writerow(["period_end", "reported_value", "release_date", "source_url", "note"])
    w.writerows(rows)
print("wrote reported.csv", len(rows), "rows")
