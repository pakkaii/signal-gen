"""Typed from MTR's results announcements (HKEXnews; links in documents.csv). Each row: announcement date, year, period, then HK$ million as first printed.
'lr' is Light Rail and Bus; before 2012's full year the company printed it together with Intercity. 'hsr' includes Intercity from 2024 (none ran).
July to December = full year less January to June. Writes printed.csv and revenue.csv. Checks that the services add up to the printed total."""
import csv
#   announced     period  total  domestic cross airport lr   intercity hsr  others(None = total less the rest)
P = """2010-08-12 2010H1 5933+x 4114 1203 324 - - - -
2011-03-03 2010FY 12635 8668 2487 694 610 - - -
2011-08-11 2011H1 6392+x 4447 1264 360 321 - - -
2012-03-08 2011FY 13509 9300 2633 751 673 - - -
2012-08-13 2012H1 6914 4768 1351 387 343 - - -
2013-03-11 2012FY 14523 10035 2847 795 578 134 - -
2013-08-26 2013H1 7258 5023 1406 401 289 69 - -
2014-03-11 2013FY 15166 10511 2923 843 600 144 - -
2014-08-25 2014H1 7729 5375 1459 440 308 71 - -
2015-03-16 2014FY 16223 11318 3049 915 639 145 - -
2015-08-13 2015H1 8147 5684 1535 460 324 68 - -
2016-03-11 2015FY 16916 11819 3172 950 671 142 - -
2016-08-09 2016H1 8617 6051 1586 486 346 68 - -
2017-03-07 2016FY 17655 12395 3252 998 707 137 - -
2017-08-10 2017H1 8957 6349 1608 503 353 65 - -
2018-03-08 2017FY 18201 12840 3277 1076 707 135 - -
2018-08-09 2018H1 9328 6531 1723 559 358 72 - -
2019-03-07 2018FY 19490 13232 3472 1156 723 214 600 93
2019-08-08 2019H1 10690 6755 1716 576 370 82 1139 52
2020-03-05 2019FY 19938 12714 3164 1011 677 175 2098 99
2020-08-06 2020H1 6234 4657 514 107 243 21 - 34
2021-03-11 2020FY 11896 9229 516 140 481 20 1277 233
2021-08-12 2021H1 6004 5000 2 51 268 0 651 32
2022-03-10 2021FY 13177 11067 5 89 583 0 1363 70
2022-08-11 2022H1 5815 4782 - 33 248 0 723 27
2023-03-09 2022FY 13404 11245 4 128 561 0 1401 65
2023-08-10 2023H1 9342 6680 - 280 323 0 1172 45
2024-03-07 2023FY 20131 13995 - 664 658 0 2503 105
2024-08-15 2024H1 11138 7037 1698 391 336 0 1622 54
2025-03-06 2024FY 23013 14507 3562 803 698 0 3338 -
2025-08-14 2025H1 11509 7241 1810 402 355 0 1656 45
2026-03-12 2025FY 23595 14681 3796 854 712 0 3461 91
2026-08-13 2026H1 11850 7252 1930 428 357 0 1830 53"""
C = ["total", "domestic", "cross", "airport", "lightrail_bus", "intercity", "hsr", "other"]
F, D = {}, {}
for l in P.split("\n"):
    d, p, *v = l.split(); D[p] = d; F[p] = {c: (None if x in ("-",) else x if "x" in x else float(x)) for c, x in zip(C, v)}
# gaps filled from the printed total and the other services
F["2010H1"]["lightrail_bus"] = 5933 - 4114 - 1203 - 324
for p, f in F.items():
    if isinstance(f["total"], str): continue
    miss = [c for c in C[1:] if f[c] is None]; rest = f["total"] - sum(f[c] or 0 for c in C[1:])
    if p == "2020H1": f["hsr"] = rest
    elif p in ("2022H1", "2023H1", "2023FY"): f["cross"] = rest
    elif f["other"] is None: f["other"] = rest
    else: assert abs(rest) <= 1.5, (p, rest)
# 2010 and 2011: January to June was first printed as fare revenue only; the year's other rail income (printed in March) is split evenly. See frozen_amendment.json
for y in ("2010", "2011"): f = F[y + "H1"]; f["other"] = F[y + "FY"]["other"] / 2; f["total"] = float(f["total"][:4]) + f["other"]
R = {}
for y in range(2010, 2027):
    a, b = F.get(f"{y}H1"), F.get(f"{y}FY"); R[f"{y}H1"] = (D[f"{y}H1"], a)
    if b: R[f"{y}H2"] = (D[f"{y}FY"], {c: (b[c] or 0) - (a[c] or 0) for c in C})
h12 = R["2012H2"][1]; h12["lightrail_bus"] += h12["intercity"]; h12["intercity"] = 0      # January to June 2012 was printed with Intercity inside
L = {r["date"]: r["link"] for r in csv.DictReader(open("documents.csv", encoding="utf-8")) if r["kind"] == "results"}
with open("printed.csv", "w", newline="", encoding="utf-8") as h:
    w = csv.writer(h); w.writerow(["period", "announced"] + C + ["link"])
    for p in F: w.writerow([p, D[p]] + [F[p][c] if F[p][c] is not None else "" for c in C] + [L[D[p]]])
with open("revenue.csv", "w", newline="", encoding="utf-8") as h:
    w = csv.writer(h); w.writerow(["half", "release_date", "services_release_date"] + C + ["scope_change", "link"])
    for p, (d, v) in R.items(): w.writerow([p, d, d] + [v[c] if v[c] is not None else "" for c in C] + ["" , L[d]])
