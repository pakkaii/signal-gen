"""Independent review, 26 December 2026. Written from frozen_choices.json; imports nothing from score.py.
Everything after part 1 was thought of AFTER the score: it can show weakness, never improve the verdict."""
import csv, itertools, random, statistics as st, sys, zipfile, io, datetime as dt
from pathlib import Path
sys.stdout.reconfigure(encoding="utf-8")
D = Path(__file__).resolve().parent
def table(n):
    with open(D / n, encoding="utf-8") as f: return list(csv.DictReader(f))
T = {r["half"]: float(r["turnover_meur"]) for r in table("revenue.csv")}
rel = {r["half"]: r["release_date"] for r in table("revenue.csv")}
Q = {r["quarter"]: float(r["turnover_meur"]) for r in table("quarters.csv")}
sale = table("sales.csv"); share = table("shares.csv")
H = sorted(set(r["half"] for r in sale))
def back(h, k):
    n = int(h[:4]) * 2 + int(h[5]) - 1 - k
    return f"{n // 2}H{n % 2 + 1}"
def tot(h, col): return sum(float(r[col]) for r in sale if r["half"] == h)
V = {h: tot(h, "value_meur") for h in H}; N = {h: tot(h, "sold_k") for h in H}
OFF = {h: (None if any(r["offered_k"] == "" for r in sale if r["half"] == h) else tot(h, "offered_k")) for h in H}
day = {h: max(r["closing_notice"] for r in sale if r["half"] == h) for h in H}; day["2014H1"] = "2014-03-26"
def bp(h):
    ok = [r for r in share if r["in_print"] <= day[h]]
    r = max(ok, key=lambda r: r["in_print"]); return float(r["buyers"]), float(r["producers"])
def main(h, T=T, V=V, N=N, Vb=None, Nb=None, s=None):
    y = back(h, 2); b, p = s or bp(h)
    return T[y] * (b * V[h] / (Vb or V)[y] + p * N[h] / (Nb or N)[y] + 1 - b - p)
def avg2(h, T=T): return st.mean([T[x] for x in (back(h, 2), back(h, 4)) if x in T])
ALL = [h for h in H if "2014H1" <= h <= "2026H1"]
C = [h for h in ALL if not 2020 <= int(h[:4]) <= 2023]
def miss(f, hs, T=T): return st.mean(abs(f[h] / T[h] - 1) * 100 for h in hs)
def wins(f, g, hs, T=T): return sum(abs(f[h] - T[h]) < abs(g[h] - T[h]) for h in hs)
def word(f, g, hs):
    w, n, l = wins(f, g, hs), len(hs), wins(f, g, hs[-8:]); a, b = miss(f, hs), miss(g, hs)
    v = "too few" if n < 12 else "worth building" if w >= .7 * n and l >= 5 and a < b else "caution" if a <= .9 * b and w >= n / 2 else "skip"
    return f"{v:8s} wins {w}/{n}, last 8 {l}, miss {a:.1f} against {b:.1f}"

print("1. REBUILD OF GRADE A FROM THE FROZEN RULES")
z = zipfile.ZipFile(D / "data/eurofxref-hist.zip")
usd = {r["Date"]: 1 / float(r["USD"]) for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]))) if r["USD"] != "N/A"}
def dollar(h):
    y = int(h[:4]); s = f"{y-1}-11-01" if h[5] == "1" else f"{y}-05-01"; e = day[h]
    m = lambda a, b: st.mean(v for d, v in usd.items() if a <= d <= b)
    old = lambda d: f"{int(d[:4]) - 1}{d[4:]}"
    return m(s, e) / m(old(s), old(e))
