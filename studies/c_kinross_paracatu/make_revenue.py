"""Typed figures -> typed.csv (as printed) -> revenue.csv (quarters). Nothing is compared with exports here."""
import csv
D = "https://web.quartr.com/m/documents/"
N = "https://www.kinross.com/English/news-and-investors/news-releases/press-release-details/"
# period, MD&A document, page, release date (Kinross's own list), produced, sold, metal sales  [9M/FY rows: totals]
M = [
("2018Q1",4042086,14,"2018-05-08",128200,128279,170.4), ("2018Q2",4042088,16,"2018-08-01",121226,117043,153.3), ("2018Q3",4042092,16,"2018-11-07",126515,125700,152.2),
("2018_9M",4042092,16,"2018-11-07",375941,371022,475.9), ("2018_FY",4042094,21,"2019-02-13",521575,523417,663.1),
("2019Q1",4042095,14,"2019-05-07",146776,146397,190.7), ("2019Q2",4042097,15,"2019-07-31",186167,186520,242.8), ("2019Q3",4042103,15,"2019-11-06",146396,145662,212.4),
("2019_9M",4042103,15,"2019-11-06",479339,478579,645.9), ("2019_FY",4042105,20,"2020-02-12",619563,619009,856.3),
("2020Q1",4042107,12,"2020-05-05",124367,121197,191.8), ("2020Q2",4042109,14,"2020-07-29",138851,140646,240.8), ("2020Q3",4042111,13,"2020-11-04",131000,128782,245.3),
("2020_9M",4042111,13,"2020-11-04",394217,390625,677.9), ("2020_FY",4042115,20,"2021-02-10",542435,541506,960.7),
("2021Q1",4042117,11,"2021-05-11",126547,126811,225.8), ("2021Q2",4042119,14,"2021-07-28",150919,143474,260.0), ("2021Q3",4042121,14,"2021-11-10",134425,133924,239.8),
("2021_9M",4042121,14,"2021-11-10",411891,404209,725.6), ("2021_FY",4042123,21,"2022-02-16",550560,549900,987.9),
("2022Q1",4042127,14,"2022-05-10",108009,101886,189.7), ("2022Q2",4042129,17,"2022-07-27",129423,133472,250.0), ("2022Q3",4042131,16,"2022-11-09",159113,152616,263.9),
("2022_9M",4042131,16,"2022-11-09",396545,387974,703.6), ("2022_FY",4042133,21,"2023-02-15",577354,571164,1021.5),
("2023Q1",4042135,11,"2023-05-09",123334,128344,242.6), ("2023Q2",4042137,11,"2023-08-02",164243,163889,322.9), ("2023Q3",4042138,22,"2023-11-08",172482,167105,321.7),
("2023_9M",4042138,22,"2023-11-08",460059,459338,887.2), ("2023_FY",4042141,18,"2024-02-14",587999,592224,1149.6),
("2024Q1",4042145,8,"2024-05-07",128273,128110,264.4), ("2024Q2",4042147,10,"2024-07-31",130228,130174,304.6), ("2024Q3",4042148,18,"2024-11-05",146174,145235,358.0),
("2024_9M",4042148,18,"2024-11-05",404675,403519,927.0), ("2024_FY",4042153,17,"2025-02-12",528574,528209,1258.9),
("2025Q1",4042156,9,"2025-05-06",146639,146855,417.7), ("2025Q2",4042160,11,"2025-07-30",149264,148787,487.0), ("2025Q3",4042162,11,"2025-11-04",150367,149903,516.3),
("2025_9M",4042162,11,"2025-11-04",446270,445545,1421.0), ("2025_FY",4042164,16,"2026-02-18",601318,600110,2058.1),
("2026Q1",4042166,10,"2026-04-29",160583,158849,772.4), ("2026Q2",3924559,11,"2026-07-29",157526,157011,700.5), ("2026Q3",3924563,12,"2026-10-28",146428,142714,607.0),
]
# 2017 metal sales: year-ago columns of the 2018 reports (warm-up only)
C = [("2017Q1",4042086,14,"2018-05-08",125.9), ("2017Q2",4042088,16,"2018-08-01",173.2), ("2017Q3",4042092,16,"2018-11-07",67.8),
     ("2017_9M",4042092,16,"2018-11-07",366.9), ("2017_FY",4042094,21,"2019-02-13",447.0)]
