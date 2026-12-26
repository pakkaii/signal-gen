"""Independent review, 26 December 2026. Own code, written from frozen_choices.json; imports nothing from score.py.
Everything from section 4 on was made after the freeze: it can lower a verdict or explain it, never raise it."""
import csv, datetime as dt, itertools, json, math, pathlib, re, statistics as st, warnings
import openpyxl
warnings.filterwarnings("ignore")
H = pathlib.Path(__file__).resolve().parent
FZ = json.loads((H / "frozen_choices.json").read_text("utf8"))
iq = lambda q: int(q[:4]) * 4 + int(q[5]) - 1
qi = lambda n: f"{n // 4}Q{n % 4 + 1}"
first = lambda n: dt.date(n // 4, n % 4 * 3 + 1, 1)
day = dt.date.fromisoformat

# ---- 1. inputs, read again
print("1. INPUTS READ AGAIN")
wb = openpyxl.load_workbook(H / "data/pama/five-years-12.xlsx", read_only=True, data_only=True)
mon = "jan feb mar apr may jun jul aug sep oct nov dec".split(); made, sold = {}, {}
for ws in wb.worksheets:
    rows = [list(r) for r in ws.iter_rows(values_only=True)]; y = int(ws.title[:4])
    cols = next({mon.index(str(c).strip()[:3].lower()) + 1: j for j, c in reversed(list(enumerate(r))) if isinstance(c, str) and "'" in c and c.strip()[:3].lower() in mon}
                for r in rows if sum(isinstance(c, str) and "'" in c and c.strip()[:3].lower() in mon for c in r) >= 12)
    k = next(k for k, r in enumerate(rows) if any(isinstance(c, str) and "massey" in c.lower() for c in r))
    for m, j in cols.items():
        n = (y + (m < 7)) * 12 + m - 1
        if isinstance(rows[k][j], (int, float)): made[n], sold[n] = rows[k][j], rows[k + 1][j]
for r in csv.DictReader(open(H / "data/units.csv")):
    n = int(r["month"][:4]) * 12 + int(r["month"][5:]) - 1
    if "PDF" in r["source"]: made[n], sold[n] = int(r["made"]), int(r["sold"])
    elif (made[n], sold[n]) != (int(r["made"]), int(r["sold"])): print("  DIFFERS from data/units.csv:", r["month"], "workbook", made[n], sold[n], "| tester", r["made"], r["sold"], "(the tester took the year's total for July 2008)")
print("  months:", len(made), "| every other month equal to data/units.csv")
tot = lambda d, n: sum(d[3 * n + i] for i in range(3)) if all(3 * n + i in d for i in range(3)) else None
rev = {iq(r["quarter"]): (float(r["net_sales_000"]), day(r["authorised"])) for r in csv.DictReader(open(H / "data/revenue.csv"))}
# each quarter's figure must be printed again as the comparative one year later (its own file and the next year's file)
txt = {q: re.sub(r"[ ,]", "", (H / f"data/txt/{qi(q)}.txt").read_text("utf8", "replace")) for q in rev}
src = re.findall(r"^(?:T = .*\n)?(?:for l in \"\"\")?(\d{4}Q\d) (\S+) (\S+) (\d{4}-\d\d-\d\d)", (H / "make_revenue.py").read_text("utf8"), re.M)
own = later = tried = 0; gone = []
for q, a, c, d in src:
    x = (a if a != "-" else c).replace(",", ""); n = iq(q); own += x in txt[n]
    if x not in txt[n]: gone.append(q + " own")
    if n + 4 in txt:
        tried += 1; hit = x in txt[n + 4] or str(round(int(x) / 1000)) in txt[n + 4]; later += hit
        if not hit: gone.append(q + " a year later")
print(f"  figure found in its own file: {own} of {len(src)}; printed again a year later: {later} of {tried}; not found: {gone}")
C2 = {}
for q, a, c, d in src: v = float(c.replace(",", "")); C2[iq(q)] = v / 1000 if len(c.replace(",", "")) > 7 else v
bad = [qi(n) for n in rev if n % 4 != 2 and n - 1 in C2 and abs(C2[n] - C2[n - 1] - rev[n][0]) > 1.5]
print("  total less the total before = the quarter, except:", bad or "none")

# ---- 2. forecasts
STOPS = [(s["who"], day(s["first_day"]), day(s["last_day"]), s["source"]) for s in FZ["public_stops"]]
def openshare(n, who, stops):
    ds = [first(n) + dt.timedelta(i) for i in range((first(n + 1) - first(n)).days)]
    return sum(not any(w in who and a <= d <= b for w, a, b, _ in stops) for d in ds) / len(ds)
gm = lambda v: math.exp(st.fmean(map(math.log, v))); hm = lambda v: len(v) / sum(1 / x for x in v)
def make(n, cut, stops=STOPS, extra=False, fix=None):
    fd = first(n + 1).replace(day=cut); M = dict(made); M.update(fix or {})
    def S(k):
        v = rev.get(n - k)
        if v is None or v[1] >= fd: raise KeyError(k)
        return v[0]
    T = lambda d, k: tot(d, n - k)
    F = {}
    def add(name, fn):
        try: F[name] = fn()
        except (KeyError, TypeError, ZeroDivisionError): F[name] = None
    s4 = lambda: sum(S(k) for k in range(1, 5))
    add("MAIN", lambda: s4() / sum(T(M, k) for k in range(1, 5)) * T(M, 0))
    add("B sold", lambda: s4() / sum(T(sold, k) for k in range(1, 5)) * T(sold, 0))
    add("B yearago", lambda: S(4) * T(M, 0) / T(M, 4)); add("B last", lambda: S(1) * T(M, 0) / T(M, 1))
    for tag, who in (("", ()), ("|either", ("Bolan", "Millat")), ("|bolan", ("Bolan",))):
        o0 = openshare(n, who, stops); s = lambda k: S(k) / openshare(n - k, who, stops)
        av = lambda c, b=0: st.fmean([s(k + b) for k in range(1, c + 1)])
        se = lambda c: st.median([s(4) / av(c, 4), s(8) / av(c, 8)]); two = lambda: (s(4) + s(8)) / 2; g = lambda: s(1) / s(5)
        L = {"last": lambda: s(1), "yearago": lambda: s(4), "ya x growth": lambda: s(4) * g(), "last x season": lambda: s(1) * st.median([s(4 * y) / s(4 * y + 1) for y in (1, 2, 3)]),
             "2y": two, "2y x growth": lambda: two() * g(), "ya x growth4": lambda: s(4) * av(4) / av(4, 4), "half last+ya": lambda: (s(1) + s(4)) / 2,
             "half 4+ya": lambda: (av(4) + s(4)) / 2, "half 4+last": lambda: (av(4) + s(1)) / 2, "half 4+2y": lambda: (av(4) + two()) / 2}
        for c in (3, 4, 6): L[f"avg{c}"] = lambda c=c: av(c); L[f"avg{c} x season"] = lambda c=c: av(c) * se(c)
        if extra:
            for c in (2, 3, 4, 6, 8):
                v = lambda c=c: [s(k) for k in range(1, c + 1)]
                L[f"+median{c}"] = lambda v=v: st.median(v()); L[f"+geo{c}"] = lambda v=v: gm(v()); L[f"+harm{c}"] = lambda v=v: hm(v())
            L["+avg8"] = lambda: av(8); L["+geo last,ya"] = lambda: gm([s(1), s(4)]); L["+geo last,ya,2y"] = lambda: gm([s(1), s(4), s(8)])
            L["+third last,ya,avg4"] = lambda: (s(1) + s(4) + av(4)) / 3; L["+lower of last,ya"] = lambda: min(s(1), s(4))
        for k, f in L.items(): add("A " + k + tag, lambda f=f: f() * o0)
    return F
def table(cut=12, lead=5, **kw):
    R = []
    for n in sorted(rev):
        F = make(n, cut, **kw)
        if None in [v for k, v in F.items() if not k[:3] == "A +"]: continue
        R.append(dict(n=n, y=rev[n][0], F=F, lead=(rev[n][1] - first(n + 1).replace(day=cut)).days))
    return R, [r for r in R if r["lead"] >= lead and r["n"] // 4 not in range(2020, 2024)]
CAP = [None]
def e(r, k): x = abs(r["F"][k] / r["y"] - 1) * 100; return min(x, CAP[0]) if CAP[0] else x
mu = lambda R, k: st.fmean(e(r, k) for r in R); med = lambda R, k: st.median(e(r, k) for r in R); w = lambda R, k, h: sum(e(r, k) < e(r, h) for r in R)
fam = lambda R: [k for k in R[0]["F"] if k[0] == "A" and all(r["F"][k] is not None for r in R)]
hard = lambda R, ks=None: min(ks or fam(R), key=lambda k: mu(R, k))
def bar(R, h, small=False):
    a, b, c = mu(R, "MAIN"), mu(R, h), w(R, "MAIN", h)
    if c >= .7 * len(R) and w(R[-8:], "MAIN", h) >= 5 and a < b: return "worth building"
    return ("caution" if c >= .5 * len(R) and a <= .9 * b else "skip") + (" (under 12 quarters, rule applied anyway)" if len(R) < 12 else "")
def show(t, R, h=None, k="MAIN"):
    h = h or hard(R); print(f"  {t:52} {w(R, k, h):2d}/{len(R)}  mean {mu(R, k):5.1f} v {mu(R, h):5.1f}  middle {med(R, k):5.1f} v {med(R, h):5.1f}  {bar(R, h) if k == 'MAIN' else ''}  [{h}]")

print("\n2. THE FROZEN SCORE, REBUILT")
ALL, C = table(); h = hard(C); show("counted", C); show("last 8, same rival", C[-8:], h); show("last 8, hardest on the last 8", C[-8:]); show("before the last 8", C[:-8]); show("all quarters", ALL, h)
seen = {iq(q) for q in FZ["lined_up_on_22_December"]}
show("without the 12 seen", [r for r in C if r["n"] not in seen], h); show("without the 12 seen, hardest picked again", [r for r in C if r["n"] not in seen]); show("neither seen nor last 8, picked again", [r for r in C[:-8] if r["n"] not in seen])
for k in ("B sold", "B yearago", "B last"): show("shorter form " + k, C, k)

print("\n3. IS THE GAIN CARRIED BY A FEW QUARTERS?")
gain = sorted(C, key=lambda r: e(r, "MAIN") - e(r, h)); total = sum(e(r, h) - e(r, "MAIN") for r in C)
print(f"  gain in mean miss {total / len(C):.1f} points; share from the best quarters:", ", ".join(f"{qi(r['n'])} {(e(r, h) - e(r, 'MAIN')) / total:.0%}" for r in gain[:6]))
for k in range(1, 13): show(f"drop the {k} quarters that help us most: +{qi(gain[k - 1]['n'])}", [r for r in C if r not in gain[:k]])
worst = sorted(C, key=lambda r: -e(r, h))
for k in (1, 2, 3, 4, 5, 6, 8, 10): show(f"drop the rival's {k} worst", [r for r in C if r not in worst[:k]])
both = sorted(C, key=lambda r: -max(e(r, h), e(r, "MAIN")))
for k in (2, 4, 6, 8): show(f"drop the {k} worst by either forecast", [r for r in C if r not in both[:k]])
for c in (100, 75, 50, 40, 30): CAP[0] = c; show(f"misses capped at {c}%", C); show(f"  last 8 capped at {c}%, the rival of the line above", C[-8:], hard(C))
CAP[0] = None
norm = [r for r in C if .75 <= tot(made, r["n"]) / (sum(tot(made, r["n"] - k) for k in range(1, 5)) / 4) <= 1.25]
show("output within 25% of its last-four average", norm); show("output further away than that", [r for r in C if r not in norm])
low = [r for r in C if tot(made, r["n"]) / (sum(tot(made, r["n"] - k) for k in range(1, 5)) / 4) < .75]; show("  of these: output fell over 25%", low); show("  of these: output rose over 25%", [r for r in C if r not in norm and r not in low])
g = {}
for r in C: R = [x for x in C if x is not r]; g.setdefault(bar(R, hard(R)), []).append(qi(r["n"]))
print("  one quarter out at a time:", {k: len(v) for k, v in g.items()})
g = {}
for a, b in itertools.combinations(range(len(C)), 2): R = [x for i, x in enumerate(C) if i not in (a, b)]; g[bar(R, h)] = g.get(bar(R, h), 0) + 1
print("  two quarters out at a time (same rival):", g)
for s in range(0, len(C) - 7, 8): show(f"block {qi(C[s]['n'])} to {qi(C[min(s + 7, len(C) - 1)]['n'])}", C[s:s + 8], h)
print("  8-quarter runs that would pass the caution rule (same rival):", sum(bar(C[s:s + 8], h)[:4] != "skip" for s in range(len(C) - 7)), "of", len(C) - 7)

print("\n4. HARDER RIVALS WITHOUT A TRACTOR COUNT (not frozen)")
XA, X = table(extra=True); assert [r["n"] for r in X] == [r["n"] for r in C]
old = [k for k in fam(X) if "+" not in k[:3]]; new = [k for k in fam(X) if k[:3] == "A +"]
for k in sorted(new, key=lambda k: mu(X, k))[:8]: show("new average", X, k); show("  its last 8", X[-8:], k)
allk = old + new; best = []
for a, b in itertools.combinations(allk, 2):
    m = st.fmean(abs((r["F"][a] + r["F"][b]) / 2 / r["y"] - 1) * 100 for r in X); best.append((m, a, b))
best.sort(); print("  best of", len(best), "half-and-half pairs, picked with hindsight:")
for m, a, b in best[:3]:
    for r in XA: r["F"]["A pair"] = (r["F"][a] + r["F"][b]) / 2 if r["F"][a] and r["F"][b] else None
    show(f"{a[2:]} + {b[2:]}", X, "A pair"); show("  its last 8", X[-8:], "A pair")
of = [k for k in old]; m = min(((st.fmean(abs((r["F"][a] + r["F"][b]) / 2 / r["y"] - 1) * 100 for r in X)), a, b) for a, b in itertools.combinations(of, 2))
for r in X: r["F"]["A pair"] = (r["F"][m[1]] + r["F"][m[2]]) / 2
show(f"named rivals only: {m[1][2:]} + {m[2][2:]}", X, "A pair")
# no hindsight: each quarter uses whichever named rival had the smallest average miss so far
for i, r in enumerate(XA):
    past = XA[:i]; r["F"]["A best so far"] = r["F"][min(old, key=lambda k: mu(past, k))] if i >= 4 else r["F"]["A half last+ya|either"]
    f = [p["y"] / p["F"][h] for p in past]; r["F"]["A hardest, own bias removed"] = r["F"][h] * (st.median(f) if i >= 4 else 1)
for k in ("A best so far", "A hardest, own bias removed"): show(k[2:], X, k); show("  its last 8", X[-8:], k)
print("  shading the hardest rival down by a fixed share (hindsight; low forecasts are punished less by a percent miss):")
for z in (.9, .85, .8, .75, .7):
    for r in XA: r["F"]["A shade"] = r["F"][h] * z; r["F"]["MAINs"] = r["F"]["MAIN"] * z
    show(f"rival x {z}, ours unchanged", X, "A shade"); print(f"      ours shaded the same way: {mu(X, 'MAINs'):.1f}, wins {w(X, 'MAINs', 'A shade')}")

print("\n5. SALES-TAX DATES (Bolan's own reviews; all in force before the forecast date)")
# +1 a rise began to bite in the quarter, -1 a cut did. Mid-March 2011: first full quarter is April-June 2011
TAX = {"2011Q2": 1, "2012Q1": -1, "2013Q1": 1, "2014Q1": 1, "2014Q3": -1, "2016Q3": -1}
TX = {iq(k): v for k, v in TAX.items()}
state = lambda n: next((TX[n - j] for j in range(3) if n - j in TX), 0)       # the change is felt for three quarters
for r in XA:
    s = state(r["n"]); f = [p["y"] / p["F"][h] for p in XA if p["n"] < r["n"] and state(p["n"]) == s != 0]
    r["F"]["A tax learned"] = r["F"][h] * (st.median(f) if f else 1)
show("tax effect learned from earlier changes", X, "A tax learned"); show("  its last 8", X[-8:], "A tax learned")
grid = [z / 20 for z in range(4, 41)]
def fit(sg): R = [r for r in X if state(r["n"]) == sg]; return min(grid, key=lambda z: st.fmean(abs(r["F"][h] * z / r["y"] - 1) for r in R))
up, dn = fit(1), fit(-1)
for r in XA: r["F"]["A tax fitted"] = r["F"][h] * {1: up, -1: dn, 0: 1}[state(r["n"])]
show(f"tax effect fitted with hindsight ({up}, {dn})", X, "A tax fitted")
show("quarters outside the tax windows", [r for r in C if not state(r["n"])]); show("quarters inside them", [r for r in C if state(r["n"])])

print("\n6. DAY THE COUNT APPEARS")
for d in (10, 12, 14, 15, 16, 17, 18, 20):
    _, R = table(cut=d); show(f"day {d}, five days' lead", R); show("  its last 8", R[-8:], hard(R))
_, R = table(cut=15); print("  lost on the 15th:", [qi(r["n"]) for r in C if r["n"] not in {x["n"] for x in R}])

print("\n7. STOPS KNOWN ONLY FROM SEARCH SUMMARIES")
s1 = [s for s in STOPS if "search summary only" not in s[3]]
s2 = [(a, b, dt.date(2019, 1, 13) if c == dt.date(2019, 1, 20) else c, d) for a, b, c, d in STOPS if not d.startswith("search summary only")]
s2 = [(a, dt.date(2024, 9, 1) if b == dt.date(2024, 8, 22) else b, c, d) for a, b, c, d in s2]
print("  removed whole:", [(a, str(b)) for a, b, c, d in STOPS if d.startswith("search summary only")])
for t, s in (("whole stops removed", s2), ("no stops at all", []), ("stops of 2024 and 2025 only", [x for x in STOPS if x[1].year >= 2024])):
    _, R = table(stops=s); show(t, R); show("  its last 8", R[-8:], hard(R))

print("\n8. OTHER CHECKS")
print("  the July 2008 slip touches only the four-quarter windows of 2008Q4 to 2009Q3; first scored quarter", qi(ALL[0]["n"]))
spt = {n: rev[n][0] / tot(made, n) for n in rev}; v = list(spt.values())
print(f"  sales per tractor made, Rs thousand, July 2008 mended: {min(v):.0f} ({qi(min(spt, key=spt.get))}) to {max(v):.0f} ({qi(max(spt, key=spt.get))}); average change from quarter to quarter {100 * st.fmean(abs(b / a - 1) for a, b in zip(v, v[1:])):.0f}%")
R = []
for n in range(iq("2009Q4"), iq("2011Q1")):
    F = make(n, 12); k = h; ok = F["MAIN"] and F[k]
    if ok: R.append(dict(n=n, y=rev[n][0], F=F, lead=(rev[n][1] - first(n + 1).replace(day=12)).days))
show("early quarters dropped only for lack of rival history", R, h); show("counted plus those", R + C, h); print("   ", [qi(r["n"]) for r in R])
b = [r for r in C if e(r, "MAIN") <= 10]; print(f"  our miss: within 10% in {len(b)} of {len(C)}, over 20% in {sum(e(r, 'MAIN') > 20 for r in C)}, over 30% in {sum(e(r, 'MAIN') > 30 for r in C)}; rival within 10% in {sum(e(r, h) <= 10 for r in C)}, over 50% in {sum(e(r, h) > 50 for r in C)}, ours over 50% in {sum(e(r, 'MAIN') > 50 for r in C)}")
print("  rival's misses over 50%:", [(qi(r["n"]), round(e(r, h)), round(e(r, "MAIN"))) for r in worst if e(r, h) > 50])
# direction against last year and last quarter, ours against the rival's
for t, k in (("a year ago", 4), ("last quarter", 1)):
    dr = lambda f: sum((r["F"][f] - rev[r["n"] - k][0]) * (r["y"] - rev[r["n"] - k][0]) > 0 for r in C); print(f"  right direction against {t}: ours {dr('MAIN')}, hardest rival {dr(h)}, always the commoner side {max(sum(r['y'] > rev[r['n'] - k][0] for r in C), sum(r['y'] < rev[r['n'] - k][0] for r in C))} of {len(C)}")
p = sum(math.comb(47, i) for i in range(29, 48)) / 2 ** 47; print(f"  chance of 29 or more of 47 by coin toss: {p:.0%}")
print("  signed error, middle:", round(st.median((r['F']['MAIN'] / r['y'] - 1) * 100 for r in C), 1), "ours;", round(st.median((r['F'][h] / r['y'] - 1) * 100 for r in C), 1), "rival")
print("  last 8 without 2025Q3:"); show("", [r for r in C[-8:] if qi(r["n"]) != "2025Q3"], h)
print("  last 8 without 2024Q4:"); show("", [r for r in C[-8:] if qi(r["n"]) != "2024Q4"], h)
r = next(r for r in C if qi(r["n"]) == "2025Q3"); print("  2025Q3, hardest rival with and without the shut-down step:", round(e(r, h)), round(e(r, "A half last+ya")), "| ours", round(e(r, "MAIN")))
R = [r for r in C if low.count(r)]; print("  quarters with output over 25% down:", [(qi(r["n"]), round(e(r, "MAIN")), round(e(r, h))) for r in R]); show("  same, frozen hardest rival", R, h); show("  output over 25% up, frozen hardest rival", [r for r in C if r not in norm and r not in low], h); show("  output within 25%, frozen hardest rival", norm, h)
av4 = lambda r: st.fmean(rev[r["n"] - k][0] for k in range(1, 5)); hi = [r for r in C if r not in norm and r not in low]
print(f"  as a warning light: output over 25% under its last-four average {len(low)} times, sales then under their own last-four average {sum(r['y'] < av4(r) for r in low)} times, by over 10% {sum(r['y'] < .9 * av4(r) for r in low)}; output over 25% above {len(hi)} times, sales above {sum(r['y'] > av4(r) for r in hi)}; other quarters: sales under in {sum(r['y'] < av4(r) for r in norm)} of {len(norm)}")
sd = lambda R, k: sum((r["F"][k] - av4(r)) * (r["y"] - av4(r)) > 0 for r in R)
nm = [k for k in fam(C) if "4" not in k or "season" in k]; bk = max(nm, key=lambda k: sd(C, k))
print(f"  right side of the last-four average: ours {sd(C, 'MAIN')} of {len(C)}, frozen hardest rival {sd(C, h)}, year ago alone {sd(C, 'A yearago')}, best named rival {sd(C, bk)} [{bk}]; in the {len(low) + len(hi)} big moves: ours {sd(low + hi, 'MAIN')}, rival {sd(low + hi, h)}, best named {max(sd(low + hi, k) for k in nm)}")
