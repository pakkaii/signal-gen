"""Builds counts.csv and diesel.csv (published) and data/market.csv (local). No revenue here."""
import csv, json, pathlib, sys, openpyxl
H = pathlib.Path(__file__).resolve().parent; D = H / "data"
def out(f, head, rows):
    with open(H / f, "w", newline="", encoding="utf-8") as g: w = csv.writer(g); w.writerow(head); w.writerows(rows)
S = [{r["data"][6:] + "-" + r["data"][3:5]: int(float(r["valor"])) for r in json.loads((D / f"sgs_{c}.json").read_text())} for c in (7384, 7385, 1380)]
out("counts.csv", ["month", "cars", "light_vans", "exports"], [[m, *(s[m] for s in S)] for m in sorted(S[0]) if all(m in s for s in S)])
w = openpyxl.load_workbook(H.parent / "c_vibra" / "data" / "mensal_brasil.xlsx", data_only=True).worksheets[0]
out("diesel.csv", ["month", "price"], [[r[0].strftime("%Y-%m"), r[4]] for r in w.iter_rows(min_row=18, values_only=True) if r[1] == "OLEO DIESEL" and r[4]])
m = openpyxl.load_workbook(D / "serie.xlsx", data_only=True)["Dados Mercado"]
out("data/market.csv", ["month", "market", "registered", "exported"], [[r[1].strftime("%Y-%m"), r[3] + r[4], r[3], r[4]] for r in m.iter_rows(min_row=5, max_row=240, values_only=True)
    if hasattr(r[1], "strftime") and all(isinstance(x, (int, float)) and x for x in r[3:5])])
C = {r["month"]: r for r in csv.DictReader(open(H / "counts.csv"))}; K = {r["month"]: r for r in csv.DictReader(open(D / "market.csv"))}
bad = [(k, round(float(K[k]["registered"]) / (int(C[k]["cars"]) + int(C[k]["light_vans"])) - 1, 3), round(float(K[k]["exported"]) / int(C[k]["exports"]) - 1, 3)) for k in K if k in C and k >= "2012"]
print(len(C), len(K), max(K), "registrations differ over 1%:", [b[:2] for b in bad if abs(b[1]) > .01], "\nexports differ over 1%:", [(b[0], b[2]) for b in bad if abs(b[2]) > .01])
print("diesel rows", sum(1 for _ in open(H / "diesel.csv")) - 1)
