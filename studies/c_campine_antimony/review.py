"""Independent rebuild (reviewer, 2 January 2027). Own code, written from frozen_choices.json. Reads the saved papers and Eurostat files themselves, not prints.csv or trade.csv (those are only compared).
Prints totals only. No company figure is typed here: every one is read from the local papers by pattern."""
import csv, datetime as dt, io, pathlib, re, statistics as st, sys, zipfile
sys.stdout.reconfigure(encoding="utf-8"); H = pathlib.Path(__file__).resolve().parent; D = H / "data"
N = lambda s: int(re.sub(r"\D", "", s)); num = r"(\d{1,3}[ .,]?\d{3})"

# ---------- company figures from the papers ----------
def grab(doc, pat): 
    m = re.search(pat, (D / "txt" / (doc + ".txt")).read_text("utf8"), re.S); assert m, (doc, pat); return [N(x) for x in m.groups()]
F = {}                                                                # (year, 'H1' or 'FY', footing) -> antimony, other part, group
def put(y, k, foot, a, r, g): F[y, k, foot] = (a, r, g)
for y, doc in ((2013, "Annual-Financial-Report-2013"), (2014, "Annual_Financial_Report_2014"), (2015, "Annual_Financial_Report_2015"), (2016, "Annual_report_2016"), (2017, "JVS_2017_ENG")):
    l = next(x for x in (D / "txt" / (doc + ".txt")).read_text("utf8").split("\n") if x.startswith("Total revenue"))
    v = [N(x) for x in re.findall(r"\d(?: ?\d){0,2}[.,]\d{3}", l)]
    put(y, "FY", "old", v[0], v[1], v[-1])
p17 = "2017-09-29_half_year"; a = grab(p17, r"Antimony: .*?turnover increased significantly to " + num + r" K€ \(" + num); b = grab(p17, r"Plastics: Turnover rose to " + num + r" K€ \(" + num); g = grab(p17, r"Revenue " + num + " " + num)
put(2017, "H1", "old", a[0], b[0], g[0]); put(2016, "H1", "old", a[1], b[1], g[1])
i18 = "interim_financial_report"; a = grab(i18, r"Turnover in € '000 " + num + " " + num + r" -?\d+% " + num + " " + num); m = grab(i18, r"BU Metals Recovery BU Lead Total.*?Turnover in € '000 " + num + " " + num); g = grab(i18, num + r" 100% " + num + " 100%")
put(2018, "H1", "new", a[0], a[2], g[0]); put(2017, "H1", "new", a[1], a[3], g[1]); put(2018, "H1", "old", a[0] + m[0], a[2], g[0]); K = a[1] / F[2017, "H1", "old"][0]; moved = (a[1] + m[1]) / F[2017, "H1", "old"][0]
j = "2018-JV-eng-web-enkel"; a = grab(j, r"BU Antimony BU Plastics Total.*?Turnover in\n" + num + " " + num + r" -?[\d,]+% " + num + " " + num); m = grab(j, r"BU Metals Recovery BU Lead Total.*?Turnover in\n" + num + " " + num)
put(2018, "FY", "new", a[0], a[2], grab(j, r"External sales [\d.]+ [\d.]+ - " + num)[0]); put(2017, "FY", "new", a[1], a[3], F[2017, "FY", "old"][2]); moved2 = (a[1] + m[1]) / F[2017, "FY", "old"][0]
ext = lambda doc: grab(doc, r"External sales " + num + " " + num + " - " + num)[2]
def two(y, k, doc, pat): a = grab(doc, pat); put(y, k, "new", a[0], a[1], ext(doc))
two(2019, "H1", "2019-interim-financial-report", r"BU Antimony BU Plastics.*?Turnover " + num + r" [\d.]+ -?\d+% " + num)
two(2020, "H1", "2020-interim-financial-report", r"BU Antimony BU Plastics Total\n30/06/20 " + num + " " + num)
two(2021, "H1", "21-interim-financial-report", r"On 30 June 2021 " + num + " " + num); two(2022, "H1", "22-rep-half-GB", r"On 30 June 2022 " + num + " " + num)
two(2019, "FY", "Campine_jaarverslag_2019_A4_ENG_WEB", r"BU Antimony BU Plastics Total.*?Turnover\n" + num + r" [\d.]+ -?[\d,]+% " + num); two(2020, "FY", "DEF-ENG", r"BU Antimony BU Plastics Total.*?Turnover\n" + num + r" [\d.,]+ -?[\d,]+% " + num)
two(2021, "FY", "Campine-BE-2021-annual-report_en", r"BU Antimony BU Plastics Total.*?Turnover\n" + num + r" [\d.,]+ -?[\d,.]+% " + num)
def three(y, k, doc, lab, split=None):
    v = grab(split or doc, lab + " " + " ".join([r"(\d{1,3}[ ,]\d{3})"] * 4)); assert abs(sum(v[:3]) - v[3]) <= 2, (doc, "units do not add up"); put(y, k, "new", v[0], v[1] + v[2], grab(doc, r"External sales (\d{1,3}[ ,]\d{3}) (\d{1,3}[ ,]\d{3}) - (\d{1,3}[ ,]\d{3})")[2])
