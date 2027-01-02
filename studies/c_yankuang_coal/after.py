"""Checks made after the first score. Cannot change the verdict. Averages and wins only."""
import csv, itertools, math, random, sys
import score as S
sys.stdout.reconfigure(encoding="utf-8")
Q, nm, mean = S.Q, S.nm, S.mean
P = {r["quarter"]: r for r in csv.DictReader(open(S.H / "data/out_periods.csv", encoding="utf-8"))}
C = [r for r in P.values() if r["counted"] == "True"]
qs = [Q(int(r["quarter"][:4]), int(r["quarter"][-1])) for r in C]
act = [float(r["actual"]) for r in C]; our = [float(r["OURS"]) for r in C]; b1 = [float(r["B1 last prices x new tonnes"]) for r in C]; h = [float(r["hard1"]) for r in C]
m1 = lambda f, I=None: 100 * mean([abs(f[i] / act[i] - 1) for i in (I or range(len(C)))])
m2 = lambda f, I=None: 100 * mean([abs(f[i] - act[i]) for i in (I or range(len(C)))]) / mean([act[i] for i in (I or range(len(C)))])
win = lambda f, g, I=None: sum(abs(f[i] - act[i]) < abs(g[i] - act[i]) for i in (I or range(len(C))))
n = len(C)

print("1. Main form worked out again with separate code")
rd = lambda f: list(csv.DictReader(open(S.H / "data" / f, encoding="utf-8")))
T = {(int(r["year"]), int(r["quarter"])): {k: float(v) for k, v in r.items() if k in S.KEYS} for r in rd("tables.csv") if r["column"] == "cur"}
N = {(int(r["year"]), int(r["quarter"])): (float(r["own"]), float(r["total"])) for r in rd("notices.csv")}
X = {(int(r["quarter"][:4]), int(r["quarter"][-1])): r for r in rd("prices_q.csv")}
Y = {(int(r["year"]), int(r["quarter"])): float(r["price_aud"]) for r in rd("yancoal.csv")}
diff = []
for r in C:
    y, k = int(r["quarter"][:4]), int(r["quarter"][-1]); p = (y, k - 1) if k > 1 else (y - 1, 4)
    a, x = X[(y, k)], [X[p]]
    t = T[p]; L = dict(t) if p[1] == 1 else {c: t[c] - T[(p[0], p[1] - 1)][c] for c in t}
    if p in ((2023, 4), (2025, 3)):        # the two bases on another footing
        o, al = N[p]; L = {"own_t": o, "tr_t": al - o, "own_inc": o * t["own_inc"] / t["own_t"], "tr_inc": (al - o) * t["tr_inc"] / t["tr_t"]}; x = [X[(p[0], j)] for j in range(1, p[1] + 1)]
    wb = float(a["wb_usd"]) * float(a["usdcny"]) / mean([float(z["wb_usd"]) * float(z["usdcny"]) for z in x])
    g = lambda s: float(a[s]) / mean([float(z[s]) for z in x]) if min(int(z[s + "_months"]) for z in [a] + x) >= 2 else wb
    au = wb
    if p in Y and (y, k) in Y and len(x) == 1 and (y, k) != (2026, 2): au = Y[(y, k)] / Y[p] * float(a["audcny"]) / float(x[0]["audcny"])
    w = t["aus_inc"] / t["own_inc"]; po, pt = L["own_inc"] / L["own_t"], L["tr_inc"] / L["tr_t"]
    if not po / 2 <= pt <= 2 * po: pt = t["tr_inc"] / t["tr_t"]
    if not po / 2 <= pt <= 2 * po: pt = po
    o, al = N[(y, k)]
    diff.append(abs(o * po * (w * au + (1 - w) * (g("coke") + g("power")) / 2) + (al - o) * pt * g("power") - float(r["OURS"])))
print("   largest difference, million yuan:", round(max(diff), 2), "over", len(diff), "quarters")

print("2. Chance: gain over the hardest and over B1, points of the quarter")
for t, f in (("hardest", h), ("last prices x new tonnes", b1)):
    d = [100 * (abs(f[i] / act[i] - 1) - abs(our[i] / act[i] - 1)) for i in range(n)]
    s = math.sqrt(sum((x - mean(d)) ** 2 for x in d) / (n - 1) / n); k = win(our, f)
    print(f"   {t}: {mean(d):.1f} give or take {2 * s:.1f}; chance of {k} or more wins by coin {sum(math.comb(n, j) for j in range(k, n + 1)) / 2 ** n:.3f}; median miss {sorted(abs(our[i] / act[i] - 1) for i in range(n))[n // 2]:.3f} v {sorted(abs(f[i] / act[i] - 1) for i in range(n))[n // 2]:.3f}")

