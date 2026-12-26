"""Royalty line of Agenus by quarter ($ thousand, read by hand in its reports on Quartr), release dates (8-K filings) and total revenue (data.sec.gov)."""
import csv, json, pathlib
H = pathlib.Path(__file__).resolve().parent; S = "https://web.quartr.com/m/sources/s"
# quarter, royalty, milestone line, how, source page
R = [("2018Q1", 0, 0, "nil: six months to June equal the second quarter", "72439773987"), ("2018Q2", 5422, 0, "three months, comparison column", "72439773987"),
 ("2018Q3", 6526.291, 0, "three months", "47014529419"), ("2018Q4", 47733 - 30424 - 11947.982, 0, "year less nine months", "72063719165"),
 ("2019Q1", 17869 - 9263, 0, "six months less second quarter", "72439773987"), ("2019Q2", 9263, 0, "three months", "72439773987"), ("2019Q3", 12204, 0, "three months", "51144328271"),
 ("2019Q4", 30424 - 30073, 15100, "year less nine months; milestone booked on its own line", "72063719165"),
 ("2020Q1", 21002 - 7846, 0, "comparison column, 2021 report", "52599685257"), ("2020Q2", 7846, 0, "comparison column, 2021 report", "52599685257"), ("2020Q3", 8947, 0, "comparison column, 2021 report", "53185063768"),
 ("2020Q4", 46500 - 29950, 0, "year (rounded to 0.1m) less nine months", "75136361087"), ("2021Q1", 16310 - 7826, 0, "six months less second quarter", "52599685257"), ("2021Q2", 7826, 0, "three months", "52599685257"),
 ("2021Q3", 12593, 0, "three months", "53185063768"), ("2021Q4", 44400 - 28903, 0, "year (rounded to 0.1m) less nine months", "75136361087"),
 ("2022Q1", 17778 - 144, 0, "comparison column, 2023 report", "59664323678"), ("2022Q2", 144, 17316, "comparison column, 2023 report; milestone on its own line", "59664323678"), ("2022Q3", 9224, 7934, "comparison column, 2023 report; milestone on its own line", "75078185100"),
 ("2022Q4", 45285 - 27001, 0, "year less nine months", "56584720359"), ("2023Q1", 19106, 0, "comparison column, 2024 report", "68649871779"), ("2023Q2", 22068, 0, "three months", "59664323678"), ("2023Q3", 20360, 0, "three months", "75078185100"),
 ("2023Q4", 114572 - 61534, 0, "year less nine months", "72938981584"), ("2024Q1", 27767, 0, "three months", "68649871779"), ("2024Q2", 22582, 0, "three months", "80406572877"), ("2024Q3", 24658, 0, "three months", "46746307676"),
 ("2024Q4", 100978 - 75006, 0, "year less nine months", "50163357861"), ("2025Q1", 23556, 0, "three months", "46887631494"), ("2025Q2", 24831, 0, "nine months less two quarters; same in the 2026 comparison column", "59040658255"), ("2025Q3", 29148, 0, "three months", "59040658255"),
 ("2025Q4", 108588 - 77535, 0, "year less nine months", "69424450555"), ("2026Q1", 57291 - 28146, 0, "six months less second quarter", "74996762929"), ("2026Q2", 28146, 0, "three months", "74996762929"), ("2026Q3", 25410, 0, "three months", "53280448086")]
s = json.load(open(H / "data/subs.json", encoding="utf-8"))["filings"]["recent"]; D = sorted(d for d, f, i in zip(s["filingDate"], s["form"], s["items"]) if f == "8-K" and "2.02" in i)
# reported (event) date where the 8-K was filed late
FIX = {"2020-08-10": "2020-08-06"}
T = {}
for r in json.load(open(H / "data/rev2.json"))["units"]["USD"]: T.setdefault((r["start"], r["end"]), r["val"] / 1e6)
E = {"1": ("01-01", "03-31"), "2": ("04-01", "06-30"), "3": ("07-01", "09-30"), "4": ("10-01", "12-31")}
def total(q):
    y, k = q.split("Q"); v = T.get((f"{y}-{E[k][0]}", f"{y}-{E[k][1]}"))
    return v if v is not None else T[(f"{y}-01-01", f"{y}-12-31")] - T[(f"{y}-01-01", f"{y}-09-30")] if k == "4" else None
with open(H / "revenue.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow(["quarter", "royalty_musd", "milestone_musd", "total_revenue_musd", "release_date", "how", "source"])
    for q, v, m, how, src in R:
        end = f"{q[:4]}-{E[q[-1]][1]}"; d = min(x for x in D if x > end); w.writerow([q, round(v / 1000, 3), round(m / 1000, 3), round(total(q), 3), FIX.get(d, d), how, S + src])