three(2022, "FY", "report-2022-eng-3", "On 31 December 2022"); three(2023, "H1", "23-rep-half-ENG", "On 30 June 2023"); three(2023, "FY", "Campine_annual-report-2023", "On 31 december 2023"); three(2024, "H1", "24-rep-half-ENG-deff", "On 30 June 2024", "25-rep-half-eng")   # the table in the 2024 paper cannot be read as text; its page 10 was opened by eye: same figures
three(2024, "FY", "campine-jaarverslag-2024-a4-eng", "On 31 December 2024"); three(2025, "H1", "25-rep-half-eng", "On 30 June 2025"); three(2025, "FY", "campine-jaarverslag-2025-a4-eng-esef-digi", "On 31 December 2025"); three(2026, "H1", "26-rep-half-eng", "On 30 June 2026")
GF = {(2022, 2): grab("230104-profit", r"approximately (\d{3}) M€")[0] * 1000 - F[2022, "H1", "new"][2], (2024, 2): grab("241212profiteng", r"approximately (\d{3}) M€")[0] * 1000 - F[2024, "H1", "new"][2], (2025, 1): grab("250528-campine-profits-eng-1", r"about (\d{3}) M€")[0] * 1000}
typed = {(int(r["period"][:4]), r["period"][4:], r["foot"]): (int(r["antimony"]), int(r["rest"]), int(r["group"])) for r in csv.DictReader(open(D / "prints.csv"))}
print("company figures read again from the papers:", len(F), "| rows of the tester:", len(typed), "| differ:", sum(F.get(k) != v for k, v in typed.items()), "| company forecasts differ:", sum(abs(GF[int(r["half"][:4]), int(r["half"][5])] - float(r["group_sales"])) > 1 for r in csv.DictReader(open(D / "guidance.csv"))))
print(f"unit split of 2018: new antimony + metals recovery / old antimony {moved:.4f} (first half 2017), {moved2:.4f} (year 2017)")

# ---------- customs records from Eurostat's own files ----------
T = {}
for f in ("be_x", "eu_x", "eu_m"):
    for r in csv.DictReader(open(D / f"trade/{f}.csv", encoding="utf-8-sig")):
        T[r["reporter"][:2], r["partner"][:3], r["product"][:2], r["indicators"][0], r["TIME_PERIOD"]] = float(r["OBS_VALUE"]) * (100 if r["indicators"][0] == "Q" else 1)
val = lambda rep, par, prod, w, y, m: T.get((rep, par, prod, w, f"{y}-{m:02d}"), 0.0)
def back(y, m, n): i = y * 12 + m - 1 - n; return i // 12, i % 12 + 1
def outside(rep, prod, w, y, m, late): return val(rep, "EXT", prod, w, y, m) - (val(rep, "GB", prod, w, y, m) if late else 0)     # late: Britain still inside the EU
M6 = lambda p: [(p[0], (p[1] - 1) * 6 + i) for i in range(1, 7)]
def E(p, late, w="V", n=5, six=True): ms = M6(p); return sum(val("BE", "WOR", "28", w, *m) for m in ms[:n]) + (outside("BE", "28", w, *ms[5], late) if six and n == 5 else 0)
def tonne(prod, ms, late): return sum(outside("EU", prod, "V", *m, late) for m in ms) / sum(outside("EU", prod, "Q", *m, late) for m in ms)
fx = {}
with zipfile.ZipFile(D / "eurofxref-hist.zip") as z:
    for r in csv.DictReader(io.TextIOWrapper(z.open(z.namelist()[0]))):
        if r["USD"] not in ("", "N/A"): fx.setdefault((int(r["Date"][:4]), int(r["Date"][5:7])), []).append(float(r["USD"]))

