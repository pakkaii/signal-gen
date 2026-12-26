"""Writes closings.csv and guidance.csv. NVR from ../c_nvr/nvr.csv, D.R. Horton from dhi.csv (make_dhi.py), the other four typed in from the
releases and calls named by their Quartr document number (https://web.quartr.com/m/documents/NUMBER). Then checks year totals."""
import csv, json, pathlib
H = pathlib.Path(__file__).parent; D = "https://web.quartr.com/m/documents/"
rd = lambda f: list(csv.DictReader(open(f, encoding="utf8"))); Q = [f"{y}Q{k}" for y in range(2015, 2027) for k in (1, 2, 3, 4)]
prev = lambda q: Q[Q.index(q) - 1]
span = lambda a, b: Q[Q.index(a): Q.index(b) + 1]
MHO = """2384 3137 2023-02-01 314068|2007 3301 2023-04-26 155157|1990 3508 2023-07-26 193754|2096 3433 2023-10-25 249394|2019 3002 2024-01-31 314068|2158 3391 2024-04-24 357051|2224 3422 2024-07-30 406825|2271 3174 2024-10-30 1761519
2402 2531 2025-01-29 1828601|1976 2847 2025-04-23 1899216|2348 2577 2025-07-23 2028303|2296 2189 2025-10-22 2195248|2301 1809 2026-01-28 2681511|1914 2245 2026-04-22 3251022|2206 2426 2026-07-29 3672384|2241 2046 2026-10-21 3912930"""
CCS = """2903 1810 2023-02-01 148879|1912 1920 2023-04-26 155464|2235 2002 2023-07-26 194116|2264 1887 2023-10-25 249765|3157 1070 2024-01-31 314368|2358 1590 2024-04-24 358109|2617 1753 2024-07-24 403593|2834 1580 2024-10-23 501574
3198 850 2025-01-29 1828938|2284 1258 2025-04-23 1899986|2587 1217 2025-07-23 2029205|2486 1117 2025-10-22 2196387|3030 789 2026-01-28 2683890|2013 1155 2026-04-22 3257511|2506 1264 2026-07-22 3672419|2442 1106 2026-10-28 3869347"""
PHM = """8848 12169 2023-01-31 313385|6394 13129 2023-04-25 154325|7518 13558 2023-07-25 192903|7076 13547 2023-10-24 248626|7615 12146 2024-01-30 313385|7095 13430 2024-04-23 356230|8097 12982 2024-07-23 402273|7924 12089 2024-10-22 500025
8103 10153 2025-01-30 1829561|6583 11335 2025-04-22 1898021|7639 10779 2025-07-22 2025561|7529 9888 2025-10-21 2193080|7821 8495 2026-01-29 2688770|6102 10427 2026-04-23 3254403|6997 10966 2026-07-22 3668536|6876 10298 2026-10-22 3868076"""
TMHC = """3797 5954 2023-02-15 2754223|2541 6267 2023-04-26 155048|3125 6165 2023-07-26 193639|2639 6118 2023-10-25 249209|3190 5289 2024-02-14 320429|2731 6244 2024-04-30 360936|3200 6256 2024-07-24 403034|3394 5692 2024-10-23 501020
3571 4742 2025-02-12 1840453|3048 5068 2025-04-23 1899082|3340 4461 2025-07-23 2027818|3324 3605 2025-10-22 2754298|3285 2819 2026-02-11 2802662|2268 3465 2026-04-22 3250848"""
NOTE = {("MHO", "2022Q4"): "year-ago column of the release a year later", ("PHM", "2022Q4"): "year-ago column of the release a year later",
        ("CCS", "2023Q4"): "year total 9,568 less the first three quarters", ("CCS", "2025Q4"): "3,030 new homes; 105 formerly let homes and 300 flats left out"}
out = []
for b, t in dict(MHO=MHO, CCS=CCS, PHM=PHM, TMHC=TMHC).items():
    for q, r in zip(Q[Q.index("2022Q4"):], t.replace("\n", "|").split("|")):
        c, k, d, i = r.split(); out.append([b, q, c, k, d, D + i, NOTE.get((b, q), "")])
