"""After the first run: count of dollar swings, side versions under the whole rule, forecasts for the next quarters. Prints totals only."""
import math, statistics as st
import score as S
A = S.table(); C = [r for r in A if not r["inperiod"]]
print("Side versions put through the whole verdict rule (looked at after the first run, decide nothing)")
for n in S.SIDE: S.line(n, C, n)
j = S.judge(C, "S2 nothing carried over"); print("  S2 per firm:", {f: (o[0], round(o[1], 2), round(o[2], 2), f"{o[3]}/{o[4]}") for f, o in j["own"].items()})
print("\nHow much the currency part moved the forecast, points, by year (average size), and k")
for y in sorted({r["q"] // 12 for r in A}): R = [r for r in A if r["q"] // 12 == y]; print(f"  {y}: full effect {st.mean(abs(r['x']) for r in R):.2f}, used {st.mean(abs(r['k'] * r['x']) for r in R):.2f}, k {st.mean(r['k'] for r in R):.2f}")
print("\nDollar swings: turns of at least 10% (monthly averages), end 2013 to today")
for col in ("sek_per_usd", "nok_per_usd"):
    v = [(S.ms(i), S.rate(col, i)) for i in range(S.mi("2013-12"), S.mi("2026-12") + 1)]
    out, ext, d = [], v[0], 0
    lo = hi = v[0]
    for m, x in v[1:]:
        if x > hi[1]: hi = (m, x)
        if x < lo[1]: lo = (m, x)
        if d <= 0 and x >= 1.1 * lo[1]:
            if d: out.append(lo)
            else: out.append(lo)
            d, hi = 1, (m, x)
        elif d >= 0 and x <= hi[1] / 1.1:
            out.append(hi); d, lo = -1, (m, x)
    print(f"  {col}: turning points " + ", ".join(f"{m} {x:.2f}" for m, x in out) + f"; now {v[-1][1]:.2f}")
d = lambda c, i: math.log(S.rate(c, i) / S.rate(c, i - 12)); I = range(S.mi("2015-01"), S.mi("2026-12") + 1)
a, b = [d("sek_per_usd", i) for i in I], [d("nok_per_usd", i) for i in I]; print(f"  yearly changes of krona and krone against the dollar move together: correlation {st.correlation(a, b):.2f}")
print("\nNext quarters, with rates up to today (the last known month stands in for months still missing)")
last = max(S.FX)
for i in range(S.mi(last) + 1, S.mi(last) + 4): S.FX[S.ms(i)] = S.FX[last]
for f, p in (("europris", "2026-12"), ("kid", "2026-12"), ("clas", "2027-01")):
    q = S.mi(p); print(f"  {f} quarter to {p}: forecast {S.MAIN.f(f, q):.1f} (k {S.MAIN.kval(q):.2f}, full effect {S.MAIN.x(f, q):+.2f})")
print("\nDoes the full currency effect go with the change of the margin on a year ago? correlation, slope (hindsight)")
for lbl, T in (("counted", C), ("2016 to 2019", [r for r in C if r["q"] // 12 < 2020]), ("2020 to 2023", [r for r in A if r["inperiod"]]), ("2024 on", [r for r in C if r["q"] // 12 > 2023])):
    for f in (None, *S.FIRMS):
        x = [r["x"] for r in T if f in (None, r["firm"])]; y = [r["act"] - r["year ago"] for r in T if f in (None, r["firm"])]
        print(f"  {lbl:13s} {f or 'all':9s} n={len(x):3d} correlation {st.correlation(x, y):+.2f} slope {sum(a * b for a, b in zip(x, y)) / sum(a * a for a in x):+.2f}")
