"""Writes revenue.csv: CJ CGV's revenue in Korea by quarter (100 million won), typed from pages opened on 26 December 2026
after the rules were committed. kind: first = the quarter's own deck or an article of the release days; later = worked back
from a growth rate, a year total or a comparison column. Release dates: the company's own list (corp.cgv.co.kr, IR data),
except 2019Q3, where one paper carried the figure three days before the listed date."""
import csv, pathlib
Q = "https://web.quartr.com/m/sources/"; N = "https://biz.newdaily.co.kr/site/data/html/"; C = "CJ Newsroom, "
R = """2016Q2,2018.4,,later,no,1974 / 0.978 (growth printed in the 2017Q2 article)
2016Q3,2885.3,2016-11-08,later,no,2692 / 0.933 (growth printed in the 2017Q3 article)
2016Q4,2202.7,2017-02-09,later,no,2489 / 1.13 (growth printed without decimals in the 2017Q4 article)
2017Q1,2167.3,2017-05-12,later,no,2202 / 1.016 (growth printed in the 2018Q1 article)
2017Q2,1974,2017-08-10,first,yes,N2017/08/10/2017081010084.html
2017Q3,2692,2017-11-09,first,yes,xportsnews article 912611
2017Q4,2489,2018-02-08,first,yes,xportsnews article 940993
2018Q1,2202,2018-05-10,first,yes,xportsnews article 973329
2018Q2,2214,2018-08-09,first,yes,N2018/08/09/2018080900144.html
2018Q3,2820,2018-11-08,first,yes,xportsnews article 1040495
2018Q4,2512,2019-02-12,first,yes,xportsnews article 1075566
2019Q1,2488,2019-05-10,first,yes,xportsnews article 1111522
2019Q2,2663,2019-08-08,first,yes,N2019/08/08/2019080800222.html
2019Q3,2821,2019-11-04,first,yes,xportsnews article 1193037; N2019/11/07/2019110700190.html
2019Q4,2567,2020-02-11,first,yes,N2020/02/11/2020021100201.html
2022Q1,846,2022-05-13,later,no,1764 / 2.085 (growth printed in the 2023Q1 release)
2022Q2,1910,2022-08-05,later,no,year 7066 less the other three quarters
2022Q3,2360,2022-11-08,first,no,xportsnews article 1652093
2022Q4,1950,2023-02-08,first,no,CCJ CGV 2022 results of 2023.02.08
2023Q1,1764,2023-05-12,first,no,Creleased 2023.05.12
2023Q2,1968,2023-07-20,first,no,xportsnews article 1749867
2023Q3,2074,2023-10-30,first,no,xportsnews article 1787595
2023Q4,1927,2024-02-07,first,no,Creleased 2024.02.07
2024Q1,1801,2024-05-10,first,yes,Qs65952151704
2024Q2,1937,2024-08-08,first,yes,Qs69656629159
2024Q3,2093,2024-11-08,first,yes,Qs81754923522
2024Q4,1757,2025-02-07,first,yes,Qs46538168153
2025Q1,1283,2025-05-08,first,yes,Qs54399352696
2025Q2,1418,2025-08-07,first,yes,Creleased 2025.08.07
2025Q3,1962,2025-11-06,first,yes,Qs74240660868
2025Q4,1941,2026-02-03,first,yes,Qs51679190264
2026Q1,1754,2026-05-08,first,yes,Creleased 2026.05.08; also half-year 3414 less 1660 in the 2026Q2 deck
2026Q2,1660,2026-08-07,first,yes,Qs60052466657
2026Q3,2590,2026-11-06,first,yes,Qs70158792057"""
with open(pathlib.Path(__file__).parent / "revenue.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["quarter", "value", "release_date", "print", "target", "source"])
    for l in R.split("\n"):
        p = l.split(",", 5); s = p[5]
        s = Q + s[1:] if s.startswith("Qs") else C + s[1:] if s.startswith("C") else s.replace("N20", N + "20"); w.writerow(p[:5] + [s])
