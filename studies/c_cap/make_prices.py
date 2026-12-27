"""Iron ore, cfr spot, US dollars a tonne, monthly, from the World Bank Pink Sheet file (copy of 2 December 2026) to data/prices.csv"""
import csv, pathlib, openpyxl
D = pathlib.Path(__file__).resolve().parent / "data"
r = list(openpyxl.load_workbook(D / "raw/CMO-Historical-Data-Monthly.xlsx", read_only=True, data_only=True)["Monthly Prices"].iter_rows(values_only=True))
j = r[4].index("Iron ore, cfr spot")
o = [[x[0].replace("M", "-"), x[j]] for x in r[6:] if x[0] and x[0] >= "2012" and isinstance(x[j], (int, float))]
with open(D / "prices.csv", "w", newline="") as f: w = csv.writer(f); w.writerow(["month", "price"]); w.writerows(o)
print(len(o), o[0][0], o[-1][0])
