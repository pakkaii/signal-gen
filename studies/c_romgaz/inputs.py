"""Writes the five input files of score.py from figures read by hand in Romgaz's own documents, and checks the sums. No forecast is made here."""
import csv, pathlib, hashlib, json
H = pathlib.Path(__file__).resolve().parent
A18, A22, A23, A24, A25 = "2019-04-25", "2023-04-28", "2024-04-25", "2025-04-30", "2026-03-26"
# quarter | revenue | printed | gas | power | split printed | upstream | upstream printed | sources (file key, page of the pdf)
REV = f"""2017Q1|1497535|2018-08-14|1155694|191843|2018-08-14|1162214|2018-08-14|rep_2018H1 p54, half year less second quarter
2017Q2|894682|2018-08-14|738010|73099|2018-08-14|752293|2018-08-14|rep_2018H1 p54
2017Q3|849429|2018-11-15|594708|116779|2018-11-15|607740|2018-11-15|rep_2018Q3 p41
2017Q4|1343540|2018-05-15|1075315|82449|{A18}|1082716|{A18}|ann_2018 p178, p203-204, year less nine months
2018Q1|1482337|2018-05-15|1302531|56610|2018-08-14|1311207|2018-08-14|rep_2018H1 p54, half year less second quarter
2018Q2|992170|2018-08-14|818049|52279|2018-08-14|900563|2018-08-14|rep_2018H1 p54
2018Q3|970100|2018-11-15|816239|61155|2018-11-15|842719|2018-11-15|rep_2018Q3 p41
2018Q4|1556635|2019-02-15|1258532|127036|{A18}|1348254|{A18}|prelim_2018 p4; ann_2018 p178, p203-204
2019Q1|1713117|2019-05-15|1475769|47068|2019-05-15|1582958|2019-05-15|rep_2019Q1 p31
2019Q2|1161670|2019-08-14|1086549|3751|2019-08-14|1095460|2019-08-14|rep_2019H1 p59, p64-65
2019Q3|916069|2019-11-14|753867|33162|2019-11-14|798012|2019-11-14|rep_2019Q3 p40, p45-46
2019Q4|1289626|2020-02-25||||1140859|2020-04-30|prelim_2019 p5; ann_2019 p119, p145: 5080482 less 282505, 145478 and 7752, less nine months
2021Q1|1327248|2022-05-13|1144128|42082|2022-05-13|1216746|2022-05-13|rep_2022Q1 p32, p36
2021Q2|922783|2022-08-12|821610|670|2022-08-12|876469|2022-08-12|rep_2022H1 p55, p62-63
2021Q3|1246498|2022-11-15|1019665|102893|2022-11-15|1068065|2022-11-15|rep_2022Q3 p40, p46-47
2021Q4|2356397|2023-02-28|2057751|175951|2023-02-28|2119673|{A22}|prelim_2022 p7; ann_2022 p134
2022Q1|3925789|2022-05-13|3445382|320953|2022-05-13|3541564|2022-05-13|rep_2022Q1 p32, p36
2022Q2|3570260|2022-08-12|3237666|177630|2022-08-12|3302601|2022-08-12|rep_2022H1 p55, p62-63
2022Q3|3316500|2022-11-15|2599114|510144|2022-11-15|2662475|2022-11-15|rep_2022Q3 p40, p46-47
2022Q4|2567563|2023-02-28|2045266|321880|2023-02-28|2090183|{A22}|prelim_2022 p7; ann_2022 p134
2023Q1|2909038|2023-05-12|2568069|121352|2023-05-12|2669148|2023-05-12|rep_2023Q1 p33, p37
2023Q2|1988279|2023-08-11|1715606|79047|2023-08-11|1769254|2023-08-11|rep_2023H1 p61, p68
2023Q3|1912950|2023-11-15|1629266|88083|2023-11-15|1684494|2023-11-15|rep_2023Q3 p42, p49
2023Q4|2191611|2024-02-28|1854027|118494|2024-02-28|1943324|{A23}|prelim_2023 p6; ann_2023 p154
2024Q1|2273012|2024-05-15|1924483|109361|2024-05-15|2025783|2024-05-15|rep_2024Q1 p32, p38
2024Q2|1623927|2024-08-14|1325744|70909|2024-08-14|1431202|2024-08-14|rep_2024H1 p63, p71-72
2024Q3|1732795|2024-11-15|1404196|127035|2024-11-15|1482697|2024-11-15|rep_2024Q3 p41, p49-50
2024Q4|2299702|2025-02-28|1929669|68236|2025-02-28|2091667|{A24}|prelim_2024 p6; ann_2024 p298, p320-321
2025Q1|2380373|2025-05-15|2094453|113125|2025-05-15|2129222|2025-05-15|rep_2025Q1 p33, p40
2025Q2|1867692|2025-08-14|1623194|64195|2025-08-14|1659740|2025-08-14|rep_2025H1 p65, p72-73
2025Q3|1799508|2025-11-14|1530284|67714|2025-11-14|1572356|2025-11-14|rep_2025Q3 p40, p48
2025Q4|1978009|2026-02-27|1676009|136999|2026-02-27|1708623|{A25}|prelim_2025 p6; ann_2025 p317, p339
2026Q1|2137869|2026-05-15|1831984|109507|2026-05-15|1868787|2026-05-15|rep_2026Q1 p36, p44
2026Q2|1745107|2026-08-14|1512360|39347|2026-08-14|1574760|2026-08-14|rep_2026H1 p68, p77
2026Q3|1817605|2026-11-13|1436695|184139|2026-11-13|1491699|2026-11-13|rep_2026Q3 p43, p52"""
G = dict(zip("2017Q1 2017Q2 2017Q3 2017Q4 2018Q1 2018Q2 2018Q3 2018Q4".split(), (1668.1, 1036.4, 879.6, 1492.5, 1561.3, 1131.4, 947.6, 1434.9)))
W = dict(zip(G, (611.5, 388.2, 465.8, 398.3, 287.3, 178.9, 284.4, 414.5)))
NOTE = [("2018Q1", "2018-05-15"), ("2018Q2", "2018-08-14"), ("2018Q3", "2018-11-15"), ("2018Q4", "2019-02-15")]
N = [[q, d, "mcm", G[q], G[l], G["2017" + q[4:]], W[q], W[l], W["2017" + q[4:]], "results document, past volumes only"] for (q, d), l in zip(NOTE, ("2017Q4", "2018Q1", "2018Q2", "2018Q3"))]
for l in """2019Q1|2019-04-17|TWh|16.23|14.85|16.09|170.9|414.5|287.3
2019Q2|2019-07-22|TWh|11.8|16.2|11.9|0.8|170.8|178.9
2019Q3|2019-10-22|TWh|9|11.8|10|120.4|0.8|284.4
2019Q4|2020-01-28|TWh|12.9|9.0|15.0|298.0|120.4|414.5
2023Q1|2023-04-25|mcm|1301.7|1218.6|1374.2|323.0|271.0|345.3
2023Q2|2023-07-26|mcm|1048.0|1301.7|1107.6|174.5|323.0|199.3
2023Q3|2023-10-25|mcm|1032.0|1048.0|1040.9|143.9|174.5|294.8
2023Q4|2024-01-30|mcm|1142.9|1032.0|1218.6|321.1|143.9|271.0
2024Q1|2024-04-26|mcm|1208.4|1142.9|1301.7|263.8|321.1|323.0
2024Q2|2024-07-25|mcm|1036.4|1208.4|1048.0|186.9|263.8|174.5
2024Q3|2024-10-28|mcm|983.9|1036.4|1032.1|278.9|186.9|143.9
2024Q4|2025-02-03|mcm|1342.7|983.9|1142.9|150.7|278.9|321.1
2025Q1|2025-04-29|mcm|1385.5|1342.7|1208.4|199.7|150.7|263.8
2025Q2|2025-07-29|mcm|1141.1|1385.5|1036.4|141.8|199.7|186.9
2025Q3|2025-10-28|mcm|1102.9|1141.1|983.9|138.6|141.8|278.9
2025Q4|2026-02-04|mcm|1192.2|1102.9|1342.7|270.0|138.6|150.7
2026Q1|2026-04-28|mcm|1244.9|1192.2|1385.5|107.0|270.0|199.7
2026Q2|2026-07-27|mcm|1118.8|1244.9|1141.1|75.0|107.0|141.8
2026Q3|2026-10-27|mcm|1061.9|1118.8|1102.9|302.2|75.0|138.6""".splitlines(): N.append(l.split("|") + ["not_" + l[:6]])
PRICE = """2019-05|2022-02|68|2019-05-17|ann_2018 p9 (68 lei) with bind_2019 p2 (May 2019 to February 2022, households and heat only), papers of the shareholders' meeting of 17 May 2019
2022-04|2024-03|150|2022-08-12|rep_2022H1 p28, extended to March 2024 by later reports; no counted quarter hangs on the extension's day
2024-04|2025-03|150|2024-04-25|ann_2023 p30 still gives 150 lei for April 2024 to March 2025
2024-04|2025-03|120|2024-08-14|rep_2024H1 p5, p30: first Romgaz document with 120 lei
2025-04|2026-03|120|2025-04-30|ann_2024 p26 (extended to March 2026) and p28 (120 lei)
2026-04|2027-03|120|2026-04-28|READING: bind_2026 p6 says order 12/2026 runs to March 2027 but prints no price; the newest printed price is carried on
2026-04|2027-03|110|2026-08-14|rep_2026H1 p31: first Romgaz document with 110 lei"""
SHARE = """2023-02-28|.90|prelim_2022, 'over 90%' for the fourth quarter of 2022
2023-08-11|.8616|rep_2023H1, half year
2023-11-15|.852|rep_2023Q3, nine months
2024-02-28|.8643|prelim_2023 p3, year
2024-05-15|.91|rep_2024Q1 p16, quarter ('approximately 91%')
2024-08-14|.6511|rep_2024H1 p5, half year
2025-04-30|.5571|ann_2024 p26, year
2025-05-15|.695|rep_2025Q1 p17, quarter
2025-08-14|.8664|rep_2025H1, second quarter
2025-11-14|.8042|rep_2025Q3, nine months
2026-02-27|.808|prelim_2025, year
2026-05-15|.788|rep_2026Q1 p21, quarter
2026-08-14|.668|rep_2026H1 p5, second quarter
2026-11-13|.71|rep_2026Q3, nine months"""
BUDGET = """2018|2018-07-17|4774500|bcons_2018, group
2019|2019-04-11|5090255|bcons_2019 p4, group
2023|2023-01-18|10557571|bcons_2023 p4, group
2024|2024-01-30|8726150|bcons_2024 p4, group
2024|2024-05-31|7966739|group budget less the cut of the parent's own budget (8281973 to 7522562, brect_2024 p2)
2025|2025-03-14|7828992|bcons_2025, group
2026|2026-04-28|7899346|bcons_2026, group
2026|2026-09-28|7897532|group budget less the cut of the parent's own budget (7413730 to 7411916, brect_2026 p3)"""
def put(f, head, rows):
    with open(H / f, "w", newline="", encoding="utf8") as h: w = csv.writer(h); w.writerow(head.split(",")); w.writerows(rows)
