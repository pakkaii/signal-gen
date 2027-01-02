"""Independent review, 2 January 2027. Written from frozen_choices.json; nothing imported or copied from score.py.
Prints averages, wins and verdicts only; rows by half go to data/review_rows.csv (local). July to December 2026 is never touched.
.venv/Scripts/python -X utf8 studies/c_cathay_associates/review.py > studies/c_cathay_associates/out_review.txt"""
import itertools, pathlib, re
import numpy as np, pandas as pd
H = pathlib.Path(__file__).resolve().parent; T = H / "data/txt"
# ---------------------------------------------------------------- inputs: Cathay's line read again from the papers
I = lambda s: (-1 if "(" in s else 1) * int(re.sub(r"\D", "", s))
pap = {}
for f in sorted(T.glob("cathay_results_*.txt")):
    d = f.name.split("_")[2]
    for t in f.read_text(encoding="utf8").split("\n"):
        if t.startswith("Share of") and "associates" in t and "other comprehensive" not in t:
            n = re.findall(r"\([\d,]+\)|\d[\d,]*", t.split("associates", 1)[1])
            if len(n) == 2: pap[d] = [I(x) for x in n]; break
line, out_day = {}, {}
for d in sorted(pap):
    y = int(d[:4])
    if d[4:6] == "08":
        if y == 2010: line[2009.0], out_day[2009.0] = pap[d][1], pd.Timestamp(d)
        line[float(y)], out_day[float(y)] = pap[d][0], pd.Timestamp(d)
for d in sorted(pap):
    y = int(d[:4]) - 1
    if d[4:6] == "03": line[y + .5], out_day[y + .5] = pap[d][0] - line[float(y)], pd.Timestamp(d)
line = pd.Series(line).sort_index()
old = pd.read_csv(H / "data/line.csv"); old.index = [int(x[:4]) + (.5 if x[-1] == "2" else 0) for x in old.half]
print("1. INPUTS")
print(f"   Cathay's line read again from {len(pap)} papers: {len(line)} halves, different from line.csv: {int((old.value - line).abs().gt(0).sum())}; printed days different: {sum(pd.Timestamp(old.printed[i]) != out_day[i] for i in old.index)}")
late = [f.name for f in T.glob("cathay_results_*.txt") if not re.search(r"Air China.{0,300}arrear", f.read_text(encoding="utf8").replace("\n", " "), re.S)]
print(f"   papers that do not state the three-month delay for Air China: {len(late)} of {len(list(T.glob('cathay_results_*.txt')))}")
ac = pd.read_csv(H / "data/airchina.csv").set_index("report"); acd = pd.to_datetime(ac.printed); ac = ac.value
n = [(k, any(f"{abs(round(v * 1000)):,}" in f.read_text(encoding="utf8") for f in T.glob(f"airchina_results_{acd[k]:%Y%m%d}_*.txt"))) for k, v in ac.items() if k[4:] != "H1"]
print(f"   Air China's figures found in the paper of their day: {sum(b for _, b in n)} of {len(n)}")
sk = pd.read_csv(H / "data/stake.csv", parse_dates=["effective", "printed"])
fx = pd.read_csv(H / "data/eurofxref-hist.zip", index_col=0, parse_dates=True).sort_index()[["HKD", "CNY", "USD"]].apply(pd.to_numeric, errors="coerce").dropna()
hkcny, usdcny = fx.HKD / fx.CNY, fx.CNY / fx.USD
w = pd.read_excel(H / "data/CMO-Historical-Data-Monthly.xlsx", sheet_name="Monthly Prices", header=None)
r0 = next(i for i in range(12) if "Crude oil, Brent" in [str(c).strip() for c in w.iloc[i]]); c0 = [str(c).strip() for c in w.iloc[r0]].index("Crude oil, Brent")
b = w[w[0].astype(str).str.fullmatch(r"\d{4}M\d\d")]; oil = pd.Series(pd.to_numeric(b[c0], errors="coerce").values, index=pd.PeriodIndex(b[0].str.replace("M", "-"), freq="M"))
# ---------------------------------------------------------------- the forecast
HALF = [float(x) / 2 for x in range(4018, 4053)]                 # January-June 2009 to January-June 2026
def span(h):
    y = int(h); return (pd.Timestamp(y - 1, 10, 1), pd.Timestamp(y, 3, 31)) if h == y else (pd.Timestamp(y, 4, 1), pd.Timestamp(y, 9, 30))
