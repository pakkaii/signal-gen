"""After the first score: against rivals that use no passenger counts, and a live forecast.   extra.py > out_extra.txt"""
import statistics as st, score as S
C = S.counted; F = S.F
for r in ("year_ago_x_fare", "last_half", "year_ago_x_growth"):
    for v in ("MAIN", "S1", "S2"):
        a, m = [S.miss(h, v) for h in C], [S.miss(h, r) for h in C]; print(f"{v:4s} against {r:18s} {st.mean(a):.2f}% v {st.mean(m):.2f}%, closer in {sum(x < y for x, y in zip(a, m))} of {len(C)}, last 8 {sum(x < y for x, y in zip(a[-8:], m[-8:]))}, 2024 on {sum(x < y for x, y in zip(a[-5:], m[-5:]))} of 5")
h = "2026H2"; n = 4
a = S.build(h, lambda x: S.back(x, 1), n); b = S.build(h, lambda x: S.back(x, 2), n); L, Y = S.R["2026H1"]["total"], S.R["2025H2"]["total"]; t = lambda x, k=6: sum(S.pass_(x, s, k) for s in S.SV)
print(f"\nLIVE, July to December 2026, passengers to October, no fare change: MAIN HK${round(a, -1):,.0f}m, S1 {round(b, -1):,.0f}, S2 {round((a + b) / 2, -1):,.0f}; last half x total passengers {round(L * t(h, n) / t('2026H1'), -1):,.0f}; year ago {Y:,.0f}")