sp = lambda s: [l.split("|") for l in s.splitlines()]
R = sp(REV)
put("revenue.csv", "quarter,revenue,printed,gas,power,split_printed,upstream,upstream_printed,source", R)
put("notices.csv", "quarter,printed,unit,gas_now,gas_last,gas_year_ago,power_now,power_last,power_year_ago,source", N)
put("prices.csv", "from,to,price,printed,source", sp(PRICE)); put("shares.csv", "printed,share,source", sp(SHARE)); put("budget.csv", "year,printed,operating_income,source", sp(BUDGET))
# checks
r = {x[0]: x for x in R}; bad = 0
def chk(name, got, want, tol=1.0):
    global bad; ok = abs(got - want) <= tol; bad += not ok; print("ok " if ok else "BAD", name, got, want)
yr = lambda y, j: sum(float(r[f"{y}Q{i}"][j]) for i in (1, 2, 3, 4))
chk("revenue 2018, first prints against later year", yr(2018, 1), 5004197, 3000); chk("revenue 2019", yr(2019, 1), 5080482)
chk("revenue 2022", yr(2022, 1), 13359653, 25000); chk("revenue 2023", yr(2023, 1), 9001878); chk("upstream 2018", yr(2018, 6), 4402748, 6); chk("upstream 2019 (half-year report moved 27458 into this segment)", yr(2019, 6) + 27458, 4644747)
chk("upstream 2022", yr(2022, 6), 11596818, 6); chk("upstream 2023", yr(2023, 6), 8066220); chk("upstream 2024", yr(2024, 6), 7031349); chk("upstream 2025", yr(2025, 6), 7069941)
n = {x[0]: x for x in N}
for q in n:
    a, b = int(q[:4]), int(q[5]); l = f"{a}Q{b-1}" if b > 1 else f"{a-1}Q4"
    if l in n and n[l][2] == n[q][2]:
        for j, nm in ((3, "gas"), (6, "power")):
            if abs(float(n[q][j + 1]) - float(n[l][j])) > .06: print("note: ", nm, "of", l, "printed as", n[l][j], "then as", n[q][j + 1])
    y = f"{a-1}Q{b}"
    if y in n and n[y][2] == n[q][2]:
        for j, nm in ((3, "gas"), (6, "power")):
            if abs(float(n[q][j + 2]) - float(n[y][j])) > .06: print("note: ", nm, "of", y, "printed as", n[y][j], "a year later as", n[q][j + 2])
for x in R:
    if x[3] and float(x[3]) + float(x[4]) > float(x[1]): print("BAD split", x[0]); bad += 1
print("problems:", bad)
fp = {f: hashlib.sha256((H / f).read_bytes()).hexdigest() for f in ("revenue.csv", "notices.csv", "prices.csv", "shares.csv", "budget.csv", "score.py", "frozen_choices.json")}
fp.update({"data/" + p.name: hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted((H / "data").glob("*.pdf"))})
json.dump(fp, open(H / "fingerprints.json", "w"), indent=0)
