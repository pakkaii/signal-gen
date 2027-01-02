"""Checks made after the first score. Averages and wins only."""
import csv, itertools, math, pathlib, sys
import score as s
H = pathlib.Path(__file__).resolve().parent
rows = s.build(); C = [r for r in rows if r["ok"] and not r["mid"]]; n = len(C); O = lambda r: r["f"]["OURS"]
# 1. a second calculation of the main form, straight from the tables
rd = lambda p: {(int(r["year"]), int(r.get("quarter", 4))): r for r in csv.DictReader(open(H / "data" / p))}
R, T, F = rd("revenue.csv"), rd("tonnes.csv"), rd("fees.csv"); K = "coal ore oil container general".split(); worst = 0
for r in rows:
    y, k = r["q"] // 4, r["q"] % 4 + 1
    fy = y - 1                                       # newest yearly paper in print on the day of the notice
    if k == 1 or True:
        d = {(a["kind"], a["year"], a["quarter"]): a["date"] for a in csv.DictReader(open(H / "documents.csv"))}
        if d["report", str(fy), "4"] > d["notice", str(y), str(k)]: fy -= 1
    fee = {c: float(F[fy, 4][c]) / float(T[fy, 4][c]) for c in K}
    wt = lambda row, t="": sum(fee[c] * float(row[c + t]) for c in K)
    if k == 1: base_r, base_w, now = float(R[y - 1, 4]["ytd"]), wt(T[y - 1, 4]), wt(T[y, 1])
    else:
        base_r = float(R[y, k - 1]["ytd"]) + float(R[y - 1, 4]["ytd"]) - float(R[y, k - 1]["comp"])
        base_w = wt(T[y, k - 1]) + wt(T[y - 1, 4]) - wt(T[y, k - 1], "_c"); now = wt(T[y, k]) - wt(T[y, k - 1])
    worst = max(worst, abs(base_r * now / base_w / O(r) - 1))
print(f"second calculation: {len(rows)} forecasts, largest difference {worst:.1e}")
miss = lambda R, f, m: sum(abs(f(r) - r["act"]) / (r["act"] if m == 0 else 1) for r in R) / len(R) / (1 if m == 0 else sum(r["act"] for r in R) / len(R))
def line(t, R, riv, f=O):
    w = [abs(f(r) - r["act"]) < abs(riv(r) - r["act"]) for r in R]
    for m in (0, 1): print(f"  {t} | measure {m + 1}: {sum(w)} of {len(w)}, last8 {sum(w[-8:])}, {100 * miss(R, f, m):.2f}% v {100 * miss(R, riv, m):.2f}%  {s.verdict(sum(w), len(w), sum(w[-8:]), miss(R, f, m), miss(R, riv, m))}")
N = list(C[0]["r"])
# 2. harder easy guesses found with hindsight: best of all pairs
E = {a: [r["r"][a] for r in C] for a in N}; A = [r["act"] for r in C]
best = min(((sum(abs((x + y) / 2 - a) / a for x, y, a in zip(E[p], E[q], A)) / n, p, q) for p, q in itertools.combinations(N, 2)))
print("best pair with hindsight:", best[1], "+", best[2]); pair = lambda r: (r["r"][best[1]] + r["r"][best[2]]) / 2
line("ours v best pair with hindsight", C, pair); line("  best shorter form (last quarter x weighted tonnes) v that pair", C, pair, lambda r: r["f"]["B4 last quarter x weighted tonnes"])
a = ("half last quarter, half same quarter of 3 years", "weighted tonnes average of four"); b = ("average of last 2", "as it is"); hard = lambda r: (r["r"][a] + r["r"][b]) / 2
line("check: the verdict line", C, hard)
# 3. how much hangs on few quarters, and chance
g = sorted(C, key=lambda r: abs(O(r) - r["act"]) / r["act"] - abs(hard(r) - r["act"]) / r["act"])
for k in (1, 2, 3): line(f"without the {k} quarters that help us most", sorted(g[k:], key=lambda r: r["q"]), hard)
for k in (1, 2): line(f"without the {k} quarters that hurt us most", sorted(g[:-k], key=lambda r: r["q"]), hard)
D = [abs(hard(r) - r["act"]) / r["act"] - abs(O(r) - r["act"]) / r["act"] for r in C]; m = sum(D) / n; sd = (sum((x - m) ** 2 for x in D) / (n - 1)) ** .5
print(f"gain {100 * m:.2f} points, two standard errors {200 * sd / n ** .5:.2f}; chance of 13 or more of 21 by coin toss {sum(math.comb(21, i) for i in range(13, 22)) / 2 ** 21:.0%}")
med = lambda f: sorted(abs(f(r) - r["act"]) / r["act"] for r in C)[n // 2]
print(f"middle miss: ours {med(O):.2%}, hardest {med(hard):.2%}; misses over 5%: ours {sum(abs(O(r) / r['act'] - 1) > .05 for r in C)}, hardest {sum(abs(hard(r) / r['act'] - 1) > .05 for r in C)}")
print("largest miss of ours falls before 2020:", max(C, key=lambda r: abs(O(r) / r["act"] - 1))["q"] < s.Q(2020, 1))
print("ours too high in", sum(O(r) > r["act"] for r in C), "of", n, "| too high in the last 8:", sum(O(r) > r["act"] for r in C[-8:]))
# 4. big moves
big = sorted(C, key=lambda r: -abs(r["r"][("last quarter", "as it is")] / r["act"] - 1))[:7]; line("the seven quarters with the largest move on the quarter before", sorted(big, key=lambda r: r["q"]), hard)
for t, ks in (("October-December", 3), ("January-March", 0), ("April-June", 1), ("July-September", 2)):
    R4 = [r for r in C if r["q"] % 4 == ks]; print(f"  {t}: {sum(abs(O(r) - r['act']) < abs(hard(r) - r['act']) for r in R4)} of {len(R4)}, {100 * miss(R4, O, 0):.1f}% v {100 * miss(R4, hard, 0):.1f}%; lead {min(r['lead'] for r in R4)} to {max(r['lead'] for r in R4)} days")
