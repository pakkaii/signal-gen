"""data/prices.csv: Brent (World Bank, saved by another study) and reais per dollar (Brazil's central bank, series 3698, saved by another study), three monthly averages per quarter."""
import csv, json
import openpyxl
W = openpyxl.load_workbook("../c_mmg/data/CMO-Historical-Data-Monthly.xlsx", read_only=True, data_only=True)["Monthly Prices"]
R = list(W.iter_rows(values_only=True)); h = next(i for i, r in enumerate(R) if r and r[2] == "Crude oil, Brent")
b = {r[0][:4] + "-" + r[0][5:]: float(r[2]) for r in R[h + 2:] if r[0]}
f = {d["data"][6:] + "-" + d["data"][3:5]: float(d["valor"]) for d in json.load(open("../f_brazil_exporters/data/bcb_usd_monthly_3698.json"))}
with open("data/prices.csv", "w", newline="") as o:
    w = csv.writer(o); w.writerow("quarter b1 b2 b3 f1 f2 f3".split())
    for y in range(2015, 2027):
        for q in range(1, 5):
            m = [f"{y}-{3 * q - 2 + i:02d}" for i in range(3)]
            if all(x in b and x in f for x in m): w.writerow([f"{y}Q{q}", *[b[x] for x in m], *[f[x] for x in m]])
print(R[h - 1], len(b), len(f))
