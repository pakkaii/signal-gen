"""checks.py: checks after the first score. Nothing here changes the frozen formula or the verdict rule."""
import random, statistics as st
from score import *
rows = rd(D / "figures.csv"); b = Book(rows); fc = {t: forecasts(t, b) for t in sorted(b.OWN)}
fc = {t: o for t, o in fc.items() if o and "MAIN" in o and (b.REL[t] - o["day"]).days >= 5}
A = list(fc); C = [t for t in A if not 2020 <= t.year <= 2023]; act = b.G
def show(name, k, Q=C): print(f"  {name:58s} miss {miss(Q,k,act,fc):5.2f}%  ours {miss(Q,'MAIN',act,fc):5.2f}%  ours closer in {won(Q,'MAIN',k,act,fc)}/{len(Q)}  last 8: {miss(Q[-8:],k,act,fc):.2f}%, {won(Q[-8:],'MAIN',k,act,fc)}/8")
print("1. where the miss comes from, in % of group revenue (counted)")
us = [abs(fc[t]["U_MAIN"] - b.US[t]) / act[t] * 100 for t in C]; re = [abs((fc[t]["MAIN"] - fc[t]["U_MAIN"]) - (act[t] - b.US[t])) / act[t] * 100 for t in C]
print(f"  United States part {st.mean(us):.2f}, rest of the group {st.mean(re):.2f}")
print("2. ratio of the printed segment to T-Mobile in euros"); r = {t: b.US[t] / TE[t] for t in b.G if t in TE and b.US.get(t)}
for y in range(2018, 2027): print("  ", y, " ".join(f"{r[t]:.3f}" for t in sorted(r) if t.year == y))
print("3. rivals thought of after the score (named late, so they cannot decide)")
for t in fc:
    p1, p4 = sh(t, -1), sh(t, -4); o = fc[t]; rest1, rest4 = b.G[p1] - b.US[p1], b.G[p4] - b.US[p4]
    o["X1"] = o["U_MAIN"] + rest1; o["X2"] = (o["X1"] + o["S1"]) / 2; o["X3"] = TE[t] + rest4
    g = .0275 if o["day"] >= dt.date(2024, 10, 10) else .015; o["X4"] = o["U_MAIN"] + rest4 * (1 + g)
    o["X5"] = o["U5"] + rest4 * (1 + g); o["X6"] = (o["R6"] + o["R5"]) / 2; o["X7"] = o["R9"] if False else (o["R6"] + o["R7"]) / 2
    o["X8"] = TE[t] + rest4 * rest1 / (b.Gc[p1] - b.USc[p1])
for k, n in (("S1", "S1 as a rival: year ago + T-Mobile's change"), ("X1", "T-Mobile's part + rest of last quarter"), ("X2", "T-Mobile's part + half and half rest"), ("X3", "T-Mobile in euros, no ratio, + rest a year ago"), ("X8", "our formula with no ratio"), ("X4", "T-Mobile's part + rest at the company's own growth range"), ("X5", "no T-Mobile report: R6 with the company's range for the rest"), ("X6", "no T-Mobile report: half R5, half R6"), ("X7", "no T-Mobile report: half R6, half R7")): show(n, k)
print("4. a steady error or a random error added to our forecast: does the numeric bar (against T1) still hold?")
def bar(f):
    o = {t: {"MAIN": f[t], "T1": fc[t]["T1"]} for t in C}; return verdict(C, "T1", act, o, "MAIN"), won(C, "MAIN", "T1", act, o)
for s in (-1, -.5, -.25, 0, .25, .5, 1): print(f"  {s:+.2f}%:", *bar({t: fc[t]["MAIN"] * (1 + s / 100) for t in C}))
random.seed(7)
for s in (.25, .5, 1):
    v = [bar({t: fc[t]["MAIN"] * (1 + random.gauss(0, s / 100)) for t in C})[0] for _ in range(4000)]; print(f"  random {s}%:", {k: round(v.count(k) / 4000, 2) for k in sorted(set(v))})
print("5. every counted quarter: day, days of lead, ours, T1, R6 (miss in %, minus = too low)")
for t in C: print(" ", t, fc[t]["day"], (b.REL[t] - fc[t]["day"]).days, *(f"{(fc[t][k]/act[t]-1)*100:+.2f}" for k in ("MAIN", "T1", "R6")))
print("   narrow wins and losses against T1 (points):", sorted(round(e(t, "T1", act, fc) - e(t, "MAIN", act, fc), 2) for t in C))
print("6. worst quarters of all, with 2020 to 2023:", [(str(t), round((fc[t]["MAIN"] / act[t] - 1) * 100, 1)) for t in sorted(A, key=lambda t: -e(t, "MAIN", act, fc))[:4]])
print("7. year-ago base restated where in print (none of the counted quarters is touched): restated quarters are July 2021 to June 2022")
for t in C: assert b.Gc[t] == b.G[sh(t, -4)] and b.USc[t] == b.US[sh(t, -4)]
print("8. big moves (the third of counted quarters that moved most from the last quarter)")
B = sorted(C, key=lambda t: -abs(act[t] / fc[t]["R1"] - 1))[:5]; show("T1, biggest moves" , "T1", B) if len(B) >= 8 else print("  ours", round(miss(B, "MAIN", act, fc), 2), "T1", round(miss(B, "T1", act, fc), 2), "R6", round(miss(B, "R6", act, fc), 2), "won against T1", won(B, "MAIN", "T1", act, fc), "of", len(B))
d = [t for t in C if (act[t] - fc[t]["R6"]) and True]; print("   right side of R6 (what a reader without T-Mobile's report expects):", sum((fc[t]["MAIN"] > fc[t]["R6"]) == (act[t] > fc[t]["R6"]) for t in d), "of", len(d))