R = {k: {} for k in ["A%d" % i for i in range(1, 14)]}; M = {}
for h in ALL:
    y, l = T[back(h, 2)], T[back(h, 1)]; b, p = bp(h); yr = int(h[:4]); M[h] = main(h)
    R["A1"][h] = y; R["A2"][h] = l; R["A3"][h] = y * l / T[back(h, 3)] if back(h, 3) in T else y
    R["A4"][h] = (y + l) / 2; R["A5"][h] = avg2(h); R["A6"][h] = R["A7"][h] = y
    if yr in (2014, 2015):
        a, c = ("Q1", "Q2") if h[5] == "1" else ("Q3", "Q4")
        R["A6"][h] = Q[f"{yr}{a}"] + Q[f"{yr-1}{c}"]; R["A7"][h] = y * Q[f"{yr}{a}"] / Q[f"{yr-1}{a}"]
    ref = {"2020H2": 2019, "2021H2": 2019, "2022H2": 2021, "2023H2": 2022, "2024H2": 2023, "2025H2": 2024}.get(h)
    R["A8"][h] = T[f"{ref}H1"] + T[f"{ref}H2"] - l if ref else y
    cnt = lambda x: sum(r["half"] == x for r in sale)
    R["A9"][h] = y * cnt(h) / cnt(back(h, 2))
    g = OFF[h] / OFF[back(h, 2)] if OFF[h] and OFF[back(h, 2)] else None
    R["A10"][h] = y * g if g else y; R["A11"][h] = y * ((b + p) * g + 1 - b - p) if g else y
    d = dollar(h); R["A12"][h] = y * d; R["A13"][h] = y * (b * d + 1 - b)
for k in R: print(f"   {k:4s} miss {miss(R[k], C):5.1f}   formula closer {wins(M, R[k], C):2d}/17, last 8 {wins(M, R[k], C[-8:])}, all {wins(M, R[k], ALL)}/25")
hard = min(R, key=lambda k: miss(R[k], C)); A5 = R["A5"]
print(f"   hardest {hard}: {word(M, R[hard], C)};  9/17 = {9/17:.1%} (at least half), 8/17 = {8/17:.1%} (not)")
lead = [(dt.date.fromisoformat(rel[h]) - dt.date.fromisoformat(day[h])).days for h in C]
print(f"   lead {min(lead)} to {max(lead)} days, mean {st.mean(lead):.0f}")

print("\n2. MAY TO OCTOBER 2024, TO THE LAST DIGIT (both forecasts are above the reported 26.8, so the lower one wins)")
ex = {"2023H2": 26.762, "2022H2": 29.510}              # thousand-euro table, bulletin of 26 January 2024, page 14
b, p = bp("2024H2"); a5r, a5x = (26.8 + 29.5) / 2, sum(ex.values()) / 2
def f24(t, v, n, vy, ny): return t * (b * v / vy + p * n / ny + 1 - b - p)
for name, t, v, n, vy, ny, a in [
    ("study's inputs, turnover to 0.1", 26.8, 233, 7380, 202, 8190, a5r),
    ("same, turnover in thousands of euros", 26.762, 233, 7380, 202, 8190, a5x),
    ("+ year-ago auctions as printed in January 2024 (201.917; 8,081)", 26.762, 233, 7380, 201.917, 8081, a5x),
    ("+ year-ago auctions and stock sales as printed (202.9; 8.1 million)", 26.762, 233, 7380, 202.9, 8100, a5x),
    ("year-ago value as in the notices, pelts as printed (202; 8,081)", 26.762, 233, 7380, 202, 8081, a5x),
    ("hindsight: this half's own table too (232.086; 7,389)", 26.762, 232.086, 7389, 201.917, 8081, a5x)]:
    f = f24(t, v, n, vy, ny); print(f"   {name:70s} formula {f:.4f}, average {a:.4f}: {'win' if f < a else 'LOSS'} by {abs(f - a):.4f}")
random.seed(26); u = random.uniform; k = 0
for _ in range(100000):   # every printed number moved inside its own rounding; pelts: offered to 0.05 million mink, percentages to half a point; shares to half a point
    bb, pp = b + u(-.005, .005), p + u(-.005, .005)
    n = u(3750, 3850) * u(.955, .965) + 316 * u(.495, .505) + u(3450, 3550) * u(.945, .955) + 277 * u(.895, .905)
    ny = u(4950, 5050) * u(.755, .765) + 500 * u(.595, .605) + u(4150, 4250) * u(.895, .905) + 365 * u(.845, .855)
    f = 26.762 * (bb * (u(127.5, 128.5) + u(104.5, 105.5)) / (u(110.5, 111.5) + u(90.5, 91.5)) + pp * n / ny + 1 - bb - pp); k += f < a5x
