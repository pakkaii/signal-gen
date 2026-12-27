"""Lead in days from the assumed customs date (8th of the month after the quarter) to the results; and what is known so far for October to December 2026."""
import csv, datetime as D, io, statistics as st, zipfile
r = {x["quarter"]: x["release_date"] for x in csv.DictReader(open("revenue.csv", encoding="utf-8"))}; L = {}
for q, d in r.items():
    y, k = int(q[:4]), int(q[5])
    if (2015 <= y <= 2018) or y >= 2024:
        f = D.date(y + (k == 4), 1 if k == 4 else 3 * k + 1, 8)
        if q == "2018Q1": f = D.date(2018, 4, 28)
        L[q] = (D.date.fromisoformat(d) - f).days
print(L); a = [v for q, v in L.items() if q[5] != "4"]; b = [v for q, v in L.items() if q[5] == "4"]
print("first three quarters: shortest", min(a), "median", st.median(a), "longest", max(a), "| fourth:", min(b), st.median(b), max(b))
C = {x["month"]: float(x["fob_usd"]) for x in csv.DictReader(open("../c_eternit/customs.csv", encoding="utf-8"))}
z = zipfile.ZipFile("../c_luk_fook_revenue/data/eurofxref-hist.zip"); E = {}
for x in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), "utf-8")):
    try: E.setdefault(x["Date"][:7], []).append(float(x["BRL"]) / float(x["USD"]))
    except ValueError: pass
print("newest ECB month", max(E), len(E[max(E)]), "days"); t = 0
for m in ("2026-10", "2026-11"): v = C[m] * st.mean(E[m]) / 1e6; t += v; print(m, "customs reais, million:", round(v, 1), "days of rates", len(E[m]))
print("October and November x 0.7724 =", round(t * .7724, 1), "million reais of revenue before December is added")