R = {h: hkcny[slice(*span(h))].mean() for h in HALF}; LO = {h: np.log(oil[slice(*[x.to_period("M") for x in span(h)])].mean()) for h in HALF}
DO = {h: np.log(usdcny[:span(h)[1]].iloc[-1] / usdcny[:span(h)[0] - pd.Timedelta(days=1)].iloc[-1]) for h in HALF}
def need(h): y = int(h); return [f"{y-1}FY", f"{y-1}M9", f"{y}Q1"] if h == y else [f"{y}M9", f"{y}Q1"]
fday = {h: max(acd[k] for k in need(h)) for h in HALF if all(k in acd for k in need(h))}
prof = {h: (ac[need(h)[0]] - ac[need(h)[1]] + (ac[need(h)[2]] if h == int(h) else 0)) for h in fday}
def stake_at(h, timed=True):
    s = sk[(sk.printed <= fday[h])]; s = s[s.effective <= span(h)[1]] if timed else s
    return s.sort_values("effective").stake.iloc[-1] / 100
base = [h for h in HALF if h >= 2010 and h in fday]
def forecast(h, k=4, stake=stake_at, rate=lambda h: R[h], less=lambda h: 0, rest=True):
    p = lambda i: stake(i) * prof[i] * rate(i) - less(i)
    past = [i for i in base if i < h and out_day[i] <= fday[h]][-k:]
    return p(h) + (np.mean([line[i] - p(i) for i in past]) if rest else 0)
C31 = [h for h in HALF if h >= 2011]; C = [h for h in C31 if not 2020 <= h < 2024]
ours = {h: forecast(h) for h in C31}
# ---------------------------------------------------------------- judge
def score(F, G, cs):
    cs = [h for h in cs if h in G]; a = np.array([line[h] for h in cs]); m = np.abs(a).mean(); res = []
    f, g = (np.abs(np.array([X[h] for h in cs]) - a) for X in (F, G))
    for den in (np.full(len(a), m), np.maximum(np.abs(a), m / 2)): res.append((np.mean(f / den), np.mean(g / den), int((f < g).sum()), int((f < g)[-8:].sum()), len(a)))
    return res
def word(x, flip=True):
    mo, mr, w, l8, n = x
    if n < 12: return "too few"
    def g(w, l8): return "worth building" if w / n >= .7 and l8 >= 5 and mo < mr else "caution" if mo <= .9 * mr and w / n >= .5 else "skip"
    a = g(w, l8); return "caution" if a == "worth building" and g(w - 1, l8 - 1) != a else a
ORD = ["too few", "skip", "caution", "worth building"]
def hardest(F, pool, cs, i): return min((n for n in pool if sum(h in pool[n] for h in cs) >= .9 * len(cs)), key=lambda n: score(F, pool[n], cs)[i][1])
def judge(F, pool, cs, show=None):
    v = []
    for i in (0, 1):
        n = hardest(F, pool, cs, i); x = score(F, pool[n], cs)[i]; v.append(word(x))
        if show is not None: print(f"   {show}, measure {i + 1}: ours {x[0]:.1%}, hardest {x[1]:.1%} ({n}); won {x[2]} of {x[4]}, last 8: {x[3]} -> {v[-1]}")
    return min(v, key=ORD.index)
# ---------------------------------------------------------------- named simple forecasts
def slopes(past, xs):
    p = [i for i in past if i - 1 in past]
    if len(p) < 6: return None
    return np.linalg.lstsq(np.array([[x[i] - x[i - 1] for x in xs] for i in p]), np.array([line[i] - line[i - 1] for i in p]), rcond=None)[0]
def singles(h):
    P = [i for i in HALF if i < h and out_day[i] <= fday[h]]; S = {"zero": {}, "last half": {P[-1]: 1.}, "year ago": {h - 1: 1.}}
    for k in (3, 4, 6, 8): q = P[-k:]; S[f"average of last {k}"] = {i: 1 / len(q) for i in q}
    for k in (2, 3): q = [h - j for j in range(1, k + 1) if h - j in P]; S[f"same half, {k} years"] = {i: 1 / len(q) for i in q}
    S["year ago plus latest change"] = {h - 1: 1., h - .5: 1., h - 1.5: -1.}
    q = sorted(P[-4:], key=lambda i: line[i]); q = q[1:3] if len(q) == 4 else q; S["middle of last 4"] = {i: 1 / len(q) for i in q}
    return P, S