print("3. Second question without the two quarters whose base is a year-to-date average price (B1 is then out of date by design)")
two = [i for i, q in enumerate(qs) if nm(q) not in ("2024Q1", "2025Q4")]
print(f"   ours {m1(our, two):.1f}% / {m2(our, two):.1f}%  B1 {m1(b1, two):.1f}% / {m2(b1, two):.1f}%  wins {win(our, b1, two)} of {len(two)}")
print(f"   ours v hardest there: {m1(our, two):.1f}% v {m1(h, two):.1f}%, wins {win(our, h, two)} of {len(two)}")
big = sorted(range(n), key=lambda i: -(abs(b1[i] / act[i] - 1) - abs(our[i] / act[i] - 1)))
for k in (1, 2, 3):
    I = [i for i in range(n) if i not in big[:k]]
    print(f"   without the {k} best for us against B1: {m1(our, I):.1f}% v {m1(b1, I):.1f}%, {win(our, b1, I)} of {len(I)}")

print("4. Where our miss comes from")
true = []
for q in qs:
    x = S.tab[(q, "cur")] if q % 4 == 0 else S.minus(S.tab[(q, "cur")], S.tab[(q - 1, "cur")])
    keep = S.notice[q]; S.notice[q] = (x["own_t"], x["tr_t"]); true.append(S.ours(q)[0]["OURS"]); S.notice[q] = keep
print(f"   with the papers' own tonnes instead of the notice's (not possible in real life): {m1(true):.1f}% / {m2(true):.1f}%")
print(f"   average signed miss {100 * mean([our[i] / act[i] - 1 for i in range(n)]):+.1f}%; too high in {sum(our[i] > act[i] for i in range(n))} of {n}")
last = []
for q in qs:
    k = S.known(q - 1, S.day[("notice", q)])[0]; last.append(k["own_inc"] + k["tr_inc"])
print(f"   up or down on last quarter called right: {sum((our[i] - last[i]) * (act[i] - last[i]) > 0 for i in range(n))} of {n}; by last prices x tonnes {sum((b1[i] - last[i]) * (act[i] - last[i]) > 0 for i in range(n))}; by the hardest {sum((h[i] - last[i]) * (act[i] - last[i]) > 0 for i in range(n))}")
for t, k in (("by quarter of the year, Jan-Mar", 0), ("Apr-Jun", 1), ("Jul-Sep", 2), ("Oct-Dec", 3)):
    I = [i for i, q in enumerate(qs) if q % 4 == k]
    print(f"   {t}: n {len(I)}, ours {m1(our, I):.1f}%, hardest {m1(h, I):.1f}%, B1 {m1(b1, I):.1f}%, wins v hardest {win(our, h, I)}, signed {100 * mean([our[i] / act[i] - 1 for i in I]):+.1f}%")

print("5. Harder simple forecasts looked for afterwards: the average of any two named ones (chosen with hindsight)")
R = [S.rivals(q) for q in qs]
names = [k for k in R[0]]
for m, t in ((m1, "share of the quarter"), (m2, "share of the average quarter")):
    V = {k: [r[k] for r in R] for k in names}
    top = sorted(names, key=lambda k: m(V[k]))[:120]
    best = min(((m([(a + b) / 2 for a, b in zip(V[x], V[y])]), x, y) for x, y in itertools.combinations(top, 2)))
    f = [(a + b) / 2 for a, b in zip(V[best[1]], V[best[2]])]
    print(f"   {t}: {best[0]:.1f}% {best[1]} + {best[2]}; ours wins {win(our, f)} of {n}, last 8 {win(our, f, list(range(n - 8, n)))}, ours {m(our):.1f}%")
hard = sorted(names, key=lambda k: m1(V[k]))[:30]
print("   wins against each of the 30 hardest named ones: from", min(win(our, V[k]) for k in hard), "to", max(win(our, V[k]) for k in hard), "of", n)

print("6. One flipped win: 17 of 26 is", S.verdict(17, 26, 6, m1(our), m1(h)), "| one flipped loss: 19 of 26 is", S.verdict(19, 26, 7, m1(our), m1(h)))
print("7. Papers and notices:", "guessing nothing:", len(names), "simple forecasts were scored, 9 shorter forms, 1 main form")
