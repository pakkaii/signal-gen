"""Builds stock.csv (SEC company data), cost.csv, extras.csv and guided_gap.csv (typed from Tesla's letters and decks, read through Quartr). No forecast here."""
import csv, datetime as dt, json, pathlib
H = pathlib.Path(__file__).resolve().parent
def out(n, head, rows):
    with open(H / n, "w", newline="", encoding="utf-8") as f: w = csv.writer(f); w.writerow(head); w.writerows(rows)
d = json.load(open(H.parent / "c_tesla_revenue/data/sec/tsla_facts.json", encoding="utf-8"))["facts"]["us-gaap"]
rows = []
for tag in ("InventoryFinishedGoods", "InventoryFinishedGoodsNetOfReserves"):
    for r in d[tag]["units"]["USD"]:
        e = dt.date.fromisoformat(r["end"])
        if e.year >= 2013: rows.append([f"{e.year}Q{e.month // 3}", round(r["val"] / 1e6, 3), r["filed"], f"data.sec.gov company data, {r['form']}, accession {r['accn']}"])
out("stock.csv", ["quarter", "value", "print_date", "source"], sorted(rows, key=lambda x: (x[0], x[2])))
C = {  # automotive cost of revenue (sales + leasing), million USD: value, Quartr document, own print or a later comparison column
"2015Q1": (631.745, "131457 (six months less Q2)"), "2015Q2": (666.386, "131457 (reprint)"), "2015Q3": (628.729, "131456 (reprint)"), "2015Q4": (896.441, "131455 (reprint)"),
"2016Q1": (779.316, "131457 (reprint)"), "2016Q2": (909.282, "131457"), "2016Q3": (1517.061, "131456"), "2016Q4": (1544.422, "131455"),
"2017Q1": (1662.675, "131452 (reprint)"), "2017Q2": (1648.011, "131452"), "2017Q3": (1930.846, "131451 (reprint)"), "2017Q4": (2191.172, "131451"),
"2018Q1": (2195.893, "104838 (reprint)"), "2018Q2": (2666.654, "104838"), "2018Q3": (4525.202, "104865 (reprint)"), "2018Q4": (4786.248, "104865"),
"2019Q1": (2973, "11410 (nine months less Q2 and Q3)"), "2019Q2": (4360, "11410 (reprint)"), "2019Q3": (4131, "11410"),
"2022Q4": (15785, "310312 (reprint)"), "2023Q1": (15755, "310312 (reprint)"), "2023Q2": (17179, "310312 (reprint)"), "2023Q3": (15957, "310312 (reprint)"), "2023Q4": (17498, "310312"),
"2024Q1": (14166, "1828920 (reprint)"), "2024Q2": (16207, "1828920 (reprint)"), "2024Q3": (15990, "1828920 (reprint)"), "2024Q4": (16510, "1828920"),
"2025Q1": (11700, "2683839 (reprint)"), "2025Q2": (13795, "2683839 (reprint)"), "2025Q3": (17590, "2683839 (reprint)"), "2025Q4": (14080, "2683839"),
"2026Q1": (12812, "3876595 (reprint)"), "2026Q2": (17053, "3876595")}
DOS = {"2018Q3": 31, "2018Q4": 19, "2019Q1": 30, "2019Q2": 18, "2019Q3": 17, "2022Q4": 13, "2023Q1": 15, "2023Q2": 16, "2023Q3": 16, "2023Q4": 15, "2024Q1": 28, "2024Q2": 18, "2024Q3": 19, "2024Q4": 12,
       "2025Q1": 22, "2025Q2": 24, "2025Q3": 10, "2025Q4": 15, "2026Q1": 27, "2026Q2": 15}
out("cost.csv", ["quarter", "auto_cost", "days_of_supply", "source"], [[q, v, DOS.get(q, ""), "Quartr document " + s] for q, (v, s) in C.items()])
out("extras.csv", ["quarter", "production", "prod_sx", "source"], [["2016Q1", 15510, 15510, "results letter Q1 2016, Quartr document 131459"]])
out("guided_gap.csv", ["quarter", "gap", "words", "source"], [
 ["2016Q2", 3000, "about 20,000 made, about 17,000 delivered", "Quartr document 131459"],
 ["2017Q4", round(.9 * 25076 - (100000 - 25000 - 22000 - 25930)), "S and X: 10% fewer made than in Q3 (25,076); 100,000 delivered in the year, 72,930 done; Model 3 left out (no number)", "Quartr document 131453"],
 ["2018Q3", "", "words only: Model 3 deliveries should outpace production", "Quartr document 104838"],
 ["2019Q1", 10000, "deliveries lower than production by about 10,000", "Quartr document 104865"],
 ["2019Q2", "", "words only: production in 2019 significantly higher than deliveries", "Quartr document 104938"]])