print(f"   every input moved at random inside its rounding: the formula wins in {k / 1000:.0f}% of 100,000 draws")

print("\n3. BETTER PELT AND VALUE FIGURES: totals printed in the half's own report (value MEUR, pelts thousand)")
PV = {"2013H1": 511.5, "2013H2": 377.7, "2014H1": 272.3, "2014H2": 233.1, "2015H1": 360.4, "2015H2": 277.0, "2016H1": 137.3, "2016H2": 197.4, "2017H1": 224.5,
      "2017H2": 212.7, "2018H1": 158.5, "2018H2": 155.9, "2019H1": 126.6, "2019H2": 170.2, "2020H1": 45.3, "2020H2": 111.6, "2021H1": 144.0, "2021H2": 247.8,
      "2022H1": 43.7, "2022H2": 228.9, "2023H1": 149.4, "2023H2": 202.9, "2024H1": 110.3, "2024H2": 232.4, "2025H1": 100.6, "2025H2": 223.7, "2026H1": 227.1}
PN = {"2013H1": 5240, "2013H2": 3889, "2014H1": 4459, "2014H2": 5338, "2015H1": 5359, "2015H2": 5779, "2016H1": 4520, "2016H2": 5951, "2017H1": 4600,
      "2017H2": 5578, "2018H1": 3977, "2018H2": 5364, "2019H1": 3257, "2019H2": 5573, "2020H1": 1600, "2020H2": 6400, "2021H1": 3800, "2021H2": 6200,
      "2022H1": 1200, "2022H2": 8100, "2023H1": 4800, "2023H2": 8100, "2024H1": 3100, "2024H2": 7400, "2025H1": 2700, "2025H2": 7300, "2026H1": 3500}
print("   study's count against the printed total: value off by %.1f%% on average, pelts by %.1f%%" % tuple(st.mean(abs(a[h] / q[h] - 1) * 100 for h in PV) for a, q in ((V, PV), (N, PN))))
print("   pelts off by more than 5%:", ", ".join(f"{h} {N[h]:.0f} v {PN[h]}" for h in PV if abs(N[h] / PN[h] - 1) > .05))
P1 = {h: main(h, Vb=PV, Nb=PN) for h in ALL}; P2 = {h: main(h, V=PV, N=PN) for h in ALL}
P3 = {h: main(h, Nb=PN) for h in ALL}
print("   year-ago half from its report (in print), this half from notices:", word(P1, A5, C))
print("   the same for pelts only:                                        ", word(P3, A5, C))
print("   hindsight, both halves from the reports:                        ", word(P2, A5, C))
print("   half     reported  formula  with printed base  with hindsight  two-year average   closer (three versions)")
for h in C: print(f"   {h} {T[h]:8.2f} {M[h]:9.2f} {P1[h]:12.2f} {P2[h]:15.2f} {A5[h]:15.2f}          " + " ".join("us " if abs(x[h] - T[h]) < abs(A5[h] - T[h]) else "avg" for x in (M, P1, P2)))
print("   other thin decisions (gap between the two misses under 0.25 million):", ", ".join(f"{h} {abs(A5[h]-T[h])-abs(M[h]-T[h]):+.2f}" for h in C if abs(abs(A5[h]-T[h])-abs(M[h]-T[h])) < .25))

print("\n4. WHICH HALF-YEARS COUNT")
for n, hs in [("frozen: half ends outside 2020 to 2023", C),
              ("by report date outside 2020 to 2023", [h for h in ALL if not "2020" <= rel[h][:4] <= "2023"]),
              ("whole half outside 2020 to 2023 (drops November 2023 to April 2024)", [h for h in C if h != "2024H1"]),
              ("without the two halves whose year-ago base is on the old calendar", C[2:]), ("all 25", ALL)]:
    k = min(R, key=lambda k: miss(R[k], hs)); print(f"   {n:70s} {k}: {word(M, R[k], hs)}")
for n, s in [("2020 to 2023 only", [h for h in ALL if h not in C])]: print(f"   {n:70s} A5: wins {wins(M, A5, s)}/8, miss {miss(M, s):.1f} against {miss(A5, s):.1f}")