def mix(*pairs):
    o = {}
    for c, d in pairs:
        for i, x in d.items(): o[i] = o.get(i, 0) + c * x
    return o
def moved(h, P, d, fits):
    v = sum(line[i] * c for i, c in d.items()); o = {"": v, " | yuan": sum(line[i] * c * R[h] / R[i] for i, c in d.items())}
    for n, (xs, s) in fits.items(): o[" | " + n] = v if s is None else v + sum(k * sum(c * (x[h] - x[i]) for i, c in d.items()) for k, x in zip(s, xs))
    return o
def build(make):
    out = {}
    for h in C31:
        P, S = singles(h); fits = {n: (xs, slopes(P, xs)) for n, xs in {"oil": [LO], "dollar": [DO], "oil and dollar": [LO, DO]}.items()}
        for n, d in make(S).items():
            for t, v in moved(h, P, d, fits).items(): out.setdefault(n + t, {})[h] = v
    return out
named = build(lambda S: {**S, **{f"half {a}, half {b}": mix((.5, S[a]), (.5, S[b])) for a, b in itertools.combinations(S, 2)}})
def with_pairs(pool, cs, F=ours):                                # "average of the two hardest" of all and of the singles, for each measure
    o = dict(pool); sg = [n for n in singles(2020.)[1]]
    for i in (0, 1):
        for names in (list(pool), sg):
            x, y = sorted(names, key=lambda n: score(F, pool[n], cs)[i][1])[:2]; o[f"mean of [{x}] and [{y}]"] = {h: (pool[x][h] + pool[y][h]) / 2 for h in C31}
    return o
N = with_pairs(named, C)
print("\n2. SCORE REBUILT"); fo = pd.read_csv(H / "data/forecasts.csv"); print(f"   our forecasts different from the study's by more than 0.1: {sum(abs(a - ours[h]) > .1 for a, h in zip(fo.ours, C31))} of {len(C31)}; simple forecasts named: {len(named)}")
lead = [(out_day[h] - fday[h]).days for h in C]; print(f"   {len(C)} counted halves, average size HK${line[C].abs().mean():.0f} million; lead {min(lead)} to {max(lead)} days, middle {np.median(lead):.0f}; every remainder used was in print on the forecast day")
V = judge(ours, N, C, "all counted"); print("   VERDICT WORD, named forecasts:", V)
for t, cs in (("2011 to 2016, unseen", [h for h in C if h < 2017]), ("before 2024", [h for h in C if h < 2024]), ("since 2024", [h for h in C if h >= 2024]), ("2020 to 2023, not counted", [h for h in C31 if h not in C])): judge(ours, with_pairs(named, cs), cs, t)
x = score(ours, named["year ago"], C); print(f"   against plain 'year ago': won {x[0][2]} of 23, {x[0][0]:.1%} against {x[0][1]:.1%}; measure 2 {x[1][0]:.1%} against {x[1][1]:.1%}")
x = score(ours, named["year ago"], [h for h in C if h >= 2024]); print(f"   since 2024 against plain 'year ago': won {x[0][2]} of 5, {x[0][0]:.1%} against {x[0][1]:.1%}")
flo = []                                                          # how much hangs on the floor of measure 2
for k in (.1, .25, .5, .75, 1.):
    a = np.array([line[h] for h in C]); m = np.abs(a).mean(); den = np.maximum(np.abs(a), k * m); e = lambda G: np.abs(np.array([G[h] for h in C]) - a)
    nm = min(N, key=lambda n: np.mean(e(N[n]) / den)); g = (np.mean(e(ours) / den), np.mean(e(N[nm]) / den), int((e(ours) < e(N[nm])).sum()), int((e(ours) < e(N[nm]))[-8:].sum()), len(C)); flo.append(f"{k:.2f}: {g[0]:.0%} v {g[1]:.0%}, won {g[2]} -> {word(g)}")
