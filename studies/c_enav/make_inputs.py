"""Writes revenue.csv, guidance.csv and early_traffic.csv: figures read by hand on Quartr, one link per value."""
import csv
S = "https://web.quartr.com/m/sources/"
REV = """2019Q1 124.080 2020-05-14 s45862780344 16 comparative
2019Q2 310.141 2020-09-29 s55893609110 70 comparative
2019Q3 541.069 2020-11-12 s51135060424 18 comparative
2019Q4 689.386 2021-04-21 s50368543189 144 comparative
2020Q1 94.271 2020-05-14 s45862780344 16 first
2020Q2 110.024 2020-09-29 s55893609110 70 first
2020Q3 186.635 2020-11-12 s51135060424 18 first
2020Q4 233.136 2021-04-21 s50368543189 144 first
2021Q1 30.071 2021-05-13 s57538438284 14 first
2021Q2 86.138 2021-08-03 s81991578985 72 first
2021Q3 221.137 2021-11-11 s70796518858 16 first
2021Q4 324.025 2022-04-21 s68248451201 138 first
2022Q1 100.451 2022-05-12 s67523726277 46 first
2022Q2 274.764 2022-08-03 s59494201292 58 first
2022Q3 500.416 2022-11-15 s48276653840 14 first
2022Q4 648.162 2023-03-15 s44503610040 141 first
2023Q1 123.512 2023-05-11 s64490053614 12 first
2023Q2 308.379 2023-08-03 s62650204358 55 first
2023Q3 536.890 2023-11-14 s48772604748 13 first
2023Q4 694.951 2024-03-21 s57410015566 126 first
2024Q1 127.873 2024-05-14 s49915909897 13 first
2024Q2 326.178 2024-08-05 s83508448938 58 first
2024Q3 567.131 2024-11-14 s76200365741 13 first
2024Q4 732.228 2025-04-01 s67305609130 213 first
2025Q1 149.700 2025-05-14 s85027948061 13 first
2025Q2 381.503 2025-07-31 s82973164846 53 first
2025Q3 654.852 2025-11-12 s50799132726 15 first
2025Q4 846.008 2026-03-23 s80470054843 211 first
2026Q1 159.848 2026-05-12 s67855047423 13 first
2026Q2 398.778 2026-08-03 s55808620609 75 first
2026Q3 690.613 2026-11-12 s76245654188 17 first"""
with open("revenue.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["period", "ytd_eur_m", "unit", "release_date", "document_link", "page", "kind"])
    for l in REV.splitlines():
        p, v, d, s, pg, k = l.split(); w.writerow([p, v, "EUR million, year to date", d, S + s, pg, "first print" if k == "first" else "comparative printed a year later"])
G = [("2024", 6.7, "2024-03-21", "s68884859560", "11.3 million service units, +6.7%"),
     ("2024", 10.8, "2024-11-14", "s71146949341300050522892", "traffic outlook raised to 10.8%"),
     ("2025", 6.2, "2025-04-01", "s53201632663977884719292", "6.2% increase in 2025 compared to 2024 (call, about minute 32)"),
     ("2025", 7.0, "2025-07-31", "s86095329819948774697915", "'will land in a 7% area'"),
     ("2025", 6.2, "2025-11-12", "s71366123768202944103849", "back to 6.2%, 'still confirmed'"),
     ("2026", 3.0, "2025-11-12", "s48794714910936882344223", "'we still confirm the 3%' for 2026"),
     ("2026", 4.1, "2026-05-12", "s90317704898010341093999", "4.1% in the budget; official outlook postponed to August"),
     ("2026", 5.9, "2026-08-03", "s59012936022354560210479", "'slightly below 6%', written here as 5.9"),
     ("2026", 7.0, "2026-11-12", "s84383844903", "'approximately 7%'")]
E = [("2024Q1", 10.6, "2024-03-21", "s55804866823746204970794", "service units, February (call, about minute 19)"),
     ("2024Q2", 11.9, "2024-05-14", "s57139808954495021509631", "number of FLIGHTS, April"),
     ("2024Q3", 7.9, "2024-08-05", "s78210770200407629685026", "number of FLIGHTS, July"),
     ("2024Q4", 9.8, "2024-11-14", "s78689947318315643564498", "en-route, October"),
     ("2025Q1", 7.35, "2025-04-01", "s88024447932523634936653", "service units, plain average of January 7.1 and February 7.6 (call, about minute 33)"),
     ("2025Q2", 7.1, "2025-05-14", "s72746799420519274351283", "April, just out from Eurocontrol"),
     ("2026Q1", 7.6, "2026-03-23", "s56375009431231125978145", "service units, January and February"),
     ("2026Q2", 3.0, "2026-05-12", "s64605851436355634764162", "number of FLIGHTS, April, 'around 3%'"),
     ("2026Q3", 6.7, "2026-08-03", "s76223460192665856119581", "FLIGHT movements, July")]
EV = {"2025-04-01": "https://web.quartr.com/m/events/254379", "2024-03-21": "https://web.quartr.com/m/events/172953"}
for fn, T in (("guidance.csv", G), ("early_traffic.csv", E)):
    with open(fn, "w", newline="", encoding="utf-8") as f:
        w = csv.writer(f); w.writerow(["applies_to", "growth_pct", "printed", "link", "what_it_is"])
        for a, g, d, s, n in T: w.writerow([a, g, d, S + s if s else EV[d], n])
