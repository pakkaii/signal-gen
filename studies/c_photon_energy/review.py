"""Independent review, 26 December 2026. Own code: nothing imported from the tester's scripts.
Reads the raw sunshine files, the local reported table (checked against the reports separately) and, for days missing,
daily sunshine of four stations. Prints scores only: no monthly company figure, no signed miss of a single month."""
import calendar, csv, itertools, json, math, pathlib, random, re, statistics as st, subprocess, sys
import numpy as np
sys.stdout.reconfigure(encoding="utf-8")
H = pathlib.Path(__file__).resolve().parent; D = H / "data"
FZ = json.load(open(H / "frozen_choices.json", encoding="utf8"))
nd = lambda k: calendar.monthrange(*k)[1]
def sh(k, n): i = k[0] * 12 + k[1] - 1 - n; return (i // 12, i % 12 + 1)
K = lambda s: (int(s[:4]), int(s[5:7])); S_ = lambda k: f"{k[0]}-{k[1]:02d}"
warm = lambda k: 4 <= k[1] <= 9

# ---------- 1. sunshine index from the raw files
WT = {"11628": 2354, "11546": 3676, "11692": 1231, "11723": 1296, "11710": 1136, "11518": 2998, "11774": 2305}
EXTRA = ["11406", "11603", "11502", "11782", "11652", "11450", "11509"]
def monthly(w):
    o = {}
    for v in json.load(open(D / f"sun/h_{w}.json", encoding="utf8"))["data"]["data"]["values"]:
        if v[1] == "SSV" and v[5] == "SUM" and v[6] not in ("", None): o[(int(v[2]), int(v[3]))] = float(v[6]) / nd((int(v[2]), int(v[3])))
    for m in range(1, 12):
        f = D / f"sun/r_{w}_{m:02d}.json"
        if f.exists():
            for v in json.load(open(f, encoding="utf8"))["data"]["data"]["values"]:
                if v[1] == "SSV" and "SUM" in v: o.setdefault((2026, m), float(v[v.index("SUM") + 1]) / nd((2026, m)))
    return o
SUN = {w: monthly(w) for w in [*WT, *EXTRA]}
def normal(w, k, n=10): v = [SUN[w][(y, k[1])] for y in range(k[0] - n, k[0]) if (y, k[1]) in SUN[w]]; return sum(v) / len(v) if len(v) >= .7 * n else None
def index(wt, n=10, change=None):
    o = {}
    for k in ((y, m) for y in range(2012, 2027) for m in range(1, 13)):
        a = b = 0
        for w, c in wt.items():
            q = normal(w, k, n)
            if k in SUN[w] and q: s = SUN[w][k] if change is None else change(w, k, SUN[w][k], q); a += c * s; b += c * q
        if b: o[k] = a / b
    return o
X = index(WT); TS = {K(r["month"]): float(r["sun_over_normal"]) for r in csv.DictReader(open(H / "signal.csv"))}
print("1. SUNSHINE INDEX rebuilt from raw files: months", len(X), "| largest gap to signal.csv", f"{max(abs(X[k] - TS[k]) for k in TS):.5f}")

# ---------- 2. reported output
R = {K(r["month"]): r for r in csv.DictReader(open(D / "figures.csv", encoding="utf8"))}
RAW = {K(r["month"]): r for r in csv.DictReader(open(D / "figures_raw.csv", encoding="utf8"))}
CAP = {k: float(r["kwp"]) for k, r in R.items()}; Y = {k: float(r["prod"]) / CAP[k] / nd(k) for k, r in R.items()}; PJ = {k: float(r["proj"]) / CAP[k] / nd(k) for k, r in R.items()}
num = lambda s: float(s.strip("%").replace(",", "."))
b1 = [k for k, r in RAW.items() if abs(num(r["pcts"].split("|")[0]) - (int(r["prod"]) / int(r["proj"]) - 1) * 100) > .11]
b2 = [k for k, r in RAW.items() if k[1] > 1 and sh(k, 1) in RAW and int(r["ytd_prod"]) != int(RAW[sh(k, 1)]["ytd_prod"]) + int(r["prod"])]
print("2. REPORTED TABLE:", len(RAW), "reports; result/projection off its printed percentage:", len(b1), "| year-to-date not equal to last one plus this month:", len(b2),
      f"(largest {max([abs(int(RAW[k]['ytd_prod']) - int(RAW[sh(k,1)]['ytd_prod']) - int(RAW[k]['prod'])) / int(RAW[k]['prod']) for k in b2] or [0]):.2%} of the month)")

# ---------- 3. forecasts, own code. Each takes a cut copy of the data, so nothing later can enter
def same(y, k, n=99): v = [y[(q, k[1])] for q in range(k[0] - 1, 2012, -1) if (q, k[1]) in y][:n]; return sum(v) / len(v) if v else None
def fit(y, x, k, base, grp=warm, lo=8):
    n = d = c = 0
    for q in y:
        if q < k and q in x and (grp is None or grp(q) == grp(k)):
            b = base({z: v for z, v in y.items() if z < q}, q)
            if b: n += (x[q] - 1) * (y[q] / b - 1); d += (x[q] - 1) ** 2; c += 1
    return n / d if c >= lo else None
def trail(y, k):
    q = [sh(k, i) for i in range(1, 13)]; q = [z for z in q if z in y]
    return PJ[sh(k, 12)] * sum(y[z] * nd(z) for z in q) / sum(PJ[z] * nd(z) for z in q) if len(q) >= 10 and sh(k, 12) in PJ else None
def go(base, x=None, grp=warm, lo=8):
    def f(k):
        y = {z: v for z, v in Y.items() if z < k}; b = base(y, k)
        if b is None: return None
        if x is None: return b * CAP[sh(k, 1)] * nd(k)
        s = fit(y, {z: v for z, v in x.items() if z <= k}, k, base, grp, lo)
        return b * (1 + s * (x[k] - 1)) * CAP[sh(k, 1)] * nd(k)
    return f
ALL = [k for k in sorted(Y) if k >= (2016, 1)]; CNT = [k for k in ALL if not 2020 <= k[0] <= 2023 and k != (2026, 9)]
ACT = {k: float(R[k]["prod"]) for k in ALL}
def C(f): return {k: f(k) for k in ALL}
def miss(F, ks): return sum(abs(F[k] / ACT[k] - 1) for k in ks) / len(ks)
def wins(F, G, ks): return sum(abs(F[k] - ACT[k]) < abs(G[k] - ACT[k]) for k in ks)
def bar(F, G, ks=CNT):
    w, n, l, a, b = wins(F, G, ks), len(ks), wins(F, G, ks[-8:]), miss(F, ks), miss(G, ks)
    return "worth building" if w / n >= .7 and l >= 5 and a < b else "caution" if a <= .9 * b and w / n >= .5 else "skip"
def line(t, F, G, ks=CNT): print(f"   {t}: {wins(F, G, ks)} of {len(ks)}; {miss(F, ks):.2%} against {miss(G, ks):.2%}")
MAIN, USUAL, SHORT = C(go(trail, X)), C(go(same)), C(go(same, X))
early = [k for k in CNT if k[0] < 2020]; late = [k for k in CNT if k[0] > 2023]; mid = [k for k in ALL if 2020 <= k[0] <= 2023]
print("3. FIXED FORMULA against the average of all same months (hardest without sunshine)")
for t, ks in (("counted", CNT), ("last 8", CNT[-8:]), ("2016 to 2019", early), ("2024 on", late)): line(t, MAIN, USUAL, ks)
print("   word:", bar(MAIN, USUAL), "| months taken out one at a time:", dict((w, sum(bar(MAIN, USUAL, [q for q in CNT if q != k]) == w for k in CNT)) for w in ("skip", "caution", "worth building")),
      f"| caution needs {0.9 * miss(USUAL, CNT):.1%}")
print("4. SHORTER FORM (usual month x learned sunshine), same rival")
for t, ks in (("counted", CNT), ("last 8", CNT[-8:]), ("2016 to 2019", early), ("2024 on", late), ("2020 to 2023, not counted", mid), ("April to September", [k for k in CNT if warm(k)]), ("October to March", [k for k in CNT if not warm(k)])): line(t, SHORT, USUAL, ks)
yrs = {y: miss(SHORT, [k for k in CNT if k[0] == y]) for y in (2016, 2017, 2018, 2019, 2024, 2025, 2026)}; print("   miss by year:", {y: f"{v:.1%}" for y, v in yrs.items()})
print("   the bar's word, had it been the fixed one (it was not):", bar(SHORT, USUAL), "| without any one month:", {bar(SHORT, USUAL, [q for q in CNT if q != k]) for k in CNT})
sl = {k: fit({z: v for z, v in Y.items() if z < k}, X, k, same) for k in CNT}
for g, t in ((True, "Apr-Sep"), (False, "Oct-Mar")): v = [sl[k] for k in CNT if warm(k) == g]; print(f"   learned effect {t}: {min(v):.2f} to {max(v):.2f}, newest {v[-1]:.2f}; earlier months behind the first one: {sum(1 for q in Y if q < [k for k in CNT if warm(k) == g][0] and warm(q) == g and same({z: v for z, v in Y.items() if z < q}, q))}")

for k in ((2026, 12), (2027, 4)): print(f"   effect to use live, {'Oct-Mar' if not warm(k) else 'Apr-Sep'}: {fit(Y, X, k, same):.3f}")

# ---------- 5. leak tests: change the future and see whether any forecast moves
rng = random.Random(1); keep = dict(Y), dict(X); bad = 0
for k in CNT:
    Y.clear(); Y.update({z: v if z < k else v * rng.uniform(.3, 3) for z, v in keep[0].items()})
    X2 = {z: v if z <= k else v * rng.uniform(.3, 3) for z, v in keep[1].items()}
    bad += abs(go(same, X2)(k) / SHORT[k] - 1) > 1e-9
Y.clear(); Y.update(keep[0])
print("5. LEAK TEST: output from the month on, and sunshine after it, replaced by random numbers: forecasts that moved:", bad, "of", len(CNT))
def noisy(sd, r): return lambda w, k, s, q: s * (1 + r.gauss(0, sd))
for sd in (.02, .05, .10):
    o = [C(go(same, index(WT, change=noisy(sd, random.Random(i))))) for i in range(12)]
    print(f"   sunshine files altered at random by {sd:.0%} per station and month (stands in for later rewriting): miss {min(miss(F, CNT) for F in o):.1%} to {max(miss(F, CNT) for F in o):.1%}, wins {min(wins(F, USUAL, CNT) for F in o)} to {max(wins(F, USUAL, CNT) for F in o)}")

# ---------- 6. last days missing, real daily sunshine
f = D / "sun/daily_ssv.csv"; DAY = {}
for w, _, _, d, v, *r in csv.reader(open(f)):
    if v not in ("", "None"): DAY.setdefault((w, K(d)), {})[int(d[8:10])] = float(v)
have = sorted({w for w, _ in DAY}); W4 = {w: WT[w] for w in have}
chk = [abs(sum(v.values()) / nd(k) - SUN[w][k]) for (w, k), v in DAY.items() if k >= (2013, 5) and k in SUN[w] and len(v) == nd(k)]
print(f"6. LAST DAYS MISSING. Daily files for {len(have)} stations, {sum(W4.values()) / sum(WT.values()):.0%} of the plant size, to December 2025; daily sums equal the monthly value within 0.01 h a day in {sum(c < .011 for c in chk)} of {len(chk)}")
D25 = [k for k in CNT if k <= (2025, 12)]
for n in (0, 1, 2, 3, 5, 10):
    def cut(w, k, s, q): v = DAY.get((w, k)); return s if n == 0 or not v or len(v) < nd(k) else (sum(z for d, z in v.items() if d <= nd(k) - n) + n * q) / nd(k)
    x = index(W4, change=cut)
    # learning uses complete months; only the month being forecast is short
    full = index(W4); F = {k: go(same, {**full, k: x[k]})(k) for k in D25}
    print(f"   last {n:2} days set to normal: {wins(F, USUAL, D25)} of {len(D25)}; {miss(F, D25):.1%} against {miss(USUAL, D25):.1%} | 2016-19 {miss(F, early):.1%}, 2024-25 {miss(F, [k for k in D25 if k[0] > 2023]):.1%}")

# ---------- 7. harder rivals without sunshine, made after the score
def anom(y, k, n): v = [y[sh(k, i)] / b for i in range(1, n + 1) if sh(k, i) in y and (b := same({z: u for z, u in y.items() if z < sh(k, i)}, sh(k, i)))]; return sum(v) / len(v) if v else 1
RV = {"middle of all same months": lambda y, k: st.median([y[(q, k[1])] for q in range(2013, k[0]) if (q, k[1]) in y]),
      "usual month x half of the last 3 months' surprise": lambda y, k: same(y, k) * (1 + .5 * (anom(y, k, 3) - 1)),
      "usual month x half of the last 12 months' surprise": lambda y, k: same(y, k) * (1 + .5 * (anom(y, k, 12) - 1)),
      "usual month x last month's surprise, share learned": None,
      "same months, newer years weigh more": lambda y, k: sum(y[(q, k[1])] * .85 ** (k[0] - q) for q in range(2013, k[0]) if (q, k[1]) in y) / sum(.85 ** (k[0] - q) for q in range(2013, k[0]) if (q, k[1]) in y),
      "usual month, neighbours blended in": None}
def learned(y, k):
    p = [(anom(y, q, 1) - 1, y[q] / b - 1) for q in y if q >= (2014, 8) and (b := same({z: v for z, v in y.items() if z < q}, q))]
    return same(y, k) * (1 + sum(a * b for a, b in p) / sum(a * a for a, _ in p) * (anom(y, k, 1) - 1))
def ridge(y, k):       # weights of three simple forecasts learned from earlier months
    def v(q): z = {i: u for i, u in y.items() if i < q}; return [same(z, q), z.get(sh(q, 12)), PJ.get(sh(q, 12))]
    t = [(v(q), y[q]) for q in y if q >= (2014, 5)]; t = [(a, b) for a, b in t if None not in a]
    A = np.array([[i / b for i in a] for a, b in t]); lam = 1.0
    w = np.linalg.solve(A.T @ A + lam * np.eye(3), A.T @ np.ones(len(A)) + lam * np.array([1, 0, 0])); return float(np.dot(w, v(k)))
RV["usual month x last month's surprise, share learned"] = learned; del RV["usual month, neighbours blended in"]; RV["learned mix of usual month, last year and projection"] = ridge
def shape(y, k):       # last year's projection x how that calendar month usually came out against it
    v = [y[(q, k[1])] / PJ[(q, k[1])] for q in range(2013, k[0]) if (q, k[1]) in y]; return PJ[sh(k, 12)] * sum(v) / len(v)
RV["projection x that month's usual result against it"] = shape
print("7. HARDER RIVALS WITHOUT SUNSHINE (made after the score)"); O = {n: C(go(f)) for n, f in RV.items()}
for n, F in sorted(O.items(), key=lambda z: miss(z[1], CNT)): print(f"   {miss(F, CNT):.1%} | fixed formula closer in {wins(MAIN, F, CNT)} | shorter form closer in {wins(SHORT, F, CNT)}, last 8: {wins(SHORT, F, CNT[-8:])} | 2024 on: {miss(F, late):.1%}, {wins(SHORT, F, late)} of {len(late)} | {n}")

# ---------- 8. neighbours of the shorter form
print("8. NEIGHBOURS OF THE SHORTER FORM (they change nothing)")
nat = index({w: 1 for w in SUN})
last = lambda n: (lambda y, k: same(y, k, n))
NB = {"one effect all year": go(same, X, None, 16), "national sunshine": go(same, nat), "usual = last 5 years": go(last(5), X), "usual = last 3 years": go(last(3), X), "normal sunshine over 7 years": go(same, index(WT, 7)), "normal sunshine over 13 years": go(same, index(WT, 13)),
      **{f"without station {w}": go(same, index({z: c for z, c in WT.items() if z != w})) for w in WT}}
# usual output matched with the sunshine of those same years
def matched(k):
    def rel(q): v = [X_[(z, q[1])] for z in range(2013, q[0]) if (z, q[1]) in Y]; return X_[q] / (sum(v) / len(v)) if v else None
    x = {q: rel(q) for q in Y if q <= k}; return go(same, {q: v for q, v in x.items() if v})(k)
X_ = {k: sum(c * SUN[w][k] for w, c in WT.items() if k in SUN[w]) / sum(c for w, c in WT.items() if k in SUN[w]) for k in ((y, m) for y in range(2013, 2027) for m in range(1, 13)) if any(k in SUN[w] for w in WT)}
NB["normal sunshine = the same years as the usual output"] = matched
for n, f in NB.items(): F = C(f); print(f"   {miss(F, CNT):.1%}, {wins(F, USUAL, CNT)} of {len(CNT)}, last 8 {wins(F, USUAL, CNT[-8:])}; 2024 on {miss(F, late):.1%} | {n}")

# ---------- 9. nothing of the company's monthly output in committed files
vals = {f"{int(r[c])}" for r in RAW.values() for c in ("prod", "proj", "ytd_prod", "ytd_proj")}
hit = {}
def scan(t): return set(re.findall(r"\d{5,}", re.sub(r"(?<=\d)[,. ](?=\d{3}(?!\d))", "", t))) & vals
g = lambda *a: subprocess.run(["git", *a], cwd=H, capture_output=True).stdout.decode("utf8", "replace")
revs = g("log", "--format=%h", "--", ".").split()
for c in revs:
    for n in g("ls-tree", "-r", "--name-only", c, ".").split():
        if n != "requests_log.csv" and scan(g("show", f"{c}:./{n}")): hit[(c, n)] = len(scan(g("show", f"{c}:./{n}")))
print("9. COMMITTED FILES, all", len(revs), "versions of this folder, holding any of the", len(vals), "monthly or year-to-date figures:", hit or "none")
