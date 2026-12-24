"""Writes revenue.csv from figures read by hand on Quartr (company results decks). Million yen.
quarter = calendar quarter (2024Q1 = January to March 2024). *_restated: the same quarter on the
new basis (customers' currency swap points netted), first printed on 29 July 2024."""
import csv
import pathlib

HERE = pathlib.Path(__file__).resolve().parent
S = "https://web.quartr.com/m/sources/"
# quarter, revenue, commission, equity_commission, interest_income, fx, release, page link, page
FIRST = [
    ("2022Q2", 7252, 3933, 3372, 2865, 457, "2022-07-28", "s83437447397", 9),
    ("2022Q3", 7668, 4109, 3595, 3103, 417, "2022-10-27", "s61599648713", 9),
    ("2022Q4", 8037, 4033, 3531, 3256, 584, "2023-01-26", "s55847750992", 9),
    ("2023Q1", 8114, 3992, 3504, 3434, 579, "2023-04-27", "s82702877515", 9),
    ("2023Q2", 9472, 4850, 4342, 4178, 496, "2023-07-28", "s59298376511", 9),
    ("2023Q3", 9615, 4805, 4295, 4112, 644, "2023-10-26", "s84658136526", 9),
    ("2023Q4", 9812, 4470, 3961, 4030, 1089, "2024-01-26", "s80693862049", 9),
    ("2024Q1", 11308, 6265, 5704, 4339, 526, "2024-04-25", "s53366052324", 9),
    ("2024Q2", 9895, 5218, 4655, 3982, 697, "2024-07-29", "s45368841991", 9),
    ("2024Q3", 10390, 5376, 4792, 3785, 1236, "2024-10-29", "s57638025971", 10),
    ("2024Q4", 9413, 4604, 4102, 3681, 1136, "2025-01-29", "s66128094704", 9),
    ("2025Q1", 9506, 4772, 4258, 4034, 715, "2025-04-28", "s47704180295", 9),
    ("2025Q2", 11407, 5246, 4721, 4402, 1751, "2025-07-29", "s70910134846", 9),
    ("2025Q3", 12432, 6101, 5593, 5036, 1291, "2025-10-29", "s54966434091", 9),
    ("2025Q4", 13454, 6736, 6143, 5354, 1355, "2026-01-28", "s84434876114", 9),
    ("2026Q1", 15367, 7880, 7324, 6087, 1386, "2026-04-27", "s74571685479", 9),
    ("2026Q2", 17299, 8765, 8194, 7162, 1348, "2026-07-28", "s81488506443", 9),
    ("2026Q3", 16750, 7343, 6766, 7763, 1615, "2026-10-28", "s48335231638", 9),
]
# inputs only: read in the eight-quarter table of the 28 July 2022 deck, not first prints
OLDER = [("2020Q3", 7024, 4118, 3674, 2717, 216), ("2020Q4", 7381, 4421, 4015, 2763, 241),
         ("2021Q1", 8512, 5347, 4898, 2948, 230), ("2021Q2", 7476, 4249, 3851, 3090, 196),
         ("2021Q3", 7840, 4470, 4014, 3132, 268), ("2021Q4", 7865, 4410, 3953, 3171, 320),
         ("2022Q1", 7435, 4325, 3800, 2892, 261)]
NEW = {"2023Q2": (8799, 3453), "2023Q3": (8830, 3381), "2023Q4": (8835, 3277), "2024Q1": (10336, 3544)}
with open(HERE / "revenue.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow("quarter,revenue,commission,equity_commission,interest_income,fx,first_print,release_date,"
               "source_url,page,revenue_restated,interest_income_restated,restated_date,restated_url".split(","))
    for r in OLDER:
        w.writerow(list(r) + ["no", "", S + "s83263323166", 32, "", "", "", ""])
    for r in FIRST:
        n = NEW.get(r[0])
        w.writerow(list(r[:6]) + ["yes", r[6], S + r[7], r[8]] +
                   ([n[0], n[1], "2024-07-29", S + "s59032867086"] if n else ["", "", "", ""]))
print("rows", len(OLDER) + len(FIRST))
