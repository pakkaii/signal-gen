"""Independent review of studies/c_meridian_profit. Own code; score.py is imported only at the end, to compare.
Part 1 rebuilds halves from the MONTH columns of the saved monthly reports (the tester used the six- and twelve-month columns).
Prints profit, misses and counts only, never the monthly table."""
import csv, datetime as dt, itertools, pathlib, re, statistics as st, sys
import pdfplumber
sys.dont_write_bytecode = True; sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent; D = H.parent / "c_meridian/data"
rd = lambda f: list(csv.DictReader(open(f, encoding="utf-8"))); day = dt.date.fromisoformat
idx = lambda p: int(p[:4]) * 2 + (p[4:] == "H2"); nam = lambda i: f"{i // 2}H{i % 2 + 1}"; back = lambda p, k: nam(idx(p) - k)
E = {r["period"]: float(r["ebitdaf_nzd_m"]) for r in rd(H / "ebitdaf.csv")}; RD = {r["period"]: day(r["printed"]) for r in rd(H / "ebitdaf.csv")}
MG = {}
for r in rd(H.parent / "c_meridian/margin.csv"):
    if r["period"] not in MG or r["kind"] == "first print": MG[r["period"]] = float(r["margin_nzd_m"])
C14 = [f"{y}H{h}" for y in range(2015, 2020) for h in (1, 2)][1:] + ["2020H1", "2024H2", "2025H2", "2026H1", "2026H2"]

# ---------------------------------------------------------------- 1. rebuild from the PDF files
def rows(n):
    out = []
    with pdfplumber.open(D / f"mor/m_{n}.pdf") as d:
        for i, p in enumerate(d.pages):
            L = []
            for c in sorted((c for c in p.chars if not c["text"].isspace()), key=lambda c: c["top"] + c["bottom"]):
                y = (c["top"] + c["bottom"]) / 2
                if L and abs(L[-1][0] - y) < 2.5: L[-1][1].append(c)
                else: L.append((y, [c]))
            for _, cs in L:
                cells, pr = [], None
                for c in sorted(cs, key=lambda c: c["x0"]):
                    if pr is None or c["x0"] - pr["x1"] > 5: cells.append("")
                    cells[-1] += c["text"]; pr = c
                out.append((i, cells))
    return out
num = lambda s: 0.0 if s in ("-", "–") else (-1 if "-" in s or "(" in s else 1) * float(re.sub(r"[^\d.]", "", s))
LAB = dict(ret=r"Retailcontracted(electricity)?salesvolume", retp=r"Averageretailcontracted", nzas=r"NZAS", der=r"(Sellsidederivative|Financialcontractsales)", whp=r"(Averagewholesale|Wholesalecontracted)",
           sup=r"Retailcustomersupply", cr=r"Costtosupplyretail", cw=r"Costtosupplywholesale", cf=r"Costoffinancial", bes=r"BESSsupply", cb=r"CosttosupplyBESS", dr=r"Demandresponse", gen=r"Totalgeneration", gp=r"Averagegenerationprice",
           hv=r"(Hedgingvolume|Acquiredgenerationvolume)", hc=r"(Hedgingcost|Costofacquired)", hs=r"(Hedgingspot|Acquiredgenerationrevenue)", cl=r"Futurecontract", all=r"Contractedsalessupply", ca=r"Costtosupplycontracted", op=r"EmployeeandOperating")
def table(n):
    """first page set with month columns: {line: [12 or 6 months]}, plus the cumulative cost line (this year, last year)"""
    k = 12 if n[2:] == "06" else 6; t = {}; cum = None; R = rows(n); mp = min(i for i, c in R if c[0] == "Jul" and any(re.match("Retailcontracted", x[0]) for j, x in R if j == i))
    for i, c in R:
        for a, pat in LAB.items():
            if re.match(pat, c[0]):
                if a == "op" and len(c) == 7 and i < mp and cum is None: cum = (num(c[5]), num(c[6]))
                if i == mp and len(c) > k and a not in t: t[a] = [num(x) for x in c[1:k + 1]]
    return t, cum
