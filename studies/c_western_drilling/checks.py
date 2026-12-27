"""Later checks, written after the first score. They never move the verdict. Own code for the count, not the scorer's.
Prints no figure of the company period by period."""
import csv, datetime as dt, io, contextlib, pathlib, random, sys
sys.dont_write_bytecode = True; sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent; E = H.parent / "c_western_energy"
Z = {r["quarter"]: r for r in csv.DictReader(open(H / "scores.csv", encoding="utf-8"))}
T = {r["quarter"]: r for r in csv.DictReader(open(H / "revenue.csv", encoding="utf-8"))}
D = dt.date.fromisoformat; Q = [q for q in Z if q[:4] != "2023"]
def back(q, k):
    n = int(q[:4]) * 4 + int(q[5]) - 1 - k; return f"{n // 4}Q{n % 4 + 1}"
def span(q):
    y, k = int(q[:4]), int(q[5]); return dt.date(y, 3 * k - 2, 1), dt.date(y + (k == 4), (3 * k) % 12 + 1, 1)
raw = {}
for r in csv.DictReader(open(E / "data/notices.csv", encoding="utf-8")):
    if r["contractor"] != "Horizon Drilling Inc.": continue
    run, act = D(r["run"]), D(r["act"][:10])
    if act > run + dt.timedelta(1) or act < run - dt.timedelta(45): act = run
    raw.setdefault(r["rig"], []).append((run, act))
def count(q, cut, year=None):
    """days on which a rig had a notice in the last 30 days, none of its later ones being nearer: day by day"""
    a, b = span(q); n = 0
    for v in raw.values():
        d = {act for run, act in v if run <= cut and (year is None or act.year == year)}
        n += sum(any(x - dt.timedelta(i) in d for i in range(30)) for x in (a + dt.timedelta(j) for j in range((b - a).days)))
    return n
rev = lambda q: float(T[q]["segment_revenue"]) / 1000
us = lambda q: float(T[q]["us_days"]) * float(T[q]["us_revenue_per_day_usd"]) * float(T[q]["cad_per_usd"]) / 1e6
gap, mine, g = 0, {}, {}
for q in Z:
    y, cut = back(q, 4), D(Z[q]["results"]) - dt.timedelta(5); one = q in ("2018Q1", "2023Q1")
    g[q] = count(q, cut, int(q[:4]) if one else None) / count(y, cut, int(y[:4]) if one else None)
    mine[q] = (rev(y) - us(y)) * g[q] + us(back(q, 1)); gap = max(gap, abs(mine[q] / float(Z[q]["MAIN"]) - 1))
print(f"1. all {len(Z)} forecasts worked out again with separate code: biggest difference {100 * gap:.3f}%")
A = {q: rev(q) for q in Z}; ms = lambda f, qs=Q: [abs(f[q] - A[q]) / A[q] for q in qs]; mean = lambda v: sum(v) / len(v)
col = lambda k: {q: float(Z[q][k]) for q in Z}
def show(tag, f, ref, qs=Q):
    m, o = ms(f, qs), ms(ref, qs); w = [a < b for a, b in zip(m, o)]
    print(f"   {tag:66} {100 * mean(m):5.1f}% against {100 * mean(o):5.1f}%  won {sum(w)} of {len(w)}, last 8: {sum(w[-8:])}")
M, K = col("MAIN"), col("K3")
names = [k for k in Z[Q[0]] if k[0] in "NMOIKJ" and k != "MAIN"]
print("2. hindsight: hardest mix of two of the 34 rivals")
best = min(((mean(ms({q: (col(a)[q] + col(b)[q]) / 2 for q in Q})), a, b) for i, a in enumerate(names) for b in names[i + 1:]))
show(f"main against half {best[1]}, half {best[2]}", M, {q: (col(best[1])[q] + col(best[2])[q]) / 2 for q in Q})
true = {q: (rev(back(q, 4)) - us(back(q, 4))) * float(T[q]["canada_days"]) / float(T[back(q, 4)]["canada_days"]) + us(back(q, 1)) for q in Q}
print("3. where the miss comes from")
show("main with the TRUE Canadian days (nobody has them) against K3", true, K)
tu = {q: M[q] - us(back(q, 1)) + us(q) for q in Q}
show("main with the TRUE US part (nobody has it) against K3", tu, K)
print("4. side: does it call the right direction against a year ago?", sum((M[q] > rev(back(q, 4))) == (A[q] > rev(back(q, 4))) for q in Q), "of", len(Q),
      "| too low in", sum(M[q] < A[q] for q in Q), "of", len(Q))
big = sorted(Q, key=lambda q: -abs(A[q] / rev(back(q, 4)) - 1))[:6]
show("six quarters with the biggest yearly change", M, K, big)
print("5. noise: random error in the growth on the list, 2,000 runs each")
random.seed(7)
for s in (.03, .05, .10):
    r = []
    for _ in range(2000):
        f = {q: (M[q] - us(back(q, 1))) * (1 + random.gauss(0, s)) + us(back(q, 1)) for q in Q}; m, o = ms(f), ms(K)
        r.append((mean(m), sum(a < b for a, b in zip(m, o))))
    print(f"   {s:.0%}: average miss {100 * mean([x[0] for x in r]):.1f}%; at least 14 of 19 won in {100 * mean([x[1] >= 14 for x in r]):.0f}% of runs; caution or better in {100 * mean([x[1] >= 10 and x[0] <= .9 * mean(ms(K)) for x in r]):.0f}%")
c = [abs(M[q] - A[q]) / A[q] - abs(K[q] - A[q]) / A[q] for q in Q]
print("6. closest calls (our miss less K3's, points):", sorted((round(100 * x, 1), q) for x, q in zip(c, Q))[-9:])
sh = (abs(M["2025Q2"] - A["2025Q2"]) / A["2025Q2"]); rest = [q for q in Q if q != "2025Q2"]
show("7. without 2025Q2, the worst miss", M, K, rest)
