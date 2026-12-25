"""NVR's reported figures as read from its reports on Quartr -> nvr.csv. Dollars in thousands. '-' = not had."""
import csv
Q = "https://web.quartr.com/m/"
S = {  # key: (what, link)
 "AR14": ("annual report 2014, quarterly table p.68, year-end prices p.17", "sources/s64419947185"),
 "AR15": ("annual report 2015, quarterly table p.67; year-end price = backlog dollars / homes", "sources/s52203798490"),
 "AR16": ("annual report 2016, quarterly table p.68; year-end price = backlog dollars (p.18) / homes", "sources/s56135211408"),
 "AR17": ("annual report 2017, quarterly table p.74; year-end price from annual report 2019 p.19", "sources/s55624242620"),
 "AR18": ("annual report 2018, quarterly table p.76; year-end price from annual report 2019 p.19", "sources/s83924564521"),
 "AR19": ("annual report 2019, quarterly table p.73; price from the year-ago column of the 2020 releases (year end: annual report p.19)", "sources/s59558999157"),
}
for k, d in {"R20Q1": 2337640, "R20Q2": 2337639, "R20Q3": 2337635, "R21Q4": 132011, "R22Q1": 120721, "R22Q2": 124449, "R22Q3": 126564, "R23Q4": 314194, "R24Q1": 356321,
             "R24Q2": 402381, "R24Q3": 500164, "R24Q4": 1827783, "R25Q1": 1947444, "R25Q2": 2052617, "R25Q3": 2238780, "R25Q4": 2683709, "R26Q1": 3295113, "R26Q2": 3672278, "R26Q3": 3955042}.items():
    S[k] = (f"results release for 20{k[1:3]}{k[3:]}", f"documents/{d}")
T = """2012Q4 - - 4979 346.2 AR14
2013Q1 750868 2272 6217 - AR14
2013Q2 992210 2878 6617 - AR14
2013Q3 1167595 3342 5656 - AR14
2013Q4 1223808 3342 4945 373.2 AR14
2014Q1 799187 2211 6059 - AR14
2014Q2 1084080 2943 6531 - AR14
2014Q3 1185160 3236 6231 - AR14
2014Q4 1306632 3469 5475 384.6 AR14
2015Q1 941538 2534 6867 - AR15
2015Q2 1221111 3175 7488 - AR15
2015Q3 1374467 3607 7139 - AR15
2015Q4 1528084 4010 6229 381.3 AR15
2016Q1 1121504 3006 7360 - AR16
2016Q2 1361741 3581 8103 - AR16
2016Q3 1507451 3922 7658 - AR16
2016Q4 1718527 4419 6884 392.8 AR16
2017Q1 1247587 3256 8052 - AR17
2017Q2 1512714 3917 8813 - AR17
2017Q3 1633726 4158 8855 - AR17
2017Q4 1781494 4630 8531 384.2 AR17
2018Q1 1490093 3896 9809 - AR18
2018Q2 1750463 4611 10162 - AR18
2018Q3 1809345 4754 9710 - AR18
2018Q4 1954403 5186 8365 376.9 AR18
2019Q1 1643206 4493 9011 376.8 AR19
2019Q2 1757448 4720 9530 369.0 AR19
2019Q3 1873331 5124 9172 371.0 AR19
2019Q4 1946859 5331 8233 380.2 AR19
2020Q1 1555707 4230 9018 381.6 R20Q1
2020Q2 1588758 4296 10623 377.5 R20Q2
2020Q3 1920751 5180 12124 384.0 R20Q3
2020Q4 2263673 6060 11549 396.2 R21Q4
2021Q1 1963711 5072 12791 406.9 R22Q1
2021Q2 2224560 5685 12627 428.5 R22Q2
2021Q3 2336615 5683 12145 442.4 R22Q3
2021Q4 2176807 5100 12730 454.2 R21Q4
2022Q1 2309227 5214 13443 463.7 R22Q1
2022Q2 2610062 5820 12286 473.9 R22Q2
2022Q3 2739445 5949 10758 472.8 R22Q3
2022Q4 2668036 5749 9162 472.2 R23Q4
2023Q1 2131333 4639 10411 460.3 R24Q1
2023Q2 2283769 5085 11231 458.6 R24Q2
2023Q3 2512409 5606 10371 463.1 R24Q3
2023Q4 2387094 5332 10229 465.0 R23Q4
2024Q1 2286177 5089 11189 466.4 R24Q1
2024Q2 2547891 5659 11597 470.3 R24Q2
2024Q3 2677640 5908 11339 469.5 R24Q3
2024Q4 2780717 6180 9953 481.4 R24Q4
2025Q1 2350445 5133 10165 475.9 R25Q1
2025Q2 2548267 5475 10069 472.1 R25Q2
2025Q3 2560343 5639 9165 479.5 R25Q3
2025Q4 2635214 5668 8448 474.4 R25Q4
2026Q1 1834879 4015 10171 462.0 R26Q1
2026Q2 2279771 5058 10998 453.9 R26Q2
2026Q3 2349284 5268 10121 453.0 R26Q3"""
fh = open("nvr.csv", "w", newline="", encoding="utf8"); w = csv.writer(fh)
w.writerow("quarter,revenue_k,settled,backlog_units_end,backlog_price_end_k,printed_in,source_url,first_printed".split(","))
for ln in T.splitlines():
    q, r, s, u, p, k = ln.split(); b = lambda x: "" if x == "-" else x
    own = k.startswith("AR") or k == f"R{q[2:]}"
    w.writerow([q, b(r), b(s), b(u), b(p), S[k][0], Q + S[k][1], "yes" if own else "no: year-ago column"])
fh.close()
# orders printed in the releases: backlog at end = backlog at start + orders - settled
O = dict(zip("2023Q1 2023Q2 2023Q3 2023Q4 2024Q1 2024Q2 2024Q3 2024Q4 2025Q1 2025Q2 2025Q3 2025Q4 2026Q1 2026Q2 2026Q3".split(),
             (None, None, 4746, 5190, 6049, 6067, 5650, 4794, 5345, 5379, 4735, 4951, 5738, 5885, 4391)))
R = {r["quarter"]: r for r in csv.DictReader(open("nvr.csv", encoding="utf8"))}; ks = list(R)
for a, q in zip(ks, ks[1:]):
    if O.get(q): d = int(R[a]["backlog_units_end"]) + O[q] - int(R[q]["settled"]) - int(R[q]["backlog_units_end"]); print(q, "roll-forward", d)
Y = {2024: (10292425, 22836), 2025: (10094269, 21915), 2023: (9314605, 20662)}
for y, (v, n) in Y.items(): print(y, sum(int(R[f"{y}Q{k}"]["revenue_k"]) for k in (1, 2, 3, 4)) - v, sum(int(R[f"{y}Q{k}"]["settled"]) for k in (1, 2, 3, 4)) - n)
