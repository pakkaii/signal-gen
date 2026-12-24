"""After the first score: how much hangs on single quarters. Changes nothing in the verdict. Imports the frozen scorer."""
import csv, random, statistics as st
from datetime import date
import score as K
S, OZ = K.S, K.OZ
sc = [p for p in K.Q if p >= "2018Q1"]; out = [p for p in sc if K.OUT(p)]
F = {p: K.dollars(p) for p in sc}
H, L, G = "R7_last_produced_x_price", "R4_last_oz_x_price", "R8_guidance_quarter_x_price"
m = lambda p, k: abs(F[p][k] / S[p] - 1)
def line(ps, k): return f"{sum(m(p,'MAIN')<m(p,k) for p in ps):2d} of {len(ps)}, miss {100*st.mean(m(p,'MAIN') for p in ps):.2f}% / {100*st.mean(m(p,k) for p in ps):.2f}%"
print("COUNTED QUARTERS (19)"); [print(f"  against {k}: {line(out, k)}; last 8: {line(sc[-8:], k)}") for k in (H, L)]
print("  MEDIAN miss MAIN / hardest / last oz:", *[f"{100*st.median(m(p,k) for p in out):.2f}%" for k in ("MAIN", H, L)])
print("DROP ONE QUARTER, against the hardest")
for p in out: print("  without", p, line([x for x in out if x != p], H))
no18 = [p for p in out if p != "2018Q1"]
print("without 2018Q1, against last oz x price:", line(no18, L), "| without 2018:", line([p for p in out if p >= "2019"], L))
print("GUIDANCE, 2024 on:", line([p for p in out if p >= "2024"], G), "| 2023 on:", line([p for p in sc if p >= "2023"], G))
for p in [x for x in sc if x >= "2023"]: print("  ", p, f"MAIN {100*(F[p]['MAIN']/S[p]-1):+.1f}%  guidance/4 {100*(F[p][G]/S[p]-1):+.1f}%")
random.seed(1)
for e in (.02, .05):
    w = []; a = []
    for _ in range(2000):
        x = [abs(F[p]["MAIN"] * (1 + random.gauss(0, e)) / S[p] - 1) for p in out]
        w.append(sum(i < m(p, H) for i, p in zip(x, out))); a.append(st.mean(x))
    print(f"random error {e:.0%} on our forecast: wins {st.mean(w):.1f} of 19, miss {100*st.mean(a):.2f}%")
prev = lambda p: K.back(p, 1)
for n, k in (("MAIN", "MAIN"), ("hardest", H), ("last oz x price", L)):
    print("direction from the quarter before,", n, *[f"{t}: {sum((F[p][k]>S[prev(p)])==(S[p]>S[prev(p)]) for p in ps)} of {len(ps)};" for t, ps in (("counted", out), ("last 8", sc[-8:]), ("all", sc))])
for t, f in (("ounces sold moved 10% or more from the quarter before", lambda p: abs(OZ[p]/OZ[prev(p)]-1) >= .1), ("moved less", lambda p: abs(OZ[p]/OZ[prev(p)]-1) < .1)):
    for n, ps in (("counted", out), ("all", sc)):
        q = [p for p in ps if f(p)]; print(f"{t}, {n}: against the hardest {line(q, H)}")
g = lambda ps: st.stdev([S[p] / K.E3[p] for p in ps])
r = [S[p] / K.E3[p] for p in sc]
print("reported sales / export dollars: mean %.3f, spread %.3f, lowest %.2f, highest %.2f" % (st.mean(r), st.stdev(r), min(r), max(r)))
for y in range(2017, 2027):
    q = [p for p in K.Q if p[:4] == str(y) and p in S]; print("  ", y, f"{sum(S[p] for p in q)/sum(K.E3[p] for p in q):.3f}")
print("average signed miss MAIN: counted %+.1f%%, last 8 %+.1f%%, all %+.1f%%" % tuple(100*st.mean(F[p]["MAIN"]/S[p]-1 for p in q) for q in (out, sc[-8:], sc)))
print("bias by quarter of the year:", {i: f"{100*st.mean(F[p]['MAIN']/S[p]-1 for p in sc if p[-1]==str(i)):+.1f}%" for i in range(1, 5)})
rel = {x["period"]: x["release_date"] for x in csv.DictReader(open("revenue.csv", encoding="utf-8")) if x["measure"] == "metal_sales"}
lead = {}
for p in sc:
    y, q = int(p[:4]), int(p[-1]); d = date(y + 1, 1, 8) if q == 4 else date(y, 3 * q + 1, 8); lead[p] = (date.fromisoformat(rel[p]) - d).days
for t, f in (("all", lambda p: 1), ("Q1-Q3", lambda p: p[-1] != "4"), ("Q4", lambda p: p[-1] == "4"), ("last 8", lambda p: p in sc[-8:])):
    v = [lead[p] for p in sc if f(p)]; print(f"lead in days from the 8th, {t}: median {st.median(v)}, shortest {min(v)}, longest {max(v)}")
print("price alone: metal sales / (ounces sold x average price), spread:", *[f"{x:.3f}" for x in (lambda v: (min(v), st.mean(v), max(v)))([S[p]/(OZ[p]*K.price(p)/1e6) for p in sc])])
print("October + November 2026 exports, US$ million:", round(sum(K.usd(k) for k in ("2026M10", "2026M11")), 1), "| four-quarter ratio for 2026Q4:", round(sum(S[p] for p in sc[-4:]) / sum(K.E3[p] for p in sc[-4:]), 4), "| two-month ratio:", round(sum(S[p] for p in sc[-4:]) / sum(K.E2[p] for p in sc[-4:]), 4), "| Oct, Nov price", K.EX["2026M10"]["gold_price_usd_oz"], K.EX["2026M11"]["gold_price_usd_oz"])
print("ounces produced 2026 so far:", sum(K.PR[f"2026Q{i}"] for i in (1, 2, 3)), "last produced", K.PR["2026Q3"])