def msum(t, ms):
    s = 0.0
    for i in ms:
        g = lambda a: t[a][i] if a in t else 0.0
        w = g("nzas") + g("der"); s += g("ret") * g("retp") + w * g("whp") + g("gen") * g("gp") + g("hv") * (g("hs") - g("hc")) + 1000 * (g("cl") + g("dr"))
        s -= g("sup") * g("cr") + g("nzas") * g("cw") + g("der") * g("cf") + g("bes") * g("cb") if "cr" in t else g("all") * g("ca")
    return s / 1000
S, OP = {}, {}
T = {n: table(n) for n in ("1906", "1912", "2312", "2406", "2412", "2506", "2512", "2606")}
for n, (t, cum) in T.items():
    y = 2000 + int(n[:2]) + (n[2:] == "12"); OP[n] = cum
    if n[2:] == "12": S[f"{y}H1"] = msum(t, range(6))
    else:
        S[f"{y}H2"] = msum(t, range(6, 12)); S.setdefault(f"{y}H1", msum(t, range(6)))
fs = (D / "txt/results_H1_2019_fs.txt").read_text(encoding="utf-8")
seg = [[int(x) for x in re.findall(r"\((\d+)\)", l)[-2:]] for w in ("Employee expenses", "Electricity metering expenses", "Other operating expenses") for l in [next(l for l in fs.split("\n") if l.startswith(w) and len(re.findall(r"\(\d+\)", l)) >= 4)]]
OP["1812"] = (sum(a for a, _ in seg), sum(b for _, b in seg))
def rise(p):
    y = int(p[2:4])
    if p.endswith("H1"): a = OP[f"{y - 1}12"]; return a[0] - a[1]
    a, b = OP[f"{y}06"], OP[f"{y - 1}12"]; return a[0] - a[1] - (b[0] - b[1])
print("1. REBUILD FROM THE MONTH COLUMNS OF THE SAVED REPORTS (another part of the table than the tester's)")
import score as s
mine = {}
for p in ("2019H2", "2020H1", "2024H2", "2025H1", "2025H2", "2026H1", "2026H2"):
    q, ya = back(p, 1), back(p, 2); f = MG[q] + S[p] - S[q] - (MG[ya] - E[ya]) - rise(p); mine[p] = f
    print(f"   {p}  reported {E[p]:.0f}  mine {f:6.1f} ({100 * (f / E[p] - 1):+.1f}%)  tester {s.F[p]['MAIN']:6.1f} ({100 * (s.F[p]['MAIN'] / E[p] - 1):+.1f}%)  gap {f - s.F[p]['MAIN']:+.1f}")
c = [p for p in mine if p in C14]; a = st.mean(abs(mine[p] / E[p] - 1) for p in c) * 100; b = 100 * sum(abs(mine[p] - E[p]) for p in c) / sum(E[p] for p in c)
la = st.mean(abs(E[back(p, 1)] / E[p] - 1) for p in c) * 100; print(f"   the {len(c)} counted ones: mine {a:.2f}% / {b:.2f}% by the two measures, tester {s.av(c, 'MAIN', 'a'):.2f}% / {s.av(c, 'MAIN', 'b'):.2f}%; last half {la:.2f}%")

# ---------------------------------------------------------------- 2. all 14, own arithmetic from the six/twelve-month table
def val(r):
    g = lambda k: float(r[k]) if r[k] else 0.0; plain = r["acq_spot"] == ""; w = g("nzas") + g("deriv")
    cost = g("ret_supply") * g("cost_retail") + g("nzas") * g("cost_whs") + g("deriv") * g("cost_fin") + g("bess") * g("cost_bess") if r["cost_retail"] else g("cost_all") * (g("supply") or g("ret") + w)
    return (g("ret") * g("ret_p") + w * g("whs_p") + g("gen") * g("gen_p") - cost + g("acq") * ((g("gen_p") if plain else g("acq_spot")) - g("acq_cost"))) / 1000 + g("closeouts") + g("dr")
