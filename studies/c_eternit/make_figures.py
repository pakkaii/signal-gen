"""figures.csv: export tonnes typed from each release (chart or table; page number of the PDF), with the release's own date."""
import csv
C={(r["year"]+"Q"+r["quarter"]):r["link"] for r in csv.DictReader(open("catalogue.csv",encoding="utf-8")) if r["row"]=="Release de Resultados"}
V="""2013Q1 22.8 2015-03-12 3 base only, read in the Q4 2014 release
2013Q2 34.7 2015-03-12 3 base only, read in the Q4 2014 release
2013Q3 31.9 2015-03-12 3 base only, read in the Q4 2014 release
2013Q4 32.6 2015-03-12 3 base only, read in the Q4 2014 release
2014Q1 33.0 2015-03-12 3 base only, read in the Q4 2014 release
2014Q2 31.8 2015-03-12 3 base only, read in the Q4 2014 release
2014Q3 33.9 2015-03-12 3 base only, read in the Q4 2014 release
2014Q4 34.3 2015-03-12 3 base only
2015Q1 32.8 2015-05-14 3
2015Q2 29.8 2015-08-06 3
2015Q3 23.3 2015-11-05 3
2015Q4 19.9 2016-03-28 3
2016Q1 19.7 2016-05-12 3
2016Q2 21.4 2016-08-11 3
2016Q3 20.7 2016-11-10 3
2016Q4 19.9 2017-03-17 3
2017Q1 21.8 2017-05-11 2
2017Q2 30.3 2017-08-10 2
2017Q3 24.4 2017-11-09 2
2017Q4 32.1 2018-04-27 5 late: after the 8 April forecast date for the next quarter
2018Q1 29.7 2018-05-25 2
2018Q2 22.5 2018-08-15 2
2018Q3 25.8 2018-11-14 4
2018Q4 31.6 2019-03-22 4
2019Q1 15.8 2019-05-10 3 all exports: home sales had ended in January 2019
2019Q2 0.0 2019-08-14 0 mine shut; zero as shown later in the Q4 2020 release
2019Q3 0.0 2019-11-14 0 mine shut; zero as shown later in the Q4 2020 release
2019Q4  2020-03-25 0 no tonnes printed in this release (2.9 appears in the Q4 2020 release)
2020Q1  2020-05-28 0 no tonnes printed in this release (5.7 appears in the Q4 2020 release)
2020Q2 18.0 2020-08-11 5
2020Q3 22.0 2020-11-10 6
2020Q4 29.3 2021-03-02 6
2021Q1 35.1 2021-05-11 6
2021Q2 49.781 2021-08-10 8
2021Q3 36.357 2021-11-09 8
2021Q4 37.183 2022-02-22 8
2022Q1 40.710 2022-05-11 8
2022Q2 54.808 2022-08-09 8
2022Q3 49.628 2022-11-08 8
2022Q4 48.914 2023-02-14 8
2023Q1 46.385 2023-05-09 8
2023Q2 47.510 2023-08-08 8
2023Q3 49.095 2023-11-07 8
2023Q4 45.823 2024-02-27 8
2024Q1 38.568 2024-05-07 8
2024Q2 40.909 2024-08-06 8
2024Q3 50.321 2024-11-05 8
2024Q4 37.092 2025-03-11 10
2025Q1 30.268 2025-05-13 8
2025Q2 47.158 2025-08-05 8
2025Q3 53.257 2025-11-11 8
2025Q4 38.269 2026-03-24 9
2026Q1 22.126 2026-05-12 8
2026Q2 37.381 2026-08-11 8
2026Q3 46.198 2026-11-10 8"""
out=[]
for l in V.splitlines():
    q,v,d,pg,*n=l.split(" ",4); out.append([q,v,d,pg if pg!="0" else "",n[0] if n else "",C.get("2014Q4" if q<"2014Q4" else q,"")])
csv.writer(open("figures.csv","w",newline="",encoding="utf-8")).writerows([["quarter","tonnes_k","release_date","pdf_page","note","link"]]+out)
F={o[0]:float(o[1]) for o in out if o[1]}
Y={2013:121.9,2014:133.0,2015:105.8,2016:81.7,2017:108.5,2018:109.6,2022:194.060,2023:188.813,2024:166.890,2025:168.951}
for y,t in Y.items(): s=sum(F[f"{y}Q{k}"] for k in range(1,5)); print(y,"quarters add to",round(s,3),"printed year",t,"" if abs(s-t)<=.2 else "CHECK")
print("9M26",round(sum(F[f"2026Q{k}"] for k in (1,2,3)),3),"printed 105.704")
