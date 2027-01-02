"""The company's yearly plan as own coal to be sold, thousand tonnes -> data/plan.csv. A plan of all coal sold or of coal made is turned into own coal sold
with last year's share from the yearly table (data/tables.csv)."""
import csv, pathlib
H = pathlib.Path(__file__).resolve().parent / "data"
T = {(r["year"], r["quarter"], r["column"]): r for r in csv.DictReader(open(H / "tables.csv", encoding="utf-8"))}
with open(H / "plan.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f); w.writerow("year own_plan_kt printed".split())
    for r in csv.DictReader(open(H / "plan_raw.csv", encoding="utf-8")):
        t = T[(str(int(r["year"]) - 1), "4", "cur")] if r["kind"] != "own sold" else None
        k = 1 if not t else float(t["own_t"]) / (float(t["made_t"]) if r["kind"] == "made" else float(t["own_t"]) + float(t["tr_t"]))
        w.writerow([r["year"], round(float(r["million_tonnes"]) * 1000 * k, 1), r["printed"]])
print("plan written")
