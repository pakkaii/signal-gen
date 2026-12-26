"""review.py: the reviewer's own rebuild, written from frozen_choices.json; none of the tester's code is used. Flight counts are read a second way, from the
airport company's own workbooks (kept local by studies/c_aot), not from the monthly PDFs. The company's figures are read from data/ (local) and each is looked
for in the report it is said to come from. Prints scores and yes/no checks only, never a company figure or a quarter's signed miss. Output: out_review.txt"""
import calendar, csv, datetime as dt, html, pathlib, re, subprocess, sys, warnings
import openpyxl
warnings.filterwarnings("ignore"); sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent; A = H.parent / "c_aot"; D = dt.date.fromisoformat
rd = lambda f: list(csv.DictReader(open(f, encoding="utf-8")))
avg = lambda v: sum(v) / len(v)
def q(p, k):                                                       # quarter end k quarters before p
    i = p.year * 4 + p.month // 3 - 1 - k; m = i % 4 * 3 + 3
    return dt.date(i // 4, m, calendar.monthrange(i // 4, m)[1])
ln = lambda p: (p - q(p, 1)).days

print("== 1. Flight counts: workbooks against flights.csv")
CELL = [("bkk", "int"), ("bkk", "dom"), ("dmk", "int"), ("dmk", "dom")]
B = {}
for f in sorted((A / "data" / "books").glob("*.xlsx")):
    y = int(re.search(r"(?:FY|fiscal-)(20\d\d)", f.name)[1]); wb = openpyxl.load_workbook(f, data_only=True)
    for ap in ("BKK", "DMK"):
        g = [list(r) for r in wb[ap].iter_rows(values_only=True)]
        for i, r in enumerate(g):
            for j, c in enumerate(r):
                t = str(c).strip().upper()
                if t not in ("INTERNATIONAL AIRCRAFT MOVEMENT", "DOMESTIC AIRCRAFT MOVEMENT"): continue
                kind = "int" if t[0] == "I" else "dom"
                for r2 in g[i + 3:i + 24]:
                    m = re.match(r"(OCT|JAN|APR|JUL)\.? ?- ?(DEC|MAR|JUN|SEP)", str(r2[j]).strip().upper())
                    if not m or m.groups() not in (("OCT", "DEC"), ("JAN", "MAR"), ("APR", "JUN"), ("JUL", "SEP")): continue
                    v = [x for x in r2[j + 1:j + 9] if isinstance(x, (int, float))]
                    p = {"OCT": dt.date(y - 1, 12, 31), "JAN": dt.date(y, 3, 31), "APR": dt.date(y, 6, 30), "JUL": dt.date(y, 9, 30)}[m[1]]
                    if len(v) >= 6 and v[3] + v[4] == v[5]: B.setdefault(p, {})[ap.lower(), kind] = v[5]
FL = {D(r["period_end"]): r for r in rd(H / ("flights.csv" if (H / "flights.csv").exists() else "data/flights.csv"))}
F = {p: {c: float(r["air_" + "_".join(c)]) for c in CELL} for p, r in FL.items()}
n = [(p, c, F[p][c], B[p][c]) for p in F if p in B for c in CELL if c in B[p]]
print("cells compared", len(n), "| quarters", len({x[0] for x in n}), "| equal", sum(x[2] == x[3] for x in n), "| largest gap", f"{max(abs(x[2] / x[3] - 1) for x in n) * 100:.2f}%", "| over 0.5%:", [(str(x[0]), "_".join(x[1])) for x in n if abs(x[2] / x[3] - 1) > .005])

print("\n== 2. Company figures: each looked for in its own report")
LR = {D(r["period_end"]): r for r in rd(H / "data/litres.csv")}; L = {p: float(r["litres_m"]) for p, r in LR.items()}
txt = {}
def text(f):
    if f not in txt: txt[f] = subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(f), "-"], capture_output=True).stdout.decode("utf8", "replace")
    return txt[f]
