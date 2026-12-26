"""checks.py: written after the first score; changes nothing. Averages and counts only; monthly detail stays in data/."""
import itertools, statistics as st
import score as Z
from score import *
CNT = [mm("2016-03", k) for k in range(46)] + [mm("2024-01", k) for k in range(35)]
F = {m: forecasts(m) for m in CNT}
AN = [n for n in F[CNT[0]] if n[0] == "A"]
ms = lambda v, hs=CNT: 100 * mean([abs(v[m] / R[m] - 1) for m in hs])
w = lambda a, b, hs=CNT: sum(abs(a[m] - R[m]) < abs(b[m] - R[m]) for m in hs)
col = lambda n: {m: F[m][n] for m in CNT}
M = col("MAIN"); e = {m: 100 * (M[m] / R[m] - 1) for m in CNT}
print(f"main: median miss {st.median(map(abs, e.values())):.1f}, average signed {mean(list(e.values())):+.1f}, over 40%: {sum(abs(x) > 40 for x in e.values())}, too high in {sum(x > 0 for x in e.values())}, last 8 signed {mean([e[m] for m in CNT[-8:]]):+.1f}")
print(f"A11: median miss {st.median([100*abs(F[m]['A11']/R[m]-1) for m in CNT]):.1f}")
for n in ("MAIN", "S1", "B5", "S2"): print(n, f"against A11: wins {w(col(n), col('A11'))}, last 8 {w(col(n), col('A11'), CNT[-8:])}, miss {ms(col(n)):.1f}")
print("\nany two simple forecasts joined (average or geometric mean), chosen with hindsight:")
P = []
for a, b in itertools.combinations(AN, 2):
    P.append((ms({m: (F[m][a] + F[m][b]) / 2 for m in CNT}), a, b, "average"))
    P.append((ms({m: math.sqrt(F[m][a] * F[m][b]) for m in CNT}), a, b, "geometric"))
P.sort()
def val(a, b, h): return {m: (F[m][a] + F[m][b]) / 2 if h == "average" else math.sqrt(F[m][a] * F[m][b]) for m in CNT}
for x in P[:6]: v = val(*x[1:]); print(f"  {x[1]} with {x[2]} ({x[3]}): miss {x[0]:.1f}, main wins {w(M, v)}/81, last 8 {w(M, v, CNT[-8:])}; Friday-week side version wins {w(col('S1'), v)}")
print("  fewest wins for the main formula against any of the", len(P), "pairs:", min(w(M, val(*x[1:])) for x in P))
T = sorted(P, key=lambda x: x[0])
print("\nother cut-offs (days before the notice): miss, wins against A11")
for L in (3, 5, 7, 10, 14):
    g = {m: forecasts(m, lead=L) for m in CNT}; v = {m: g[m]["MAIN"] for m in CNT}; s1 = {m: g[m]["S1"] for m in CNT}
    print(f"  {L:2d}: main {ms(v):.1f}, {w(v, col('A11'))}; Friday weeks {ms(s1):.1f}, {w(s1, col('A11'))}")
print("\nleads:", sorted((NOT[m] - max(P_["posted"] for P_ in Z.P.values() if P_["posted"] <= NOT[m] - DAY * 5)).days for m in CNT))
q = {}
for k in range(1, 13): q[k] = [e[m] for m in CNT if int(m[5:]) == k]
print("average signed miss by calendar month:", {k: round(mean(v)) for k, v in q.items()})
big = sorted(CNT, key=lambda m: -abs(math.log(R[m] / R[mm(m, -12)])))[:27]; oth = [m for m in CNT if m not in big]
print(f"27 biggest moves: main {ms(M, big):.1f}, A11 {ms(col('A11'), big):.1f}, wins {w(M, col('A11'), big)}; other 54: {ms(M, oth):.1f}, {ms(col('A11'), oth):.1f}, wins {w(M, col('A11'), oth)}")
print("right side of last year (up or down):", sum((M[m] > R[mm(m, -12)]) == (R[m] > R[mm(m, -12)]) for m in CNT), "of 81; A11:", sum((F[m]['A11'] > R[mm(m, -12)]) == (R[m] > R[mm(m, -12)]) for m in CNT))
m = "2026-12"; c = max(p["posted"] for p in Z.P.values()); W = weekly(c, "main"); W1 = W; back = [mm(m, -k) for k in range(1, 13)]
s = S(m, c, W); f = s * sum(R[b] for b in back) / sum(S(b, c, W) for b in back)
s1 = S(m, c, W, "fri"); f1 = s1 * sum(R[b] for b in back) / sum(S(b, c, W, "fri") for b in back)
print(f"\nDecember 2026, pages to {c}: main {f:,.0f} million yen; Friday weeks {f1:,.0f}; year ago x growth of S {R['2025-12'] * s / S('2025-12', c, W):,.0f}")
a = b = c0 = 0
for m in CNT:
    c = NOT[m] - DAY * 5; a += S(m, c, weekly(c, "main")); b += S(m, c, weekly(c, "printed")); c0 += R[m]
print(f"\nshare of all reported takings in the counted months: weekend sums with gaps filled {100*a/c0:.0f}%, weekend yen actually printed {100*b/c0:.0f}%")
def g(n, r):
    k, l, x, y = w(col(n), col(r)), w(col(n), col(r), CNT[-8:]), ms(col(n)), ms(col(r))
    return f"{k}/81, last 8 {l}, miss {x:.1f} against {y:.1f}"
print("Friday-week side version against A11:", g("S1", "A11"), "; against B5:", g("S1", "B5"))