print("\n5. HARDER RIVALS WITHOUT THE SIGNAL (after the fact)")
X = {}
X["two-year average, with the quarter already reported (2014, 2015)"] = {h: A5[h] for h in ALL}
for yr in (2014, 2015):
    for hf, a, c in (("H1", "Q1", "Q2"), ("H2", "Q3", "Q4")):
        X["two-year average, with the quarter already reported (2014, 2015)"][f"{yr}{hf}"] = Q[f"{yr}{a}"] + st.mean(Q[k] for k in (f"{yr-1}{c}", f"{yr-2}{c}") if k in Q)
# second year for the 2014 half-years, which the frozen rival lacks. Old-calendar quarters, all in print by October 2013 (saved interim reports):
# March-May 2012 = 44.313 - 19.736; June-August 2012 = 60.076 - 44.313; September-November 2012 = 8.124; December 2011-February 2012 = 19.736 - 9.863
O = {"dec": 19.736 - 9.863, "mar": 44.313 - 19.736, "jun": 60.076 - 44.313, "sep": 8.124}
a = {h: A5[h] for h in ALL}; a["2014H1"] = (T["2013H1"] + O["dec"] + O["mar"]) / 2; a["2014H2"] = (T["2013H2"] + O["jun"] + O["sep"]) / 2
X["two-year average, 2014 also given its second year"] = a
key = "two-year average, with the quarter already reported (2014, 2015)"
a = dict(X[key]); a["2014H1"] = Q["2014Q1"] + (Q["2013Q2"] + O["mar"]) / 2; a["2014H2"] = Q["2014Q3"] + (Q["2013Q4"] + O["sep"]) / 2
FULL = "both free steps: quarter already reported AND the second year in 2014"; X[FULL] = a
a = dict(a); a["2015H1"], a["2015H2"] = A5["2015H1"], A5["2015H2"]; X["the same, but only quarters in print on the day (none in 2015)"] = a
for k in (3, 4, 5): X[f"average of same half, {k} years"] = {h: st.mean([T[back(h, 2*i)] for i in range(1, k+1) if back(h, 2*i) in T]) for h in ALL}
X["middle of two-year average, year ago, offered pelts"] = {h: st.median([A5[h], R["A1"][h], R["A11"][h]]) for h in ALL}
X["two-year average x dollar step"] = {h: A5[h] * R["A13"][h] / R["A1"][h] for h in ALL}
X["two-year average x offered pelts step"] = {h: A5[h] * R["A11"][h] / R["A1"][h] for h in ALL}
X["two-year average, then outlook reading (A8) where it exists"] = {h: R["A8"][h] if h in ("2024H2", "2025H2") else A5[h] for h in ALL}
plan = {"2024": 10.5 / 15.515, "2025": 9.95 / 11.37}   # pelts the bulletin of January said would be offered / pelts offered the year before
X["two-year average, then January's supply plan (2024, 2025)"] = {h: T[back(h, 2)] * plan[h[:4]] if h[:4] in plan else A5[h] for h in ALL}
words = {"2014H1": -1, "2014H2": -1, "2015H1": 1, "2015H2": 1, "2016H1": -1, "2016H2": -1, "2017H2": 1, "2018H2": -1, "2024H2": -1, "2025H2": -1}
for x in (.1, .2, .3): X[f"outlook word 'clearly better/worse' (mostly about profit) as {x:.0%}"] = {h: T[back(h, 2)] * (1 + x * words[h]) if h in words else A5[h] for h in ALL}
for n, r in sorted(X.items(), key=lambda t: miss(t[1], C)): print(f"   {n:75s} {word(M, r, C)}")
f = X[FULL]
print("   the four half-years this changes (reported; formula; frozen average; both free steps):")
for h in ("2014H1", "2014H2", "2015H1", "2015H2"): print(f"     {h} {T[h]:.2f}; {M[h]:.2f}; {A5[h]:.2f}; {f[h]:.2f}   {'formula' if abs(M[h]-T[h]) < abs(f[h]-T[h]) else 'RIVAL'} closer")
print("   same rival, year-ago pelts and value as printed in the reports:", word(P1, f, C)); print("   same rival, hindsight figures for both halves:                ", word(P2, f, C))
print("   same rival, all 25:", wins(M, f, ALL), "of 25, miss", f"{miss(f, ALL):.1f}")
print("   closer of all 13 frozen rivals half by half (hindsight, nobody could pick it): formula wins", sum(all(abs(M[h]-T[h]) < abs(R[k][h]-T[h]) for k in R) for h in C), "of 17")
print("   formula closer / middle miss:", "; ".join(f"{k} {wins(M, R[k], C)}, {st.median(abs(R[k][h]/T[h]-1)*100 for h in C):.1f}%" for k in ("A5", "A1", "A6", "A10", "A11")), f"; formula {st.median(abs(M[h]/T[h]-1)*100 for h in C):.1f}%")
w = [h for h in C if abs(M[h]-T[h]) < abs(A5[h]-T[h])]; o = [h for h in C if h not in w]
print(f"   in our 9 wins: {miss(M, w):.1f} against {miss(A5, w):.1f}; in our 8 losses: {miss(M, o):.1f} against {miss(A5, o):.1f}")
print("   largest misses of the average:", ", ".join(f"{h} {abs(A5[h]/T[h]-1):.0%}" for h in sorted(C, key=lambda h: -abs(A5[h]/T[h]-1))[:5]))
q = [h for h in C if h not in ("2014H1", "2016H1")]; print("   without the two largest (after the fact):", word(M, A5, q))

