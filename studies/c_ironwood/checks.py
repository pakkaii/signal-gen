"""Worked out AFTER the first score. Rivals nobody had named, the middle miss, the size of the cost swing. Changes nothing in the verdict file."""
import statistics as st
from score import *
X = COLL; C = [q for q in QS if q in X and q in S and DAYS(CUT[q], REL[q]) >= 5 and not 2020 <= int(q[:4]) <= 2023]; F = {q: forecasts(q, X) for q in C}
m = lambda g, hs=C: 100 * mean([abs(g(q) / X[q] - 1) for q in hs]); a = lambda g: 100 * mean([abs(g(q) - X[q]) for q in C]) / mean([X[q] for q in C]); w = lambda g, hs=C: sum(abs(F[q]["MAIN"] - X[q]) < abs(g(q) - X[q]) for q in hs)
print("middle miss: ours %.1f%%, hardest rival %.1f%%" % tuple(100 * st.median(abs(F[q][n] / X[q] - 1) for q in C) for n in ("MAIN", "A guide_even_lo|last")))
R = []
for e1 in ("lo", "mid", "hi"):
    for e2 in ("lo", "mid", "hi"):
        for fb in ("last", "avg4", "sum_sales_season"): R.append((f"half revenue guidance ({e1}) half sales guidance ({e2}) | {fb}", lambda q, e1=e1, e2=e2, fb=fb: (F[q][f"A guide_even_{e1}|{fb}"] + F[q][f"A guide_s_even_{e2}|{fb}"]) / 2))
for fb in ("last_b", "last_c", "sum_sales_half_season_last", "sum_sales_ya", "sum4_sales_half_season_last", "half_ya_last_c", "avg3_c"):
    for g in ("guide_even_lo", "guide_even_mid", "guide_s_even_mid"): R.append((f"{g} | {fb}", lambda q, g=g, fb=fb: F[q][f"A {g}|last"] if guided(q, "revenue") else F[q]["A " + fb]))
for n, g in sorted(R, key=lambda r: m(r[1]))[:4]: print(f"{n}: miss {m(g):.2f}, wins {w(g)}/{len(C)}, last 8 {w(g, C[-8:])}")
for n, g in sorted(R, key=lambda r: a(r[1]))[:3]: print(f"  by average quarter {n}: miss {a(g):.2f} (ours {a(lambda q: F[q]['MAIN']):.2f}), wins {w(g)}/{len(C)}, last 8 {w(g, C[-8:])}")
G = [q for q in C if guided(q, "revenue")]; print("quarters with guidance in print:", len(G)); 
Y = [q for q in QS if "2025Q1" <= q <= "2026Q3"]; print("since January 2025 (no correction lines): miss %.1f%% of" % m(lambda q: F[q]["MAIN"], Y), len(Y), "quarters")
L = QS[QS.index("2026Q3")]; print("next quarter: half of sales %+.1f; with costs averaged over four %+.1f" % (X[L] - .5 * SAL[L], mean([X[back(L, k)] - .5 * SAL[back(L, k)] for k in range(4)])))
g = [r for r in GUIDE if r["year"] == "2026"][-1]; d = ["2026Q1", "2026Q2", "2026Q3"]; o = TOT[L] - COLL[L]
print("rivals for it: revenue guidance", [round(float(g[k]) - sum(TOT[x] for x in d) - o, 1) for k in ("revenue_low", "revenue_high")], "sales guidance", [round(.5 * (float(g[k]) - sum(SAL[x] for x in d)) + X[L] - .5 * SAL[L], 1) for k in ("sales_low", "sales_high")], "sales left", [round(float(g[k]) - sum(SAL[x] for x in d), 1) for k in ("sales_low", "sales_high")])
