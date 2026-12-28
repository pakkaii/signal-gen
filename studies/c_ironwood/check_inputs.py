"""Total revenue in data/ironwood.csv against the first value filed in data.sec.gov company facts (file saved by the scout), and quarters against full years."""
import json, csv, pathlib, datetime as dt
H = pathlib.Path(__file__).resolve().parent; g = json.load(open(H.parent / "idea_scout/notes/round13/files/34_work/iw_facts.json"))["facts"]["us-gaap"]; D = dt.date.fromisoformat
T = {r["quarter"]: float(r["total_revenue_musd"]) for r in csv.DictReader(open(H / "data/ironwood.csv", encoding="utf-8"))}; q, y = {}, {}
for t in ("Revenues", "RevenueFromContractWithCustomerExcludingAssessedTax", "SalesRevenueNet"):
    for x in sorted(g.get(t, {"units": {"USD": []}})["units"]["USD"], key=lambda x: x["filed"]):
        if "start" not in x: continue
        n = (D(x["end"]) - D(x["start"])).days; e = D(x["end"]); k = f"{e.year}Q{(e.month + 2) // 3}"
        for lo, hi, S in ((80, 100, q), (350, 380, y)):
            if lo < n < hi and (k not in S or x["filed"] < S[k][1]): S[k] = (x["val"] / 1e6, x["filed"])
ok = [k for k in T if k in q and abs(T[k] - q[k][0]) < .01]; print("quarters equal to the filing index:", len(ok), "; different:", [(k, round(T[k] - q[k][0], 2)) for k in T if k in q and k not in ok])
for yr in range(2015, 2026):
    s = sum(T[f"{yr}Q{j}"] for j in (1, 2, 3, 4)); f = y.get(f"{yr}Q4"); print(yr, "year agrees" if f and abs(s - f[0]) < .01 else f"differs by {s - f[0]:.2f}" if f else "no year")
