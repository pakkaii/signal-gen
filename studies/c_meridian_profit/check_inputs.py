"""Input checks before the score: no forecast is worked out here. Periods, dates, gaps between halves, and that nothing was printed after it is used."""
import csv, datetime as dt
E = list(csv.DictReader(open("ebitdaf.csv", encoding="utf-8"))); M = {r["period"]: r for r in csv.DictReader(open("../c_meridian/margin.csv", encoding="utf-8")) if r["kind"] == "first print"}
print(len(E), "halves", E[0]["period"], "to", E[-1]["period"], "| missing pages:", [r["period"] for r in E if not r["pdf_page"].isdigit()])
print("results date differs from the margin study:", [(r["period"], r["printed"], M[r["period"]]["printed"]) for r in E if r["period"] in M and M[r["period"]]["printed"] != r["printed"]])
C = list(csv.DictReader(open("data/costs.csv", encoding="utf-8"))); print(len(C), "cost rows; order of dates ok:", [r["printed"] for r in C] == sorted(r["printed"] for r in C))
by = {(r["report"], r["span"]): r for r in C}
for r in C:      # this year's cost column against last year's column a year later
    n = by.get((f"{int(r['report']) + 100}", r["span"]))
    if n: d = float(n["last_year"]) - float(r["this_year"]); print("  cost line", r["report"], "reprinted a year later", "unchanged" if d == 0 else "changed")
for y in range(2011, 2027):
    k = [r for r in E if r["period"].startswith(str(y))]; assert len(k) == 2, y
