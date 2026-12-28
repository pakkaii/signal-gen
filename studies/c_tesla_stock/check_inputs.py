"""Checks on the inputs. Signal and figure are never put side by side here."""
import csv, json, pathlib, collections
H = pathlib.Path(__file__).resolve().parent; T = H.parent / "c_tesla_revenue"
rd = lambda p: list(csv.DictReader(open(p, encoding="utf-8")))
cost = {r["quarter"]: float(r["auto_cost"]) for r in rd(H / "cost.csv")}
rev = {r["quarter"]: float(r["value"]) for r in reversed(rd(T / "prints.csv")) if r["line"] == "automotive"}
sig = {r["quarter"]: r for r in rd(T / "signals.csv")}; rel = {r["quarter"]: r["first_release"] for r in rd(T / "dates.csv")}
print("automotive gross margin (cost against revenue read earlier):"); print("  " + " ".join(f"{q} {1-cost[q]/rev[q]:.1%}" for q in cost if q in rev))
# yearly sums
for y, tot in ((2016, 4750.081), (2017, 7432.704), (2018, 14173.997)): print(y, "sum of quarters", round(sum(cost[f"{y}Q{k}"] for k in (1, 2, 3, 4)), 3), "printed year", tot)
print("9 months 2018", round(sum(cost[f"2018Q{k}"] for k in (1, 2, 3))), "printed 9388 | year 2015", round(sum(cost[f"2015Q{k}"] for k in (1, 2, 3, 4)), 3), "printed 2823.302")
f = json.load(open(T / "data/sec/tsla_facts.json", encoding="utf-8"))["facts"]["us-gaap"]["CostOfRevenue"]["units"]["USD"]
by = {}
import datetime as dt
for r in f:
    if (dt.date.fromisoformat(r["end"]) - dt.date.fromisoformat(r["start"])).days < 100: by.setdefault(f"{r['end'][:4]}Q{int(r['end'][5:7])//3}", []).append((r["filed"], r["val"] / 1e6))
bad = [q for q in cost if q in by and not .6 < cost[q] / sorted(by[q])[0][1] < 1]; print("share of total cost out of range:", bad, "| not in SEC data:", [q for q in cost if q not in by])
st = collections.defaultdict(list)
for r in rd(H / "stock.csv"): st[r["quarter"]].append((r["print_date"], float(r["value"])))
print("quarters with a stock figure:", len(st), min(st), max(st)); print("reprinted with another value (rounding aside):", [(q, len({round(v) for _, v in p})) for q, p in st.items() if len({round(v) for _, v in p}) > 1])
print("first print, first results release, days between:"); print("  " + "; ".join(f"{q} {(dt.date.fromisoformat(min(st[q])[0]) - dt.date.fromisoformat(rel[q])).days}" for q in rel if q in st))
C = [q for q in sig if "2016Q2" <= q <= "2019Q4" or q >= "2024"]; print("candidates", len(C), "| no production:", [q for q in C if not sig[q]["production"]], "| notice after release less 5 days:", [q for q in C if (dt.date.fromisoformat(rel[q]) - dt.date.fromisoformat(sig[q]["notice_date"])).days < 5])
