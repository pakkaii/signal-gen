"""SJM Holdings: gaming revenue typed from its HKEX announcements (HK$ million), one row per
announcement, written to sjm_cumulative.csv with the announcement's URL and date.

Each row is what one announcement states: the period's figure and the year-ago figure
on the same basis. "Gaming revenue" (gross) to 2017; "net gaming revenue" (after
commissions and incentives) from 2018, with 2017 restated in the 2018 announcements.
Where an announcement gives only a percentage change, the year-ago figure is worked out
from it and the note says so. Quarters are built from these rows in build_panel.py.
The URL is looked up by date in data/hkex_sjm/announcements.json (from get_data.py).
"""
import csv
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
# (year, period, current, year_ago, announcement date dd/mm/yyyy, note)
ROWS = [
    (2014, "Q1", 22789, 21734, "12/05/2014", ""), (2014, "H1", 44112, 42129, "13/08/2014", ""),
    (2014, "Q3", 18091, 21060, "10/11/2014", "year-ago from stated -14.1%"), (2014, "9M", 62203, 63214, "10/11/2014", "year-ago from stated -1.6%"),
    (2014, "FY", 79269, 86956, "25/02/2015", ""),
    (2015, "Q1", 14281, 22789, "04/05/2015", ""), (2015, "H1", 26319, 44112, "12/08/2015", ""),
    (2015, "Q3", 11243, 18091, "03/11/2015", "year-ago from Q3 2014 announcement; stated -37.9%"), (2015, "9M", 37562, 62203, "03/11/2015", "year-ago from Q3 2014 announcement; stated -39.6%"),
    (2015, "FY", 48590, 79269, "23/02/2016", ""),
    (2016, "Q1", 11019, 14281, "03/05/2016", ""), (2016, "H1", 20884, 26319, "08/08/2016", ""),
    (2016, "Q3", 9992, 11243, "01/11/2016", "stated -11.1%"), (2016, "9M", 30876, 37562, "01/11/2016", "stated -17.8%"),
    (2016, "FY", 41272, 48282, "28/02/2017", "both years now net of direct sales incentives (2015 was 48,590 before)"),
    (2017, "Q1", 10389, 10973, "04/05/2017", "2016 restated net of sales incentives (was 11,019)"), (2017, "H1", 20375, 20793, "01/08/2017", ""),
    (2017, "Q3", 10015, 9955, "31/10/2017", "year-ago from stated +0.6%"), (2017, "9M", 30390, 30759, "31/10/2017", "year-ago from stated -1.2%"),
    (2017, "FY", 41290, 41272, "28/02/2018", ""),
    (2018, "Q1", 8410, 7881, "02/05/2018", "net gaming revenue from here on; 2017 restated"), (2018, "H1", 16843, 15362, "31/07/2018", ""),
    (2018, "Q3", 8328, 7606, "30/10/2018", ""), (2018, "9M", 25171, 22968, "30/10/2018", ""), (2018, "FY", 33677, 31095, "28/02/2019", ""),
    (2019, "Q1", 8476, 8410, "30/04/2019", ""), (2019, "H1", 16720, 16843, "30/07/2019", ""),
    (2019, "Q3", 8059, 8328, "29/10/2019", ""), (2019, "9M", 24779, 25171, "29/10/2019", ""), (2019, "FY", 33159, 33677, "16/03/2020", ""),
    (2020, "Q1", 3407, 8476, "05/05/2020", ""), (2020, "H1", 4272, 16720, "28/07/2020", ""),
    (2020, "Q3", 841, 8059, "29/10/2020", ""), (2020, "9M", 5113, 24779, "29/10/2020", ""), (2020, "FY", 7304, 33159, "23/02/2021", ""),
    (2021, "Q1", 2412, 3407, "04/05/2021", ""), (2021, "H1", 5076, 4272, "03/08/2021", ""),
    (2021, "Q3", 2276, 841, "04/11/2021", ""), (2021, "9M", 7352, 5113, "04/11/2021", ""), (2021, "FY", 9608, 7304, "28/02/2022", ""),
    (2022, "Q1", 2350, 2412, "03/05/2022", ""), (2022, "H1", 3811, 5076, "01/08/2022", ""),
    (2022, "Q3", 913, 2276, "31/10/2022", ""), (2022, "9M", 4724, 7352, "31/10/2022", ""), (2022, "FY", 6092, 9608, "08/03/2023", ""),
    (2023, "Q1", 3705, 2350, "15/05/2023", ""), (2023, "H1", 8695, 3811, "21/08/2023", ""),
    (2023, "Q3", 5413, 913, "14/11/2023", ""), (2023, "9M", 14108, 4724, "14/11/2023", ""), (2023, "FY", 20059, 6092, "06/03/2024", ""),
    (2024, "Q1", 6464, 3705, "09/05/2024", ""), (2024, "H1", 12897, 8695, "27/08/2024", ""),
    (2024, "Q3", 6995, 5413, "12/11/2024", ""), (2024, "9M", 19892, 14108, "12/11/2024", ""), (2024, "FY", 26846, 20059, "04/03/2025", ""),
    (2025, "Q1", 6949, 6464, "29/04/2025", ""), (2025, "H1", 13628, 12897, "28/08/2025", ""),
    (2025, "Q3", 6537, 6995, "12/11/2025", ""), (2025, "9M", 20165, 19892, "12/11/2025", ""), (2025, "FY", 26203, 26846, "05/03/2026", ""),
    (2026, "Q1", 5364, 6949, "07/05/2026", ""), (2026, "H1", 10560, 13628, "25/08/2026", ""),
    (2026, "Q3", 4758, 6537, "05/11/2026", ""), (2026, "9M", 15318, 20165, "05/11/2026", ""),
]
ann = json.load(open(os.path.join(HERE, "data", "hkex_sjm", "announcements.json"), encoding="utf-8"))
url = {}
for a in ann:
    if "SUPPLEMENTAL" not in a["title"]:
        url[a["date"][:10]] = "https://www1.hkexnews.hk" + a["link"]
with open(os.path.join(HERE, "sjm_cumulative.csv"), "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["year", "period", "current_hkd_m", "year_ago_hkd_m", "release_date", "source_url", "note"])
    for y, p, c, ya, d, note in ROWS:
        w.writerow([y, p, c, ya, f"{d[6:]}-{d[3:5]}-{d[:2]}", url[d], note])
print("sjm_cumulative.csv", len(ROWS), "rows")
