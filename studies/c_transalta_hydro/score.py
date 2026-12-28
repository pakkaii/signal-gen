"""Scores the frozen rules (frozen_choices.json). Reads data/counted.csv, data/reported.csv (quarter,dams,total,...), data/lta.csv, data/price.csv.
The part that may be published goes to the screen; the part by single quarter goes only to data/out_quarters.txt."""
import csv, sys
import numpy as np
from net import DATA
Q = lambda i: "%dQ%d" % (i // 4, i % 4 + 1)
I = lambda s: int(s[:4]) * 4 + int(s[5]) - 1
COUNTED = [I(x) for x in "2019Q1 2019Q2 2019Q3 2019Q4 2024Q1 2024Q2 2024Q3 2024Q4 2025Q1 2025Q2 2025Q3 2025Q4 2026Q1 2026Q2 2026Q3".split()]
LINED = [I("2025Q3"), I("2026Q3")]            # meter and printed figure already put side by side by a scout on 22 December


def load():
    C = {I(r["quarter"]): {k: float(v) for k, v in r.items() if k != "quarter"} for r in csv.DictReader(open(DATA / "counted.csv"))}
    for c in C.values(): c["n"] = c["BIG"] + c["BRA"] + c["BOW1"]
    R, T = {}, {}
    for r in csv.DictReader(open(DATA / "reported.csv", encoding="utf-8")): R[I(r["quarter"])] = float(r["dams"]); T[I(r["quarter"])] = float(r["total"])
    L = {int(r["q"]) - 1: float(r["gwh"]) for r in csv.DictReader(open(DATA / "lta.csv"))}
    P = {I(r["quarter"]): float(r["price"]) for r in csv.DictReader(open(DATA / "price.csv"))}
    return C, R, T, L, P


def ours(C, R, t):
    n = lambda k: C[t - k]["n"]; r = lambda k: R[t - k]; o = {}
    if any(t - k not in R or t - k not in C for k in range(1, 5)): return None
    c = n(0); r4 = sum(r(k) for k in range(1, 5)); c4 = sum(n(k) for k in range(1, 5))
    o["MAIN count x ratio of last four"] = c * r4 / c4
    o["S1 plain count"] = c
    o["S2 last quarter's ratio"] = c * r(1) / n(1)
    o["S3 year-ago ratio"] = c * r(4) / n(4)
    o["B count + last quarter's difference"] = c + r(1) - n(1)
    o["B count + average difference of last four"] = c + (r4 - c4) / 4
    o["B count + year-ago difference"] = c + r(4) - n(4)
    o["B first two months x 3/2 x ratio"] = (C[t]["m1"] + C[t]["m2"]) * 1.5 * r4 / c4
    o["B Bow River counted, rest as last year"] = r(4) * (C[t]["BOW1"] + C[t - 4]["BIG"] + C[t - 4]["BRA"]) / n(4)
    o["B Bighorn and Brazeau counted, Bow as last year"] = r(4) * (C[t]["BIG"] + C[t]["BRA"] + C[t - 4]["BOW1"]) / n(4)
    return o


def rivals(C, R, T, L, P, t):
    if any(t - k not in R for k in range(1, 9)): return {}
    h = lambda k: R[t - k]; tot = lambda k: T[t - k]; o = {}
    av = {n: sum(h(k) for k in range(1, n + 1)) / n for n in (2, 3, 4, 6, 8)}; last, ya = h(1), h(4); s2 = (h(4) + h(8)) / 2
    o["last quarter"], o["year ago"], o["same quarter, two years"] = last, ya, s2
    for n, v in av.items(): o["average of last %d" % n] = v
    g = h(1) / h(5); y4 = sum(h(k) for k in range(1, 5)) / sum(h(k) for k in range(5, 9))
    o["year ago x latest growth"] = ya * g; o["year ago x half growth"] = ya * (1 + g) / 2; o["year ago x yearly growth"] = ya * y4
    base = {"last": last, "year ago": ya, "two-year season": s2}; base.update({"average of %d" % n: av[n] for n in (3, 4, 6, 8)})
    for a in ("last", "year ago"):
        for b, v in base.items():
            if a != b and not (a == "year ago" and b == "last"): o["half %s, half %s" % (a, b)] = (base[a] + v) / 2
    # the company's own long-term average for all its dams, by quarter of the year, brought to the 13 dams by their past share
    q = lambda k: L[(t - k) % 4]; sh4 = sum(h(k) for k in range(1, 5)) / sum(tot(k) for k in range(1, 5))
    l1 = {"year-ago share": lambda k: q(k) * h(k + 4) / tot(k + 4), "four-quarter share": lambda k: q(k) * sh4}
    LT = {}
    for nm, f in l1.items():
        LT["long-term average x " + nm] = f(0)
        gap = last / f(1); g4 = sum(h(k) for k in range(1, 5)) / sum(f(k) for k in range(1, 5))
        LT["long-term average x %s x last quarter's gap" % nm] = f(0) * gap; LT["long-term average x %s x half that gap" % nm] = f(0) * (1 + gap) / 2
        LT["long-term average x %s x last year's gap" % nm] = f(0) * g4; LT["long-term average x %s + last quarter's gap in GWh" % nm] = f(0) + last - f(1)
    for k, v in list(LT.items()):
        o["L " + k] = v
        for n, x in base.items(): o["L half %s, half %s" % (k, n)] = (v + x) / 2
    if t in P and t - 1 in P and t - 4 in P:
        a, b = P[t] / P[t - 1], P[t] / P[t - 4]
        o["P last x half price change"], o["P year ago x half price change"] = last * (1 + a) / 2, ya * (1 + b) / 2
        o["P last x price change"], o["P year ago x price change"] = last * a, ya * b
    # all hydropower of Alberta in the same file, without knowing whose dam is whose
    if all(t - k in C for k in range(5)):
        N = lambda k: C[t - k]["ALL"]; n4 = sum(N(k) for k in range(1, 5)); r4 = sum(h(k) for k in range(1, 5))
        s1, sy, s4 = last / N(1), ya / N(4), r4 / n4
        A = {"last share": N(0) * s1, "year-ago share": N(0) * sy, "four-quarter share": N(0) * s4, "average of three shares": N(0) * (s1 + sy + s4) / 3}
        A["none (Alberta's total as it is)"] = N(0)
        o["T last + change in Alberta's total"] = last + N(0) - N(1); o["T year ago + change in Alberta's total"] = ya + N(0) - N(4); o["T average of four + change in Alberta's total"] = r4 / 4 + N(0) - n4 / 4
        lt = LT["long-term average x year-ago share"]
        for k, v in A.items():
            o["T Alberta's total x " + k] = v
            for n, x in list(base.items()) + [("long-term average", lt)]:
                for w in (.5, .75): o["T %d%% Alberta's total x %s, rest %s" % (100 * w, k, n)] = w * v + (1 - w) * x
    return o


def miss(F, R, ts, how):
    e = [abs(F[t] - R[t]) for t in ts]
    return 100 * sum(e) / sum(R[t] for t in ts) if how == "a" else float(np.mean([min(100, 100 * x / R[t]) for x, t in zip(e, ts)]))


def wins(A, B, R, ts): return sum(abs(A[t] - R[t]) < abs(B[t] - R[t]) - 1e-9 for t in ts)


def grade(n, w, w8, n8, m, r):
    if n < 12: return "too few"
    if w >= .7 * n and w8 >= 5 * n8 / 8 and m < r: return "worth building"
    if m <= .9 * r and w >= n / 2: return "build with caution"
    return "skip"


def judge(M, V, R, ts, how, keep=lambda k: True):
    full = [k for k in V if keep(k) and all(t in V[k] for t in ts)]
    k = min(full, key=lambda k: miss(V[k], R, ts, how)); l8 = ts[-8:]
    w, w8, m, r = wins(M, V[k], R, ts), wins(M, V[k], R, l8), miss(M, R, ts, how), miss(V[k], R, ts, how)
    return k, w, w8, m, r, grade(len(ts), w, w8, len(l8), m, r)


def build(edit=None):
    C, R, T, L, P = load(); O, V = {}, {}
    if edit: edit(C)
    for t in COUNTED:
        if t not in C or t not in R: continue
        for k, v in (ours(C, R, t) or {}).items(): O.setdefault(k, {})[t] = v
        for k, v in rivals(C, R, T, L, P, t).items(): V.setdefault(k, {})[t] = v
    return C, R, O, V


NT = lambda k: not k.startswith("T ")
if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    C, R, O, V = build(); M = O["MAIN count x ratio of last four"]; ts = [t for t in COUNTED if t in M]
    print("counted quarters:", len(ts), "| rivals:", len(V), "| of them without Alberta's hydropower total:", sum(map(NT, V)))
    for how, nm in (("a", "a) share of the average quarter"), ("b", "b) share of the quarter itself")):
        print("\n== MEASURE", nm)
        k, w, w8, m, r, g = judge(M, V, R, ts, how)
        print("GRADE A, every rival: %s | won %d of %d, last 8: %d | miss %.2f%% against %.2f%% | hardest: %s" % (g, w, len(ts), w8, m, r, k))
        l8 = ts[-8:]; print("  last 8: miss %.2f%% against %.2f%%" % (miss(M, R, l8, how), miss(V[k], R, l8, how)))
        print("  one win flipped:", grade(len(ts), w - 1, w8 - 1, 8, m, r))
        k2, x, x8, m, r2, g2 = judge(M, V, R, ts, how, NT)
        print("  for information, rivals without Alberta's total: %s | won %d, last 8: %d | %.2f%% against %.2f%% | %s" % (g2, x, x8, m, r2, k2))
        ns = [t for t in ts if t not in LINED]; z = judge(M, V, R, ns, how); print("  without the 2 quarters lined up before (%d): %s, won %d, last 8: %d, %.2f%% against %.2f%% (%s)" % (len(ns), z[5], z[1], z[2], z[3], z[4], z[0]))
        full = sorted((x for x in V if all(t in V[x] for t in ts)), key=lambda x: miss(V[x], R, ts, how))
        print("  hardest rivals, all:"); [print("    %6.2f%%  we won %2d  %s" % (miss(V[x], R, ts, how), wins(M, V[x], R, ts), x)) for x in full[:8]]
        print("  hardest rivals without Alberta's total, then the plain ones:"); f2 = [x for x in full if NT(x)]
        [print("    %6.2f%%  we won %2d  %s" % (miss(V[x], R, ts, how), wins(M, V[x], R, ts), x)) for x in f2[:6] + [x for x in f2[6:] if x in ("last quarter", "year ago", "average of last 4", "average of last 8", "same quarter, two years", "L long-term average x year-ago share", "L long-term average x four-quarter share")]]
        print("  GRADE B, shorter forms:")
        for x in O: print("    %6.2f%%  main won %2d of %d  %s" % (miss(O[x], R, ts, how), wins(M, O[x], R, ts), len(ts), x))
        B = {x: O[x] for x in O if not x.startswith("MAIN")}; z = judge(M, B, R, ts, how); print("  grade B: %s against %s, won %d of %d" % (z[5], z[0], z[1], len(ts)))
        z = judge(O["S1 plain count"], V, R, ts, how); print("  plain count against the hardest rival: %s, won %d, last 8: %d, %.2f%% against %.2f%%" % (z[5], z[1], z[2], z[3], z[4]))
    ka, kb = judge(M, V, R, ts, "a")[0], judge(M, V, R, ts, "b")[0]
    with open(DATA / "out_quarters.txt", "w", encoding="utf-8") as f:
        print("miss in % (positive = too high): main, plain count, hardest a, hardest b, last, year ago; printed / counted", file=f)
        for t in ts: print(Q(t), *["%+7.2f" % (100 * (F[t] / R[t] - 1)) for F in (M, O["S1 plain count"], V[ka], V[kb], V["last quarter"], V["year ago"])], " %.4f" % (R[t] / C[t]["n"]), file=f)
    print("\nversions tried: 1 main, 3 side, %d other shorter forms" % (len(O) - 4))
