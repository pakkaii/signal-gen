"""Typed figures (read in Tesla's letters and decks through Quartr) into prints.csv, outlook.csv, dates.csv, counts_before_2015.json. No forecast is computed here."""
import csv, json, pathlib
H = pathlib.Path(__file__).resolve().parent
def out(n, head, rows):
    with open(H / n, "w", newline="", encoding="utf-8") as f: w = csv.writer(f); w.writerow(head); w.writerows(rows)
# quarter: first results release. Dates: item 2.02 in the SEC filing list; before 2015 the date on the letter
REL = dict(zip([f"{y}Q{q}" for y in range(2015, 2020) for q in (1,2,3,4)], """2015-05-06 2015-08-05 2015-11-03 2016-02-10 2016-05-04 2016-08-03 2016-10-26 2017-02-22 2017-05-03 2017-08-02
2017-11-01 2018-02-07 2018-05-02 2018-08-01 2018-10-24 2019-01-18 2019-04-24 2019-07-24 2019-10-23 2020-01-29""".split()))
REL |= dict(zip(["2022Q3","2022Q4"] + [f"{y}Q{q}" for y in range(2023, 2027) for q in (1,2,3,4)][:15], """2022-10-19 2023-01-25 2023-04-19 2023-07-19 2023-10-18 2024-01-24 2024-04-23 2024-07-23 2024-10-23 2025-01-29
2025-04-22 2025-07-23 2025-10-22 2026-01-28 2026-04-22 2026-07-22 2026-10-21""".split()))
REL |= {"2013Q3":"2013-11-05","2013Q4":"2014-02-19","2014Q1":"2014-05-07","2014Q2":"2014-07-31","2014Q3":"2014-11-05","2014Q4":"2015-02-11"}
# quarter: automotive, total, Quartr document
P = {
"2013Q3":(430.196,431.346,"131465 (reprint; first print date from memory, unverified, does not matter for any cut-off)"),"2013Q4":(610.851,615.219,"131462 (reprint)"),
"2014Q1":(618.811,620.542,"131465 (nine months less Q2 and Q3)"),"2014Q2":(768.242,769.349,"131465 (reprint)"),"2014Q3":(849.009,851.804,"131465"),"2014Q4":(956.661,956.661,"131462"),
"2015Q1":(893.320,939.880,"131463"),"2015Q2":(878.090,954.976,"131461"),"2015Q3":(852.555,936.789,"131460"),"2015Q4":(1117.007,1214.379,"131458"),
"2016Q1":(1026.064,1147.048,"131459"),"2016Q2":(1181.852,1270.017,"131457"),"2016Q3":(2148.727,2298.436,"131456"),"2016Q4":(1994.123,2284.631,"131455"),
"2017Q1":(2289.600,2696.270,"131454"),"2017Q2":(2286.616,2789.557,"131452"),"2017Q3":(2362.889,2984.675,"131453; total: SEC XBRL"),"2017Q4":(2702.195,3288.249,"131451; total: SEC XBRL"),
"2018Q1":(2735.317,3408.751,"104819; total: SEC XBRL"),"2018Q2":(3357.681,4002.231,"104838; total: SEC XBRL"),"2018Q3":(6098.766,6824.413,"104841; total: SEC XBRL"),
"2018Q4":(6323.219,7225.873,"104865; total: SEC XBRL"),"2019Q1":(3723.861,4541.464,"104938; total: SEC XBRL"),"2019Q2":(5376.389,6349.676,"105213; total: SEC XBRL"),
"2019Q3":(5353,6303,"11410"),"2019Q4":(6368,7384,"337177"),
"2022Q3":(18692,21454,"246732 (reprint)"),"2022Q4":(21307,24318,"246732 (reprint)"),"2023Q1":(19963,23329,"246732 (reprint)"),"2023Q2":(21268,24927,"246732 (reprint)"),
"2023Q3":(19625,23350,"246732"),"2023Q4":(21563,25167,"310312"),"2024Q1":(17378,21301,"356517"),"2024Q2":(19878,25500,"402608"),"2024Q3":(20016,25182,"501520"),"2024Q4":(19798,25707,"1828920"),
"2025Q1":(13967,19335,"1898504"),"2025Q2":(16661,22496,"2029201"),"2025Q3":(21205,28095,"2196351"),"2025Q4":(17693,24901,"2683839"),"2026Q1":(16234,22387,"3252343"),"2026Q2":(20516,28236,"3876595"),"2026Q3":(20560,28046,"4247382")}
FIRST = {**REL, "2018Q4": "2019-01-30"}     # revenue itself came with the letter of 30 January, after the profit note of 18 January
rows = [[l, q, v, FIRST[q], "Quartr document " + s] for q, (a, t, s) in P.items() for l, v in (("automotive", a), ("total", t))]
# narrower 'Automotive' line from 2015: 2014 quarters reprinted a year later
rows += [["automotive", q, v, d, "Quartr document " + s + " (restated, narrower line)"] for q, v, d, s in (("2014Q1",588.871,"2015-05-06","131463"),("2014Q4",890.396,"2015-05-06","131463"),("2014Q2",727.829,"2015-08-05","131461"),("2014Q3",799.915,"2015-11-03","131460"))]
out("prints.csv", ["line","quarter","value","print_date","source"], rows)
out("dates.csv", ["quarter","first_release"], [[q, d] for q, d in REL.items() if q >= "2015"])
O = """2015Q1|total|quarter|9500|approximately 9,500|131462
2015Q2|total|quarter|10500|10,000 to 11,000|131463
2015Q3|total|quarter|11507|about the same number as in Q2|131461
2015Q4|total|quarter|18000|17,000 to 19,000|131460
2016Q1|total|quarter|16000|number for the quarter|131458
2016Q2|total|quarter|17000|number for the quarter|131459
2016Q3|total|half|50000|number for the second half|131457
2016Q4|total|quarter|25000|just over 25,000|131456
2017Q1|total|half|48500|47,000 to 50,000 in the first half|131455
2017Q2|total|half|48500|unchanged|131454
2017Q3|sx|half|47077|second half above the first half (47,077)|131452
2017Q3|m3|quarter|1500|just over 1,500 produced|131452
2017Q4|sx|year|100000|about 100,000 in the year|131453
2018Q1|sx|year|100000|about 100,000 in the year|131451
2018Q2|sx|quarter|21800|similar to Q1|104819
2018Q3|sx|year|100000|about 100,000 in the year|104838
2018Q3|m3|quarter|52500|50,000 to 55,000 produced|104838
2018Q4|sx|year|100000|about 100,000 in the year|104841
2018Q4|m3|quarter|55840|should continue to increase: last quarter's number|104841
2019Q1|sx|quarter|21800|slightly below Q1 2018|104865
2019Q1|m3|quarter|51394|about 10,000 below production, which rises from 61,394|104865
2019Q2|total|quarter|95000|90,000 to 100,000|104938
2019Q3|total|quarter|95200|increase on the quarter before: last quarter's number. Other reading: 360,000 to 400,000 in the year|105213
2019Q4|total|quarter|97000|increase on the quarter before: last quarter's number. Other reading: above 360,000 in the year|11410
2024Q4|total|year|1808581|slight growth in 2024: last year's total|501520
2025Q1|total|year|1789226|return to growth in 2025: last year's total|1828920"""
out("outlook.csv", ["quarter","scope","basis","value","words","source"], [x.split("|")[:5] + ["Quartr document " + x.split("|")[5]] for x in O.split("\n")])
json.dump([[q, d, n, n, 0, "", "", "", "", "results letter, Quartr document " + s] for q, d, n, s in (("2014Q1","2014-05-07",6457,"131466"),("2014Q2","2014-07-31",7579,"131464"),("2014Q3","2014-11-05",7785,"131465"),("2014Q4","2015-02-11",9834,"131462"))], open(H / "counts_before_2015.json", "w"), indent=0)