print("   floor of measure 2 as a share of the average half: " + "; ".join(flo))
# ---------------------------------------------------------------- forecasts nobody named
print("\n3. HARDER SIMPLE FORECASTS NOBODY NAMED (found after the score; may lower, never raise)")
def report(title, pool, top=3):
    g = {n: [word(z) for z in score(ours, pool[n], C)] for n in pool}
    print(f"   -- {title}: {len(pool)} tried; 'skip' against ours on either measure: {sum('skip' in v for v in g.values())}")
    for i in (0, 1):
        for n in sorted(pool, key=lambda n: score(ours, pool[n], C)[i][1])[:top]: x = score(ours, pool[n], C)[i]; print(f"      measure {i + 1}: {n[:110]}: {x[1]:.1%} against ours {x[0]:.1%}, won {x[2]} of {x[4]}, last 8 {x[3]} -> {word(x)}")
cx = {}
for y, a, f in pd.read_csv(H / "data/cx_profit.csv", names=["y", "h1", "fy"], skiprows=1).itertuples(index=False):
    cx[float(y)] = a
    if not np.isnan(f): cx[y + .5] = f - a
own = {h: cx[h] - line[h] for h in cx if h in line}              # Cathay's own profit without the line, known with its last paper
new = {}
def put(n, h, v): new.setdefault(n, {})[h] = v
for h in C31:
    P, S = singles(h); pv = lambda n: sum(line[i] * c for i, c in S[n].items())
    q = [i for i in P if i - 1 in P]
    k = sum(line[i] * line[i - 1] for i in q) / sum(line[i - 1] ** 2 for i in q) if len(q) >= 4 else 1
    put("year ago, shrunk by the share that held in the past", h, k * line[h - 1])
    pst = [i for i in P if i in base and i <= h]; s0 = lambda i: stake_at(i) if i in fday and i >= 2010 else .181
    put("year ago, moved by Cathay's new stake", h, line[h - 1] * stake_at(h) / s0(h - 1)); put("year ago, moved by stake and yuan", h, line[h - 1] * stake_at(h) / s0(h - 1) * R[h] / R[h - 1])
    for lag in (1, 2, 3):                                         # fuel felt earlier or later
        X = {i: np.log(oil[slice(span(i)[0].to_period("M") - lag, span(i)[1].to_period("M") - lag)].mean()) for i in HALF if i <= h}; s = slopes(P, [X]); put(f"year ago, moved by oil {lag} months earlier", h, line[h - 1] + (0 if s is None else s[0] * (X[h] - X[h - 1])))
    o = [i for i in P if i - .5 in own and i - 1.5 in own and i - 1 in P]
    s = (sum((line[i] - line[i - 1]) * (own[i - .5] - own[i - 1.5]) for i in o) / sum((own[i - .5] - own[i - 1.5]) ** 2 for i in o)) if len(o) >= 4 else 0
    put("year ago, moved by the change in Cathay's own last profit without associates", h, line[h - 1] + (s * (own[h - .5] - own[h - 1.5]) if h - 1.5 in own and h - .5 in own and out_day[h - .5] <= fday[h] else 0))
    miss = {n: np.mean([abs(named[n][i] - line[i]) for i in C31 if i < h and i in P]) if [i for i in C31 if i < h and i in P] else (0 if n == "year ago" else 1) for n in S}; best = min(miss, key=miss.get)
    put("the single that had been best so far", h, pv(best)); put("middle one of all eleven singles", h, np.median([pv(n) for n in S])); put("average of all eleven singles", h, np.mean([pv(n) for n in S]))
new.update({f"{n}, halved with year ago": {h: (d[h] + line[h - 1]) / 2 for h in C31} for n, d in list(new.items()) if not n.startswith("year ago, moved by stake")})
report("plain ideas, one by one", new, 4)
for n in new: 
    if "halved" not in n: x = score(ours, new[n], C); print(f"         {n}: {x[0][1]:.1%} and {x[1][1]:.1%}, ours won {x[0][2]}, last 8 {x[0][3]}")
