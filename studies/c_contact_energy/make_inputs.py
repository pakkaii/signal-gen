"""Writes ebitdaf.csv, guidance.csv and reports.csv: figures typed from the company's documents, with document and page."""
import csv
E = """2014H1|2015-02-16|264|total|comparative|2015 half-year report p.3
2014FY|2015-09-03|587|total|comparative|2015 annual report, segments
2015H1|2015-02-16|257|total|first print|2015 half-year report p.3
2015FY|2015-09-03|525|total|first print|2015 annual report, segments
2016H1|2016-02-15|254|total|first print|2016 half-year report p.4
2016FY|2016-08-15|523|total|first print|2016 annual report p.29
2017H1|2017-02-13|261|total|first print|2017 half-year report p.3
2017FY|2017-08-14|494|total|first print|2017 annual report p.16
2017H1|2018-01-30|264|total|restated|December 2017 operating report, segment note (new accounting standards)
2017FY|2018-01-30|501|total|restated|December 2017 operating report, segment note (new accounting standards)
2018H1|2018-02-12|236|total|first print|2018 half-year report p.4
2018FY|2018-08-13|481|total|first print|FY18 results presentation p.29
2017FY|2018-09-10|465|cont|restated|2018 annual report p.54, continuing operations
2018FY|2018-09-10|449|cont|restated|2018 annual report p.53, continuing operations
2018H1|2019-01-30|217|cont|restated|New operating segments, January 2019, continuing operations
2019H1|2019-02-11|291|total|first print|HY19 results presentation p.5
2019H1|2019-02-11|278|cont|first print|HY19 results presentation p.5, continuing operations
2019FY|2019-08-12|518|total|first print|FY19 results presentation p.5
2019FY|2019-08-12|505|cont|first print|FY19 results presentation p.5, continuing operations
2020H1|2020-02-10|221|cont|first print|HY20 results presentation p.5
2020FY|2020-08-10|451|cont|first print|FY20 results presentation p.5
2021H1|2021-02-15|246|cont|first print|HY21 results presentation p.5
2020FY|2021-08-16|446|cont|restated|FY21 results presentation p.5
2021FY|2021-08-16|553|cont|first print|FY21 results presentation p.5
2022H1|2022-02-14|322|cont|first print|HY22 results presentation p.5
2022FY|2022-08-15|537|cont|first print|FY22 results presentation p.4
2023H1|2023-02-13|246|cont|first print|HY23 results presentation p.4, underlying (reported 126)
2022FY|2023-08-14|546|cont|restated|FY23 results presentation p.4
2023FY|2023-08-14|573|cont|first print|FY23 results presentation p.4, underlying (reported 460)
2023H1|2024-02-19|257|cont|restated|HY24 results presentation p.4
2024H1|2024-02-19|325|cont|first print|HY24 results presentation p.4, underlying (reported 354)
2024FY|2024-08-19|663|cont|first print|FY24 results presentation p.4, underlying (reported 675)
2024H1|2025-02-17|334|cont|restated|HY25 results presentation p.28, write-offs moved out
2025H1|2025-02-17|404|cont|first print|HY25 results presentation p.7
2025FY|2025-08-18|774|cont|first print|FY25 results presentation p.6, underlying (reported 872)
2026H1|2026-02-16|500|cont|first print|HY26 results presentation p.9
2026FY|2026-08-10|1011|cont|first print|FY26 results presentation p.11"""
G = """2016|2016-02-15|||525||2016 half-year report: not expected 'to be materially different to FY15' (first said December 2015)
2020|2019-02-11|||480||HY19 results presentation p.29 ('guidance affirmed')
2020|2019-08-12|||480||FY19 results presentation p.27 and 34
2020|2020-02-10|||480|246|HY20 results presentation p.27
2021|2020-08-10|||480||FY24 results presentation p.28, 'guidance at beginning of the year'
2021|2021-02-15|||480|246|HY21 results presentation p.21
2022|2021-08-16|||520||FY21 results presentation p.27
2022|2022-02-14|||520|267|HY22 results presentation p.24
2023|2022-08-15|||550||FY22 results presentation p.28
2023|2023-02-13|||530|280|FY23 results presentation p.14 ('updated guidance at 1H23 of $530m'); HY23 p.40
2024|2023-08-14|||600||FY23 results presentation p.34
2024|2024-02-19|||620|312|HY24 results presentation p.27 and 32
2025|2024-08-19|||770||FY24 results presentation p.40
2025|2025-02-17|||770|385|HY25 results presentation p.30 and 37
2026|2025-08-18|||945||FY25 results presentation p.29, after Manawa costs (980 before)
2026|2026-02-16|||965|479|HY26 results presentation p.21, after Manawa costs (995 before)"""
R = """2016H2|2016-06|2016-07-28
2017H1|2016-12|2017-01-27
2017H2|2017-06|2017-07-19
2018H1|2017-12|2018-01-30
2018H2|2018-06|2018-07-20
2019H1|2018-12|2019-01-18
2019H2|2019-06|2019-07-23
2020H1|2019-12|2020-01-22
2020H2|2020-06|2020-07-17
2021H1|2020-12|2021-01-20
2021H2|2021-06|2021-07-16
2022H1|2021-12|2022-01-25
2022H2|2022-06|2022-07-19
2023H1|2022-12|2023-01-25
2023H2|2023-06|2023-07-23
2024H1|2023-12|2024-01-19
2024H2|2024-06|2024-07-19
2025H1|2024-12|2025-01-23
2025H2|2025-06|2025-07-18
2026H1|2025-12|2026-01-21
2026H2|2026-06|2026-07-20"""
def w(f, head, t):
    with open(f, "w", newline="", encoding="utf-8") as h: c = csv.writer(h); c.writerow(head); c.writerows(l.split("|") for l in t.splitlines())
w("ebitdaf.csv", ["period", "printed", "value_nzd_m", "tag", "kind", "source"], E); w("guidance.csv", ["year", "printed", "low", "high", "mid", "norm_h1", "source"], G); w("reports.csv", ["half", "report", "saved"], R)