print("\n6. FRAGILITY")
for h in C:
    c = [x for x in C if x != h]; k = min(R, key=lambda k: miss(R[k], c)); v = word(M, R[k], c)
    if not v.startswith("caution"): print("   leaving out", h, "changes the word:", v)
print("   leave one out: words are", sorted({word(M, R[min(R, key=lambda k: miss(R[k], c))], c).split()[0] for c in ([x for x in C if x != h] for h in C)}))
print("   leave out one of our nine wins AND count the 2024 tie as a loss: 7/16 = 44% -> skip;  2024 tie alone as a loss: 8/17 -> skip")
for db in (-.05, .05): print(f"   buyers' share {db:+.2f} (rest takes the difference):", word({h: main(h, s=(bp(h)[0] + db, bp(h)[1])) for h in ALL}, A5, C))
for dp in (-.05, .05): print(f"   producers' share {dp:+.2f}:", word({h: main(h, s=(bp(h)[0], bp(h)[1] + dp)) for h in ALL}, A5, C))
print("   against the rival with both free steps, leave one out:", sorted((h, word(M, f, [x for x in C if x != h]).split()[0]) for h in C if not word(M, f, [x for x in C if x != h]).startswith("skip")))
from collections import Counter
cn = Counter()
for _ in range(5000):     # rounding only: turnover printed to 0.1 moves by 0.05, values by 0.5, pelts by the measured average error of this study's counts
    t = {h: v + (u(-.05, .05) if h >= "2017H2" and h != "2018H1" else 0) for h, v in T.items()}
    v = {h: V[h] + u(-.5, .5) + u(-.5, .5) for h in H}; n = {h: N[h] * (1 + random.gauss(0, .03)) for h in H}
    cn[sum(abs(main(h, t, v, n) - t[h]) < abs(avg2(h, t) - t[h]) for h in C)] += 1
print("   rounding of value and turnover, pelts +-3%: wins of 17:", dict(sorted((k, f"{x/50:.0f}%") for k, x in cn.items())), f"-> at least 9 in {sum(x for k, x in cn.items() if k >= 9)/50:.0f}%")

print("\n7. LIVE FORECAST, MAY TO OCTOBER 2026")
h = "2026H2"; y = back(h, 2); b, p = bp(h); gv = V[h] / V[y]
print(f"   value {V[h]:.0f}/{V[y]:.0f}, pelts {N[h]:.0f}/{N[y]:.0f}, shares {b}/{p}: formula {main(h):.2f}; year-ago half as printed in its report {main(h, Vb=PV, Nb=PN):.2f}")
print(f"   simplest versions: value with buyers' share only (B3) {T[y]*(b*gv+1-b):.1f}; half the growth in value, no shares (B7) {T[y]*(1+gv)/2:.1f}; two-year average {avg2(h):.1f}")
r = T["2026H1"] / M["2026H1"]; print(f"   scaled by the last half's overshoot: {main(h)*r:.1f}")