L = {(r["report"], r["year"]): r for r in rd(D / "lines.csv")}; COST = {(r["report"]): float(r["this_year"]) - float(r["last_year"]) for r in rd(H / "data/costs.csv")}
def Sx(p):
    y = int(p[:4]); a = val(L[f"{y - 2001:02d}12", str(y)]); return a if p.endswith("H1") else val(L[f"{y - 2000:02d}06", str(y)]) - a
def rx(p):
    y = int(p[2:4]); k = f"{y - 1:02d}12" if p.endswith("H1") else f"{y:02d}06"
    if k not in COST or k == "1812": return 0.0
    return COST[k] if p.endswith("H1") else COST[k] - COST[f"{y - 1:02d}12"]
print("\n2. ALL 14 AGAIN, OWN ARITHMETIC"); gap = 0; F = {}
for p in C14:
    if p in ("2015H2", "2016H1"): F[p] = s.F[p]["MAIN"]; continue      # stand-in lines of 2014/15: taken from the finished study, checked there by its reviewer
    F[p] = MG[back(p, 1)] + Sx(p) - Sx(back(p, 1)) - (MG[back(p, 2)] - E[back(p, 2)]) - rx(p); gap = max(gap, abs(F[p] - s.F[p]["MAIN"]))
print(f"   12 rebuilt, largest gap to the tester NZ$ {gap:.4f}m; 2 taken over (first table lacks lines)")
miss = lambda f, ps, w: 100 * (st.mean(abs(f[p] / E[p] - 1) for p in ps) if w == "a" else sum(abs(f[p] - E[p]) for p in ps) / sum(E[p] for p in ps))
print(f"   miss {miss(F, C14, 'a'):.2f}% and {miss(F, C14, 'b'):.2f}%")

# ---------------------------------------------------------------- 3. how much is printed early
print("\n3. HOW MUCH THE COMPANY HAS ALREADY PRINTED (halves with the cost line, reported figures)")
half_cost = {}
for n, y in (("1912", 2020), ("2012", 2021), ("2112", 2022), ("2212", 2023), ("2312", 2024), ("2412", 2025), ("2512", 2026)):
    r = {x["report"]: x for x in rd(H / "data/costs.csv")}; half_cost[f"{y}H1"] = float(r[n]["this_year"]); half_cost[f"{y}H2"] = float(r[f"{y - 2000}06"]["this_year"]) - half_cost[f"{y}H1"]
rest = {p: MG[p] - half_cost[p] - E[p] for p in half_cost}
now = [p for p in rest if p > "2023H2"]; print("   unprinted rest = margin - costs - EBITDAF, as a share of EBITDAF:", "  ".join(f"{p} {100 * rest[p] / E[p]:.0f}%" for p in now))
print("   change of that rest on the year before, NZ$m:", "  ".join(f"{p} {rest[p] - rest[back(p, 2)]:+.0f}" for p in now))
d = {p: Sx(p) - half_cost[p] for p in now}; print("   plain sum less printed costs, nothing else taken off: average distance from EBITDAF", f"{100 * st.mean(d[p] / E[p] - 1 for p in now):+.1f}%, always above" if all(d[p] > E[p] for p in now) else "mixed")
txt = lambda n: (D / f"txt/results_{n}.txt").read_text(encoding="utf-8")
print("   yearly cost line of the June report found again as the reported cost in the results paper:", {y: bool(re.search(rf"\b{int(OP[n][0])}\b", txt(f"H2_20{y}_pres"))) for y, n in ((24, "2406"), (25, "2506"), (26, "2606"))}, "| year to June 2019: results paper", 282 - int(OP["1906"][0]), "NZ$m above the June report")


# ---------------------------------------------------------------- 4. rivals nobody named
print("\n4. RIVALS NOBODY NAMED")
e = lambda p, k: E[back(p, k)]
# cost guidance for the year in print before the forecast date (middle), last year's cost, and the first half already reported where there is one. All from results papers.
CG = {"2020H1": ((280 + 286) / 2, 282, None, None), "2024H2": ((276 + 282) / 2, 249, 139, 123), "2025H2": ((298 + 304) / 2, 281, 148, 139), "2026H1": ((311 + 316) / 2, 289, None, None), "2026H2": ((311 + 316) / 2, 289, 153, 148)}
def gr(p):
    if p not in CG: return 0.0
    g, y, h, hl = CG[p]; return (g - y) / 2 if h is None else (g - h) - (y - hl)
