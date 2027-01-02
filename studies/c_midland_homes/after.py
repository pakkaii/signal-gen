"""Later checks, all written after the first score. Averages and counts only; quotes and periods stay in data/ (local)."""
import csv, datetime as dt, pathlib, sys
import score as S
sys.stdout.reconfigure(encoding="utf-8")
H = S.H; T = S.T; W = S.W; R = S.R; mean = S.mean
# 1 is today's table what was printed then?
def ms(a, b):
    y, m = map(int, a.split("-")); y2, m2 = map(int, b.split("-"))
    return [(k // 12, k % 12 + 1) for k in range(y * 12 + m - 1, y2 * 12 + m2)]
q = list(csv.DictReader(open(H / "data/quotes.csv", encoding="utf-8"))); off = []
for r in q:
    a = sum(S.reg[x][r["key"]] for x in ms(r["a_from"], r["a_to"]))
    v = a if r["kind"] == "level" else 100 * (a / sum(S.reg[x][r["key"]] for x in ms(r["b_from"], r["b_to"])) - 1)
    d = abs(v - float(r["quoted"]))
    if d > float(r["tol"]) + 1e-6: off.append((r["what"], f"{d:.2f}", r["kind"]))
split = [r for r in q if r["key"] in ("new_n", "new_v", "used_n", "used_v")]
print(f"1. Registry figures quoted in Midland's papers: {len(q)}, of them {len(split)} on new or used homes; agree with today's table to the last printed digit: {len(q) - len(off)}; off: {len(off)}")
with open(H / "data/quotes_off.txt", "w", encoding="utf-8") as f: f.write("\n".join(map(str, off)))
# 2 lead
D = {r["period"]: dt.date.fromisoformat(r["date"]) for r in csv.DictReader(open(H / "documents.csv", encoding="utf-8")) if r["kind"] == "results"}
al = [dt.date.fromisoformat(r["date"]) for r in csv.DictReader(open(H / "documents.csv", encoding="utf-8")) if r["kind"] == "alert"]
C = [t for t in range(T(2010, 1), S.LAST + 1) if not 2020 <= t // 2 <= 2023]
ld = {h: [] for h in (0, 1)}
for t in C:
    y = t // 2; res = D[f"{y}H1"] if t % 2 == 0 else D[f"{y}FY"]; fd = dt.date(y, 7, 7) if t % 2 == 0 else dt.date(y + 1, 1, 7); ld[t % 2].append((res - fd).days)
print("2. lead from the forecast day, days: first halves", min(ld[0]), "to", max(ld[0]), "| second halves", min(ld[1]), "to", max(ld[1]))
# 3 variants chosen AFTER the score
rows = [dict(t=t, act=R[t], f=S.ours(t), r=S.rivals(t), s=S.totals(t)) for t in C]
def miss(f, m, Z=rows): return 100 * mean([abs(f(r) - r["act"]) / (r["act"] if m == 0 else 1) for r in Z]) / (1 if m == 0 else mean([r["act"] for r in Z]))
H1 = ("half last half, half average of last 6", "as it is"); H2 = [("half last half, half average of last 6", "as it is"), ("half last half, half average of last 3", "as it is")]
h = [lambda r: r["r"][H1], lambda r: mean([r["r"][x] for x in H2])]
def line(n, f):
    o = []
    for m in (0, 1):
        w = [abs(f(r) - r["act"]) < abs(h[m](r) - r["act"]) for r in rows]; a, b = miss(f, m), miss(h[m], m)
        o.append(f"{sum(w)} of {len(w)}, last8 {sum(w[-8:])}, {a:.1f}% v {b:.1f}% {S.verdict(sum(w), len(w), sum(w[-8:]), a, b)}")
    print(f"   {n:<62}", " || ".join(o))
two = lambda t: (R[t - 1] + R[t - 2]) / 2
print("3. after the fact, v the hardest rival (measure 1 || measure 2):")
line("ours", lambda r: r["f"]["OURS"])
for p in (.25, .5, .75): line(f"ours, {p:g} of the move", lambda r, p=p: two(r["t"]) + p * (r["f"]["OURS"] - two(r["t"])))
ta = lambda r, k: two(r["t"]) * W(r["t"], k, 0) / mean([W(r["t"] - 1, k, 0), W(r["t"] - 2, k, 0)])
for k, n in (("all_v", "value"), ("all_n", "number"), ("res_v", "home value, no split"), ("res_n", "home number, no split")):
    line(f"total deals only, half the move ({n})", lambda r, k=k: (two(r["t"]) + ta(r, k)) / 2)
line("new homes weigh 4", lambda r: (lambda V: sum(R[r["t"] - i] for i in (1, 2)) / sum(V(r["t"] - i, 6) for i in (1, 2)) * 1.2 * V(r["t"], 5))(lambda t, n: W(t, "used", 1, n) + 4 * (W(t, "w1", 1, n) - W(t, "used", 1, n))))
b = [(r["f"]["OURS"] / r["act"] - 1) * 100 for r in rows]
print(f"4. lean of ours: {mean(b):+.1f}% on average; too high in {sum(x > 0 for x in b)} of {len(b)}; largest three misses average {mean(sorted(map(abs, b))[-3:]):.0f}%, the other halves {mean(sorted(map(abs, b))[:-3]):.1f}%")
up = [(r["act"] > two(r["t"])) == (r["f"]["OURS"] > two(r["t"])) for r in rows]
print("   direction against the average of the last two halves right:", sum(up), "of", len(up))
big = sorted(rows, key=lambda r: -abs(r["act"] / R[r["t"] - 1] - 1))[:8]; w = [abs(r["f"]["OURS"] - r["act"]) < abs(h[0](r) - r["act"]) for r in big]
print(f"   the 8 halves that moved most from the half before: won {sum(w)}; miss {miss(lambda r: r['f']['OURS'], 0, big):.1f}% v {miss(h[0], 0, big):.1f}%")
for m in (0, 1):
    d = [(abs(h[m](r) - r["act"]) - abs(r["f"]["OURS"] - r["act"])) / (r["act"] if m == 0 else mean([x["act"] for x in rows])) * 100 for r in rows]
    sd = (sum((x - mean(d)) ** 2 for x in d) / (len(d) - 1)) ** .5
    print(f"   measure {m + 1}: gain {mean(d):.1f} points, standard error {sd / len(d) ** .5:.1f}")
# how steady is the rate, how big is the share of new homes
import statistics as st
rt = [R[t] / W(t, "w2", 1) for t in range(T(2009, 2), S.LAST)]
ch = [abs(a / b - 1) * 100 for a, b in zip(rt[1:], rt)]
print(f"5. revenue per weighted dollar moves {mean(ch):.0f}% from half to half on average; revenue itself moves {mean([abs(R[t] / R[t - 1] - 1) * 100 for t in C]):.0f}%")
P = S.P; g = [P[(p, 'cur')] / float(r["group"]) * 100 for r in S.rd("data/segment.csv") for p in [r["period"]] if r["column"] == "cur"]
print(f"   residential column as a share of group revenue: lowest {min(g):.0f}%, highest {max(g):.0f}%")
# 6 would small later changes in the Registry's table matter? this half's sum pushed by 3% either way, at random, 2,000 times
import random
random.seed(1); tally = [{}, {}]; n = 2000
base = [(r["f"]["OURS"], r["act"], h[0](r), h[1](r)) for r in rows]; am = mean([r["act"] for r in rows])
for _ in range(n):
    f = [o * (1 + random.choice((-.03, .03))) for o, *_ in base]
    for m in (0, 1):
        w = [abs(x - b[1]) < abs(b[2 + m] - b[1]) for x, b in zip(f, base)]; d = (lambda b: b[1]) if m == 0 else (lambda b: am)
        v = S.verdict(sum(w), len(w), sum(w[-8:]), mean([abs(x - b[1]) / d(b) for x, b in zip(f, base)]), mean([abs(b[2 + m] - b[1]) / d(b) for b in base]))
        tally[m][v] = tally[m].get(v, 0) + 1
for m in (0, 1): print(f"6. measure {m + 1}, this half's Registry sum off by 3% either way: " + ", ".join(f"{k} {100 * v / n:.0f}%" for k, v in sorted(tally[m].items(), key=lambda x: -x[1])))
