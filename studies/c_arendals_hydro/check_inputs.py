"""Checks the inputs before the score. Nothing here sets a river or price value beside the company's revenue."""
import csv, datetime as dt, sys
import score as s
sys.stdout.reconfigure(encoding="utf-8"); mean = s.mean
qs = [q for a, b in (("2017Q1", "2017Q3"), ("2018Q1", "2018Q4"), ("2019Q1", "2019Q3"), ("2023Q1", "2026Q3")) for q in range(s.ix(a), s.ix(b) + 1)]
def hours(d):
    h = dt.datetime(d.year, d.month, d.day, tzinfo=s.OSLO).astimezone(s.UTC); e = d + dt.timedelta(1); e = dt.datetime(e.year, e.month, e.day, tzinfo=s.OSLO).astimezone(s.UTC)
    while h < e: yield h.strftime("%Y-%m-%dT%H"); h += dt.timedelta(hours=1)
D = [d for q in qs for d in s.days(q)]; H = [u for d in D if d.year != 2018 or d.month < 10 for u in hours(d)]      # October to December 2018 is used with daily prices only
print("days in the quarters used", len(D), "| days without flow", sum(d not in s.QD for d in D), "| without price", sum(d not in s.PD for d in D), "| hours", len(H), "| hours without flow", sum(u not in s.QH for u in H), "| without price", sum(u not in s.PH for u in H))
allq = [d for d in s.QD]; print("flow by day", min(allq), "to", max(allq), "| gaps", (max(allq) - min(allq)).days + 1 - len(allq), "| lowest and highest m3/s", round(min(s.QD.values()), 1), round(max(s.QD.values())))
print("average flow 2007 to 2025", round(mean([v for d, v in s.QD.items() if d.year <= 2025]), 1), "m3/s; NVE's station list: 3558 million m3 a year =", round(3558.21e6 / 365.25 / 86400, 1))
qual = {}
for r in s.rd("data/flow_d.csv"): qual[r["quality"]] = qual.get(r["quality"], 0) + 1
print("quality marks of the daily values (0 unknown, 1 raw, 2 controlled, 3 corrected)", qual)
for nme, X, Y in (("flow", s.QH, s.QD), ("price", s.PH, s.PD)):
    g = []
    for d in D:
        v = [X[u] for u in hours(d) if u in X]
        if len(v) >= 23 and d in Y: g.append((mean(v), Y[d]))
    if g: print(f"{nme}: day value against the average of its hours, {len(g)} days: average gap {mean([abs(a - b) for a, b in g]):.2f}, largest {max(abs(a - b) for a, b in g):.1f}, average level {mean([b for a, b in g]):.1f}")
yr = [sum(s.E(q, stop=False) for q in range(y * 4, y * 4 + 4)) for y in range(2007, 2026)]
print("energy by the formula, average year 2007 to 2025:", round(mean(yr)), "GWh; NVE's normal 1991 to 2020 for both plants: 489 GWh")
print("share of days at the limit of Bøylefoss:", f"{100 * mean([s.SHARE * s.QD[d] >= 124 for d in D if d in s.QD]):.0f}%")
R = {y: [s.REV[q][0] for q in range(y * 4, y * 4 + 4) if q in s.REV] for y in range(2017, 2027)}
for y, t in [(int(r["year"]), float(r["revenue"])) for r in s.rd("data/printed_years.csv")]: print("quarters of", y, "against the printed year: gap", round(sum(R[y]) - t))
pr = {r["quarter"]: float(r["eur"]) for r in s.rd("data/printed_prices.csv")}
print("average NO2 price against the company's printed one, 13 quarters: largest gap", round(max(abs(s.PE(s.ix(k)) - v) for k, v in pr.items()), 2), "euro")
print("reservoir weeks", len(s.RD), min(s.RD), max(s.RD), "| filling", min(s.RD.values()), max(s.RD.values()), "| zone months", len(s.ZM))
