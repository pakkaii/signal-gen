"""Checks the typed figures: revenue = commission + net trading income + interest income (net trading read
separately from the decks' breakdown pages), and quarters add up to the printed year-to-date totals.
Also prints two shares quoted in results.md. Run: python -I -X utf8 checks.py"""
import csv
import datetime as dt
import pathlib

R = {r["quarter"]: r for r in csv.DictReader(open(pathlib.Path(__file__).resolve().parent / "revenue.csv", encoding="utf-8"))}
TRADING = {"2020Q3": 189, "2020Q4": 197, "2021Q1": 217, "2021Q2": 137, "2021Q3": 237, "2021Q4": 284, "2022Q1": 218,
           "2022Q2": 454, "2022Q3": 455, "2022Q4": 748, "2023Q1": 688, "2023Q2": 443, "2023Q3": 698, "2023Q4": 1313,
           "2024Q1": 704, "2024Q2": 695, "2024Q3": 1230, "2024Q4": 1128, "2025Q1": 700, "2025Q2": 1759, "2025Q3": 1295,
           "2025Q4": 1365, "2026Q1": 1399, "2026Q2": 1366, "2026Q3": 1639}
NEW = {"2023Q2": 495, "2023Q3": 645, "2023Q4": 1089, "2024Q1": 526}
v = lambda q, c="revenue": float(R[q][c])
bad = [q for q in R if abs(v(q) - v(q, "commission") - TRADING[q] - v(q, "interest_income")) > 2]
bad += [q + " new" for q in NEW if abs(v(q, "revenue_restated") - v(q, "commission") - NEW[q] - v(q, "interest_income_restated")) > 2]
print("quarters whose three lines do not add up to revenue:", bad or "none", "of", len(R), "+ 4 reprinted")
for name, qs, total in [("Apr-Dec 2022", ["2022Q2", "2022Q3", "2022Q4"], 22957), ("Apr-Dec 2023", ["2023Q2", "2023Q3", "2023Q4"], 28899),
                        ("Apr-Sep 2025", ["2025Q2", "2025Q3"], 23839), ("Apr-Sep 2026", ["2026Q2", "2026Q3"], 34048)]:
    print(name, sum(v(q) for q in qs), "printed", total)
for q in R:
    if R[q]["first_print"] == "yes" and q >= "2025":
        s = (v(q, "commission") + v(q, "fx")) / v(q)
        print(q, f"commission + currency = {100 * s:.0f}% of revenue")
lag = []
for q in R:
    if R[q]["release_date"]:
        y, k = int(q[:4]), int(q[5])
        end = dt.date(y + k // 4, k % 4 * 3 + 1, 1) - dt.timedelta(days=1)
        lag.append((dt.date.fromisoformat(R[q]["release_date"]) - end).days)
print("days from quarter end to results:", min(lag), "to", max(lag))
