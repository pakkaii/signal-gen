"""Writes revenue_early.csv, guidance_early.csv and early_traffic_early.csv: figures read by hand in ENAV's own reports of 2016 to 2019,
found on its investor pages. Documents are named, not linked: ENAV's terms ask that its pages are not deep-linked. Page = page of the PDF file."""
import csv
REV = """2015Q1 106.409 2016-05-19 42 c|Interim Report on operations at 31 March 2016
2015Q2 260.092 2016-09-26 65 c|Half-year financial report at 30 June 2016
2015Q3 441.876 2016-11-10 11 c|Interim Report on Operations at 30 September 2016
2015Q4 566.073 2017-03-16 133 c|Annual Financial Report 2016
2016Q1 111.186 2016-05-19 42 f|Interim Report on operations at 31 March 2016
2016Q2 265.520 2016-09-26 65 f|Half-year financial report at 30 June 2016
2016Q3 456.470 2016-11-10 11 f|Interim Report on Operations at 30 September 2016
2016Q4 583.297 2017-03-16 133 f|Annual Financial Report 2016
2017Q1 111.496 2017-05-10 13 f|Interim Financial Report at 31 March 2017
2017Q2 275.798 2017-08-09 74 f|Half-year Financial Report at 30 June 2017
2017Q3 478.511 2017-11-13 12 f|Interim Financial Report at 30 September 2017
2017Q4 615.331 2018-03-12 155 f|Annual Financial Report 2017
2018Q1 120.543 2018-05-14 14 f|Interim Financial Report at 31 March 2018
2018Q2 301.324 2018-08-02 80 f|Half-year Consolidated Financial Report at 30 June 2018
2018Q3 524.733 2018-11-13 15 f|Interim Financial Report at 30 September 2018
2018Q4 675.414 2019-03-11 67 f|Annual Financial Report 2018
2019Q1 124.080 2019-05-15 14 f|Interim Financial Report at 31 March 2019
2019Q2 310.141 2019-08-06 71 f|Consolidated Interim Financial Report at 30 June 2019
2019Q3 541.069 2019-11-13 13 f|Interim Financial Report at 30 September 2019
2019Q4 689.386 2020-03-12 135 f|Annual Financial Report 2019"""
NOTE = {"2015Q4": "annual report filed 31 March 2017; results announced 16 March", "2016Q4": "annual report filed 31 March 2017; results announced 16 March",
        "2017Q4": "results slides of 12 March 2018 print 615; the exact figure is in the annual report filed 30 March", "2018Q4": "results slides of 11 March 2019 print 675.4; the exact figure is in the annual report filed that month", "2019Q4": "results slides of 12 March 2020 print 689.4; the exact figure is in the annual report"}
with open("revenue_early.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["period", "ytd_eur_m", "unit", "release_date", "document", "page", "kind", "note"])
    for l in REV.splitlines():
        a, n = l.split("|"); p, v, d, pg, k = a.split()
        w.writerow([p, v, "EUR million, year to date", d, "ENAV, " + n, pg, "first print" if k == "f" else "comparative printed in the 2016 report", NOTE.get(p, "")])
G = [("2017", 2.8, "2017-03-31", "Annual Financial Report 2016, page 62", "Eurocontrol's forecast for Italy, service units, quoted as the outlook"),
     ("2018", 4.3, "2018-03-30", "Annual Financial Report 2017, page 80", "middle of 'between +3.2% and +5.4% for service units', Eurocontrol's estimate quoted as the outlook"),
     ("2018", 8.7, "2018-08-02", "Half-year Consolidated Financial Report at 30 June 2018, page 38", "year-end result 'at the levels recorded in the first half of the year', which was +8.7%"),
     ("2019", 7.4, "2019-08-06", "Consolidated Interim Financial Report at 30 June 2019, page 33", "growth for the entire year 'could equal' that of the first half, which was +7.4%")]
E = [("2018Q1", 7.6, "2018-03-12", "Results Presentation FY 2017", "en-route traffic, service units, January 2018")]
for fn, T in (("guidance_early.csv", G), ("early_traffic_early.csv", E)):
    with open(fn, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["applies_to", "growth_pct", "printed", "link", "what_it_is"])
        for a, g, d, s, n in T: w.writerow([a, g, d, "ENAV, " + s, n])
