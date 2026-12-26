"""Independent review of c_eucatex, written from frozen_choices.json and frozen_amendment.json, not from score.py.
Reads the raw customs files again. Prints totals only: no quarter's figure, miss or ratio."""
import csv, json, math, pathlib, statistics as st, collections
H = pathlib.Path(__file__).resolve().parent; S = H.parent
FX = {r["data"][6:] + "-" + r["data"][3:5]: float(r["valor"]) for r in json.load(open(S / "f_brazil_exporters/data/bcb_usd_monthly_3698.json"))}
REV = {r["quarter"]: float(r["export_kbrl"]) for r in csv.DictReader(open(H / "data/revenue.csv"))}
usd, kg, seen = collections.defaultdict(float), collections.defaultdict(float), collections.Counter()
def load(p, heads):
    for r in json.load(open(p, encoding="utf-8"))["data"]["list"]:
        if r["headingCode"] in heads:
            k = (r["headingCode"], r["noMunMinsgUf"], f"{r['year']}-{int(r['monthNumber']):02d}")
            seen[k] += 1; usd[k] += float(r["metricFOB"]); kg[k] += float(r["metricKG"])
for y in range(2015, 2027): load(S / f"idea_scout/data/round8_P/7202_4411_{y}.json", {"4411"})
load(H / "data/review_wood.json", {"4410", "4412", "4418"})
SA, BO = "Salto - SP", "Botucatu - SP"
def ix(q): return int(q[:4]) * 4 + int(q[5]) - 1
def nm(i): return f"{i // 4}Q{i % 4 + 1}"
def mon(i, lag=0): return [f"{(i * 3 + j - lag) // 12}-{(i * 3 + j - lag) % 12 + 1:02d}" for j in range(3)]
E = {ix(q): v for q, v in REV.items()}
def fx(i): return sum(FX[m] for m in mon(i)) / 3
def cus(i, lag=0, start="2018-10", heads=("4411",), d=usd, rate=1, n=1):
    return sum(d[h, t, m] * (FX[m] if rate else 1) for j in range(n) for m in mon(i - j, lag) for h in heads for t in (SA, BO) if t == SA or m >= start)
