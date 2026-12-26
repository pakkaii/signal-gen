"""Checks made AFTER the first score. Nothing here changes the verdict."""
import math, sys, csv
from score import *
import score as Z
T, C = {}, []
for q in qs:
    if not "2013Q1" <= q <= "2026Q3": continue
    m, A, B, V, s, u = forecasts(q)
    st = [rev(back(q, k)) / rev(back(q, k + 1)) for k in (4, 8, 12) if back(q, k + 1) and back(q, k + 1) in R]
    step = math.exp(sum(map(math.log, st)) / len(st)); L = rev(back(q, 1)); Y = rev(back(q, 4)); g = L / rev(back(q, 5))
    km = lambda x, ms: cnt(x, ms, 0) / len(ms)
    X = {"N1 last quarter x [s x usual step + 1 - s]": L * (s * step + 1 - s), "N2 half A3, half A5": (Y * g + L * step) / 2, "N3 last quarter x half usual step": L * (1 + (step - 1) / 2),
         "N4 half A1, half A3": (L + Y * g) / 2,
         "P1 last quarter x Kia change, full": L * km(q, (1, 2)) / km(back(q, 1), (1, 2, 3)),
         "P2 last quarter x half Kia change": L * (1 + (km(q, (1, 2)) / km(back(q, 1), (1, 2, 3)) - 1) / 2),
         "P3 B4 with all makes": L * (s * (cnt(q, (1, 2), 1) / 2) / (cnt(back(q, 1), (1, 2, 3), 1) / 3) + 1 - s)}
    T[q] = {"act": rev(q), "main": m, **A, **B, **V, **X}
al = list(T); C = [q for q in al if not "2020" <= q[:4] <= "2023"]
miss = lambda q, k: abs(T[q][k] / T[q]["act"] - 1) * 100
avg = lambda Q, k: sum(miss(q, k) for q in Q) / len(Q)
B4 = "B4 last quarter x Kia change"
print("ADDED AFTER THE SCORES. Average miss on the 39 counted quarters, 2013-19, 2024 on, last 8, all; B4 closer / main closer on counted")
for k in [B4, "main"] + [k for k in T[al[0]] if k[0] in "ANP"]:
    print(f"{k:46s} {avg(C, k):6.2f} {avg([q for q in C if q < '2020'], k):6.2f} {avg([q for q in C if q > '2023Z'], k):6.2f} {avg(C[-8:], k):6.2f} {avg(al, k):6.2f}   B4 {sum(miss(q, B4) < miss(q, k) for q in C)}  last 8 {sum(miss(q, B4) < miss(q, k) for q in C[-8:])}  main {sum(miss(q, 'main') < miss(q, k) for q in C)}")
late = ("2018Q1", "2019Q2", "2024Q3"); Q = [q for q in C if q not in late]
print("without the three quarters whose second sheet has no proven save date by the 10th: main", round(avg(Q, "main"), 2), "A11", round(avg(Q, "A11 latest growth with known purchase"), 2), "B4", round(avg(Q, B4), 2), len(Q))
H1 = "A11 latest growth with known purchase"
print("main, largest misses:", sorted(((round(100 * (T[q]["main"] / T[q]["act"] - 1), 1), q) for q in C), key=lambda x: -abs(x[0]))[:6])
print("main, average signed miss:", round(sum(100 * (T[q]["main"] / T[q]["act"] - 1) for q in C) / len(C), 1))
def corr(a, b):
    ma, mb = sum(a) / len(a), sum(b) / len(b); return sum((x - ma) * (y - mb) for x, y in zip(a, b)) / math.sqrt(sum((x - ma) ** 2 for x in a) * sum((y - mb) ** 2 for y in b))
for n, QQ in (("counted", C), ("2013-19", [q for q in C if q < "2020"]), ("2024 on", [q for q in C if q > "2023Z"])):
    yy = [math.log(rev(q) / rev(back(q, 4))) for q in QQ]; qq = [math.log(rev(q) / rev(back(q, 1))) for q in QQ]
    print(n, "correlation, yearly change: Kia", round(corr(yy, [math.log(cnt(q, (1, 2), 0) / cnt(back(q, 4), (1, 2), 0)) for q in QQ]), 2), "all makes", round(corr(yy, [math.log(cnt(q, (1, 2), 1) / cnt(back(q, 4), (1, 2), 1)) for q in QQ]), 2),
          "| change on last quarter: Kia", round(corr(qq, [math.log(cnt(q, (1, 2), 0) / 2 / (cnt(back(q, 1), (1, 2, 3), 0) / 3)) for q in QQ]), 2))
w = [q for q in C if miss(q, B4) < miss(q, H1)]
print("B4 against A11 with any one quarter removed: smallest and largest gap in average miss:", *[round(f(avg([x for x in C if x != q], H1) - avg([x for x in C if x != q], B4) for q in C), 2) for f in (min, max)], "| wins", len(w), "of", len(C))
q = "2026Q4"; print("\nNext quarter,", q); 
if "--live" in sys.argv:
    R[q] = {"car": float("nan"), "latvia": 0, "lithuania": 0}
    m, A, B, V, s, u = forecasts(q); print("main", round(m), {k: round(v) for k, v in {**A, **B}.items()}, "s", round(s, 2), "u", [round(x, 2) for x in u])