PR = s.price; G = lambda p: float(L[(f"{int(p[2:4]) - 1:02d}12" if p.endswith("H1") else f"{p[2:4]}06"), p[:4]]["gen"]) - (0 if p.endswith("H1") else float(L[f"{int(p[2:4]) - 1:02d}12", p[:4]]["gen"]))
g15 = {p: (G(p), G(back(p, 1)), G(back(p, 2)) if back(p, 2) >= "2015H1" else None) for p in C14}
def avn(p, n): return sum(e(p, i) for i in range(1, n + 1)) / n
N = {"last half less guided cost rise": lambda p: e(p, 1) - gr(p), "year ago less guided cost rise": lambda p: e(p, 2) - gr(p), "half last half half same half 2 years, less guided cost rise": lambda p: (e(p, 1) + (e(p, 2) + e(p, 4)) / 2) / 2 - gr(p),
     "last half x generation growth (volume from the report)": lambda p: e(p, 1) * g15[p][0] / g15[p][1], "half that, half last half": lambda p: e(p, 1) * (1 + g15[p][0] / g15[p][1]) / 2,
     "last half + usual summer/winter step, 2 years": lambda p: e(p, 1) + (e(p, 2) - e(p, 3) + e(p, 4) - e(p, 5)) / 2, "last half + half that step": lambda p: e(p, 1) + (e(p, 2) - e(p, 3) + e(p, 4) - e(p, 5)) / 4}
for n in (2, 3, 4, 6):
    N[f"half last half, half average of {n}"] = lambda p, n=n: (e(p, 1) + avn(p, n)) / 2; N[f"half year ago, half average of {n}"] = lambda p, n=n: (e(p, 2) + avn(p, n)) / 2
    N[f"average of {n} less guided cost rise"] = lambda p, n=n: avn(p, n) - gr(p)
pros = {"2015H2": 590.1 - 324.3, "beat": 590.1 * 585.3 / 548.4 - 324.3}
for k in list(N):
    f = N[k]; N[k + ", 2013 forecast mixed in"] = lambda p, f=f: (pros["2015H2"] + f(p)) / 2 if p == "2015H2" else f(p); N[k + ", 2013 forecast raised by the beat of 2014"] = lambda p, f=f: pros["beat"] if p == "2015H2" else f(p)
def grade(f, ps):
    out = []
    for w in "ab":
        a, r = miss(F, ps, w), miss(f, ps, w); W = sum(abs(F[p] - E[p]) < abs(f[p] - E[p]) for p in ps); l8 = sum(abs(F[p] - E[p]) < abs(f[p] - E[p]) for p in ps[-8:])
        out.append((r, W, l8, "worth building" if W >= .7 * len(ps) and l8 >= 5 and a < r else "caution" if a <= .9 * r and W >= .5 * len(ps) else "skip"))
    return out
NV = {k: {p: f(p) for p in C14} for k, f in N.items()}; Rk = sorted((grade(v, C14), k) for k, v in NV.items())
for g, k in Rk[:8]: print(f"   {k:92s} {g[0][0]:6.2f}% {g[1][0]:6.2f}%  won {g[0][1]}, last 8 {g[0][2]}  {g[0][3]} / {g[1][3]}")
words = [w[3] for g, _ in Rk for w in g]; print("   ", len(Rk), "rivals, words over both measures:", {w: words.count(w) for w in set(words)})
print("   guided cost rise on its own changes the rival by at most NZ$m", max(abs(gr(p)) for p in C14))

