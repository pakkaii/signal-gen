"""checks.py: looked at AFTER the first score. Tries to break the result; prints totals only, no single quarter's figure."""
import datetime as dt, random, statistics as st
import score as s
d = dt.date
fc = {t: s.forecasts(t) for t in s.E if t in s.OWN}; act = {t: s.E[t][0] for t in s.E}
A = [t for t in sorted(fc) if fc[t]]
C = [t for t in A if t >= d(2015, 3, 31) and not 2020 <= t.year <= 2023]
def smooth(t, kind):
    """company forecast bridges with a middle-of-last-four bridge, as our formula has"""
    go, gp = s.guide(t)
    if go is None: return None
    L = [s.shift(t, -i) for i in range(1, 5)]; L = [q for q in L if q in s.ORD and q in s.OP and q in s.E]
    if kind == "G4": return go - st.median(s.ORD[q][0] - s.E[q][0] for q in L)
    if kind == "G5": return go - st.median(s.OP[q][0] for q in L)
    if gp is None: return None
    return go - gp - st.median(s.ORD[q][0] - s.OP[q][0] - s.E[q][0] for q in L)
for t in A:
    for k in ("G4", "G5", "G6"): fc[t][k] = smooth(t, k)
def show(name, T, ks):
    for k in ks:
        G = [t for t in T if fc[t].get(k) is not None]
        if G:
            a, b = s.miss(G, "MAIN", act, fc), s.miss(G, k, act, fc)
            print(f"{name:46s} {k:3s} n={len(G):2d} main {a:6.0f} rival {b:6.0f} ({100*(1-a/b):+4.0f}% smaller) won {s.won(G,'MAIN',k,act,fc)}/{len(G)}, last 8 {s.won(G[-8:],'MAIN',k,act,fc)}/8")
print("--- company forecast with a smoothed bridge (G4 whole gap, G5 operating profit, G6 other items)"); show("counted", C, ["G1", "G4", "G5", "G6"])
half = {d(2015, 6, 30), d(2015, 9, 30), d(2016, 6, 30), d(2016, 9, 30)}
print("--- without the four quarters whose half-year company forecast was not found"); show("counted, those four out", [t for t in C if t not in half], ["G1", "G4", "R9", "R7"])
rest = {d(2016, 6, 30), d(2016, 9, 30), d(2016, 12, 31), d(2017, 3, 31)}
print("--- without the year of the 2016 accounting change"); show("counted, that year out", [t for t in C if t not in rest], ["G1", "R9"])
big = {d(2024, 12, 31), d(2025, 3, 31), d(2025, 6, 30), d(2025, 9, 30)}
print("--- without the Middle East loss of 2024-25 and the quarter after each"); show("counted, those four out", [t for t in C if t not in big], ["G1", "G4", "R9", "R7", "R11"])
print("--- typical (middle) miss")
G = [t for t in C if fc[t]["G1"] is not None]
for k in ("MAIN", "G1", "R9", "R1"): print(f"  {k:5s} {st.median(abs(fc[t][k]-act[t]) for t in G):6.0f}   middle quarter's figure {st.median(act[t] for t in G):6.0f}")
random.seed(1); D = [abs(fc[t]["G1"] - act[t]) - abs(fc[t]["MAIN"] - act[t]) for t in G]; n = 20000
print(f"  redrawing the {len(G)} quarters at random: our average miss is smaller than G1's in {100*sum(sum(random.choice(D) for _ in D) > 0 for _ in range(n))/n:.0f}% of draws")
print("  share of our total miss from the three worst quarters:", round(100 * sum(sorted((abs(fc[t]['MAIN']-act[t]) for t in G))[-3:]) / sum(abs(fc[t]['MAIN']-act[t]) for t in G)), "%")
print("--- signal in print:", sum(s.FILED[t] < d.fromisoformat(s.F[t]["release_date"]) for t in C), "of", len(C), "counted; smallest gap Nucor filing to Yamato release",
      min((d.fromisoformat(s.F[t]["release_date"]) - s.FILED[t]).days for t in C), "days; assumed release dates among counted:", sum(s.F[t]["date_proof"] == "assumed" for t in C))
print("--- does Nucor's change point the right way for Yamato's change, quarter on quarter?")
U = [t for t in C if s.shift(t, -1) in s.E]; x = lambda t: s.N[t] * s.FX[t]
print("  same direction in", sum((x(t) > x(s.shift(t, -1))) == (act[t] > act[s.shift(t, -1)]) for t in U), "of", len(U))
