"""After the first score: recalculates the main results from the CSV files alone, and looks at the simplest use of the price. Decides nothing."""
import csv, pathlib
H = pathlib.Path(__file__).resolve().parent
S = {r["period"]: float(r["sales_mch"]) for r in csv.DictReader(open(H / "enex.csv", encoding="utf-8"))}
P = {r["quarter"]: float(r["station_basket_pesos_per_litre"]) for r in csv.DictReader(open(H / "prices.csv", encoding="utf-8"))}
def sh(q, n):
    i = int(q[:4]) * 4 + int(q[5]) - 1 + n
    return f"{i // 4}Q{i % 4 + 1}"
Q = [q for q in S if sh(q, -1) in S and sh(q, -5) in S and "2014Q4" <= q and not "2020" <= q < "2024"]
e = {}
for q in Q + ["2024Q1"] * ("2024Q1" not in Q):
    l, y, g = sh(q, -1), sh(q, -4), sh(q, -5)
    py = S.get(g, 1288070.0)                       # October to December 2022, from the release of 28 March 2024
    f = dict(M=S[y] * P[q] / P[y] * S[l] / py / (P[l] / P[g]), R1=S[l], R5=S[y] * P[q] / P[y], R6=S[l] * P[q] / P[l])
    e[q] = {k: abs(v / S[q] - 1) * 100 for k, v in f.items()}
a = lambda d, k: round(sum(x[k] for x in d.values()) / len(d), 2)
w = lambda d, k, j: f"{sum(x[k] < x[j] for x in d.values())} of {len(d)}"
def show(t, d): print(t, "n", len(d), {k: a(d, k) for k in ("M", "R1", "R5", "R6")}, "| M beats R6", w(d, "M", "R6"), "| R6 beats R1", w(d, "R6", "R1"))
e = dict(sorted(e.items()))
show("all counted", e); show("last 8", dict(list(e.items())[-8:]))
show("2014-2019", {q: x for q, x in e.items() if q < "2020"}); show("2024-2026", {q: x for q, x in e.items() if q > "2020"})
show("without 2015Q1 and 2026Q2", {q: x for q, x in e.items() if q not in ("2015Q1", "2026Q2")})
show("without 2026Q2", {q: x for q, x in e.items() if q != "2026Q2"})
v = {q: 100 * (S[q] / S[sh(q, -4)] / (P[q] / P[sh(q, -4)]) - 1) for q in e}
print("implied litre and mix growth on the year:", {q: round(x, 1) for q, x in v.items()})
print("2027Q1 inputs:", {q: (S.get(q), round(P[q], 1)) for q in ("2025Q3", "2025Q4", "2026Q3", "2026Q4")})
