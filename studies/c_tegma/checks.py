"""Looked at AFTER the first score: they cannot set or change the verdict. Prints totals only."""
import itertools, sys
import score as s
sys.stdout.reconfigure(encoding="utf-8")
Q = [q for q in s.qs if "2013Q2" <= q <= "2026Q3" and not "2020" <= q[:4] <= "2023"]
F = {q: s.forecasts(q) for q in Q}; H = "A13 A3 with diesel"
m = lambda q, x: abs(x / s.R[q] - 1) * 100
av = lambda L, f: sum(m(q, f(q)) for q in L) / len(L)
wi = lambda L, f: sum(m(q, F[q][0]) < m(q, f(q)) for q in L)
def line(t, f, L=Q): print(f"{t:62s} n={len(L)} ours {av(L, lambda q: F[q][0]):5.2f} rival {av(L, f):5.2f} won {wi(L, f)}  last 8: {wi(L[-8:], f)}")
line("named hardest", lambda q: F[q][1][H]); line("without Q2-Q4 2013", lambda q: F[q][1][H], [q for q in Q if q > "2013Z"])
line("without quarters whose growth base is 2020-2023 (2024Q1-2025Q1)", lambda q: F[q][1][H], [q for q in Q if not "2024Q1" <= q <= "2025Q1"])
print("\nAll pairs and threes of named grade A rivals, smallest misses:")
N = [k for k in F[Q[0]][1]]
P = sorted((av(Q, lambda q: sum(F[q][1][k] for k in c) / len(c)), c) for n in (2, 3) for c in itertools.combinations(N, n))
for a, c in P[:4]: line(" + ".join(k.split()[0] for k in c), lambda q: sum(F[q][1][k] for k in c) / len(c))
print("\nDiesel weight in the hardest rival:")
for w in (0, .2, .5, .7, 1): line(f"weight {w}", lambda q: F[q][1]["A3 year ago x latest growth"] * (F[q][1][H] / F[q][1]["A3 year ago x latest growth"]) ** (w / .35))
print("\nSeason step without steps that touch 2020 to 2023:")
def clean(q):
    st = [s.R[s.back(q, k)] / s.R[s.back(q, k + 1)] for k in range(4, 60, 4) if s.qs.index(q) > k and s.back(q, k + 1) in s.R and not any("2020" <= z[:4] <= "2023" for z in (s.back(q, k), s.back(q, k + 1)))][:3]
    return s.R[s.back(q, 1)] * s.gm(st)
line("last quarter x clean usual season", clean); line("average of that and the hardest", lambda q: (clean(q) + F[q][1][H]) / 2)
print("\nThe same diesel step given to our formula (our side version, after the fact):")
A3 = "A3 year ago x latest growth"; v = lambda q: F[q][0] * F[q][1][H] / F[q][1][A3]
print(f"   miss {av(Q, v):.2f}, closer than the hardest rival {sum(m(q, v(q)) < m(q, F[q][1][H]) for q in Q)}")
d = sorted((m(q, F[q][1][H]) - m(q, F[q][0]), q) for q in Q)
print("\nNarrow calls (gap under 0.5 points):", [(q, "ours" if g > 0 else "rival") for g, q in d if abs(g) < .5])
print("Our misses over 10%:", [(q, round((F[q][0] / s.R[q] - 1) * 100)) for q in Q if m(q, F[q][0]) > 10], " rival's:", len([q for q in Q if m(q, F[q][1][H]) > 10]))
xs = [F[q][5] for q in Q]; mean = lambda z: sum(z) / len(z)
def corr(a, b): x, y = mean(a), mean(b); return sum((i - x) * (j - y) for i, j in zip(a, b)) / (sum((i - x) ** 2 for i in a) * sum((j - y) ** 2 for j in b)) ** .5
a = [x[0] / x[1] for x in xs]; b = [s.R[q] / s.R[s.back(q, 4)] / x[2] for q, x in zip(Q, xs)]
print("Change in yearly growth, cars against revenue, correlation:", round(corr(a, b), 2), " average change in growth of revenue per car, points:", round(mean([abs(j / i - 1) for i, j in zip(a, b)]) * 100, 1))
print("\nBehind the seasons: yearly growth of cars wrong way? main against its shorter forms, last 8:")
for k in ("B1 cars only", "B3 last quarter x change in cars", "B6 average of main and B3"): line(k, lambda q: F[q][2][k])
q = "2026Q3"; print("\nCounts in hand for Q4 2026 (October + November), all vehicles counted:", {y: sum(sum(s.CM[f"{y}-{m}"]) for m in ("10", "11")) for y in ("2025", "2026")})