Q = [i for i in sorted(E) if ix("2018Q1") <= i <= ix("2026Q3") and not 2020 <= i // 4 <= 2023 and i - 1 in E and i - 4 in E]
def avd(i, n): v = [E[i - j] / fx(i - j) for j in range(1, n + 1) if i - j in E]; return sum(v) / len(v) * fx(i)
def main(i, **k): return E[i - 4] * cus(i, **k) / cus(i - 4, **k)
def miss(f, i): return abs(f(i) / E[i] - 1) * 100
def avg(f, q): return sum(miss(f, i) for i in q) / len(q)
def won(f, g, q): return sum(miss(f, i) < miss(g, i) for i in q)
def word(f, g, q):
    a, b, w, l = avg(f, q), avg(g, q), won(f, g, q), won(f, g, q[-8:])
    if len(q) < 12: return "too few"
    return "worth building" if w >= .7 * len(q) and l >= 5 and a < b else "build with caution" if a <= .9 * b and w >= .5 * len(q) else "skip"
riv = lambda i: avd(i, 3)
def line(t, f, q=Q, g=riv): print(f"{t:62s} n={len(q):2d} miss {avg(f, q):5.1f} rival {avg(g, q):5.1f} closer {won(f, g, q):2d} last 8 {won(f, g, q[-8:])} {word(f, g, q)}")
print("1. REBUILD"); line("main formula, plant swap October 2018", main)
print("   last eight: ours %.1f rival %.1f" % (avg(main, Q[-8:]), avg(riv, Q[-8:])))
line("plant swap September 2018 (as first frozen)", lambda i: main(i, start="2018-09"))
line("half main, half last quarter x dollar", lambda i: (main(i) + E[i - 1] * fx(i) / fx(i - 1)) / 2)
for t, f in (("average of last 4 x dollar", lambda i: avd(i, 4)), ("average of last 6 x dollar", lambda i: avd(i, 6)), ("last quarter x dollar", lambda i: avd(i, 1)), ("year ago x dollar", lambda i: E[i - 4] * fx(i) / fx(i - 4)), ("year ago", lambda i: E[i - 4])): print(f"   rival {t:40s} {avg(f, Q):5.1f}  last 8 {avg(f, Q[-8:]):5.1f}")
print("   removing one quarter changes the word:", sum(word(main, riv, [j for j in Q if j != i]) != word(main, riv, Q) for i in Q), "times")
print("\n2. CUSTOMS ROWS")
print("   rows repeated for one town, heading and month:", sum(v > 1 for v in seen.values()), "| months without a Salto or Botucatu row:", sum((("4411", t, m) not in seen) for t in (SA, BO) for i in range(ix("2017Q1"), ix("2026Q3") + 1) for m in mon(i)))
mine = {r["month"]: r for r in csv.DictReader(open(H / "customs.csv"))}
print("   customs.csv differs from the raw files in", sum(abs(float(mine[m][c]) - d["4411", t, m]) > .5 for m in mine for c, t, d in (("salto_usd", SA, usd), ("botucatu_usd", BO, usd), ("salto_kg", SA, kg), ("botucatu_kg", BO, kg))), "cells")
near = lambda x: f"about {round(x * 20) * 5}%"      # to the nearest five points, so that no reported figure can be worked back
for a, b in ((2017, 2019), (2022, 2023), (2024, 2025), (2026, 2026)):
    ii = [i for i in E if a <= i // 4 <= b and i != ix('2018Q4')]; t = sum(E[i] / fx(i) for i in ii) * 1000
    d = lambda heads, start: sum(cus(i, heads=heads, rate=0, start=start) for i in ii) / t
    print(f"   {a} to {b}: towns' fibreboard dollars / reported export revenue in dollars {near(d(('4411',), '2018-10'))}; with 4410, 4412 and 4418 too {near(d(('4411', '4410', '4412', '4418'), '2018-10'))}")
sh = lambda i, **k: cus(i, **k) / E[i]
base = st.median(sh(i) for i in E if i // 4 in (2017, 2018, 2019))
print("   quarters of 2017 to 2019 whose share is over twice the median:", sum(sh(i) > 2 * base for i in E if i // 4 < 2020), "(October to December 2018, when Botucatu still held the seller's exports)")
late = [t for (h, t, m) in usd if h == "4411"]; N = collections.Counter()
for (h, t, m), v in usd.items():
    if h == "4411" and "2025-10" <= m <= "2026-09": N[t] += v
    if h == "4411" and "2024-10" <= m <= "2025-09": N[t] -= v
print("   towns whose fibreboard dollars grew most, October 2025 to September 2026 against the year before ($m):", [(t, round(v / 1e6, 1)) for t, v in N.most_common(5)])
print("   Salto and Botucatu over the same time ($m):", round(N[SA] / 1e6, 1), round(N[BO] / 1e6, 1))
print("\n3. CUTS")
bad = (ix("2018Q4"), ix("2019Q4"))
C = [i for i in Q if i not in bad]
print(f"   without October to December 2018 and 2019 (mixed-up plant): n={len(C)} closer {won(main, riv, C)} last 8 {won(main, riv, C[-8:])} {word(main, riv, C)}")
D = [i for i in Q if i // 4 < 2020 and i not in bad]
print("   2018 and 2019 without those two: closer", won(main, riv, D), "of", len(D))
print("\n4. OTHER FORMS, AFTER THE FACT (cannot change the verdict)")
F = {"with 4410, 4412 and 4418 added": lambda i: main(i, heads=("4411", "4410", "4412", "4418")), "window one month earlier": lambda i: main(i, lag=1), "window three months earlier": lambda i: main(i, lag=3),
     "six months of customs growth": lambda i: main(i, n=2), "twelve months of customs growth": lambda i: main(i, n=4),
     "rival x (six months' customs growth) to the power 0.25": lambda i: riv(i) * (cus(i, n=2, rate=0) / cus(i - 4, n=2, rate=0)) ** .25,
     "rival x (customs / average of 4 quarters) to the power 0.1": lambda i: riv(i) * (cus(i, rate=0) / (cus(i, n=4, rate=0) / 4)) ** .1,
     "rival x (customs / average of 4 quarters) to the power 0.25": lambda i: riv(i) * (cus(i, rate=0) / (cus(i, n=4, rate=0) / 4)) ** .25,
     "rival x (last quarter's customs / average of 4) to the power 0.25": lambda i: riv(i) * (cus(i - 1, rate=0) / (cus(i - 1, n=4, rate=0) / 4)) ** .25,
     "three quarters in, last three out: customs x average share": lambda i: cus(i) * sum(E[i - j] for j in (1, 2, 3) if i - j in E) / sum(cus(i - j) for j in (1, 2, 3) if i - j in E),
     "half of that, half rival": lambda i: .5 * riv(i) + .5 * cus(i) * sum(E[i - j] for j in (1, 2, 3) if i - j in E) / sum(cus(i - j) for j in (1, 2, 3) if i - j in E)}
for t, f in F.items(): line(t, f); 
def corr(a, b): return st.correlation(a, b)
print("   correlation, change on last quarter without the dollar, revenue against customs, windows 0, 1, 2, 3 months earlier:", [round(corr([math.log(E[i] / fx(i) / (E[i - 1] / fx(i - 1))) for i in Q if i not in bad and i - 1 not in bad], [math.log(cus(i, lag=l, rate=0) / cus(i - 1, lag=l, rate=0)) for i in Q if i not in bad and i - 1 not in bad]), 2) for l in (0, 1, 2, 3)])
print("   correlation, yearly growth in reais, customs against revenue:", round(corr([math.log(E[i] / E[i - 4]) for i in Q], [math.log(cus(i) / cus(i - 4)) for i in Q]), 2), "| without the two mixed-up quarters:", round(corr([math.log(E[i] / E[i - 4]) for i in C], [math.log(cus(i) / cus(i - 4)) for i in C]), 2))