def has(t, x): return any(re.search(r"(?<![\d.,])" + re.escape(s) + r"(?![\d,]|\.\d)", t) for s in {f"{x:,.0f}", f"{x:,.1f}"})
found, miss, soft = 0, [], []
for p in sorted(L):
    if p < D("2015-03-31") or 2020 <= p.year <= 2022: continue
    f = H / "data/mdna" / LR[p]["source"]; t = text(f)
    if has(t, L[p]): found += 1; continue
    year = sum(L[q(p, k)] for k in range(p.month // 3))            # else the year to date must be printed there
    (soft if any(has(t, year + e) for e in (-1, 0, 1)) else miss).append(str(p))
print("reports read", len(txt), "| figure printed in its own report:", found, "| only the year to date printed:", soft, "| neither:", miss)
rel = {}
for f in sorted((H / "data").glob("ann_*.html")):
    z = [html.unescape(x).strip() for x in re.sub(r"<[^>]*>", "\n", f.read_text(encoding="utf8")).split("\n") if x.strip()]
    for a, l in enumerate(z):
        m = re.match(r"Management Discussion.*Ending (\d+)[- ](\w{3})[- ](20\d\d)\s*$", l); d = next((x for x in z[a + 1:a + 3] if re.fullmatch(r"\d\d \w+ 20\d\d", x)), None)
        if m and d: rel[dt.datetime.strptime(" ".join(m.groups()), "%d %b %Y").date()] = dt.datetime.strptime(d, "%d %B %Y").date()
RD = {p: D(r["results_date"]) for p, r in LR.items() if r["results_date"]}
print("results dates against the list of exchange notices: compared", len(rel.keys() & RD.keys()), "different", [str(p) for p in rel.keys() & RD.keys() if rel[p] != RD[p]])
lm = {}
for r in rd(A / "requests_log.csv") + rd(H / "requests_log.csv"):
    if r["last_modified"]: lm[r["saved_as"].split("/")[-1]] = dt.datetime.strptime(r["last_modified"][5:16], "%d %b %Y").date()
G, C = rd(H / "data/guidance.csv"), rd(H / "data/part.csv")
print("targets and early months: server's date later than the date used:", [(r["source"].split()[0][:34], r["published"], str(lm.get(r["source"].split()[0]))) for r in G + C if lm.get(r["source"].split()[0], D("2000-01-01")) > D(r["published"])])

print("\n== 3. Score")
W = dict(zip(CELL, (34, 4, 10, 4))); ONE = dict.fromkeys(CELL, 1); BK = {CELL[0]: 1, CELL[1]: 1}
fsum = lambda p, w, T=F: sum(w[c] * T[p][c] for c in w)
FD = {p: D(r["forecast_date"]) for p, r in FL.items() if r["forecast_date"]}
def counted(start="2015-03-31"):
    o, no = [], []
    for p in sorted(L):
        if p < D(start) or 2020 <= p.year <= 2023: continue
        ok = p in FD and (RD[p] - FD[p]).days >= 5 and RD[q(p, 1)] < FD[p] and q(p, 4) in F
        (o if ok else no).append(p)
    return o, no
P, NO = counted(); print("counted", len(P), P[0], "to", P[-1], "| left out", [str(p) for p in NO]); lead = sorted((RD[p] - FD[p]).days for p in P); print("days before results:", lead[0], lead[len(P) // 2], lead[-1])
print("the last eight counted:", [str(p) for p in P[-8:]])
yq = lambda p: [q(p, k) for k in range(p.month // 3 - 1, p.month // 3 - 5, -1)]
def latest(R, p): v = [r for r in R if D(r["published"]) <= FD[p]]; return max(v, key=lambda r: r["published"]) if v else None
grow = lambda p: L[q(p, 4)] * L[q(p, 1)] / L[q(p, 5)]
def season(p):                                                     # last quarter x usual step, last three such years without 2020 to 2023
    v = [L[a] / L[q(a, 1)] for a in (q(p, 4 * k) for k in range(1, 12)) if a in L and q(a, 1) in L and not 2020 <= a.year <= 2023][:3]; return L[q(p, 1)] * avg(v)
def goal(p, GG=G):
    r = latest([x for x in GG if int(x["year"]) == p.year], p)
    return None if not r else float(r["target_m"]) if r["target_m"] else (1 + float(r["growth"])) * sum(L[q(a, 4)] for a in yq(p))
def g1(p, GG=G): T = goal(p, GG); return T and T * L[q(p, 4)] / sum(L[q(a, 4)] for a in yq(p))
def g2(p, GG=G): T = goal(p, GG); return T and (T - sum(L[a] for a in yq(p) if a < p)) * L[q(p, 4)] / sum(L[q(a, 4)] for a in yq(p) if a >= p)
def c2(p):
    r = latest([x for x in C if D(x["period_end"]) == p], p)
    if not r: return None
    k = int(r["months"]); return (float(r["ytd_m"]) - sum(L[a] for a in yq(p) if a < p)) * ln(p) / sum(calendar.monthrange(p.year, p.month - 2 + i)[1] for i in range(k))
def half(f, g): return lambda p: (f(p) + g(p)) / 2 if f(p) and g(p) else None
def orr(*fs): return lambda p: next(x for x in (f(p) for f in fs) if x)
ours = lambda p, w=W, T=F: L[q(p, 4)] * fsum(p, w, T) / fsum(q(p, 4), w, T)
drift = lambda p, w: ours(p, w) * (L[q(p, 1)] / L[q(p, 5)]) / (fsum(q(p, 1), w) / fsum(q(p, 5), w))
G15 = G + [dict(year="2015", target_m="", growth="0.08", published="2015-03-18"), dict(year="2015", target_m="", growth="0.087", published="2015-08-18")]   # the same decks' "expected growth"
hard = orr(half(g2, grow), season)
E = lambda f, ps: [abs(f(p) / L[p] - 1) * 100 for p in ps]
def word(m, h):
    n, w, w8 = len(m), sum(a < b for a, b in zip(m, h)), sum(a < b for a, b in zip(m[-8:], h[-8:]))
    return ("worth building" if w >= .7 * n and w8 >= 5 and avg(m) < avg(h) else "caution" if avg(m) <= .9 * avg(h) and w >= n / 2 else "skip"), w, w8
def line(n, f, ps=None, h=hard):
    ps = ps or P; m, r = E(f, ps), E(h, ps); v = word(m, r); print(f"{n[:66]:67}{avg(m):5.2f}% | hardest {avg(r):.2f}% | closer {v[1]}/{len(ps)}, last 8 {v[2]}/8 | {v[0]}")
line("OUR FORMULA", ours)
print("-- without flights"); 
R = {"half target less done, half growth": hard, "half yearly target x pattern, half growth": orr(half(g1, grow), season), "yearly target x pattern": orr(g1, season), "target less done": orr(g2, season), "early months x days": orr(c2, season), "last quarter x season": season, "year ago x growth": grow, "year ago": lambda p: L[q(p, 4)], "last quarter": lambda p: L[q(p, 1)]}
for k in (3, 4, 6): R[f"average of last {k}"] = lambda p, k=k: avg([L[q(p, i)] for i in range(1, k + 1)])
for k, f in R.items(): line(k, f)
print("-- harder ones nobody named (cannot raise a verdict)")
X = {"hardest, with the 8% and 8.7% growth the 2015 decks also print": orr(half(lambda p: g2(p, G15), grow), season), "half target less done, half last quarter x season": orr(half(g2, season), season), "half yearly pattern, half last quarter x season": orr(half(g1, season), season), "thirds: target less done, growth, season": lambda p: (g2(p) + grow(p) + season(p)) / 3 if g2(p) else (grow(p) + season(p)) / 2, "early months averaged with the hardest": lambda p: (c2(p) + hard(p)) / 2 if c2(p) else hard(p), "half growth, half last quarter x season": half(grow, season)}
for k, f in X.items(): line(k, f)
print("-- other flight forms")
Y = {"Suvarnabhumi flights, all alike": lambda p: ours(p, BK), "both airports, all alike": lambda p: ours(p, ONE), "ours x last quarter's drift": lambda p: drift(p, W), "Suvarnabhumi flights x last quarter's drift": lambda p: drift(p, BK), "ours, counts from the year-end workbooks": lambda p: ours(p, W, B),
     "half Suvarnabhumi flights, half last quarter x season": half(lambda p: ours(p, BK), season), "half Suvarnabhumi flights, half hardest": half(lambda p: ours(p, BK), hard), "half ours, half hardest": half(ours, hard)}
for k, f in Y.items(): line(k, f)
print("-- the same against the best without a company outlook (last quarter x season)")
for k in ("Suvarnabhumi flights, all alike", "ours x last quarter's drift", "half Suvarnabhumi flights, half last quarter x season"): line(k, Y[k], None, season)
print("-- neighbours of the three weights: ", end="")
t = [(avg(E(lambda p: ours(p, dict(zip(CELL, (a, d, b, d)))), P)), word(E(lambda p: ours(p, dict(zip(CELL, (a, d, b, d)))), P), E(hard, P))[0], (a, b, d)) for a in (20, 25, 30, 34, 40, 45) for b in (6, 8, 10, 12, 15) for d in (2, 3, 4, 5, 6)]
print(len(t), "sets, miss from", f"{min(t)[0]:.2f}% to {max(t)[0]:.2f}%; verdicts {sorted({x[1] for x in t})}; best at {min(t)[2]}")

wide = []                                                           # with hindsight: also Don Mueang's domestic flights at nothing, which checks.py never tried
for a in (1, 2, 3, 5, 8, 12):
    for b in (0, 1, 2, 3, 5):
        for d in (0, 1):
            for c in (0, 1):
                e0 = E(lambda p: ours(p, dict(zip(CELL, (a, c, b, d)))), P); wide.append((avg(e0), word(e0, E(hard, P)), (a, c, b, d)))
wide.sort(); print("   wider set with hindsight,", len(wide), "weightings; best three (Suvarnabhumi international, domestic, Don Mueang international, domestic):", [(f"{x[0]:.2f}%", x[1], x[2]) for x in wide[:3]], "| any above skip:", sum(x[1][0] != "skip" for x in wide))

print("\n== 4. Firmness")
m, h = E(ours, P), E(hard, P); print("one quarter removed:", {word(m[:i] + m[i + 1:], h[:i] + h[i + 1:])[0] for i in range(len(P))}, "| any two removed:", {word([x for a, x in enumerate(m) if a not in (i, j)], [x for a, x in enumerate(h) if a not in (i, j)])[0] for i in range(len(P)) for j in range(i)})
FD[D("2019-03-31")] = D("2019-04-23"); line("January to March 2019 added, at the date in the file name", ours, sorted(P + [D("2019-03-31")])); line("   Suvarnabhumi flights alone, same", Y["Suvarnabhumi flights, all alike"], sorted(P + [D("2019-03-31")]))
RD.setdefault(D("2013-12-31"), D("2014-02-20")); P14, _ = counted("2014-03-31"); P14 = [p for p in P14 if p != D("2019-03-31")]; line("with 2014", ours, P14)
up = sum(L[p] > L[q(p, 4)] for p in P); print("quarters above a year ago:", up, "of", len(P), "| our formula said 'above':", sum(ours(p) > L[q(p, 4)] for p in P), "| average lean", f"{avg([(ours(p) / L[p] - 1) * 100 for p in P]):+.1f}%")
print("both quarters of early 2024 read more than 9% high:", all(ours(D(d)) / L[D(d)] > 1.09 for d in ("2024-03-31", "2024-06-30")))
f = lambda v, w: sum(v[c] * w[c] for c in CELL)
lev = [fsum(p, W) / 2000 / L[p] for p in P]; print("the weights as litres per departure give the printed level (not used by the formula) to within 15%:", all(abs(x - 1) < .15 for x in lev))

print("\n== 5. The four quarters left out, airport totals from the airport company's presentations, for information")
src = open(H / "checks.py", encoding="utf-8").read(); T = {D(a): [int(x) for x in b.split(",")] for a, b in re.findall(r'"(\d{4}-\d\d-\d\d)": \(([\d, ]+)\)', src)}
day = {"2025-12-31": "2026-02-13", "2026-03-31": "2026-04-25", "2026-06-30": "2026-07-25", "2026-09-30": "2026-10-25"}
for p in T: FD[p] = D(day[str(p)])
bk = lambda p: L[q(p, 4)] * T[p][0] / T[p][2] if p in T else ours(p, BK); tot = lambda p: L[q(p, 4)] * (T[p][0] + T[p][1]) / (T[p][2] + T[p][3]) if p in T else ours(p, ONE)
ps = sorted(T); print("average miss: all flights", f"{avg(E(tot, ps)):.2f}% | Suvarnabhumi {avg(E(bk, ps)):.2f}% | hardest {avg(E(hard, ps)):.2f}% | last quarter x season {avg(E(season, ps)):.2f}%")
line("30 quarters, Suvarnabhumi flights v hardest", bk, P + ps); line("30 quarters, Suvarnabhumi flights v last quarter x season", bk, P + ps, season); line("30 quarters, all flights v hardest", tot, P + ps)
line("30 quarters, half Suvarnabhumi flights, half hardest", half(bk, hard), P + ps); line("30 quarters, half Suvarnabhumi flights, half season, v hardest", half(bk, season), P + ps); line("   the same v last quarter x season", half(bk, season), P + ps, season)
print("average miss in the four alone: half Suvarnabhumi flights with hardest", f"{avg(E(half(bk, hard), ps)):.2f}% | with last quarter x season {avg(E(half(bk, season), ps)):.2f}%")

print("\n== 6. Second figure, service revenue")
SR = {D(r["period_end"]): (float(r["service_m"]), r["basis"]) for r in rd(H / "data/service.csv")}; PS = [p for p in P if p in SR and q(p, 4) in SR and SR[p][1] == SR[q(p, 4)][1] and q(p, 1) in SR]
fee = lambda p: SR[q(p, 1)][0] / L[q(p, 1)]; e = lambda f: [abs(f(p) * fee(p) / SR[p][0] - 1) * 100 for p in PS]
for n, r in (("half target less done", hard), ("half yearly pattern", R["half yearly target x pattern, half growth"])): a, b = e(ours), e(r); print(n, len(PS), f"{avg(a):.2f}% v {avg(b):.2f}%", word(a, b))