# ---------- half-years ----------
prev = lambda p, n=1: ((lambda i: (i // 2, i % 2 + 1))(p[0] * 2 + p[1] - 1 - n)); avg = lambda x: sum(x) / len(x)
def own(p, foot): a = F.get((p[0], "H1", foot)); y = F.get((p[0], "FY", foot)); return a if p[1] == 1 else (tuple(u - v for u, v in zip(y, a)) if a and y else None)
def history(p):
    """newest first: antimony, other part, group; only papers out on the forecast day"""
    foot = "new" if p >= (2018, 2) else "old"; out = []
    for n in range(1, 27):
        q = prev(p, n); 
        if q < (2013, 1): break
        v = own(q, foot) if not (foot == "new" and p == (2018, 2) and q == (2017, 2)) else None; s = 1       # the restated year 2017 came out only on 26 March 2019
        if v is None and foot == "new": v, s = own(q, "old"), K
        if v is None: v = tuple(x / 2 for x in F[q[0], "FY", "old"])
        out.append((v[0] * s, v[1], v[2]))
    return out
def starts(x):
    """the twelve starting points, x newest first"""
    c = lambda *i: avg([x[j] for j in i if j < len(x)]); d = {"last half": x[0], **{f"last {n}": c(*range(n)) for n in (2, 3, 4, 6, 8)}}
    e = {"year ago": x[1], "same half 2y": c(1, 3), "same half 3y": c(1, 3, 5), "year ago x latest growth": x[1] * x[0] / x[2], "season": x[0] * x[1] / x[2], "season 2y": x[0] * avg([x[i] / x[i + 1] for i in (1, 3) if i + 1 < len(x)])}
    return d, e
def line(X):
    """all starting points and half-and-half mixes of one series"""
    d, e = starts(X); return {**d, **e}, [(i, j) for i in d for j in e]
def guess(p, hist, metal=None):
    late = p < (2021, 1); q = [prev(p, n) for n in range(1, len(hist) + 1)]; W = [h[0] + h[1] for h in hist]; A = [h[0] for h in hist]; R = [h[1] for h in hist]; O = {}
    lag = lambda g, n: [back(*m, n) for m in M6(g)]; mt = metal or (lambda g: tonne("81", M6(g), late))
    S = {"metal": mt, "metal 3 months earlier": lambda g: tonne("81", lag(g, 3), late), "oxide price": lambda g: tonne("28", M6(g), late), "dollar": lambda g: avg([1 / avg(fx[m]) for m in M6(g)]),
         "other makers": lambda g: sum(outside("EU", "28", "V", *m, late) - outside("BE", "28", "V", *m, late) for m in M6(g))}
    now = {k: f(p) for k, f in S.items()}; old = {k: [f(g) for g in q] for k, f in S.items()}; old["exports half before"] = [E(g, late, n=6) for g in q]; now["exports half before"] = old["exports half before"][0]
    b, mix = line(W); ab, _ = line(A); rb, _ = line(R)
    def add(tag, d, m): O.update({(k, tag): v for k, v in d.items()}); O.update({(f"half {i}, half {j}", tag): (d[i] + d[j]) / 2 for i, j in (mix if m else [])})
    add("as it is", b, True)
    for k in now:
        mb, _ = line(old[k]); f = {x: now[k] / mb[x] for x in b}; m = k == "metal"
        add(k + ", whole", {x: b[x] * f[x] for x in b}, m); add(k + ", antimony", {x: ab[x] * f[x] + rb[x] for x in b}, m)
        if k not in ("dollar", "other makers", "exports half before"): add(k + ", half, whole", {x: b[x] * (1 + f[x]) / 2 for x in b}, m); add(k + ", half, antimony", {x: ab[x] * (1 + f[x]) / 2 + rb[x] for x in b}, m)
    G = GF.get(p); ways = {"less other": G and G - (hist[0][2] - W[0]), "x share": G and G * W[0] / hist[0][2]}
    for w, v in ways.items():
        for src in ("as it is", "metal, antimony"):
            for x in b: u = O[x, src]; O[x, src + " | company " + w] = v or u; O[x, src + " | half company " + w] = ((v or u) + u) / 2
    return O
def extra(p, hist, O):
    late = p < (2021, 1); q = [prev(p, n) for n in range(1, len(hist) + 1)]; A = [h[0] for h in hist]; R = [h[1] for h in hist]; W = [a + r for a, r in zip(A, R)]; X = {}
    lag = lambda g, n: [back(*m, n) for m in M6(g)]; P = lambda g, n=0: tonne("81", lag(g, n), late); five = ("last half", "last 2", "last 3", "year ago", "same half 2y")
    rate = [a / P(g) for a, g in zip(A, q)]; r2 = avg(rate[:2]) * P(p) + R[0]
    for n in (2, 3, 4, 6): X[f"1 steady rate, last {n}"] = avg(rate[:n]) * P(p) + R[0]
    X["1 steady rate, same half 2y"] = avg([rate[1], rate[3]]) * P(p) + R[0]
    for tag, f in {"2 smoothed price": lambda g: (P(g) + P(g, 3)) / 2, "3 price 1 month earlier": lambda g: P(g, 1), "3 price 2 months earlier": lambda g: P(g, 2), "5 value of metal entering": lambda g: sum(outside("EU", "81", "V", *m, late) for m in M6(g))}.items():
        o = line([f(g) for g in q])[0]; n = f(p)
        for x in five: X[f"{tag}, {x}, whole"] = line(W)[0][x] * n / o[x]; X[f"{tag}, {x}, antimony"] = line(A)[0][x] * n / o[x] + line(R)[0][x]
    px = [P(g) for g in q]; mx, ma = avg(px), avg(A); sl = sum((u - mx) * (v - ma) for u, v in zip(px, A)) / sum((u - mx) ** 2 for u in px); X["4 straight line"] = ma + sl * (P(p) - mx) + R[0]
    for x in five:
        for w in ("whole", "antimony"): X[f"6 two prices, {x}, {w}"] = (O[x, "metal, " + w] + O[x, "oxide price, " + w]) / 2
    G = GF.get(p); oth = avg([hist[i][2] - W[i] for i in (0, 1)]); sh = avg([W[i] / hist[i][2] for i in (0, 1)])
    for fn, fb in {"last 2": O["last 2", "metal, antimony"], "steady rate": r2, "best without company": O["half last 8, half year ago", "metal, whole"]}.items():
        X[f"7 company less other of last 2, else {fn}"] = G - oth if G else fb; X[f"7 company x share of last 2, else {fn}"] = G * sh if G else fb; X[f"7 company less other, else {fn}"] = G - (hist[0][2] - W[0]) if G else fb
    al = list(O.values()); me = [v for k, v in O.items() if k[1].startswith("metal, ") and "company" not in k[1]]; X.update({"8 middle of all": st.median(al), "8 average of all": avg(al), "8 middle, metal price": st.median(me), "8 average, metal price": avg(me)})
    return X

res = {r["half"]: dt.date.fromisoformat(r["results"]) for r in csv.DictReader(open(H / "dates.csv"))}; rows = []
for n in range(20):
    p = prev((2026, 1), 19 - n); late = p < (2021, 1); hist = history(p); q = prev(p); fo = "new" if p >= (2018, 2) else "old"; o = own(p, fo); a, r = hist[0][:2]; lead = (res[f"{p[0]}H{p[1]}"] - (dt.date(p[0], 6, 30) if p[1] == 1 else dt.date(p[0], 12, 31))).days - 48
    five = lambda g: tonne("81", M6(g)[:5], late); O = guess(p, hist)
    rows.append(dict(p=p, y=o[0] + o[1], f=a * E(p, late) / E(q, late) + r, b2=a * E(p, late, six=False) / E(q, late, six=False) + r, b4=hist[1][0] * E(p, late) / E(prev(p, 2), late) + hist[1][1], O=O, O5=guess(p, hist, five), lead=lead, hist=hist))
C = [r for r in rows if not 2020 <= r["p"][0] <= 2023]; assert len(C) == 12 and min(r["lead"] for r in rows) >= 5
old = {r["half"]: r for r in csv.DictReader(open(D / "out_periods.csv"))}; z = [(r, old[f"{r['p'][0]}H{r['p'][1]}"]) for r in rows]
print("largest gap to the tester's forecasts and figures, thousand euros: ours %.1f, figure %.1f" % (max(abs(r["f"] - float(v["OURS"])) for r, v in z), max(abs(r["y"] - float(v["actual"])) for r, v in z)), "| leads in days", sorted(r["lead"] for r in C), "| easy guesses", len(C[0]["O"]))
def miss(f, m, Q=C): e = [abs(f(r) - r["y"]) for r in Q]; return 100 * (avg([x / r["y"] for x, r in zip(e, Q)]) if m == 1 else sum(e) / sum(r["y"] for r in Q))
def word(w, l, a, b, n=12): up = lambda w, l: w / n >= .7 and l >= 5 and a < b; return ("caution (bar met, capped)" if up(w - 1, l - 1) else "caution (one flipped win)") if up(w, l) else "caution" if a <= .9 * b and 2 * w >= n else "skip"
def show(tag, g, m, f=lambda r: r["f"]): w = [abs(f(r) - r["y"]) < abs(g(r) - r["y"]) for r in C]; a, b = miss(f, m), miss(g, m); print(f"  {tag:<66}{sum(w):>2} of 12, last 8 {sum(w[-8:])}  {a:5.2f}% v {b:5.2f}%  {word(sum(w), sum(w[-8:]), a, b)}")
def hardest(ok, m, key="O", Q=C):
    ks = sorted((k for k in C[0]["O"] if ok(k)), key=lambda k: miss(lambda r: r[key][k], m, Q)); a = ks[0]; b = next(k for k in ks if k[0] != a[0]); duo = lambda r: (r[key][a] + r[key][b]) / 2; one = lambda r: r[key][a]
    return (duo, f"two: {a} + {b}") if miss(duo, m, Q) < miss(one, m, Q) else (one, str(a))
co = lambda k: "company" in k[1]; cu = lambda k: any(s in k[1] for s in ("metal", "oxide", "other makers", "exports"))
read = {"A whole list (the verdict)": lambda k: True, "B without company forecasts": lambda k: not co(k), "C without customs records": lambda k: not cu(k), "D without both": lambda k: not co(k) and not cu(k)}
for m in (1, 2):
    print(f"\nmeasure {m}: {'share of the half-year itself' if m == 1 else 'share of the average half-year'}")
    for t, ok in read.items(): g, n = hardest(ok, m); show(t, g, m); print("       ", n)
    if "extra" not in sys.argv: continue
    g, n = hardest(lambda k: True, m, "O5"); show("E sixth month of metal price late, easy guesses only", g, m); show("E sixth month late on both sides", g, m, lambda r: r["b2"])
    pick = [(r, hardest(lambda k: True, m, Q=[s for s in C if s is not r])[0](r)) for r in C]; d = {r["p"]: v for r, v in pick}; show("F hardest chosen on the other 11", lambda r: d[r["p"]], m)
    for r in rows: r.setdefault("X", extra(r["p"], r["hist"], r["O"]))
    print("  extra simple forecasts:", len(C[0]["X"]), "| miss less than ours:", sum(miss(lambda r: r["X"][k], m) < miss(lambda r: r["f"], m) for k in C[0]["X"]), "| give skip alone:", sum(word(sum(w := [abs(r["f"] - r["y"]) < abs(r["X"][k] - r["y"]) for r in C]), sum(w[-8:]), miss(lambda r: r["f"], m), miss(lambda r: r["X"][k], m)) == "skip" for k in C[0]["X"]))
    done = set()
    for k in sorted(C[0]["X"], key=lambda k: miss(lambda r: r["X"][k], m)):
        if k[0] not in done: done.add(k[0]); show("best of " + k, lambda r: r["X"][k], m)
    g, n = hardest(lambda k: True, m); show("year ago x exports v hardest (shorter form)", g, m, lambda r: r["b4"])

if "extra" in sys.argv:      # checks added after the extras were scored; they cannot change the verdict
    rank = ["skip", "caution", "caution (one flipped win)", "caution (bar met, capped)"]; both = []; alone = []
    for m in (1, 2):
        v = []
        for s in C:
            Q = [r for r in C if r is not s]; g = hardest(lambda k: True, m, Q=Q)[0]; w = [abs(r["f"] - r["y"]) < abs(g(r) - r["y"]) for r in Q]; v.append(word(sum(w), sum(w[-8:]), miss(lambda r: r["f"], m, Q), miss(g, m, Q), 11))
        both.append(v); alone.append(sum(word(sum(w := [abs(r["f"] - r["y"]) < abs(r["O"][k] - r["y"]) for r in C]), sum(w[-8:]), miss(lambda r: r["f"], m), miss(lambda r: r["O"][k], m)) == "skip" for k in C[0]["O"]))
    low = [min(a, b, key=rank.index) for a, b in zip(*both)]; print("\nleaving out each half-year in turn and choosing the hardest guess again (eleven are too few for a verdict): lower word skip", low.count("skip"), "of 12; first measure alone", both[0].count("skip"), "; second", both[1].count("skip"))
    print("listed guesses that give skip on their own, first and second measure:", alone, "of", len(C[0]["O"]))
    a, b = ([tonne("81", M6(g), g < (2021, 1)) for g in [prev((2026, 1), n) for n in range(21)]], [E(g, g < (2021, 1)) for g in [prev((2026, 1), n) for n in range(21)]]); c = [(x / y - 1, u / v - 1) for x, y, u, v in zip(a, a[1:], b, b[1:])]
    print("change on the half-year before, metal price against Belgian oxide exports, 20 half-years: correlation %.2f" % st.correlation(*zip(*c)))
