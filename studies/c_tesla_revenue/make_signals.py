"""Counts from the delivery notices (files on disk) into signals.csv. Typed values are checked against the notice text."""
import csv, glob, html, pathlib, re, json
H = pathlib.Path(__file__).resolve().parent; S = H.parent / "f_car_registrations/data/sec/tesla"
# quarter: file prefix, deliveries, sx, m3, production, prod_sx, prod_m3, lease share of the total (None = not printed)
T = {
"2015Q1":("2015-04-03",10030,10030,0,None,None,None,None),"2015Q2":("2015-07-02",11507,11507,0,None,None,None,None),
"2015Q3":("2015-10-02",11580,11580,0,None,None,None,None),"2015Q4":("2016-01-04",17400,17400,0,None,None,None,None),
"2016Q1":("2016-04-04",14820,14820,0,None,None,None,None),"2016Q2":("2016-07-05",14370,14370,0,18345,18345,0,None),
"2016Q3":("2016-10-03",24500,24500,0,25185,25185,0,None),"2016Q4":("2017-01-03",22200,22200,0,24882,24882,0,None),
"2017Q1":("2017-04-03",25000,25000,0,25418,25418,0,None),"2017Q2":("2017-07-03",22000,22000,0,25708,25708,0,None),
"2017Q3":("2017-10-02",26150,25930,220,25336,25076,260,None),"2017Q4":("2018-01-03",29870,28320,1550,24565,22140,2425,None),
"2018Q1":("2018-04-03",29980,21800,8180,34494,24728,9766,None),"2018Q2":("2018-07-02",40740,22300,18440,53339,24761,28578,None),
"2018Q3":("2018-10-02",83500,27660,55840,80142,26903,53239,None),"2018Q4":("2019-01-02",90700,27550,63150,86555,25161,61394,None),
"2019Q1":("2019-04-04",63000,12100,50900,77100,14150,62950,None),"2019Q2":("2019-07-02",95200,17650,77550,87048,14517,72531,None),
"2019Q3":("2019-10-02",97000,17400,79600,96155,16318,79837,"15/8"),"2019Q4":("2020-01-03",112000,19450,92550,104891,17933,86958,8),
"2022Q4":("2023-01-03",405278,17147,388131,439701,20613,419088,4),"2023Q1":("2023-04-03",422875,10695,412180,440808,19437,421371,5),
"2023Q2":("2023-07-03",466140,19225,446915,479700,19489,460211,5),"2023Q3":("2023-10-02",435059,15985,419074,430488,13688,416800,4),
"2023Q4":("2024-01-02",484507,22969,461538,494989,18212,476777,2),"2024Q1":("2024-04-02",386810,17027,369783,433371,20995,412376,2),
"2024Q2":("2024-07-02",443956,21551,422405,410831,24255,386576,2),"2024Q3":("2024-10-02",462890,22915,439975,469796,26128,443668,3),
"2024Q4":("2025-01-02",495570,23640,471930,459445,22727,436718,5),"2025Q1":("2025-04-02",336681,12881,323800,362615,17161,345454,4),
"2025Q2":("2025-07-02",384122,10394,373728,410244,13409,396835,2),"2025Q3":("2025-10-02",497099,15933,481166,447450,11624,435826,2),
"2025Q4":("2026-01-02",418227,11642,406585,434358,11706,422652,3),"2026Q1":("2026-04-02",358023,16130,341893,408386,13775,394611,1),
"2026Q2":("2026-07-02",480126,12364,467762,451758,8822,442936,2),"2026Q3":("2026-10-02",486532,8295,478237,464391,7004,457387,1)}
# not a single printed number, worked out from printed ones
DER = {("2015Q4","sx"),("2016Q2","x"),("2017Q3","sx"),("2017Q3","prod_sx"),("2017Q4","sx"),("2017Q4","prod_sx"),("2018Q1","sx"),("2018Q2","sx"),("2018Q3","sx"),("2018Q4","sx")}
KEYS = ["deliveries","sx","m3","production","prod_sx","prod_m3","lease_pct"]
rows = []
for q,(d,*v) in T.items():
    fs = [f for f in glob.glob(str(S / (d + "_*"))) if re.search(r"ex9|exhibit9|exhibit991|ex991", f) and f.endswith("htm")]
    t = " ".join(html.unescape(re.sub(r"<[^>]+>", " ", open(f, encoding="utf-8", errors="replace").read())) for f in fs).replace("\u00a0", " ")
    if v[1] is not None: assert v[1] + v[2] == v[0], q
    if v[3]: assert v[4] + v[5] == v[3], q
    miss = [k for k, x in zip(KEYS, v) if isinstance(x, int) and x > 20 and f"{x:,}" not in t and not (x == v[0] and k == "sx")]
    print(q, d, "not printed as one number:", miss)
    if q == "2019Q3": v[6] = round((17400*.15 + 79600*.08) / 97000 * 100, 2)      # only the two groups' shares are printed
    acc = [r for r in json.load(open(S / "_filings.json")) if r["date"] == d and any(r["acc"] in f for f in fs)][0]["acc"]
    rows.append([q, d, *["" if x is None else x for x in v], "delivery notice, SEC filing " + acc])
rows += json.loads((H / "counts_before_2015.json").read_text()) if (H / "counts_before_2015.json").exists() else []
rows.sort()
with open(H / "signals.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["quarter","notice_date",*KEYS,"source"]); w.writerows(rows)
