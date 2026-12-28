"""Builds data/prices.csv from the World Bank file on disk, and data/units.csv from the typed tables data/units_typed.txt (notices) and data/units_reports.txt (reports)."""
import csv, openpyxl, statistics as st
wb = openpyxl.load_workbook("../c_antofagasta/data/CMO-Historical-Data-Monthly.xlsx", read_only=True)
R = list(wb["Monthly Prices"].iter_rows(values_only=True))
col = {"copper": 64, "lead": 65, "zinc": 68, "gold": 69, "silver": 71}
assert [R[4][c].strip() for c in col.values()] == ["Copper", "Lead", "Zinc", "Gold", "Silver"], [R[4][c] for c in col.values()]
Q = {}
for r in R[6:]:
    if r[0] and r[0][:4] >= "2014":
        for m, c in col.items(): Q.setdefault((m, f"{r[0][:4]}Q{(int(r[0][5:]) + 2) // 3}"), []).append(float(r[c]) / (1 if m in ("gold", "silver") else 2204.62262))
with open("data/prices.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["metal", "quarter", "average"])
    for (m, q), v in sorted(Q.items()):
        if len(v) == 3: w.writerow([m, q, st.mean(v)])
N = {"C": "Chelopech", "A": "Ada Tepe", "V": "Vares"}; out, dates = [], []
for fn, kind in (("data/units_typed.txt", "notice"), ("data/units_reports.txt", "report")):
    for l in open(fn):
        t = l.split()
        if not t: continue
        q, on, res = t[:3]; dates.append((q, res)) if kind == "notice" else None
        b = "n" if t[-1] == "n" else "y"; t = t[3:-1] if b == "n" else t[3:]
        i = 0
        while i < len(t):
            m = t[i]; j = next((k for k in range(i + 1, len(t)) if t[k] in N), len(t)); v = t[i + 1:j]; i = j
            for k, me in enumerate(["gold", "copper"]):
                if m == "A" and me == "copper": continue
                out.append([q, N[m], me, v[k], v[k + 2] if len(v) > 3 else "", b if m == "A" else "y", on, kind, fn])
            for k, me in enumerate(["silver", "zinc", "lead"]):
                if len(v) > 4: out.append([q, N[m], me, v[4 + 2 * k], v[5 + 2 * k], "y", on, kind, fn])
with open("data/units.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow("quarter,mine,metal,sold,produced,booked,printed,kind,source".split(",")); w.writerows(out)
with open("data/results_dates.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow(["quarter", "results"]); w.writerows(dates)
print(len(out), "unit rows;", len(Q), "metal quarters")
# revenue by mine, each number looked up again in that quarter's own report; year sums compared where the year report prints them
import glob
d = dict(dates); miss = []; rows = []
for l in open("data/revenue_typed.txt"):
    q, rep, *v = l.split(); t = open(glob.glob(f"data/reports/{rep}_*.txt")[0], encoding="utf8", errors="replace").read()
    for m, x in zip(("Chelopech", "Ada Tepe", "Vares"), v):
        if f"{int(x):,}" not in t: miss.append((q, m))
        rows.append([q, m, int(x) / 1000, d.get(q, "2017-02-15"), rep])
with open("data/revenue.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow("quarter,mine,revenue,results_date,source".split(",")); w.writerows(rows)
print(len(rows), "revenue rows; not found in the quarter's own report:", miss)
t = open(glob.glob("data/reports/18860_*.txt")[0], encoding="utf8", errors="replace").read()
for y, reps in ((2015, "10087"), (2016, "10087"), (2017, "10075"), (2018, "15615"), (2019, "7807"), (2020, "7799"), (2021, "7791"), (2022, "15607"), (2023, "16355"), (2024, "16839"), (2025, "18860")):
    t = open(glob.glob(f"data/reports/{reps}_*.txt")[0], encoding="utf8", errors="replace").read()
    for m in ("Chelopech", "Ada Tepe", "Vares"):
        s = round(sum(r[2] for r in rows if r[0][:4] == str(y) and r[1] == m) * 1000)
        if s: print(y, m, "sum of the quarters found in the year report:", any(f"{s + e:,}" in t for e in (-1, 0, 1)))
