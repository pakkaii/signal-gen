"""Checks made after the first score. Same formula, same quarters; nothing here changes the verdict upwards."""
import itertools, json, pathlib, random, re, html, sys, statistics as st
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parent)); import score as s
R = s.build(); C = s.counted(R); M = ("main", "second")
print("1. day of the month on which the count is taken as in print")
for d in (12, 15, 19, 20, 21, 22, 25):
    X = s.counted(s.build(d)); print(f"  forecast on the {d}th: {len(X)} quarters,", "; ".join(f"{s.wins(X, 'MAIN', s.hardest(X, m))}/{len(X)} last8 {s.wins(X[-8:], 'MAIN', s.hardest(X, m))} {s.avg(X, 'MAIN', m):.1f}% v {s.avg(X, s.hardest(X, m), m):.1f}% {s.grade(X, 'MAIN', s.hardest(X, m), m)}" for m in M))
print("2. harder guesses nobody had named: every even mix of two, and of three, of the 29 plain and 29 open-day rivals")
A = [k for k in s.names(C, "A") if "|" not in k or k.endswith("|open")]
for n in (2, 3):
    for m in M:
        best = []; g = {}
        for c in itertools.combinations(A, n):
            for r in C: r["f"]["T"] = sum(r["f"][k] for k in c) / n
            gr = s.grade(C, "MAIN", "T", m); g[gr] = g.get(gr, 0) + 1; best.append((s.avg(C, "T", m), s.wins(C, "MAIN", "T"), s.wins(C[-8:], "MAIN", "T"), gr, c))
        best.sort(); print(f"  mixes of {n}, {m}: grades {g}"); [print("    %.1f%% wins %d last8 %d %s %s" % b) for b in best[:4]]
for r in C: r["f"].pop("T")
print("3. leave out two quarters at a time, hardest picked again")
for m in M:
    g = {}
    for i, j in itertools.combinations(range(len(C)), 2):
        X = [r for k, r in enumerate(C) if k not in (i, j)]; k = s.grade(X, "MAIN", s.hardest(X, m), m); g[k] = g.get(k, 0) + 1
    print("  ", m, g)
print("4. only quarters with dated news of the count (2017Q1 on)"); X = [r for r in C if r["q"] >= "2017"]
for m in M: h = s.hardest(X, m); print("  ", m, h); s.line("2017 on", X, h, m); print("   ", s.grade(X, "MAIN", h, m))
print("5. October-December 2024 as half year less first quarter (merger restated)")
fig, U = s.load(); q = json.loads("0") ; import csv
rd = {(r["fy"], r["period"], r["col"]): r for r in csv.DictReader(open(s.H / "data/readings.csv", encoding="utf8"))}
alt = float(rd["2025", "H1", "cum"]["gross"]) - float(rd["2025", "Q1", "cum"]["gross"]); old = s.load
def new():
    f, u = old(); f["2024Q4"] = (alt, float(rd["2025", "H1", "cum"]["sales"]) - float(rd["2025", "Q1", "cum"]["sales"]), f["2024Q4"][2]); return f, u
s.load = new; X = s.counted(s.build())
for m in M: h = s.hardest(X, m); s.line(m, X, h, m); s.line("last 8", X[-8:], h, m); print("   ", s.grade(X, "MAIN", h, m))
s.load = old
print("6. count with random error of 5% and 10% per month (200 tries): share of tries with each verdict")
random.seed(3); csvu = {r["month"]: int(r["units"]) for r in csv.DictReader(open(s.H / "../c_millat/units_monthly.csv", encoding="utf8"))}
order = ["skip", "build with caution", "worth building"]
hs = {m: s.hardest(C, m) for m in M}; fg = {r["q"]: r for r in C}
for e in (.05, .10):
    g = {}
    for t in range(200):
        z = {k: v * (1 + random.gauss(0, e)) for k, v in csvu.items()}; u = {q: sum(z[x] for x in s.months(q)) for q in fig if all(x in z for x in s.months(q))}
        for r in C: L = [s.shift(r["q"], -i) for i in (1, 2, 3, 4)]; r["f"]["N"] = u[r["q"]] * sum(fig[p][0] for p in L) / sum(u[p] for p in L)
        k = min((s.grade(C, "N", hs[m], m) for m in M), key=order.index); g[k] = g.get(k, 0) + 1
    print("  ", e, g)
print("7. how much the pieces move, quarter on quarter, middle move, counted quarters")
ch = lambda f: st.median(abs(f(r["q"]) / f(s.shift(r["q"], -1)) - 1) * 100 for r in C)
print("   tractors %.0f%%, gross profit %.0f%%, gross profit per tractor %.0f%%, gross margin %.1f points" % (ch(lambda q: U[q]), ch(lambda q: fig[q][0]), ch(lambda q: fig[q][0] / U[q]), st.median(abs(fig[r["q"]][0] / fig[r["q"]][1] - fig[s.shift(r["q"], -1)][0] / fig[s.shift(r["q"], -1)][1]) * 100 for r in C)))
print("   average of the last three years' margin and spread:", [round(100 * fig[r["q"]][0] / fig[r["q"]][1], 1) for r in C[-11:]])
print("8. side form B_sales_margin (tractors x last sales per tractor x four-quarter margin)")
for m in M:
    h = s.hardest(C, m); s.line("counted " + m, C, h, m, "B_sales_margin"); s.line("last 8 " + m, C[-8:], h, m, "B_sales_margin")
print("9. within 10%:", sum(s.err(r, "MAIN") < .1 * r["act"] for r in C), "within 20%:", sum(s.err(r, "MAIN") < .2 * r["act"] for r in C), "of", len(C))
print("10. next: October to December 2026, count for October and November only =", csvu["2026-10"] + csvu["2026-11"])
p = ["2025Q4", "2026Q1", "2026Q2", "2026Q3"]; g = sum(fig[k][0] for k in p) / sum(U[k] for k in p); a = fig["2026Q3"][1] / U["2026Q3"] * sum(fig[k][0] for k in p) / sum(fig[k][1] for k in p)
print("   gross profit per tractor, last four quarters: Rs %.0f thousand; side form Rs %.0f thousand" % (g, a))
for dec in (1500, 2500, 3500): n = csvu["2026-10"] + csvu["2026-11"] + dec; print(f"   if December is {dec}: {n * g / 1e6:.2f} bn, side form {n * a / 1e6:.2f} bn")
print("   year ago %.2f bn, last quarter %.2f bn; December 2025 count %d" % (fig["2025Q4"][0] / 1e6, fig["2026Q3"][0] / 1e6, csvu["2025-12"]))
