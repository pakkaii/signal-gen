"""Independent rebuild of the USS test from the extraction CSVs (no import of the test's code), plus stress checks.
Run from the project root:  .venv/Scripts/python -I -X utf8 studies/c_uss/review1.py"""
import csv, datetime as dt, pathlib, random, statistics as st
H = pathlib.Path(__file__).resolve().parent
rd = lambda n: list(csv.DictReader(open(H / n, encoding="utf-8")))
day = dt.date.fromisoformat
FEE = ("consign_fee_m", "completion_fee_m", "buyer_fee_m")
idx = lambda q: int(q[:4]) * 4 + int(q[5]) - 1
name = lambda i: f"{i // 4}Q{i % 4 + 1}"
def qend(i):
    y, m = i // 4, (i % 4 + 1) * 3
    return dt.date(y + (m == 12), m % 12 + 1, 1) - dt.timedelta(days=1)
REP = {idx(r["quarter"]): dict(date=day(r["results_date"]), s=float(r["segment_sales_m"]), f=[float(r[c]) for c in FEE]) for r in rd("extraction/uss_reported.csv")}
MON = {r["month"]: (int(r["consigned"]), int(r["sold"]), r["published_date"]) for r in rd("extraction/uss_monthly.csv")}
PLAN = [(day(r["given_on"]), day(r["period_end"]), float(r["segment_plan_m"])) for r in rd("extraction/uss_plan.csv") if r["segment_plan_m"]]
months = lambda i: [f"{i // 4}-{(i % 4) * 3 + k:02d}" for k in (1, 2, 3)]
CNT = {i: [sum(MON[m][j] for m in months(i)) for j in (0, 1)] for i in range(idx("2013Q1"), idx("2026Q3") + 1)}
FIRST, LAST = idx("2015Q1"), idx("2026Q3")

def forecasts(i, days=10, rep=REP, cnt=CNT):
    fd = qend(i) + dt.timedelta(days=days)
    def known(k):
        assert rep[k]["date"] <= fd, ("not public", name(k), name(i))
        return rep[k]["s"]
    p = rep[i - 1]; assert p["date"] <= fd
    c, s = cnt[i][0] / cnt[i - 1][0], cnt[i][1] / cnt[i - 1][1]
    other = p["s"] - sum(p["f"])
    o = dict(form=p["f"][0] * c + (p["f"][1] + p["f"][2]) * s + other, sold_only=p["s"] * s, cons_only=p["s"] * c, avg_ratio=p["s"] * (c + s) / 2,
             sold_fees_fixed_other=sum(p["f"]) * s + other,
             S_last=known(i - 1), S_yearago=known(i - 4), S_growth=known(i - 4) * known(i - 1) / known(i - 5), S_avg2y=(known(i - 4) + known(i - 8)) / 2)
    # year-ago sales x year-on-year growth of cars sold; and year-ago growth of last quarter carried on by the change in car growth
    o["yearago_x_sold"] = known(i - 4) * cnt[i][1] / cnt[i - 4][1]
    g = lambda k: sum(cnt[k]) / sum(cnt[k - 4])
    o["growth_plus_cars"] = o["S_growth"] * g(i) / g(i - 1)
    if i % 4 == 0:
        z = [x for x in PLAN if x[1] == qend(i) and x[0] <= fd]
        if z: o["guid"] = max(z)[2] - sum(known(i - k) for k in (1, 2, 3))
    return o

F = {i: forecasts(i) for i in range(FIRST, LAST + 1)}
S4 = ("S_last", "S_yearago", "S_growth", "S_avg2y")
out = lambda i: not 2020 <= i // 4 <= 2023
ape = lambda i, v: abs(v / REP[i]["s"] - 1) * 100
OUT = [i for i in F if out(i)]; L8 = list(F)[-8:]; OLD = [i for i in OUT if i < idx("2020Q1")]; PRE = [i for i in OUT if i not in L8]
def rec(a, b, ii, FF=F):
    A = [ape(i, FF[i][a]) for i in ii]; B = [ape(i, FF[i][b]) for i in ii]
    return f"{sum(x < y for x, y in zip(A, B))}/{len(ii)}  {st.mean(A):.2f} v {st.mean(B):.2f}"
