"""Checks made AFTER the first score. None of them changes the verdict's formula or rivals."""
import datetime as dt
import itertools
import random
import score as s

A, REL, ONE = s.REP, s.REL, s.ONE
co = "Western"
Q = s.COUNTED[co]
F = {q: s.forecast(co, q)[0] for q in Q}
miss = lambda f: [abs(f[q] - A[co][q]) / A[co][q] for q in Q]
main = miss({q: F[q]["MAIN"] for q in Q})
av = lambda v: 100 * sum(v) / len(v)
show = lambda n, f: (lambda m: print(f"{n:58} miss {av(m):5.1f}%  main won {sum(a < b for a, b in zip(main, m))} of {len(Q)}  last 8: {av(m[-8:]):.1f}%, {sum(a < b for a, b in zip(main[-8:], m[-8:]))} of 8"))(miss(f))

print("1. A rival nobody could have had: year ago x the TRUE change in western Canada's industry days (drillers' association,")
print("   printed by Western itself on results day; 2018Q4 and 2019Q4 worked out from Western's printed market shares)")
IND = dict(zip(Q, [-.02, -.07, .12, None, -.33, -.25, -.32, None, -.01, .08, .11, .08, .03, -.03, -.13, -.06, -.07, .21, .16]))
SH = {"2018Q4": (.096, .10), "2019Q4": (.082, .096)}       # share now (9.6% and 8.2%, 2019 report), a year earlier (10%, 2018 report)
for q, (a, b) in SH.items():
    IND[q] = (A[co][q] / a) / (A[co][s.qn(q, -4)] / b) - 1
print("  ", {q: round(v, 2) for q, v in IND.items()})
T = {q: A[co][s.qn(q, -4)] * (1 + IND[q]) for q in Q}
show("   true industry change", T)
show("   half true industry change, half N3", {q: (T[q] + F[q]["N3"]) / 2 for q in Q})
n8 = lambda q: F[q]["N8"]
show("   average of true industry change, N3 and N8", {q: (T[q] + F[q]["N3"] + n8(q)) / 3 for q in Q})

print("\n2. Every average of two of the 18 rivals: the best five on hindsight")
ks = [k for k in F[Q[0]] if k[0] in "NI" and k != "N9"]
al = sorted((av(miss({q: (F[q][a] + F[q][b]) / 2 for q in Q})), a, b) for a, b in itertools.combinations(ks, 2))
for m, a, b in al[:5]:
    show(f"   {a} + {b}", {q: (F[q][a] + F[q][b]) / 2 for q in Q})

print("\n3. What the lists said N days after the quarter ended (yearly change, lists run by then)")
nm = s.FZ["names"][co]
for n in (-10, -5, -3, -1, 1, 3, 7, 14):
    f = {}
    for q in Q:
        b = s.bounds(q)[1]
        L = s.Lists(b + (n - 1) * ONE, floor=(2017, 2018) if q == "2018Q1" else None)
        d = max(0, 1 - n)
        f[q] = A[co][s.qn(q, -4)] * L.days(q, nm, drop=d) / L.days(s.qn(q, -4), nm, drop=d)
    m = miss(f)
    r = miss({q: F[q]["I1"] for q in Q})
    print(f"   {n:+3} days: miss {av(m):4.1f}%, wins against I1 {sum(a < b for a, b in zip(m, r))} of {len(Q)}")

print("\n4. Random error put into the contractor's yearly change (500 runs each)")
random.seed(1)
r = miss({q: F[q]["I1"] for q in Q})
for sd in (.05, .10, .15):
    ok = bad = 0
    tot = 0
    for _ in range(500):
        m = miss({q: F[q]["MAIN"] * random.gauss(1, sd) for q in Q})
        w = [a < b for a, b in zip(m, r)]
        ok += sum(w) / 19 >= .7 and sum(w[-8:]) >= 5 and av(m) < av(r)
        tot += av(m)
    print(f"   error of {sd:.0%}: still worth building in {ok / 5:.0f}% of runs, average miss {tot / 500:.1f}%")

print("\n5. Reported days per rig-day on Alberta's list, and yearly changes")
L = s.Lists(dt.date(2026, 12, 25))
xs, ys, zs = [], [], []
for c in ("Western", "Ensign", "Total"):
    qs = [q for q in s.COUNTED[c]]
    print("  ", c, " ".join(f"{q}:{A[c][q] / L.days(q, s.FZ['names'][c]):.2f}" for q in qs))
    x = [L.days(q, s.FZ["names"][c]) / L.days(s.qn(q, -4), s.FZ["names"][c]) for q in qs]
    i = [L.days(q, None) / L.days(s.qn(q, -4), None) for q in qs]
    y = [A[c][q] / A[c][s.qn(q, -4)] for q in qs]
    cor = lambda a, b: (lambda ma, mb: sum((p - ma) * (r - mb) for p, r in zip(a, b)) / (sum((p - ma) ** 2 for p in a) * sum((r - mb) ** 2 for r in b)) ** .5)(sum(a) / len(a), sum(b) / len(b))
    print(f"      correlation of yearly changes {cor(x, y):.2f}; after taking out Alberta's change {cor([a / b for a, b in zip(x, i)], [a / b for a, b in zip(y, i)]):.2f}")
    side = sum((a / b > 1) == (c_ / b > 1) for a, b, c_ in zip(x, i, y))
    print(f"      right side of the industry (company better or worse than Alberta): {side} of {len(qs)}")

print("\n6. Main by quarter of the year (Western), our miss and I1's")
for k in "1234":
    j = [n for n, q in enumerate(Q) if q[5] == k]
    print(f"   Q{k}: {av([main[n] for n in j]):.1f}% against {av([r[n] for n in j]):.1f}%, won {sum(main[n] < r[n] for n in j)} of {len(j)}")

print("\n7. Where 2026Q4 stands: October only, same days a year earlier")
for c in ("Western", "Ensign", "Total", None):
    d = lambda q: L.days(q, s.FZ["names"].get(c), drop=61)
    print("  ", c or "Alberta", d("2026Q4"), d("2025Q4"), f"{d('2026Q4') / d('2025Q4') - 1:+.0%}")

print("\n8. The three together (description, no verdict): average miss over the companies present, per quarter")
w = n = 0
for q in Q:
    a, b = [], []
    for c, h in (("Western", "I1"), ("Ensign", "N6"), ("Total", "I7")):
        if q in s.COUNTED[c]:
            f = s.forecast(c, q)[0]
            a.append(abs(f["MAIN"] - A[c][q]) / A[c][q])
            b.append(abs(f[h] - A[c][q]) / A[c][q])
    w += sum(a) / len(a) < sum(b) / len(b)
    n += 1
print(f"   won {w} of {n} quarters against each company's own hardest rival")