nd = "2016-01-26 2016-04-21 2016-07-21 2016-10-20 2017-01-25 2017-04-20 2017-07-21 2017-10-19 2018-01-25 2018-04-19 2018-07-20 2018-10-18 2019-01-25 2019-04-22 2019-07-19 2019-10-18 2020-01-28".split()
nd2 = "2023-01-31 2023-04-25 2023-07-25 2023-10-24 2024-01-30 2024-04-23 2024-07-23 2024-10-22 2025-01-28 2025-04-22 2025-07-23 2025-10-22 2026-01-28 2026-04-22 2026-07-23 2026-10-22".split()
rel = dict(zip(span("2015Q4", "2019Q4"), nd)) | dict(zip(span("2022Q4", "2026Q3"), nd2))
filed = json.load(open(H.parent / "c_nvr/data/sec/sub_nvr.json", encoding="utf8"))["filings"]["recent"]["filingDate"]; missing = [d for d in rel.values() if d not in filed]
print("NVR results dates not in the SEC filing list saved by the NVR study (recent part):", missing)
for r in rd(H.parent / "c_nvr/nvr.csv"):
    if r["quarter"] in rel: out.append(["NVR", r["quarter"], r["settled"], r["backlog_units_end"], rel[r["quarter"]], r["source_url"], "studies/c_nvr/nvr.csv: " + r["printed_in"]])
for r in rd(H / "dhi.csv"):
    if r["quarter"] <= "2019Q4" or r["quarter"] >= "2022Q4": out.append(["DHI", r["quarter"], r["closings"], r["backlog_end"], r["release_date"], r["source"], "release saved by studies/c_dr_horton"])
out.sort(key=lambda r: (r[0], r[1]))
with open(H / "closings.csv", "w", newline="", encoding="utf8") as f: w = csv.writer(f); w.writerow("builder quarter closings backlog_end release_date source note".split()); w.writerows(out)
C = {(r[0], r[1]): int(r[2]) for r in out}; R = {(r[0], r[1]): r[4] for r in out}
for (b, y), t in {("CCS", 2023): 9568, ("CCS", 2024): 11007, ("PHM", 2023): 28603, ("PHM", 2024): 31219, ("PHM", 2025): 29572, ("MHO", 2025): 8921}.items():
    print(b, y, "sum of quarters", sum(C[b, f"{y}Q{k}"] for k in (1, 2, 3, 4)), "printed", t)
