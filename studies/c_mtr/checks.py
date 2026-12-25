"""After the first score. Nothing here can improve the verdict; the rival 'knows the new line' can only lower it (it is asked for by DEEP_TEST_PROTOCOL.md and was left out of the frozen file)."""
import random, statistics as st, score as S
R, C, b = S.R, S.counted, S.back
def pct(h, v): return abs(v / R[h]["total"] - 1) * 100
def rep(name, f, H=C): 
    m = [pct(h, f(h)) for h in H]; o = [S.miss(h, "MAIN") for h in H]
    print(f"{name:74s} miss {sum(m)/len(m):.2f}%  MAIN {sum(o)/len(o):.2f}% ({1 - sum(o)/sum(m):+.0%} smaller), MAIN closer in {sum(x < y for x, y in zip(o, m))} of {len(H)}; last 8: {st.mean(m[-8:]):.2f}% v {st.mean(o[-8:]):.2f}%, {sum(x < y for x, y in zip(o[-8:], m[-8:]))} of 8")
NOH = [s for s in S.SV if s != "hsr"]
def knows(h, fare):
    """last half x change in total passengers (x fare change); in January to June 2019 the High Speed Rail part is last half's revenue per day it ran (100 days) x 181 days"""
    if h != "2019H1": return S.F[h]["last_x_total_passengers_x_fare" if fare else "last_x_total_passengers"]
    L = b(h, 1); rest = R[L]["total"] - R[L]["hsr"]; n = S.N[h]
    g = sum(S.pass_(h, s, n) for s in NOH) / sum(S.pass_(L, s) for s in NOH); w = sum(R[L][s] * S.step(h, L, s) for s in NOH) + rest - sum(R[L][s] for s in NOH)
    return (rest * g if not fare else w * g) + R[L]["hsr"] / 100 * 181
print("RIVALS"); rep("frozen hardest: last half x total passengers", lambda h: S.F[h]["last_x_total_passengers"]); rep("frozen: last half x total passengers x fare", lambda h: S.F[h]["last_x_total_passengers_x_fare"])
rep("added: last half x total passengers, knows the new line", lambda h: knows(h, False)); rep("added: last half x total passengers x fare, knows the new line", lambda h: knows(h, True))
print("  January to June 2019, miss: MAIN", round(S.miss("2019H1", "MAIN"), 1), " rivals that know the new line", round(pct("2019H1", knows("2019H1", False)), 1), round(pct("2019H1", knows("2019H1", True)), 1))
N19 = [h for h in C if h != "2019H1"]; print("without January to June 2019"); rep("  last half x total passengers", lambda h: S.F[h]["last_x_total_passengers"], N19); rep("  last half x total passengers x fare", lambda h: S.F[h]["last_x_total_passengers_x_fare"], N19)
E24 = [h for h in C if h > "2024"]; print("2024 on (five halves)"); rep("  last half x total passengers x fare", lambda h: S.F[h]["last_x_total_passengers_x_fare"], E24)
print("\nSIDE VERSIONS against the added rivals (cannot decide)")
for v in ("S1", "S2", "S3"):
    for fare in (False, True):
        a = [S.miss(h, v) for h in C]; m = [pct(h, knows(h, fare)) for h in C]; print(f"  {v} {st.mean(a):.2f}% v {st.mean(m):.2f}% ({1 - sum(a)/sum(m):+.0%}), closer in {sum(x < y for x, y in zip(a, m))} of {len(C)}, last 8 {sum(x < y for x, y in zip(a[-8:], m[-8:]))}", "with fare" if fare else "")
print("\nPATTERN of MAIN's misses (forecast too high +): January to June", [round((S.F[h]['MAIN'] / R[h]['total'] - 1) * 100, 1) for h in C if h[5] == "1"], " July to December", [round((S.F[h]['MAIN'] / R[h]['total'] - 1) * 100, 1) for h in C if h[5] == "2"])
flat = lambda h: S.F[h]["MAIN"] - (S.pass_(h, "hsr", S.N[h]) * R[b(h, 1)]["hsr"] / S.pass_(b(h, 1), "hsr") if R[b(h, 1)]["hsr"] else 0) + (R[b(h, 1)]["hsr"] or 0)
print("High Speed Rail held at last half's level, 2019H2 and 2024 on: miss", round(st.mean(pct(h, flat(h)) for h in C if h >= "2019H2"), 2), "against MAIN", round(st.mean(S.miss(h, "MAIN") for h in C if h >= "2019H2"), 2))
print("\nBY SERVICE, average miss of MAIN's part over the counted halves (% of the service's revenue)")
for s in S.SV:
    H = [h for h in C if R[h][s] and R[b(h, 1)][s] and S.pass_(b(h, 1), s) and h not in ("2013H1",)]; m = [abs(S.pass_(h, s, S.N[h]) * R[b(h, 1)][s] / S.pass_(b(h, 1), s) * S.step(h, b(h, 1), s) / R[h][s] - 1) * 100 for h in H]; print(f"  {s:14s} {st.mean(m):.1f}%  ({len(H)} halves)")
random.seed(1); hard = [pct(h, knows(h, False)) for h in C]
for sd in (.005, .01):
    w = [sum(pct(h, S.F[h]["MAIN"] * (1 + random.gauss(0, sd))) < x for h, x in zip(C, hard)) for _ in range(4000)]; print(f"{sd:.1%} random error in the forecast: at least half won in {st.mean(x >= len(C) / 2 for x in w):.0%} of trials, 70% won in {st.mean(x >= .7 * len(C) for x in w):.0%}")
print("halves where a dated copy proves the months used:", sum(1 for r in S.rd("timing.csv") if r["half"] in C and "no copy" not in r["basis"]), "of", len(C)); 
pr = [r["half"] for r in S.rd("timing.csv") if r["half"] in C and "no copy" not in r["basis"]]; rep("only those halves", lambda h: S.F[h]["last_x_total_passengers"], pr)
print("lead, days:", {h: (S.rel[h] - S.fdate(h)).days for h in C}, "middle", st.median((S.rel[h] - S.fdate(h)).days for h in C))
