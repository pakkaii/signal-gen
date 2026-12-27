"""customs_reais.csv: the older study's customs months (kilos, dollars) beside the month's average dollar rate of Brazil's central bank (series 3698).
Every month from 2013 on gets a row; a month without customs amounts stays empty (counted as zero from 2014). The rate is checked against the ECB's file."""
import csv, io, json, statistics as st, zipfile
B = {f"{r['data'][6:]}-{r['data'][3:5]}": float(r["valor"]) for r in json.load(open("../f_brazil_exporters/data/bcb_usd_monthly_3698.json", encoding="utf-8"))}
C = {r["month"]: r for r in csv.DictReader(open("../c_eternit/customs.csv", encoding="utf-8"))}
ms = [f"{y}-{m:02d}" for y in range(2013, 2027) for m in range(1, 13) if f"{y}-{m:02d}" <= "2026-10"]
assert all(m in B for m in ms)
csv.writer(open("customs_reais.csv", "w", newline="", encoding="utf-8")).writerows([["month", "kg", "fob_usd", "rate"]] + [[m, C[m]["kg"] if m in C else "", C[m]["fob_usd"] if m in C else "", B[m]] for m in ms])
E = {}
z = zipfile.ZipFile("../c_luk_fook_revenue/data/eurofxref-hist.zip")
for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]), "utf-8")):
    try: E.setdefault(r["Date"][:7], []).append(float(r["BRL"]) / float(r["USD"]))
    except ValueError: pass
g = [abs(st.mean(E[m]) / B[m] - 1) * 100 for m in ms if m in E]
print(len(ms), "months;", len(g), "checked against the ECB: average gap", round(st.mean(g), 2), "% largest", round(max(g), 2), "%")
print("months with no customs row since 2014:", [m for m in ms if m >= "2014" and m not in C])
# reads the amounts only to test that they are whole numbers above zero; nothing is printed
assert all(int(C[m]["kg"]) > 0 and int(C[m]["fob_usd"]) > 0 for m in ms if m in C)
