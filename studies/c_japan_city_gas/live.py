"""Next forecast: October to December 2026. December's customs price is not out yet (about 20 January 2027)."""
from score import *
k = (2026, 3); p = dict(P)
Rq = R[2026, 2]; print("known customs prices, thousand yen a tonne:", {m: round(P[m] / 1000, 1) for m in sorted(P)[-8:]})
KNOWN_ALL = sorted(j for j in Q if j < k); vol = V[prev(k, 4)]
sl = middle_slope([(full(j), Q[j]) for j in KNOWN_ALL])
for label, dec in (("December = November", P[2026, 11]), ("December 5% dearer", P[2026, 11] * 1.05), ("December 5% cheaper", P[2026, 11] * .95)):
    p[2026, 12] = dec
    print(label, "gap", round(gap(k, p)), "yen/t, year-ago volume", vol, "slope", round(sl, 3), "forecast", round(sl * full(k, p), 0))
print("company, 29 Oct 2026: year -240, so far -199, left for two quarters", remaining(k), "| evenly", r_co_even(k))
oil = [C[m] / FX[m] for m in ((2026, 10), (2026, 11))]; yen = [FX[m] for m in ((2026, 10), (2026, 11))]
print("customs crude Oct, Nov $/barrel", [round(x, 1) for x in oil], "yen", [round(x, 1) for x in yen], "assumed", Rq["a_oil"], Rq["a_fx"])
a = Rq["s_oil"] * (st.mean(oil) - Rq["a_oil"]) + Rq["s_fx"] * (st.mean(yen) - Rq["a_fx"])
print("company, oil and yen updated: next quarter", round(remaining(k) + a / 2), "| evenly", round(remaining(k) / 2 + a / 2))
print("last quarter", Q[2026, 2], "| year ago", Q[2025, 3])
# price change with delay and slope fitted
best = None; P[2026, 12] = P[2026, 11]
for d in range(1, 7):
    g = lambda j: st.mean(P[back(m, d)] - P[m] for m in months(j)) / 1000
    T = [(g(j), Q[j]) for j in KNOWN_ALL]; b = ls_slope(T); e = st.mean(abs(y - b * x) for x, y in T)
    if best is None or e < best[0]: best = (e, d, b, b * g(k))
print("price change version: delay", best[1], "months, forecast", round(best[3]))