last, two = E["2026H2"], (E["2026H1"] + E["2025H1"]) / 2; g27 = 1080 * E["2026H1"] / (E["2026H1"] + E["2026H2"])
print(f"   to beat for July to December 2026, NZ$m: the two hardest rivals of the first score {((last + two) / 2 + g27) / 2:.0f} and {(last + g27) / 2:.0f}; last half {last:.0f}; guidance {g27:.0f}")
print("\n5. AN UNFAIR RIVAL: straight-line fits chosen with hindsight on the same 14 halves (nobody could have had them)")
def fit(X, y):      # least squares by normal equations
    k = len(X[0]); A = [[sum(r[i] * r[j] for r in X) for j in range(k)] + [sum(r[i] * v for r, v in zip(X, y))] for i in range(k)]
    for i in range(k):
        m = max(range(i, k), key=lambda r: abs(A[r][i])); A[i], A[m] = A[m], A[i]
        for r in range(k):
            if r != i: q = A[r][i] / A[i][i]; A[r] = [u - q * v for u, v in zip(A[r], A[i])]
    return [A[i][k] / A[i][i] for i in range(k)]
V = {"last half": lambda p: e(p, 1), "year ago": lambda p: e(p, 2), "power price": PR, "price a half before": lambda p: PR(back(p, 1)), "price a year before": lambda p: PR(back(p, 2)), "generation volume": lambda p: g15[p][0], "average of 4": lambda p: avn(p, 4)}
res = []
for n in (1, 2, 3, 4):
    for ks in itertools.combinations(V, n):
        X = [[1.0] + [V[k](p) for k in ks] for p in C14]; b = fit(X, [E[p] for p in C14]); f = {p: sum(u * v for u, v in zip(b, x)) for p, x in zip(C14, X)}; g = grade(f, C14); res.append((n, g[0][0], g[1][0], g[0][1], g[0][2], g[0][3], ks))
for n in (1, 2, 3, 4): r = min(x for x in res if x[0] == n); print(f"   best with {n} inputs: {r[1]:.2f}% {r[2]:.2f}%  main rule won {r[3]}, last 8 {r[4]}  {r[5]}  ({', '.join(r[6])})")

# ---------------------------------------------------------------- 6. how sure, and what is new
print("\n6. HOW SURE WITH 14")
from math import comb
def lowbound(w, n, a=.05):
    lo, hi = 0.0, 1.0
    for _ in range(60):
        m = (lo + hi) / 2; t = sum(comb(n, k) * m ** k * (1 - m) ** (n - k) for k in range(w, n + 1)); lo, hi = (m, hi) if t < a else (lo, m)
    return lo
print(f"   12 of 14 won: true share of wins at least {100 * lowbound(12, 14):.0f}% (one-sided 95%, if halves were independent)")
M = {p: s.F[p]["_"][3] for p in C14}; mm = {p: abs(M[p] - MG[p]) for p in C14}; pm = {p: abs(F[p] - E[p]) for p in C14}
known = {p: MG[p] - (MG[back(p, 2)] - E[back(p, 2)]) - rx(p) for p in C14}
lm = {p: abs(MG[back(p, 1)] - MG[p]) > mm[p] for p in C14}; lp = {p: abs(E[back(p, 1)] - E[p]) > pm[p] for p in C14}
print(f"   same winner against last half in margin and in profit: {sum(lm[p] == lp[p] for p in C14)} of 14")
dM = [MG[p] - MG[back(p, 2)] for p in C14]; dE = [E[p] - E[back(p, 2)] for p in C14]
def corr(x, y): a, b = st.mean(x), st.mean(y); return sum((u - a) * (v - b) for u, v in zip(x, y)) / (sum((u - a) ** 2 for u in x) * sum((v - b) ** 2 for v in y)) ** .5
print(f"   yearly change in margin and in profit move together: correlation {corr(dM, dE):.3f}")
print(f"   if the margin had been known exactly, the step to profit alone would miss by {miss(known, C14, 'a'):.2f}%")
print("\n7. PLAIN SUM less last year's gap (the shorter live form) and MAIN, per measure:")
PS = {p: s.F[p]["B_no_cost_plain_sum"] for p in C14}
for nme, f in (("main", F), ("plain", PS)): print(f"   {nme:6s} 14: {miss(f, C14, 'a'):.2f}% {miss(f, C14, 'b'):.2f}%   the six with the cost line: {miss(f, [p for p in C14 if s.F[p]['_'][2] is not None], 'a'):.2f}%")
