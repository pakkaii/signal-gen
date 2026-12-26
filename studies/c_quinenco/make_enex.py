"""Enex quarterly sales as first printed (typed from the passages shown by extract.py), checked against the text of each release."""
import csv, pathlib, re
from get_data import Q, B
HERE = pathlib.Path(__file__).resolve().parent
T = """2013Q3 545163 339549 2013-11-29
2013Q4 522399 350564 2014-03-28
2014Q1 549303 342724 2014-05-30
2014Q2 535805 347407 2014-09-05
2014Q3 551941 545163 2014-11-28
2014Q4 539755 522399 2015-03-30
2015Q1 443871 549303 2015-05-29
2015Q2 423193 535805 2015-09-04
2015Q3 394654 551941 2015-11-26
2015Q4 435910 539755 2016-03-29
2016Q1 402197 443871 2016-05-27
2016Q2 407059 423193 2016-09-09
2016Q3 428212 394654 2016-11-28
2016Q4 453966 435910 2017-03-30
2017Q1 447843 402197 2017-05-29
2017Q2 455257 407059 2017-09-07
2017Q3 472102 428212 2017-11-27
2017Q4 513523 453966 2018-03-29
2018Q1 526404 447843 2018-05-29
2018Q2 541433 455257 2018-09-06
2018Q3 572537 472102 2018-11-28
2018Q4 635939 513523 2019-03-27
2019Q1 617216 526404 2019-05-29
2019Q2 638947 541433 2019-09-05
2019Q3 643810 572537 2019-11-28
2019Q4 670339 635939 2020-03-26
2023Q1 1203953 939989 2023-05-29
2023Q2 1165465 1051179 2023-09-07
2023Q3 1173523 1207126 2023-11-28
2023Q4 1260873 1288070 2024-03-28
2024Q1 1197497 1203953 2024-05-28
2024Q2 1219848 1165465 2024-09-05
2024Q3 1213285 1173523 2024-11-28
2024Q4 1223134 1260873 2025-03-27
2025Q1 1235808 1197497 2025-05-29
2025Q2 1192847 1219848 2025-09-11
2025Q3 1235904 1213285 2025-11-27
2025Q4 1292232 1223134 2026-03-30
2026Q1 1253853 1235808 2026-05-29
2026Q2 1593657 1192847 2026-09-10
2026Q3 1514500 1235904 2026-11-27"""
NOTE = {"2017Q4": "No release file on the site. Full-year sales of 1,888,725 (statements for 2017, sales note and commentary) less the three printed quarters. The release a year later prints the same 513,523. Date is that of the company's results notice.",
        "2018Q4": "Release prints its date as March 27, 2018, a slip for 2019.", "2017Q2": "Spanish edition; no English file found."}
URL = {"2017Q4": B + "2018/04/EF-Quinenco-diciembre-2017.pdf"}
MON = "January February March April May June July August September October November December".split()
with open(HERE / "enex.csv", "w", newline="", encoding="utf-8") as f:
    c = csv.writer(f); c.writerow(["period", "sales_mch", "year_ago_same_release_mch", "release_date", "source_url", "note"])
    for l in T.splitlines():
        q, a, b, d = l.split()
        c.writerow([q, a, b, d, URL.get(q) or B + Q[q], NOTE.get(q, "")])
        t = HERE / f"data/rel/{q}.txt"
        if not t.exists():
            print(q, "no text file"); continue
        s = t.read_text(encoding="utf-8")
        ok = all(re.search(f"{int(x):,}".replace(",", "[.,]"), s) for x in (a, b))
        y, m, dd = d.split("-")
        dt = re.search(rf"{MON[int(m) - 1]} {int(dd)}, {y}|{int(dd)} de septiembre de {y}", s)
        if not ok or not dt: print(q, "numbers", ok, "date", bool(dt))
rows = {r.split()[0]: r.split() for r in T.splitlines()}
for q, r in rows.items():
    y = f"{int(q[:4]) - 1}{q[4:]}"
    if y in rows and rows[y][1] != r[2]: print("comparative differs from first print", q)
print("4Q17:", 1888725 - 447843 - 455257 - 472102, "| 2025:", 1235808 + 1192847 + 1235904 + 1292232, "| rows", len(rows))