uneven = build(lambda S: {f"{c:.2f} {a} + {1 - c:.2f} {b}": mix((c, S[a]), (1 - c, S[b])) for a, b in itertools.permutations(S, 2) for c in (1 / 3, 1 / 4)}); report("uneven mixes of two singles (1:2, 2:1, 1:3, 3:1), each also moved by prices", uneven)
thirds = build(lambda S: {" + ".join(t) + " (thirds)": mix(*[(1 / 3, S[x]) for x in t]) for t in itertools.combinations(S, 3)}); report("equal mixes of three singles, each also moved by prices", thirds)
ALL = {**N, **new, **uneven, **thirds}; print("   -- everything above together with the named ones, the hardest decides (picked from about 2,300 after the score, so partly luck)"); judge(ours, ALL, C, "all simple forecasts")
ALL2 = with_pairs(ALL, C); print("   -- the same, with the mean of its two hardest added once more"); W = judge(ours, ALL2, C, "all and their mean"); print("   WORD WITH THE UNNAMED ONES:", W)
def mid(date):                                                    # Air China's own early notices: middle of the range printed (RMB million), or share of the year-ago figure
    t = re.sub(r"\s+", " ", next(T.glob(f"airchina_alerts_{date}_*.txt")).read_text(encoding="utf8")); m = re.search(r"between RMB([\d.]+) billion (?:and|to) RMB([\d.]+) billion", t)
    return 500 * (float(m[1]) + float(m[2])) if m else None
m = re.search(r"decrease by (\d+)% to (\d+)%", re.sub(r"\s+", " ", next(T.glob("airchina_alerts_20140421_*.txt")).read_text(encoding="utf8")))
q14, q15, n15 = ac["2013Q1"] * (1 - (int(m[1]) + int(m[2])) / 200), mid("20150416"), mid("20151015")
for h, v in ((2014., ac["2013FY"] - ac["2013M9"] + q14), (2015., ac["2014FY"] - ac["2014M9"] + q15), (2015.5, n15 - ac["2015Q1"])):
    put("notice", h, ours[h] + stake_at(h) * R[h] * (v - prof[h]))
K = [2014., 2015., 2015.5]; e = lambda G: np.mean([abs(G[h] - line[h]) for h in K]) / line[C].abs().mean(); print(f"   -- Air China's early profit notices cover a whole delayed half only in {len(K)} counted halves; the same formula on them misses {e(new['notice']):.1%}, on the full reports {e(ours):.1%}, about two weeks sooner. They are the same signal, not a rival.")
# ---------------------------------------------------------------- fragility
print("\n4. FRAGILITY")
def drop(F, cs=C): return [judge(F, with_pairs(named, [h for h in cs if h != d], F), [h for h in cs if h != d]) for d in cs]
d = drop(ours); print("   leaving out each half in turn, hardest forecast chosen afresh: " + ", ".join(f"{k} {d.count(k)}" for k in ORD if k in d))
def before(h): s = sk.sort_values("effective"); i = s.index.get_loc(s[(s.printed <= fday[h]) & (s.effective <= span(h)[1])].index[-1]); return s.stake.iloc[max(0, i - 1)] / 100
loop = {h: stake_at(h) * .2999 * (cx[h] + cx.get(h - .5, cx[h])) / 2 for h in base}
NB = {"stake a year earlier": lambda h: forecast(h, stake=lambda i: stake_at(max(i - 1, 2010.))), "stake half a year earlier": lambda h: forecast(h, stake=lambda i: stake_at(max(i - .5, 2010.))), "the stake before the newest one, always": lambda h: forecast(h, stake=before),
      "Air China's part alone": lambda h: forecast(h, rest=False), "cross-holding taken out (hindsight)": lambda h: forecast(h, less=lambda i: loop[i]), "currency: last day instead of average": lambda h: forecast(h, rate=lambda i: hkcny[:span(i)[1]].iloc[-1]),
      "no currency": lambda h: forecast(h, rate=lambda i: 1.), **{f"others: average of last {k}": (lambda k: lambda h: forecast(h, k=k))(k) for k in (1, 2, 3, 6, 8)}}
for n, f in NB.items():
    F = {h: f(h) for h in C31}; v = judge(F, with_pairs(named, C, F), C); x = [score(F, N[hardest(F, N, C, i)], C)[i] for i in (0, 1)]; print(f"   {n}: miss {x[0][0]:.1%} and {x[1][0]:.1%}, won {x[0][2]} and {x[1][2]}, last 8 {x[0][3]} and {x[1][3]} -> {v}")
e = np.array([line[h] - ours[h] for h in C]); z = np.array([h >= 2024 for h in C]); print(f"   we were too low by HK${e[z].mean():.0f} million on average since 2024, {e[~z].mean():.0f} before")
pd.DataFrame({"half": C31, "actual": [line[h] for h in C31], "ours": [ours[h] for h in C31], "year_ago": [line[h - 1] for h in C31]}).to_csv(H / "data/review_rows.csv", index=False)