bad = [r for r in rd(H / "dhi.csv") if r["quarter"] >= "2023Q4" and r["yearago_printed"] and int(r["yearago_printed"]) != C["DHI", f"{int(r['quarter'][:4]) - 1}{r['quarter'][4:]}"]]; print("D.R. Horton year-ago columns that differ:", len(bad))
# forecasts: quarter it is for | kind | low | high | document. Printed with the results of the quarter before.
G = """PHM 2024Q1 q 6200 6600 3758548|PHM 2024Q2 q 7800 8200 5566677|PHM 2024Q3 q 7400 7800 3738087|PHM 2024Q4 q 7900 8300 3761544|PHM 2025Q1 q 6400 6800 5566685|PHM 2025Q2 q 7400 7800 5566688|PHM 2025Q3 q 7200 7600 3797919
PHM 2025Q4 q 7200 7600 5566694|PHM 2026Q1 q 5700 6100 5566696|PHM 2026Q2 q 6700 7100 5566709|PHM 2026Q3 q 7000 7400 3883654
PHM 2024Q1 fy 30000 30000 3758548|PHM 2024Q2 fy 31000 31000 5566677|PHM 2024Q3 fy 31000 31000 3738087|PHM 2024Q4 fy 31000 31000 3761544|PHM 2025Q1 fy 31000 31000 5566685|PHM 2025Q2 fy 29000 30000 5566688|PHM 2025Q3 fy 29000 29000 3797919
PHM 2025Q4 fy 29000 29400 5566694|PHM 2026Q1 fy 28500 29000 5566696|PHM 2026Q2 fy 28500 29000 5566709|PHM 2026Q3 fy 28500 29000 3883654
TMHC 2024Q1 q 2700 2700 320429|TMHC 2024Q2 q 3000 3000 360936|TMHC 2024Q3 q 3200 3200 403034|TMHC 2024Q4 q 3400 3400 501020|TMHC 2025Q1 q 2900 2900 1840453|TMHC 2025Q2 q 3200 3200 1899082|TMHC 2025Q3 q 3200 3300 2027818|TMHC 2025Q4 q 3100 3300 2754298|TMHC 2026Q1 q 2200 2200 2802662
TMHC 2024Q1 fy 12000 12000 320429|TMHC 2024Q2 fy 12500 12500 360936|TMHC 2024Q3 fy 12600 12800 403034|TMHC 2024Q4 fy 12725 12725 501020|TMHC 2025Q1 fy 13500 14000 1840453|TMHC 2025Q2 fy 13000 13500 1899082|TMHC 2025Q3 fy 13000 13500 2027818|TMHC 2025Q4 fy 12800 13000 2754298|TMHC 2026Q1 fy 11000 11000 2802662
CCS 2025Q1 q 2358 2358 3766582|CCS 2025Q2 q 2300 2500 3774136|CCS 2025Q3 q 2300 2500 2206769|CCS 2026Q1 q 2100 2300 3765906|CCS 2026Q2 q 2200 2400 3252877|CCS 2026Q3 q 2500 2700 3876793
CCS 2024Q1 fy 10000 11000 314368|CCS 2024Q2 fy 10000 11000 358109|CCS 2024Q3 fy 10700 11300 403593|CCS 2024Q4 fy 10900 11300 501574|CCS 2025Q1 fy 11700 12400 1828938|CCS 2025Q2 fy 10400 11000 1899986|CCS 2025Q3 fy 10000 10500 2029205|CCS 2025Q4 fy 10000 10250 2196387
CCS 2026Q1 fy 10000 11000 3765906|CCS 2026Q2 fy 9500 10500 3257511|CCS 2026Q3 fy 9750 10500 3672419
DHI 2017Q1 conv .88 .92 3592401|DHI 2017Q2 conv .81 .84 3593212|DHI 2017Q3 conv .88 .90 3587325|DHI 2017Q4 conv .83 .86 3588627|DHI 2018Q1 conv .97 1.00 3643278|DHI 2018Q2 conv .87 .89 3596155|DHI 2018Q3 conv .90 .93 3622464
DHI 2018Q4 q 11000 11500 3560596|DHI 2019Q1 q 12800 13300 3553437|DHI 2019Q2 q 14500 15000 3557489|DHI 2019Q3 q 15700 16000 3512488|DHI 2019Q4 q 12100 12400 3784397
DHI 2024Q1 q 20000 20500 3757304|DHI 2024Q2 q 23500 24000 3808780|DHI 2024Q3 q 24000 24500 3802095|DHI 2024Q4 q 17500 18000 2619105|DHI 2025Q1 q 20000 20500 2569943|DHI 2025Q2 q 22000 22500 2526368|DHI 2025Q3 q 23500 24000 2228896|DHI 2025Q4 q 17100 17600 2208460
DHI 2026Q1 q 19700 20200 3235822|DHI 2026Q2 q 23500 24000 3253685|DHI 2026Q3 q 22500 23000 3878279
DHI 2017Q1 fy 43500 45500 release|DHI 2017Q2 fy 44500 46000 release|DHI 2017Q3 fy 45800 46200 3587325|DHI 2017Q4 fy 50500 52500 release|DHI 2018Q1 fy 50500 52500 release|DHI 2018Q2 fy 51500 52500 release|DHI 2019Q2 fy 55000 56000 release|DHI 2019Q4 fy 60000 61000 release
DHI 2024Q2 fy 89000 91000 3808780|DHI 2024Q3 fy 90000 90500 3802095|DHI 2025Q2 fy 85000 87000 2526368|DHI 2025Q3 fy 85000 85500 2228896|DHI 2026Q1 fy 86000 88000 3235822|DHI 2026Q2 fy 86000 87500 3253685|DHI 2026Q3 fy 83800 84300 3878279"""
rows = []
for r in G.replace("\n", "|").split("|"):
    b, q, k, lo, hi, i = r.split(); d = R[b, prev(q)]
    if (b, q) == ("DHI", "2018Q4"): d = "2018-11-08"
    note = "said to be 'similar to' the first quarter of 2024 (2,358)" if (b, q, k) == ("CCS", "2025Q1", "q") else "'at least'" if (b, q, k) == ("TMHC", "2024Q1", "fy") else ""
    rows.append([b, q, k, float(lo), float(hi), d, D + i if i != "release" else f"D.R. Horton results release of {d}, saved by studies/c_dr_horton", note])
with open(H / "guidance.csv", "w", newline="", encoding="utf8") as f: w = csv.writer(f); w.writerow("builder for_quarter kind low high print_date source note".split()); w.writerows(rows)
print(len(out), "closings;", len(rows), "forecasts")