def wins(ii, FF, b="S_growth", a="form"): return sum(ape(i, FF[i][a]) < ape(i, FF[i][b]) for i in ii)

if __name__ == "__main__":
    print("== 1. rebuild v periods.csv")
    P = {idx(r["quarter"]): r for r in rd("periods.csv")}
    bad = [(name(i), k) for i in F for k, c in (("form", "form"), ("S_last", "S_last"), ("S_yearago", "S_yearago"), ("S_growth", "S_growth"), ("S_avg2y", "S_avg2y"), ("guid", "S_guid"), ("sold_only", "sales x sold only"))
           if k in F[i] and abs(float(P[i][c]) / F[i][k] - 1) > 1e-5]
    print("mismatches:", bad, "| blank guidance agrees:", all((P[i]["S_guid"] == "") == ("guid" not in F[i]) for i in F))
    print("simple forecasts before last 8:", {s: round(st.mean(ape(i, F[i][s]) for i in PRE), 2) for s in S4})
    print("guidance quarters outside:", len(G := [i for i in OUT if "guid" in F[i]]), rec("guid", "S_growth", G))
    V = {"outside": OUT, "last 8": L8, "2015-19": OLD, "before last 8": PRE, "all": list(F)}
    for n, ii in V.items(): print(f"{n:15}", rec("form", "S_growth", ii))
    lag = {name(i): (day(MON[months(i)[2]][2]) - qend(i)).days for i in F if MON[months(i)[2]][2]}
    print("last month's count out by day 10:", all(v <= 10 for v in lag.values()), max(lag.values()), "| undated:", [name(i) for i in F if name(i) not in lag])
    print("last quarter's results to forecast date, fewest days:", min((qend(i) + dt.timedelta(days=10) - REP[i - 1]["date"]).days for i in F), "| shortest lead", min((REP[i]["date"] - qend(i)).days - 10 for i in F))

    print("\n== closest calls (size of the miss gap, points)")
    gap = {i: ape(i, F[i]["S_growth"]) - ape(i, F[i]["form"]) for i in OUT}
    for i in sorted(OUT, key=lambda i: abs(gap[i]))[:14]: print(name(i), f"{gap[i]:+.2f}", "win" if gap[i] > 0 else "loss")

    print("\n== signed misses by quarter of year, outside 2020-23 and 2024-26 (form % over/under)")
    sg = lambda i: (F[i]["form"] / REP[i]["s"] - 1) * 100
    for k in range(4):
        a = [sg(i) for i in OUT if i % 4 == k]; b = [(name(i), round(sg(i), 2)) for i in OUT if i % 4 == k and i // 4 >= 2024]
        print(f"Q{k + 1}: mean {st.mean(a):+.2f}, low in {sum(x < 0 for x in a)} of {len(a)}; 2024-26 {b}")
    print("low overall", sum(sg(i) < 0 for i in OUT), "of", len(OUT), "| all 47:", sum(sg(i) < 0 for i in F), "| last 8:", sum(sg(i) < 0 for i in L8))
    print("where the big misses come from (actual less form, JPY m: consignment, completion, buyer, other):")
    for q in ("2015Q1", "2015Q2", "2015Q3", "2016Q4", "2019Q1", "2024Q2", "2025Q2", "2026Q2", "2026Q3"):
        i = idx(q); c, s = [CNT[i][j] / CNT[i - 1][j] for j in (0, 1)]; a, b = REP[i], REP[i - 1]
        d = [a["f"][0] - b["f"][0] * c, a["f"][1] - b["f"][1] * s, a["f"][2] - b["f"][2] * s, (a["s"] - sum(a["f"])) - (b["s"] - sum(b["f"]))]
        print(" ", q, [round(x) for x in d], "as % of sales", [round(x / a["s"] * 100, 2) for x in d])

    print("\n== 5. each simple forecast, and the closest one with hindsight")
    for s in S4: print(f"{s:10}", {n: rec("form", s, ii) for n, ii in V.items()})
    for i in F: F[i]["best"] = min((F[i][s] for s in S4 + (("guid",) if "guid" in F[i] else ())), key=lambda v: ape(i, v))
    print("closest  ", {n: rec("form", "best", ii) for n, ii in V.items()})
    no17 = [i for i in OUT if name(i) not in ("2017Q3", "2017Q4")]
    print("without 2017Q3-Q4", rec("form", "S_growth", no17), "| without 2017Q4-2018Q4", rec("form", "S_growth", [i for i in OUT if not idx("2017Q4") <= i <= idx("2018Q4")]))
    lap = [i for i in OLD if not idx("2017Q4") <= i <= idx("2018Q4")]
    print("2015-19 without the five quarters bent by JAA/HAA Kobe:", rec("form", "S_growth", lap), "| outside without 2017Q4 and 2018Q4:", rec("form", "S_growth", [i for i in OUT if name(i) not in ("2017Q4", "2018Q4")]))
    print("April-June, last five years (all years):", [(name(i), round(sg(i), 2), "win" if ape(i, F[i]["form"]) < ape(i, F[i]["S_growth"]) else "loss") for i in F if i % 4 == 1 and i // 4 >= 2022])
    print("average signed miss: outside", round(st.mean(map(sg, OUT)), 2), "all", round(st.mean(map(sg, F)), 2), "last 8", round(st.mean(map(sg, L8)), 2))
    print("Apr-Jun not scored:", rec("form", "S_growth", [i for i in OUT if i % 4 != 1]))
    F20 = {i: forecasts(i, 20) for i in F}
    print("day 20: outside", rec("form", "S_growth", OUT, F20), "| shortest lead", min((REP[i]["date"] - qend(i)).days - 20 for i in F))
    print("wins by under 0.3 points:", [name(i) for i in OUT if 0 < gap[i] < .3], "| under 0.5:", [name(i) for i in OUT if 0 < gap[i] < .5], "| losses by under 0.3:", [name(i) for i in OUT if -.3 < gap[i] <= 0])

    print("\n== what the fee split adds (outside | last 8 | 2015-19), against S_growth")
    for k in ("form", "sold_only", "cons_only", "avg_ratio", "sold_fees_fixed_other", "yearago_x_sold", "growth_plus_cars"):
        print(f"{k:22}", " | ".join(rec(k, "S_growth", ii) for ii in (OUT, L8, OLD)))
    print("form against each version: ", {k: rec("form", k, OUT) for k in ("sold_only", "avg_ratio", "sold_fees_fixed_other", "growth_plus_cars")})

    print("\n== noise (2,000 draws): wins outside of 31 (median, 5th centile), share of draws passing 22/31 and 5/8")
    random.seed(1)
    def trial(so, sc):
        w, ok = [], 0
        for _ in range(2000):
            FF = {}
            for i in OUT:
                p = REP[i - 1]; e = lambda s: random.gauss(0, s)
                FF[i] = dict(F[i]); c, s = CNT[i][0] / CNT[i - 1][0] * (1 + e(sc)), CNT[i][1] / CNT[i - 1][1] * (1 + e(sc))
                FF[i]["form"] = p["f"][0] * c + (p["f"][1] + p["f"][2]) * s + (p["s"] - sum(p["f"])) * (1 + e(so))
            a = wins(OUT, FF); w.append(a); ok += a >= 22 and wins(L8, FF) >= 5
        w.sort(); return w[1000], w[100], ok / 2000
    for so, sc in ((.03, 0), (.05, 0), (.1, 0), (0, .01), (0, .02), (.05, .01)): print(f"other +-{so:.0%}, car ratios +-{sc:.0%}:", trial(so, sc))
    o = lambda i: REP[i]["s"] - sum(REP[i]["f"])
    print("actual quarter-to-quarter change in 'other': average size", round(st.mean(abs(o(i) / o(i - 1) - 1) * 100 for i in OUT), 1), "%; share of sales", round(st.mean(o(i) / REP[i]["s"] * 100 for i in OUT), 1), "%")
    print("\nform right about faster/slower growth than S_growth:", sum((F[i]["form"] > F[i]["S_growth"]) == (REP[i]["s"] > F[i]["S_growth"]) for i in OUT), "of", len(OUT))
    gd = [i for i in F if "guid" in F[i]]
    print("right side of plan (Jan-Mar):", sum((F[i]["form"] > F[i]["guid"]) == (REP[i]["s"] > F[i]["guid"]) for i in gd), "of", len(gd), "; actual above plan in", sum(REP[i]["s"] > F[i]["guid"] for i in gd))
