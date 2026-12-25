"""SEC company facts -> figures.csv. First filed value of each quarter; July-September = year less nine months.
Releases dates = the 8-K with item 2.02 (its report date) from the submissions file."""
import csv, datetime as dt, json
g = json.load(open("data/sec/facts.json", encoding="utf8"))["facts"]["us-gaap"]
D = dt.date.fromisoformat
SALES = ["SalesRevenueGoodsNet", "SalesRevenueNet", "RevenueFromContractWithCustomerExcludingAssessedTax", "RevenueFromContractWithCustomerIncludingAssessedTax", "Revenues"]
COGS = ["CostOfGoodsSold", "CostOfGoodsAndServicesSold"]


def first(tags):
    out = {}
    for t in tags:
        for x in g[t]["units"]["USD"]:
            if "start" not in x or x["form"] not in ("10-Q", "10-K", "10-Q/A", "10-K/A"): continue
            n = round((D(x["end"]) - D(x["start"])).days / 91.3)
            k = (x["end"], n); v = (x["filed"], x["val"], x["accn"])
            if k not in out or v[0] < out[k][0]: out[k] = v
    return out


def per(end):
    d = D(end) - dt.timedelta(days=10); return f"{d.year}Q{(d.month-1)//3+1}"


gp, sa, co = first(["GrossProfit"]), first(SALES), first(COGS)
inv = {}
for x in g["InventoryNet"]["units"]["USD"]:
    if x["end"] not in inv or x["filed"] < inv[x["end"]][0]: inv[x["end"]] = (x["filed"], x["val"])
s = json.load(open("data/sec/submissions.json", encoding="utf8"))["filings"]["recent"]
rel = sorted(s["reportDate"][i] for i in range(len(s["form"])) if s["form"][i] == "8-K" and "2.02" in s["items"][i])
rows = []
for end in sorted({e for e, n in gp}):
    def val(T):
        if (end, 1) in T: return T[(end, 1)][1], T[(end, 1)][0], "quarter as filed"
        if (end, 4) in T:
            nine = [e for (e, n) in T if n == 3 and 80 <= (D(end) - D(e)).days <= 100]
            if nine: return T[(end, 4)][1] - T[(nine[0], 3)][1], T[(end, 4)][0], "year less nine months"
        return None
    a, b, c = val(gp), val(sa), val(co)
    if not (a and b) or end not in inv: print("missing", end, a, b, end in inv); continue
    r = next((x for x in rel if x > end), "")
    chk = "" if not c else ("ok" if abs(b[0] - c[0] - a[0]) < 2000 else f"sales-cogs-gp={b[0]-c[0]-a[0]}")
    late = (D(a[1]) - D(end)).days
    rows.append([per(end), end, b[0], a[0], round(100 * a[0] / b[0], 2), inv[end][1], r, a[1], a[2] + ("; first filed as a comparative a year later" if late > 120 else ""), chk])
with open("figures.csv", "w", newline="") as f:
    w = csv.writer(f); w.writerow("period period_end net_sales gross_profit margin_pct inventory release_date filed how check".split()); w.writerows(rows)
for r in rows: print(*r)
