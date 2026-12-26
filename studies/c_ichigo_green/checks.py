"""Looks made after the first score. They change no verdict."""
import itertools
from score import *
ALL = [m for m in sorted(O) if m >= SCORE_FROM]; CNT = [m for m in ALL if not "2020" <= m[:4] <= "2023"]
F = {m: forecasts(m)[0] for m in ALL}; e = lambda n, m: 100 * abs(F[m][n] / O[m] - 1)
ms = lambda n, h: mean([e(n, m) for m in h]); w = lambda n, h: sum(e("MAIN", m) < e(n, m) for m in h)
print("by calendar month, counted: miss ours / A24, wins")
for q in range(1, 13):
    h = [m for m in CNT if int(m[5:]) == q]; print(f"  {q:2d} {ms('MAIN', h):5.1f} {ms('A24', h):5.1f}  {w('A24', h)}/{len(h)}")
s = sorted(CNT, key=lambda m: -e("A24", m)); t = len(s) // 3
for n, h in (("third where A24 missed most", s[:t]), ("middle", s[t:2 * t]), ("third where A24 missed least", s[2 * t:])): print(n, f"ours {ms('MAIN', h):.1f} A24 {ms('A24', h):.1f} won {w('A24', h)}/{len(h)}")
mv = sorted(CNT, key=lambda m: -abs(O[m] / basis(m) / mean([R(add(m, -i)) for i in range(1, 13)]) - 1))[:18]
print("18 months furthest from plan x recent level (known only afterwards): ours", round(ms("MAIN", mv), 1), "A2", round(ms("A2", mv), 1), "won", w("A2", mv))
d = [m for m in CNT if (F[m]["MAIN"] > F[m]["A2"]) == (O[m] > F[m]["A2"])]; print("right side of plan x recent level:", len(d), "of", len(CNT), "; last 8:", sum(m in d for m in CNT[-8:]))
for lo, hi in ((2, 2), (3, 4), (5, 9)):
    h = [m for m in CNT if lo <= int(DATE[m][8:]) - 1 <= hi]; print(f"lead {lo} to {hi} days: {len(h)} months, ours {ms('MAIN', h):.1f} A24 {ms('A24', h):.1f} won {w('A24', h)}")
print("average signed miss, ours, counted:", round(mean([100 * (F[m]["MAIN"] / O[m] - 1) for m in CNT]), 2), " Dec to Feb:", round(mean([100 * (F[m]["MAIN"] / O[m] - 1) for m in CNT if m[5:] in ("12", "01", "02")]), 2))
A = [n for n in F[ALL[0]] if n[0] == "A"]; pm = {}
for a, b in itertools.combinations(A, 2): pm[a, b] = mean([100 * abs((F[m][a] + F[m][b]) / 2 / O[m] - 1) for m in CNT])
for a, b in sorted(pm, key=pm.get)[:5]:
    r = lambda m: 100 * abs((F[m][a] + F[m][b]) / 2 / O[m] - 1)
    print(f"later rival, half {a} half {b}: miss {pm[a, b]:.2f}, ours closer in {sum(e('MAIN', m) < r(m) for m in CNT)}/53, last 8 {sum(e('MAIN', m) < r(m) for m in CNT[-8:])}")
P25 = lambda n: 100 * mean([O[m] / basis(m) for m in CNT if m[:4] == n])
print("output/plan by year:", {y: round(100 * sum(O[m] for m in O if m[:4] == y) / sum(series(m) for m in O if m[:4] == y), 1) for y in map(str, range(2018, 2027))})
fyO = {f: sum(O[m] for m in O if fy(m) == f) for f in range(2018, 2027)}
print("fund-year output, change on the year %:", {f: round(100 * (fyO[f] / fyO[f - 1] - 1), 1) for f in range(2019, 2027)})
half = lambda n: [abs(sum(F[m][n] for m in h) / sum(O[m] for m in h) - 1) * 100 for h in ([m for m in CNT if m[:4] == y and (m[5:] >= "07") == b] for y in ("2018", "2019", "2024", "2025", "2026") for b in (False, True)) if len(h) == 6]
print("half-years (sum of monthly forecasts) miss: ours", round(mean(half("MAIN")), 1), "A24", round(mean(half("A24")), 1), "plan", round(mean(half("A1")), 1), "n", len(half("A1")))
m = "2026-12"; k = slope(m, sf("mw")); rows = {int(r["station"]): (float(r["hours"]), r["mark"]) for r in rd("data/sun.csv") if r["month"] == m}
nrm = lambda st: mean([SUN[st, add(m, -12 * i)] for i in range(1, 11)]); part = {st: (1 if "]" in x else (h + nrm(st) * 6 / 31) / nrm(st)) for st, (h, x) in rows.items()}
s12 = sum(MW[p] * part[STATION[p]] for p in MW) / sum(MW.values()); g = lambda x: 1 + k * (sf("mw")(x) - 1); L12 = [add(m, -i) for i in range(1, 13)]
lev = mean([R(x) / g(x) for x in L12])
print(f"December 2026, sunshine to about the 25th then normal: S {s12:.2f} (two stations incomplete, set to normal), k {k:.2f}, L {lev:.3f}, forecast {basis(m) * lev * (1 + k * (s12 - 1)) / 1e6:.2f} GWh; each 0.1 of S moves it {basis(m) * lev * k * .1 / 1e6:.3f}")
print("  A24", round((basis(m) * mean([R(add(m, -i)) for i in range(1, 25)]) + mean([O[add(m, -12 * i)] for i in (1, 2, 3)])) / 2e6, 2), " new plan", PLAN[m] / 1e6, " old plan carried", round(basis(m) / 1e6, 2), " a year ago", O["2025-12"] / 1e6)
print("  station ratios", {st: round(v, 2) for st, v in part.items()})
