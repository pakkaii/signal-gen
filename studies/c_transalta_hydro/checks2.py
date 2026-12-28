"""After the first score. Hindsight forms that follow from small_dams.py, and a few more rivals. Averages, wins and grades only."""
import csv, sys
from net import DATA
from score import build, judge, miss, wins, load, NT, I, COUNTED
sys.stdout.reconfigure(encoding="utf-8")
C, R, O, V = build(); ts = COUNTED; C, R, T, L, P = load()
S = {I(r["quarter"]): float(r["small4"]) for r in csv.DictReader(open(DATA / "counted4.csv"))}
n17 = {t: C[t]["n"] + (S[t] if t >= I("2023Q1") else 0) for t in C}
r4 = lambda D, t: sum(R[t - k] for k in range(1, 5)) / sum(D[t - k] for k in range(1, 5))
F = {"17 dams from 2023, 13 before: plain count": {t: n17[t] for t in ts}, "the same x ratio of last four": {t: n17[t] * r4(n17, t) for t in ts}}
print("HINDSIGHT, does not count for the verdict")
for nm, M in F.items():
    for how in "ab": z = judge(M, V, R, ts, how); y = judge(M, V, R, ts, how, NT); print(f"  {nm} ({how}): miss {z[3]:.2f}%, won {z[1]} of 15, last 8: {z[2]}, would be '{z[5]}' | without Alberta's total won {y[1]}, last 8: {y[2]}")
    x = [t for t in ts if t >= I("2024Q1")]; print(f"     2024 on (11): miss {miss(M, R, x, 'a'):.2f}% / {miss(M, R, x, 'b'):.2f}%; 2019 (4): {miss(M, R, ts[:4], 'a'):.2f}%")
print("MORE RIVALS with Alberta's total, named after the score")
A = lambda t: C[t]["ALL"]; X = {}
X["average of 'x year-ago share' and 'year ago + change'"] = {t: (A(t) * R[t - 4] / A(t - 4) + R[t - 4] + A(t) - A(t - 4)) / 2 for t in ts}
X["Alberta's total less last year's other hydro"] = {t: A(t) - (A(t - 4) - R[t - 4]) for t in ts}
for w in (.25, .5): X[f"{w:.0%} four-quarter share, rest year-ago share"] = {t: A(t) * (w * r4({k: A(k) for k in C}, t) + (1 - w) * R[t - 4] / A(t - 4)) for t in ts}
W = {k: v for k, v in V.items()}; W.update(X); M = O["MAIN count x ratio of last four"]
for k, v in X.items(): print(f"  {miss(v, R, ts, 'a'):.2f}% / {miss(v, R, ts, 'b'):.2f}%, we won {wins(M, v, R, ts)}  {k}")
for how in "ab": z = judge(M, W, R, ts, how); print(f"  verdict with these added ({how}): {z[5]}, won {z[1]}, last 8: {z[2]}, {z[3]:.2f}% against {z[4]:.2f}% ({z[0]})")
P2 = O["S3 year-ago ratio"]
for how in "ab": z = judge(P2, V, R, ts, how); print(f"  side version, year-ago ratio ({how}): {z[5]}, won {z[1]}, last 8: {z[2]}, {z[3]:.2f}% against {z[4]:.2f}%")