# 2015 to 2017 ounces: first printed in the news releases (mine table)
R = [("2015Q1","2015-05-05","2015/Kinross-Reports-2015-Second-Quarter-Results-7292015",124685,124929), ("2015Q2","2015-07-29","2015/Kinross-Reports-2015-Second-Quarter-Results-7292015",110366,107169),
("2015Q3","2015-11-10","2015/Kinross-Reports-2015-Third-Quarter-Results",129064,134838), ("2015Q4","2016-02-10","2016/Kinross-Reports-2015-Fourth-Quarter-and-Full-Year-Results",113547,117796),
("2016Q1","2016-05-10","2016/Kinross-Reports-2016-First-Quarter-Results",119376,117090), ("2016Q2","2016-07-27","2016/Kinross-Reports-2016-Second-Quarter-Results",126774,126365),
("2016Q3","2016-11-02","2016/Kinross-reports-2016-third-quarter-results",111889,111796), ("2016Q4","2017-02-15","2017/Kinross-reports-2016-fourth-quarter-and-full-year-results",124975,127576),
("2017Q1","2017-05-02","2017/Kinross-reports-2017-first-quarter-results",108096,103276), ("2017Q2","2017-08-02","2017/Kinross-reports-2017-second-quarter-results",138869,137056),
("2017Q3","2017-11-08","2017/Kinross-reports-2017-third-quarter-results",46971,53076), ("2017Q4","2018-02-14","2018/Kinross-reports-2017-fourth-quarter-and-full-year-results",66023,62843)]
out = []
def add(p, m, v, d, link, page, basis):
    out.append([p, m, v, "US$ million" if m == "metal_sales" else "gold-equivalent ounces", d, link, page, basis])
T = {r[0]: r for r in M}
for y in range(2018, 2027):
    q = [T[f"{y}Q{i}"] for i in (1, 2, 3)]
    if y < 2026:
        n, f = T[f"{y}_9M"], T[f"{y}_FY"]
        for j, tol in ((4, 5), (5, 5), (6, .25)):
            gap = sum(x[j] for x in q) - n[j]
            print(y, ["produced", "sold", "metal sales"][j - 4], "three quarters less nine months:", round(gap, 1), "" if abs(gap) <= tol else "  <-- CHECK")
        q.append((f"{y}Q4", f[1], f[2], f[3], f[4] - n[4], f[5] - n[5], round(f[6] - n[6], 1)))
    for x in q:
        b = "printed" if x[0][-1] != "4" else "full year less nine months"
        note = {"2023Q3": "; sales from the segment note, ounces from the July to September 2024 release (year-ago column)", "2024Q3": "; sales from the segment note, ounces from that quarter's release"}.get(x[0], "")
        for m, j in (("metal_sales", 6), ("oz_sold", 5), ("oz_produced", 4)):
            add(x[0], m, x[j], x[3], D + str(x[1]), x[2], b + note)
c = {r[0]: r for r in C}
for p in ("2017Q1", "2017Q2", "2017Q3"):
    add(p, "metal_sales", c[p][4], c[p][3], D + str(c[p][1]), c[p][2], "year-ago column, warm-up only")
add("2017Q4", "metal_sales", round(447.0 - 366.9, 1), "2019-02-13", D + "4042094", 21, "full year less nine months, year-ago columns, warm-up only")
for p, d, u, a, b in R:
    note = "printed" if p != "2015Q1" else "from the next quarter's release (the May release page has no table)"
    add(p, "oz_sold", b, d, N + u + "/default.aspx", "", note); add(p, "oz_produced", a, d, N + u + "/default.aspx", "", note)
print("2017 ounces, releases against 2018 reports' year-ago columns:", sum(r[4] for r in R[8:]) == 356251, sum(r[3] for r in R[8:]) == 359959)
out.sort(key=lambda r: (r[1], r[0]))
with open("revenue.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["period", "measure", "value", "unit", "release_date", "link", "page", "basis"]); w.writerows(out)
with open("guidance.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f, lineterminator="\n"); w.writerow(["year", "brazil_output_guidance_oz", "release_date", "link", "page"])
    w.writerows([[2023, 580000, "2023-02-15", D + "3400498", 35], [2024, 510000, "2024-02-14", D + "3400469", 11], [2025, 585000, "2025-02-12", D + "3400389", 9], [2026, 600000, "2026-02-18", D + "3400114", 5]])
print(len(out), "rows")
for r in out:
    if r[1] != "oz_produced" and r[0][-1] == "4": print(r[0], r[1], r[2])
