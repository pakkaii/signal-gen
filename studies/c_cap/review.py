"""Independent review of c_cap. Own code, score.py not imported.  python -X utf8 review.py > out_review.txt
Reads the papers' text, the raw customs files, the World Bank file and the company's own spreadsheet. Prints scores, never a table value."""
import csv, datetime as dt, math, re, statistics as st, sys, warnings
from pathlib import Path
import openpyxl
sys.dont_write_bytecode = True; warnings.filterwarnings("ignore")
D = Path(__file__).resolve().parent / "data"
Q = [(y, k) for y in range(2013, 2027) for k in (1, 2, 3, 4)]
nm = lambda q: f"{q[0]}Q{q[1]}"
def back(q, n): i = q[0] * 4 + q[1] - 1 - n; return (i // 4, i % 4 + 1)
mon = lambda q: [(q[0], 3 * q[1] - 2 + i) for i in range(3)]
def shiftm(m, n): i = m[0] * 12 + m[1] - 1 + n; return (i // 12, i % 12 + 1)
mean = st.mean

print("1. REVENUE, read again from the papers by my own reader")
def es(s): return float(s.replace(".", "").replace(",", ".")) if "," in s else float(s.replace(".", "")) / 1000
ytd, old, made = {}, {}, {}
for q in Q:
    f = D / f"txt/{nm(q)}.txt"
    if not f.exists(): continue
    t = re.sub(r"\s+", " ", f.read_text(encoding="utf8"))
    if q[0] < 2020:
        a = re.search(r"(?:filial CMP(?: \(CAP Minería\))?)[^$]{0,30}MUS\$ ([\d.]+\d)", t) or re.search(r"CAP Minería \(CMP\),[^$]{0,110}? MUS\$ ([\d.]+\d)", t)
        ytd[q] = es(a[1])
    else:
        s = t[t.index("Resumen de resultados por segmento"):]
        s = s[s.index("Ingresos de Explotación"):]
        s = re.sub(r"\b(?:\d{1,2}M ?\d\d\d?\d?|\dQ\d\d)\b", " ", s[len("Ingresos de Explotación"):])
        a = re.findall(r"(?<![\d.,])(\d{1,3}(?:\.\d{3})+|\d{1,3}(?:\.\d{3})*,\d)(?![\d.,])", s)[:2]
        ytd[q] = es(a[0]); old[back(q, 4)] = es(a[1])
    b = (D / f"pdf/{nm(q)}.pdf").read_bytes(); m = re.findall(rb"CreationDate ?\(D:(\d{8})", b)[-1].decode(); made[q] = dt.date(int(m[:4]), int(m[4:6]), int(m[6:]))
tab = {(int(r["quarter"][:4]), int(r["quarter"][-1])): r for r in csv.DictReader(open(D / "revenue.csv"))}
first = [q for q in tab if tab[q]["kind"] == "first"]
print("  first prints in the tester's table:", len(first), "| my reader agrees on", sum(abs(ytd[q] - float(tab[q]["ytd"])) < .0006 for q in first), "| file dates agree", sum(str(made[q]) == tab[q]["made"] for q in first))
print("  differences:", [nm(q) for q in first if abs(ytd[q] - float(tab[q]["ytd"])) >= .0006])
print("  year-ago column of 2021 to 2026 papers agrees with the table:", sum(abs(v - float(tab[q]["ytd"])) < .06 for q, v in old.items()), "of", len(old))
for q in tab:
    if q not in ytd: ytd[q] = old.get(q, float(tab[q]["ytd"]))          # only 2013 is taken from the tester's table
R = {q: ytd[q] - (ytd[back(q, 1)] if q[1] > 1 else 0) for q in ytd}

print("\n2. CUSTOMS, added up again from the raw files, every code that begins with 2601")
ES = "enero febrero marzo abril mayo junio julio agosto septiembre octubre noviembre diciembre".split()
def sheet(p): return list(openpyxl.load_workbook(p, read_only=True, data_only=True).worksheets[0].iter_rows(values_only=True))
def ore(p):
    rows = sheet(p); head = next(r for r in rows if any("Arancelario" in str(c) and "digo" in str(c) and "POR" not in str(c) for c in r) and any("Enero" in str(c) for c in r))
    cols = {}
    for j, c in enumerate(head):
        w = str(c).lower().replace(" ", "").split("-")
        if w[0] in ES and len(w) == 2: cols[(int(w[1]), ES.index(w[0]) + 1)] = j
    out, codes = {m: 0.0 for m in cols}, set()
    for r in rows:
        c = next((str(x).strip() for x in r[:3] if x is not None), "")
        if c.startswith("2601") and len(c) == 8:
            codes.add(c)
            for m, j in cols.items(): out[m] += float(r[j] or 0)
    return out, codes
M, codes = {}, {}
for y in range(2014, 2027): v, codes[y] = ore(D / f"customs/{y}.xlsx"); M.update(v)
their = {(int(r["month"][:4]), int(r["month"][5:])): float(r["usd"]) for r in csv.DictReader(open(D / "customs.csv"))}
print("  months:", len(M), "| equal to the tester's:", sum(abs(M[m] - their[m]) < 1 for m in M), "| codes met:", sorted(set().union(*codes.values())))
C = {q: sum(M[m] for m in mon(q)) / 1e6 for q in Q if all(m in M for m in mon(q))}

rows = list(openpyxl.load_workbook(D / "raw/CMO-Historical-Data-Monthly.xlsx", read_only=True, data_only=True)["Monthly Prices"].iter_rows(values_only=True))
j = next(i for r in rows[:8] for i, c in enumerate(r) if c and str(c).startswith("Iron ore"))
P = {(int(r[0][:4]), int(r[0][5:])): r[j] for r in rows if isinstance(r[0], str) and re.fullmatch(r"\d{4}M\d\d", r[0]) and isinstance(r[j], (int, float))}
av = {q: mean(P[m] for m in mon(q)) for q in Q if all(m in P for m in mon(q))}
step = {q: 1 + .5 * (P[mon(q)[2]] - P[mon(back(q, 1))[2]]) / av[q] for q in av}
T = {(int(r["quarter"][:4]), int(r["quarter"][-1])): float(r["kt"]) for r in csv.DictReader(open(D / "tonnes.csv"))}
bad = []
for q in T:                                                               # tonnes against the year-to-date amounts in the papers of the time
    f = D / f"txt/{nm(q)}.txt"
    if not f.exists(): continue
    t = f.read_text(encoding="utf8"); s = sum(T[(q[0], k)] for k in range(1, q[1] + 1))
    near = [float(x.replace(".", "").replace(",", ".")) for x in re.findall(r"(?<![\d.,])\d{1,2}\.\d{3}(?:,\d)?(?![\d.,])", t)]
    if not any(abs(x - s) <= 1.5 for x in near): bad.append(nm(q))
print("  tonnes shipped, year to date, found in the paper of the time for all but:", bad)
x = {k: re.sub(r"\s+", " ", (D / f"txt/{k}.txt").read_text(encoding="utf8")) for k in ("2024Q1", "2024Q2", "2024Q3", "2024Q4")}
print("  tonnes of 2023, which the papers of 2023 give only rounded, against the year-ago column of the papers of 2024:", [any(f"{sum(T[(2023, k)] for k in range(1, n + 1)) / 1000 + z / 1000:.3f}" in x[f"2024Q{n}"] for z in (-1, 0, 1)) for n in (1, 2, 3, 4)])
plans = [(int(r["year"]), float(r["kt"]), dt.date.fromisoformat(r["printed"])) for r in csv.DictReader(open(D / "plan.csv"))]

ok = [q for q in Q if (2015, 1) <= q <= (2026, 3) and not 2020 <= q[0] <= 2023]
end = lambda q: (dt.date(q[0] + (q[1] == 4), q[1] * 3 % 12 + 1, 1) - dt.timedelta(1))
L4 = lambda q: [back(q, i) for i in (1, 2, 3, 4)]
def ours(q, c=C, s=step, r=R): return c[q] * s[q] * sum(r[x] for x in L4(q)) / sum(c[x] * s[x] for x in L4(q))
W = {q: av[q] * step[q] for q in av}
def avgk(q, k, p): b = [back(q, i) for i in range(1, k + 1)]; return p[q] * sum(R[x] for x in b) / sum(p[x] for x in b)
def pertonne(q, p): return sum(R[x] for x in L4(q)) / sum(T[x] * p[x] for x in L4(q)) * p[q]
used = {}
def plan_kt(q, day=None, fallback=False, years=1, whole=False):
    day = day or made[q] - dt.timedelta(5)
    c = [(d, k) for y, k, d in plans if y == q[0] and d <= day]
    if c: tot = max(c)[1]; used[q] = max(c)
    elif fallback: tot = sum(T[(q[0] - 1, k)] for k in (1, 2, 3, 4))
    else: return None
    if whole: return tot / 4
    done = sum(T[(q[0], k)] for k in range(1, q[1])); sh = []
    for y in range(q[0] - 1, q[0] - 1 - years, -1):
        if all((y, k) in T for k in (1, 2, 3, 4)): sh.append(T[(y, q[1])] / sum(T[(y, k)] for k in range(q[1], 5)))
    return (tot - done) * mean(sh)
def hard(q, p=W, **k): v = plan_kt(q, **k); return v * pertonne(q, p) if v else avgk(q, 4, p)

def word(w, a, b):
    n = len(w)
    if n < 12: return "too few"
    if sum(w) / n >= .7 and sum(w[-8:]) >= 5 and mean(a) < mean(b): return "worth building"
    return "build with caution" if sum(w) / n >= .5 and mean(a) <= .9 * mean(b) else "skip"
def score(t, f, g, ks=ok, r=None, quiet=False):
    r = r or R; a = [abs(f(q) / r[q] - 1) for q in ks]; b = [abs(g(q) / r[q] - 1) for q in ks]; w = [x < y for x, y in zip(a, b)]
    if not quiet: print(f"  {t}: won {sum(w)} of {len(w)} ({sum(w)/len(w):.0%}), miss {mean(a):.2%} against {mean(b):.2%}, last 8 won {sum(w[-8:])} -> {word(w, a, b)}")
    return w, a, b

print("\n3. MAIN SCORE, rebuilt")
w, a, b = score("main formula against the frozen hardest rival", ours, hard)
ft = (D.parent / "out_first.txt").read_text(encoding="utf8")
line = re.findall(r"  (\d{4})Q(\d) +([\d.]+)% +([\d.]+)%  (won|lost)", ft)
print("  quarters that agree with out_first.txt (both misses to 0.1 point, and won or lost):", sum(abs(x * 100 - float(l[2])) < .06 and abs(y * 100 - float(l[3])) < .06 and (l[4] == "won") == z for l, x, y, z in zip(line, a, b, w)), "of", len(line))
print("  with one win more:", word([True] * (sum(w) + 1) + [False] * (30 - sum(w)), a, b), "| two more:", sum(w) + 2, "of 31, share", f"{(sum(w)+2)/31:.0%}, would read caution", "| one fewer: skip")

print("\n4. DATES of the hardest rival")
print("  days from quarter end to results file:", min((made[q] - end(q)).days for q in ok), "to", max((made[q] - end(q)).days for q in ok), "| lead over an assumed customs day of 14 days after the quarter:", min((made[q] - end(q)).days - 14 for q in ok), "to", max((made[q] - end(q)).days - 14 for q in ok))
early = lambda q: hard(q, day=end(q) + dt.timedelta(14))
diff = [nm(q) for q in ok if abs(early(q) / hard(q) - 1) > 1e-9]
used.clear(); [hard(q) for q in ok]
print("  quarters with a plan in print:", len(used), "| youngest plan, days before the quarter's results:", min((made[q] - v[0]).days for q, v in used.items()), "| quarters where asking on the customs day would give another plan:", diff)
print("  previous quarter's results in print on the customs day:", sum(made[back(q, 1)] <= end(q) + dt.timedelta(14) for q in ok if back(q, 1) in made), "of", sum(back(q, 1) in made for q in ok), "(the others: bases from a year-ago column)")
print("  2026 plan ranges, printed again in the paper of 2026Q3:", all(x in re.sub(r"\s+", " ", (D / "txt/2026Q3.txt").read_text(encoding="utf8")) for x in ("14,6 a 15,1 millones", "15,1 a 15,6 millones")))
print("  plan of 2015 to 2017, printed in the paper of 2014Q4:", all(x in re.sub(r"\s+", " ", (D / "txt/2014Q4.txt").read_text(encoding="utf8")) for x in ("15 millones de toneladas en 2015", "17 millones de toneladas en 2016", "18 millones de toneladas en 2017")))
print("  If the plan were not allowed or its dates were wrong:")
score("no plan at all, average of last 4 + price and settlement", ours, lambda q: avgk(q, 4, W))
score("no plan, average of last 3 + price and settlement", ours, lambda q: avgk(q, 3, W))
score("no plan, average of last 3 + price", ours, lambda q: avgk(q, 3, av))
score("the plans read from slides (2024 to 2026) taken out", ours, lambda q: hard(q) if q[0] < 2020 else avgk(q, 4, W))

print("  If the plans of 2024 to 2026 had been typed wrong by a fixed amount (thousand tonnes):")
keep = plans[:]
for z in (-1000, -500, 500, 1000): plans[:] = [(y, k + z * (y > 2020), d) for y, k, d in keep]; score(f"{z:+d}", ours, hard)
plans[:] = keep
g = {}
for n, p in (("no price step", {q: 1.0 for q in av}), ("price", av), ("price and settlement", W)):
    for k in (1, 3, 4, 6): g[f"average of last {k}, {n}"] = (lambda q, k=k, p=p: avgk(q, k, p))
    g[f"year ago, {n}"] = lambda q, p=p: R[back(q, 4)] * p[q] / p[back(q, 4)]
    g[f"plan (last year's split, last 4), {n}"] = lambda q, p=p: hard(q, p)
    g[f"plan (last year's split, last quarter), {n}"] = lambda q, p=p: (plan_kt(q) * R[back(q, 1)] / T[back(q, 1)] / p[back(q, 1)] * p[q]) if plan_kt(q) else avgk(q, 4, p)
gg = {n: score(n, ours, f, quiet=True) for n, f in g.items()}
print("  Our wins against the frozen rivals one at a time (21 of the 39 lines rebuilt), nearest first:")
for n in sorted(gg, key=lambda n: mean(gg[n][2]))[:8]: print(f"    {mean(gg[n][2]):.1%} {n}: won {sum(gg[n][0])} -> {word(*gg[n])}")
print("    words over all 21:", {k: sum(word(*v) == k for v in gg.values()) for k in ("worth building", "build with caution", "skip")})

print("\n5. MISSING RIVALS (list committed before this was run)")
def season(q):
    k = [R[(y, q[1])] / av[(y, q[1])] / mean(R[x] / av[x] for x in L4((y, q[1]))) for y in range(q[0] - 1, q[0] - 4, -1) if all(x in R for x in L4((y, q[1])))]
    return avgk(q, 4, av) * (mean(k) if k else 1)
lag = {q: mean(P[shiftm(m, -1)] for m in mon(q)) for q in av}
last = lambda q: avgk(q, 1, av); yago = lambda q: R[back(q, 4)] * av[q] / av[back(q, 4)]
acc = [(2018, 4), (2019, 1), (2019, 2), (2019, 3), (2019, 4)]
new = {
 "1 quarter of the plan": lambda q: (plan_kt(q, whole=True) or 0) * pertonne(q, av) or avgk(q, 4, av),
 "2 plan, three-year pattern": lambda q: hard(q, av, years=3),
 "3 year-ago tonnes": lambda q: T[back(q, 4)] * pertonne(q, av),
 "4 last four x season": season,
 "5 mean of hardest and last four": lambda q: (hard(q) + avgk(q, 4, av)) / 2,
 "6 mean of hardest and last quarter": lambda q: (hard(q) + last(q)) / 2,
 "7 middle of hardest, last quarter, year ago": lambda q: st.median((hard(q), last(q), yago(q))),
 "8 plan, else last year's total": lambda q: hard(q, fallback=True),
 "9 plan, price one month earlier": lambda q: hard(q, lag),
 "10 last four, price one month earlier": lambda q: avgk(q, 4, lag)}
res = {n: score(n, ours, f) for n, f in new.items()}
print("  shown, not counted:"); score("hardest, but last quarter + price in the accident quarters", ours, lambda q: last(q) if q in acc else hard(q))
n0 = min(res, key=lambda n: mean(res[n][2])); print("  hardest of the added ones:", n0, f"{mean(res[n0][2]):.2%}")
hn = new[n0]
print("\n   Second grade, forms that use customs")
alone = lambda q: C[q]
score("main against the plain customs sum", ours, alone)
score("main against mean of plain sum and main", ours, lambda q: (C[q] + ours(q)) / 2)
score("main against half customs forecast, half plan forecast", ours, lambda q: (ours(q) + hard(q)) / 2)
score("plain customs sum against the hardest rival (cannot change the verdict)", alone, hard)
score("plain customs sum against the hardest of all, added ones included", alone, hn if mean(res[n0][2]) < mean(b) else hard)

print("\n6. ROBUSTNESS, frozen hardest rival / hardest added rival")
for t, ks in (("2015 to 2019", [q for q in ok if q[0] < 2020]), ("2024 to 2026", [q for q in ok if q[0] > 2023]), ("without the accident quarters 2018Q4 to 2019Q4", [q for q in ok if q not in acc]), ("2015Q1 to 2018Q3", [q for q in ok if q < (2018, 4)]),
              ("without the three partly seen quarters", [q for q in ok if q[0] < 2026]), ("without the big revaluation quarter 2024Q1", [q for q in ok if q != (2024, 1)])):
    score(t, ours, hard, ks); score("    same, added rival", ours, hn, ks)
dw = [word(*(lambda z: (z[0], z[1], z[2]))(score("", ours, hard, [q for q in ok if q != x], quiet=True))) for x in ok]; print("  one quarter left out:", {x: dw.count(x) for x in set(dw)})
dw = [word(*score("", ours, hn, [q for q in ok if q != x], quiet=True)) for x in ok]; print("  the same against the hardest added rival:", {x: dw.count(x) for x in set(dw)})
rr = [q for q in ok if q[0] > 2023]; z = {n: score(n, ours, f, rr, quiet=True) for n, f in {**g, **new}.items()}
print(f"  2024 to 2026 against all {len(z)} simple forecasts rebuilt here: ours wins at least half (6 of 11) against {sum(sum(v[0]) >= 6 for v in z.values())}, has the smaller average miss against {sum(mean(v[1]) < mean(v[2]) for v in z.values())}; those that miss by less than ours:", [n for n, v in z.items() if mean(v[2]) < mean(v[1])])
d = [y - x for x, y in zip(a, b)]; print(f"  mean gain {mean(d):.1%} with a standard error of {st.stdev(d)/31**.5:.1%}; without the accident quarters {mean([x for q, x in zip(ok, d) if q not in acc]):.1%}")

print("\n7. WHY IT FAILS SINCE 2024 (all of this after the score; no line changes the verdict)")
ns = {}; exec((D / "typed/review_pieces.py").read_text(encoding="utf8"), ns)
par = lambda s: (int(s[:4]), int(s[-1]))
def quarterly(d):
    d = {par(k): v for k, v in d.items()}; o = {}
    for q in d: o[q] = d[q] - (d.get(back(q, 1), 0) if q[1] > 1 else 0)
    return o
RV = quarterly(ns["REVAL"]); RV[(2023, 3)] = ns["REVAL_Q3_2023"]; RV[(2023, 2)] = ns["REVAL"]["2023Q3"] - ns["REVAL_Q3_2023"] - ns["REVAL"]["2023Q1"]
FR = quarterly(ns["FREIGHT"])
rec = [q for q in ok if q[0] > 2023]
core = {q: R[q] - RV[q] - FR.get(q, 0) for q in RV}
ws = [[c for c in r if c is not None] for r in openpyxl.load_workbook(D / "raw/plan_2026Q3.xlsx", data_only=True).active.iter_rows(values_only=True)]
i = next(i for i, r in enumerate(ws) if r and r[0] == "CMP"); qq = [(2000 + int(x[2:]), int(x[0])) for x in ws[i][1:] if re.fullmatch(r"\dQ\d\d", str(x))]
sp = {r[0]: dict(zip(qq, r[2:])) for r in ws[i:i + 8] if len(r) > 2}; real = sp["Precio promedio"]; prod = sp["Ventas productos mineros"]
ck = [core[q] / (real[q] * T[q] / 1000) for q in core if q >= (2023, 4)]; print(f"  check, since the last quarter of 2023: revenue less revaluation less freight = realised price x tonnes, ratio {min(ck):.2f} to {max(ck):.2f} over {len(ck)} quarters; outside 0.97 to 1.03 in", [nm(q) for q in core if q >= (2023, 4) and abs(core[q] / (real[q] * T[q] / 1000) - 1) > .03])
for q in ((2026, 1), (2026, 2), (2026, 3)): print(f"  'mining product sales' {nm(q)} / (realised price x tonnes) = {prod[q]/(real[q]*T[q]):.2f}")
print(f"  freight earned as a share of revenue: 2024 {0:.0%}, 2025 {sum(FR[(2025,k)] for k in (1,2,3,4))/sum(R[(2025,k)] for k in (1,2,3,4)):.0%}, first nine months of 2026 {sum(FR[(2026,k)] for k in (1,2,3))/ytd[(2026,3)]:.0%}")
one = {q: 1.0 for q in av}
CS = {q: sum(M[shiftm(m, 1)] for m in mon(q)) / 1e6 for q in Q if all(shiftm(m, 1) in M for m in mon(q))}
def err(t, f, r, ks=rec): e = [f(q) / r[q] - 1 for q in ks]; print(f"    {t}: miss {mean(map(abs, e)):.1%}, average sign {mean(e):+.1%}")
print("  2024 to 2026 (11 quarters), ratio of the last four quarters, taking out one cause after another:")
err("as frozen", ours, R)
err("without our price step", lambda q: ours(q, s=one), R)
cw = lambda c: (lambda q: c[q] * sum(core[x] for x in L4(q)) / sum(c[x] for x in L4(q)))
err("revaluation known, taken out", lambda q: C[q] * sum(R[x] - RV[x] for x in L4(q)) / sum(C[x] for x in L4(q)), {q: R[q] - RV[q] for q in RV})
err("revaluation and freight known, taken out", cw(C), core)
err("the same, and customs months read one month later", cw(CS), core)
err("only customs one month later, nothing taken out", lambda q: ours(q, c=CS, s=one), R)
ore65 = {q: real[q] * T[q] / 1000 for q in T if q in real}
print("  Customs month against the company's own shipments by month (chart in its papers, January 2025 to September 2026):")
mm = {(int(k[:4]), int(k[5:])): v for k, v in ns["MONTHLY"].items()}
for s in (-1, 0, 1, 2):
    k = [m for m in mm if shiftm(m, s) in M]; print(f"    customs {s:+d} month: correlation of tonnes with customs dollars / price {st.correlation([mm[m] for m in k], [M[shiftm(m, s)] / P[shiftm(m, s)] for m in k]):.2f} on {len(k)} months")
n = D.parent.parent / "idea_scout/data/notes"
KG = {}
for y in (2024, 2025, 2026):
    f = n / f"trade_cl_expo_peso_{y}.xlsx"
    if f.exists(): KG.update(ore(f)[0])
if KG:
    for s in (-1, 0, 1, 2):
        k = [m for m in mm if shiftm(m, s) in KG]; print(f"    customs WEIGHT {s:+d} month: correlation {st.correlation([mm[m] for m in k], [KG[shiftm(m, s)] for m in k]):.2f}, average gap {mean(abs(KG[shiftm(m, s)] / 1e6 / mm[m] - 1) for m in k):.0%} on {len(k)} months")
    k = [m for m in mm if shiftm(m, 1) in KG]; print(f"    customs weight, one month later, over company tonnes, all months together: {sum(KG[shiftm(m, 1)] for m in k) / 1e6 / sum(mm[m] for m in k):.2f}")
    k = [m for m in KG if m[0] == 2024]; print(f"    customs weight over company tonnes, year 2024: {sum(KG[m] for m in k) / 1e6 / sum(T[(2024, i)] for i in (1, 2, 3, 4)):.2f}")
print("  Quarter tonnes against customs dollars / price, by years:")
for t, ks in (("2015 to 2019", [q for q in ok if q[0] < 2020]), ("2020 to 2023", [q for q in Q if 2020 <= q[0] <= 2023]), ("2024 to 2026", rec)):
    print(f"    {t}: same months {st.correlation([T[q] for q in ks], [C[q]/av[q] for q in ks]):.2f}, one month later {st.correlation([T[q] for q in ks], [CS[q]/lag[q] if False else CS[q]/mean(P[shiftm(m,1)] for m in mon(q)) for q in ks]):.2f}")
print("  The frozen formula with customs one month later. Found after the score, so it is not a result:")
for t, ks in (("all 31", ok), ("2015 to 2019", [q for q in ok if q[0] < 2020]), ("2024 to 2026", rec)): score(t, lambda q: ours(q, c=CS), hard, ks)
late = [q for q in ok if (made[q] - end(q)).days >= 31 + 14 + 5]; print("  that file would be out in time (45 days after the quarter, 5 days before results) in", len(late), "of 31 quarters:", *map(nm, late))
C2 = {q: 1.5 * (M[mon(q)[1]] + M[mon(q)[2]]) / 1e6 for q in C}
score("two months only (second and third customs month x 1.5), in time everywhere, also after the score", lambda q: C2[q] * step[q] * sum(R[x] for x in L4(q)) / sum(CS[x] * step[x] for x in L4(q)), hard)
home = []
for y in (2014, 2015, 2016, 2017, 2018, 2019):
    t = re.sub(r"\s+", " ", (D / f"txt/{y}Q4.txt").read_text(encoding="utf8")); x = float(re.search(r"mercado externo[^.]{0,60}?([\d.]+) MTM", t)[1].replace(".", "")); home.append(1 - x / sum(T[(y, k)] for k in (1, 2, 3, 4)))
print(f"  Sales at home (own steel mill and others), share of tonnes in 2014 to 2019: {min(home):.0%} to {max(home):.0%}")
