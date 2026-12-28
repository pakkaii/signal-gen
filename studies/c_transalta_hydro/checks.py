"""Later checks, run after the first score. Prints averages, wins and grades only, never a single quarter."""
import csv, datetime as dt, random, sys
import numpy as np
from net import DATA
from score import build, judge, miss, wins, grade, NT, I, Q, COUNTED, load
sys.stdout.reconfigure(encoding="utf-8")
MAIN, PLAIN = "MAIN count x ratio of last four", "S1 plain count"
C, R, O, V = build(); M = O[MAIN]; ts = [t for t in COUNTED if t in M]
def show(nm, x, M=M, V=V):
    for how in "ab":
        z, y = judge(M, V, R, x, how), judge(M, V, R, x, how, NT)
        print(f"{nm:44s} {how} n={len(x):2d} miss {z[3]:.2f}% | every rival {z[4]:.2f}% won {z[1]:2d}, {z[5]} | without Alberta's total {y[4]:.2f}% won {y[1]:2d}, {y[5]}")
show("all", ts); show("summer half (April to September)", [t for t in ts if t % 4 in (1, 2)]); show("winter half", [t for t in ts if t % 4 in (0, 3)])
show("2024 on", [t for t in ts if t >= I("2024Q1")]); show("2019", [t for t in ts if t < I("2020Q1")]); show("without fourth quarters", [t for t in ts if t % 4 != 3])
show("last 8 alone", ts[-8:])
print("\nleaving out one quarter, rival picked again:")
for how in "ab":
    g = [judge(M, V, R, [t for t in ts if t != x], how) for x in ts]; g2 = [judge(M, V, R, [t for t in ts if t != x], how, NT) for x in ts]
    print(" ", how, "every rival:", {k: [z[5] for z in g].count(k) for k in {z[5] for z in g}}, "| without the total:", {k: [z[5] for z in g2].count(k) for k in {z[5] for z in g2}})
print("\nlast days left out, filled with the average of the quarter's other days (rivals keep the full total):")
D = list(csv.DictReader(open(DATA / "daily.csv"))); by = {}
for r in D: d = dt.date.fromisoformat(r["date"]); by.setdefault(d.year * 4 + (d.month - 1) // 3, []).append(sum(float(r[c]) for c in ("BIG", "BRA", "BOW1")) / 1000)
for n in (3, 7, 10, 20):
    F = {t: M[t] * sum(by[t][:-n]) / (len(by[t]) - n) * len(by[t]) / sum(by[t]) for t in ts}
    for how in "ab": z = judge(F, V, R, ts, how); y = judge(F, V, R, ts, how, NT); print(f"  {n:2d} days {how}: miss {z[3]:.2f}%, won {z[1]}, {z[5]} | without the total: won {y[1]}, {y[5]}")
print("\nrandom error in our count (500 trials):"); random.seed(5)
for s in (1, 2, 5):
    for how in "ab":
        g = {}; g2 = {}
        for _ in range(500):
            F = {t: M[t] * (1 + random.gauss(0, s / 100)) for t in ts}; a = judge(F, V, R, ts, how)[5]; b = judge(F, V, R, ts, how, NT)[5]; g[a] = g.get(a, 0) + 1; g2[b] = g2.get(b, 0) + 1
        print(f"  {s}% {how}: every rival", {k: f"{v / 5:.0f}%" for k, v in g.items()}, "| without the total", {k: f"{v / 5:.0f}%" for k, v in g2.items()})
k = np.array([R[t] / C[t]["n"] for t in ts]); print("\nprinted / counted: average %.2f, spread (standard deviation) %.1f%%" % (k.mean(), 100 * k.std(ddof=1) / k.mean()))
su = np.array([R[t] / C[t]["n"] for t in ts if t % 4 in (1, 2)]); wi = np.array([R[t] / C[t]["n"] for t in ts if t % 4 in (0, 3)]); print("  summer half %.2f, winter half %.2f; 2019 %.2f, 2024 on %.2f" % (su.mean(), wi.mean(), k[:4].mean(), k[4:].mean()))
sh = np.array([C[t]["n"] / C[t]["ALL"] for t in ts]); print("the 13 dams' share of the 12 hydro codes: average %.0f%%, lowest %.0f%%, highest %.0f%%" % (100 * sh.mean(), 100 * sh.min(), 100 * sh.max()))
d = [t for t in ts if abs(M[t] / R[t - 4] - 1) > .02]; print("direction against a year ago right:", sum((M[t] - R[t - 4]) * (R[t] - R[t - 4]) > 0 for t in d), "of", len(d), "where we forecast a move of over 2%")
print("biggest moves (upper third against a year ago): miss %.2f%% against %.2f%% for year ago" % (lambda b: (miss(M, R, b, "b"), miss(V["year ago"], R, b, "b")))(sorted(ts, key=lambda t: -abs(R[t] / R[t - 4] - 1))[:5]))
print("rival chosen without hindsight (best record so far, from the 5th quarter on):")
for how in "ab":
    for nm, keep in (("every rival", lambda k: True), ("without the total", NT)):
        F = {}
        for i in range(4, len(ts)): b = min((k for k in V if keep(k)), key=lambda k: miss(V[k], R, ts[:i], how)); F[ts[i]] = V[b][ts[i]]
        x = ts[4:]; print(f"  {how} {nm}: {miss(M, R, x, how):.2f}% against {miss(F, R, x, how):.2f}%, won {wins(M, F, R, x)} of {len(x)}")
