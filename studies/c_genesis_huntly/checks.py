"""Later checks named in frozen_choices.json, written before the first score. Uses score.py unchanged."""
import random, sys
import numpy as np
import score as s
sys.stdout.reconfigure(encoding="utf-8")
C, R, O, V, S, k19 = s.build(); M = O["MAIN count x last quarter's ratio"]
ts = [t for t in s.COUNTED if t in R and t in M]


def line(name, tt, M=M, V=V):
    if len(tt) < 2: return
    a, b = s.judge(M, V, R, tt, "a"), s.judge(M, V, R, tt, "b"); l8 = "last 8: %d" % a[2]
    print("%-46s n %2d | a) won %2d, %s, %.2f%% against %.2f%% -> %s | b) won %2d, %.2f%% against %.2f%% -> %s" % (name, len(tt), a[1], l8, a[3], a[4], a[5], b[1], b[3], b[4], b[5]))


line("all counted", ts)
o = sorted(ts, key=lambda t: R[t])
line("without the smallest quarter", [t for t in ts if t != o[0]]); line("without the largest quarter", [t for t in ts if t != o[-1]])
line("without both", [t for t in ts if t not in (o[0], o[-1])]); line("without the three smallest", [t for t in ts if t not in o[:3]])
line("2024 on alone", [t for t in ts if t >= s.I("2024Q1")]); line("2019 alone", [t for t in ts if t < s.I("2020Q1")])
line("last 8 alone", ts[-8:]); line("without quarters seen", [t for t in ts if t not in s.SEEN])
line("quarters read from a year-ago column", [s.I(x) for x in ("2019Q3", "2019Q4", "2024Q3", "2024Q4", "2025Q1")])
line("own report at hand", [t for t in ts if t not in [s.I(x) for x in ("2019Q3", "2019Q4", "2024Q3", "2024Q4", "2025Q1")]])
print("\neach quarter left out:")
for t in ts: line("  without " + s.Q(t), [x for x in ts if x != t])
print("\nhalf-years (both quarters added):")
ka = s.hardest(V, R, ts, "a"); hv = [(a, a + 1) for a in ts if a % 2 == 0 and a + 1 in ts]
for a, b in hv:
    r = R[a] + R[b]; print("  %s+%s: ours %+.1f%%, hardest rival %+.1f%%" % (s.Q(a), s.Q(b), 100 * ((M[a] + M[b]) / r - 1), 100 * ((V[ka][a] + V[ka][b]) / r - 1)))
print("\nrandom error in every Huntly count, 2000 draws (verdict by measure a, share of draws):")
random.seed(5); base = {t: C[t]["hly"] for t in C}
kb = s.hardest(V, R, ts, "a")
for pct in (1, 2, 5):
    n = {}; w = []
    for _ in range(2000):
        e = {t: 1 + random.gauss(0, pct / 100) for t in range(ts[0] - 4, ts[-1] + 1)}
        MM = {t: M[t] * e[t] / (e[t - 1] if t - 1 in R else 1) for t in ts}
        l8 = ts[-8:]; ww = s.wins(MM, V[kb], R, ts); w.append(ww)
        g = s.grade(len(ts), ww, s.wins(MM, V[kb], R, l8), 8, s.miss(MM, R, ts), s.miss(V[kb], R, ts)); n[g] = n.get(g, 0) + 1
    print("  %d%%: average wins %.1f, %s" % (pct, sum(w) / len(w), {k: round(v / 2000, 2) for k, v in n.items()}))
print("\nwhat the named units add, by the class of the rival (measure a):")
full = [x for x in V if all(t in V[x] for t in ts)]
for nm, f in (("memory only", lambda x: x[:2] not in ("N ", "P ", "L ")), ("price", lambda x: x[:2] == "P " or x in ("L line on price", "L line on log price")),
              ("lakes and weather", lambda x: x.startswith("L ") and any(k in x for k in ("hydro", "storage", "inflows"))),
              ("national output by fuel", lambda x: x[:2] == "N " or any(k in x for k in ("thermal", "coal")))):
    g = [x for x in full if f(x)]
    if g:
        x = min(g, key=lambda x: s.miss(V[x], R, ts)); print("  %-24s best %.2f%%, we won %d of %d (%s); its grade alone: %s" % (nm, s.miss(V[x], R, ts), s.wins(M, V[x], R, ts), len(ts), x, s.judge(M, {x: V[x]}, R, ts, "a")[5]))
print("\ndirection against last quarter:", sum((M[t] > R[t - 1]) == (R[t] > R[t - 1]) for t in ts if t - 1 in R), "of", sum(t - 1 in R for t in ts))
