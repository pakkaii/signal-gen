"""Independent rebuild of the Arendals hydropower score, from the raw files in data/ (not tracked). Written from frozen_choices.json; score.py is used only at the end, to compare.
Prints averages, wins and verdict words; no figure, forecast or miss of a single quarter, and no score without one named quarter."""
import json, re, subprocess, sys, zipfile
from pathlib import Path
import numpy as np, pandas as pd
sys.stdout.reconfigure(encoding="utf-8"); H = Path(__file__).resolve().parent; D = H / "data"; Q = lambda s: pd.Period(s, "Q"); J = lambda p: json.loads(Path(p).read_text("utf-8"))

# ---------- raw files ----------
def nve(res):
    a = [(o["time"], o["value"], o["quality"]) for f in sorted((D / "raw").glob(f"flow_{res}_*.json")) for o in J(f)["data"][0]["observations"]]
    x = pd.DataFrame(a, columns=["t", "v", "q"]).dropna(subset=["v"]); x["t"] = pd.to_datetime(x.t, utc=True); return x[x.v > 0].drop_duplicates("t", keep="last").set_index("t").sort_index()
def smard(kind):
    a = [p for f in (D / "raw/smard").glob(f"*4997_DE_{kind}_*.json") for p in J(f)["series"] if p[1] is not None]
    x = pd.Series(dict(a)).sort_index(); x.index = pd.to_datetime(x.index, unit="ms", utc=True); return x
fh, fd = nve(60), nve(1440); end = pd.Timestamp("2026-10-01", tz="Europe/Oslo"); fh = fh[fh.index < end]; fd.index = fd.index.tz_localize(None).normalize(); fd = fd[~fd.index.duplicated()]
ph = smard("hour"); ph = ph[ph.index < end]; pdx = smard("day"); pdx = pdx[pdx.index < end]; pdx.index = pdx.index.tz_convert("Europe/Berlin").tz_localize(None).normalize()
days = pd.date_range("2007-01-01", "2026-09-30"); Fd = fd.v.reindex(days).interpolate(limit=5)
with zipfile.ZipFile(D / "eurofxref-hist.zip") as z: fx = pd.read_csv(z.open(z.namelist()[0]), usecols=["Date", "NOK"], parse_dates=["Date"], na_values="N/A").set_index("Date").NOK.dropna().sort_index()
fx = fx.reindex(pd.date_range("2006-12-20", "2026-09-30")).ffill()

def work(d):
    """share of Flatenfoss at work on each day"""
    w = pd.Series(1., index=d); w[(d >= "2025-10-01") & (d <= "2025-12-31")] = .5; w[(d >= "2026-05-16") & (d <= "2026-11-15")] = 0; return w
def energy(q, w, s=.868, big=124, small=140, kb=.146, ks=.0247): return 3.6e3 * (kb * np.minimum(s * q, big) + ks * np.minimum(s * q, small) * w)      # kWh an hour
idx = pd.date_range("2016-12-31", "2026-09-30 23:00", freq="h", tz="Europe/Oslo"); T = pd.DataFrame(index=idx); T["day"] = idx.tz_localize(None).normalize()
utc = idx.tz_convert("UTC"); T["f"] = fh.v.groupby(fh.index.floor("h")).last().reindex(utc).values; T["p"] = ph.reindex(utc).values
T["fill"] = T.f.isna() | T.p.isna(); T["f"] = T.f.fillna(T.day.map(Fd)); T["p"] = T.p.fillna(T.day.map(pdx)); T["x"] = T.day.map(fx); T["q"] = T.day.dt.to_period("Q"); T["w"] = T.day.map(work(days))
def V(**k): return (energy(T.f, T.w if k.pop("stop", True) else 1., **k) * T.p * T.x).groupby(T.q).sum() / 1e9
dq = days.to_period("Q"); W = work(days); PK = (pdx.reindex(days) * fx.reindex(days)); Pq = PK.groupby(dq).mean(); Eq = (24 * energy(Fd, W)).groupby(dq).sum() / 1e6
Vday = (24 * energy(Fd, W) * PK).groupby(dq).sum(min_count=80) / 1e9

# ---------- company ----------
R = pd.read_csv(D / "revenue.csv", parse_dates=["printed"]); R.index = R.quarter.map(Q); rev = R.revenue.astype(float); prt = R.printed
K = [Q(s) for s in "2018Q1 2018Q2 2018Q3 2019Q1 2019Q2 2019Q3".split()] + list(pd.period_range("2024Q1", "2026Q3", freq="Q")); A = np.array([rev[q] for q in K])
def score(f, g, idx=None):
    """misses by both measures, wins, wins of the last 8"""
    i = np.arange(len(K)) if idx is None else np.array(idx); a = A[i]; x, y = np.abs(np.asarray(f)[i] - a), np.abs(np.asarray(g)[i] - a)
    return 100 * np.mean(x / a), 100 * np.mean(y / a), 100 * x.sum() / a.sum(), 100 * y.sum() / a.sum(), int((x < y).sum()), int((x < y)[-8:].sum()), len(i)
def word(w, n, l, a, b):
    ok = lambda w, l: w / n >= .7 and l >= 5 and a < b
    if n < 12: return "too few"
    return "worth building" if ok(w, l) and ok(w - 1, l - 1) else "caution" if ok(w, l) or (a <= .9 * b and w / n >= .5) else "skip"
def both(f, g1, g2=None, idx=None):
    a = score(f, g1, idx); b = score(f, g1 if g2 is None else g2, idx); return f"measure 1: {a[0]:.1f}% v {a[1]:.1f}%, {a[4]} of {a[6]}, last 8: {a[5]}, {word(a[4], a[6], a[5], a[0], a[1])} | measure 2: {b[2]:.1f}% v {b[3]:.1f}%, {b[4]} of {b[6]}, last 8: {b[5]}, {word(b[4], b[6], b[5], b[2], b[3])}"
yr = lambda v: np.array([rev[q - 4] * v[q] / v[q - 4] for q in K]); v0 = V(); ours = yr(v0)

print("== 1. Papers of 2018 and 2019 =="); txt = {f.stem: subprocess.run(["pdftotext", "-layout", "-enc", "UTF-8", str(f), "-"], capture_output=True).stdout.decode("utf-8", "replace") for f in (D / "pap").glob("*.pdf")}
def nums(paper, rx): m = re.search(rx, txt[paper]); return [int(x) for x in m.groups()]
q2, q2y, h1, h1y = nums("Q2-18", r"kraftvirksomheten utgjorde i 2\. kvartal MNOK (\d+) \((\d+)\) og pr[^\n]*\n\s*30\.06 MNOK (\d+) \((\d+)\)")
q3, q3y = nums("Q3-2018", r"kraftvirksomheten utgjorde i 3\. kvartal MNOK (\d+) \((\d+)\)")
q1, q4, q1y, full = [int(x) for x in re.search(r"Driftsinntekter +(\d+) +(\d+) +(\d+) +(\d+)\s*\n", txt["Q1-2019"][txt["Q1-2019"].index("AFK KRAFTPRODUKSJON"):]).groups()]
a19, a18 = [int(x) for x in re.search(r"\n\s*Driftsinntekter +(\d+) +(\d+) ", txt["Q2-2019"][txt["Q2-2019"].index("Segmentrapport"):]).groups()]
m = re.search(r"Driftsinntekter +(\d+) +(\d+) +(\d+) +(\d+)\s*\n", txt["Q3-2019"][txt["Q3-2019"].index("AFK KRAFTPRODUKSJON"):]); n3, n3y, n9, n9y = map(int, m.groups())
mine = {"2017Q1": h1y - q2y, "2017Q2": q2y, "2017Q3": q3y, "2018Q1": h1 - q2, "2018Q2": q2, "2018Q3": q3, "2018Q4": q4, "2019Q1": q1, "2019Q2": a19 - q1, "2019Q3": n3}
print("typed revenue against the papers,", len(mine), "quarters: differences", sum(rev[Q(k)] != v for k, v in mine.items()), "| first quarter of 2018 by subtraction agrees with the year-ago column of the paper of May 2019:", q1y == mine["2018Q1"], "| nine months 2019 less half-year agrees with the third quarter within 1:", abs(n9 - a19 - n3) <= 1, "| largest change of a year-ago figure in a later paper, million kroner:", max(abs(n3y - q3), abs(a18 - h1)))

print("\n== 2. Rebuild =="); P = pd.read_csv(D / "out_periods.csv"); P.index = P.quarter.map(Q)
print("hours filled, largest share of a quarter: %.2f%%" % (100 * T.groupby("q").fill.mean()[[q for q in {*K, *[k - 4 for k in K]}]].max()), "| largest difference from the tester's forecasts, million kroner: %.2f" % np.max(np.abs(ours - P.OURS[K])), "| daily form %.2f" % np.max(np.abs(yr(Vday) - P["B1 daily prices and flow"][K])))

# all simple forecasts of the frozen list, in own code
Rj = [x for x in J(D / "raw/reservoir.json") if x["dato_Id"][:10] <= "2026-09-30"]
def res(typ, nr, key="fyllingsgrad"):
    x = pd.Series({pd.Timestamp(r["dato_Id"][:10]): r[key] for r in Rj if r["omrType"] == typ and r["omrnr"] == nr}).sort_index(); return x.reindex(pd.date_range(x.index[0], "2026-09-30")).ffill()
NO2 = res("EL", 2); qm = lambda x: x.groupby(x.index.to_period("Q")).mean(); qs = lambda x: x.groupby(x.index.to_period("Q")).first()
zm = pd.read_csv(D / "zone.csv"); zone = zm.groupby(pd.PeriodIndex(zm.month, freq="M").asfreq("Q")).mwh.sum()
wq = W.groupby(dq).mean()
def yearsback(q, f="mean"):
    """normal water: energy of the same quarter in the ten years before, with this quarter's stops"""
    return getattr(pd.Series([(24 * energy(Fd[dq == q - 4 * i], wq[q])).sum() / 1e6 for i in range(1, 11)]), f)()
NW = {q: yearsback(q) for q in K}; NWm = {q: yearsback(q, "median") for q in K}
def known(q): d = (q + 1).start_time.normalize() + pd.Timedelta(days=4); return [g for g in rev.index if q - 12 <= g < q and prt[g] <= d]
import score as sc
LINE = {pd.Period(year=i // 4, quarter=i % 4 + 1, freq="Q") for i in sc.INLINE}                 # quarters with a usable outlook: a fact about the papers, taken from the tester
def rivals(q):
    old = known(q); new = max(old); one = lambda g: 1.; z = q.year >= 2024; out = {}
    past = {"as it is": (one, 1.), "price": (Pq.get, Pq[q]), "normal water": (Eq.get, NW[q]), "normal water x price": (lambda g: Eq[g] * Pq[g], NW[q] * Pq[q]), "reservoirs": (qm(NO2).get, qm(NO2)[q]), "reservoirs x price": (lambda g: qm(NO2)[g] * Pq[g], qm(NO2)[q] * Pq[q]),
        "reservoirs at start": (qs(NO2).get, qs(NO2)[q]), "reservoirs at start x price": (lambda g: qs(NO2)[g] * Pq[g], qs(NO2)[q] * Pq[q]), "river of the quarter before x price": (lambda g: Eq[g - 1] * Pq[g], Eq[q - 1] * Pq[q]), "zone output x price": (lambda g: zone[g] * Pq[g], zone[q] * Pq[q]) if z else (Pq.get, Pq[q])}
    for mv, (f, now) in past.items():
        u = {g: rev[g] / f(g) for g in old}; last = u.get(q - 1, u[new]); uu = {**u, q - 1: last}; av = lambda L: np.mean([uu[g] for g in L if g in uu]); h = q - 5 in uu
        S1 = {"last quarter": last, **{f"average of last {n}": av([q - i for i in range(1, n + 1)]) for n in (2, 3, 4, 6, 8)}}
        S2 = {"year ago": uu[q - 4], "same quarter of 2 years": av([q - 4, q - 8]), "same quarter of 3 years": av([q - 4, q - 8, q - 12]), "year ago x latest growth": uu[q - 4] * (last / uu[q - 5] if h else 1), "last x season": last * (uu[q - 4] / uu[q - 5] if h else 1)}
        for n, v in {**S1, **S2, **{f"half {a}, half {b}": (S1[a] + S2[b]) / 2 for a in S1 for b in S2}}.items(): out[n, mv] = v * now
        if mv in ("price", "normal water x price", "zone output x price"):
            for k in (4, 8): g = [q - i for i in range(1, k + 1) if q - i in u]; out[f"last {k} pooled", mv] = rev[g].sum() / sum(f(i) for i in g) * now
    plain = [n for n, mv in out if mv == "as it is"]; c = None
    if q in LINE:
        y0 = q - (q.quarter - 1); tot = sum(rev[y0 - 4 + i] for i in range(4)) - sum(rev[y0 + i] for i in range(q.quarter - 1)); c = tot * rev[q - 4] / sum(rev[y0 - 4 + i] for i in range(q.quarter - 1, 4))
    for n in plain:
        a, p = out[n, "as it is"], out[n, "price"]; out[n, "half of the price move"] = (a + p) / 2
        for mv, v in (("as it is", a), ("price", p)): out[n, mv + " | company's words"] = c or v; out[n, mv + " | half company's words"] = (c + v) / 2 if c else v
    return out
RR = pd.DataFrame({q: rivals(q) for q in K}).T; RR.columns = pd.MultiIndex.from_tuples(RR.columns)
m1 = lambda F: 100 * (F.sub(A, axis=0).abs().div(A, axis=0)).mean(); m2 = lambda F: 100 * F.sub(A, axis=0).abs().sum() / A.sum()
def hardest(F, m, duo=True):
    """smallest miss, the two averages of two included as the frozen list asks"""
    r = m(F).sort_values(kind="stable"); a = r.index[0]; best = (r.iloc[0], F[a].values, a)
    if duo:
        for c in (next(n for n in r.index if n[0] != a[0] and n[1] != a[1]), next(n for n in r.index if n != a)):
            v = (F[a] + F[c]) / 2; e = m(v.to_frame()).iloc[0]
            if e < best[0]: best = (e, v.values, (a, c))
    return best
h1b, h2b = hardest(RR, m1), hardest(RR, m2); print("simple forecasts worked out:", RR.shape[1]); print("hardest, measure 1: %.1f%%" % h1b[0], h1b[2]); print("hardest, measure 2: %.1f%%" % h2b[0], h2b[2])
S0 = pd.DataFrame({q: sc.rivals(q.year * 4 + q.quarter - 1, ((q + 1).start_time + pd.Timedelta(days=4)).date()) for q in K}).T; S0.columns = pd.MultiIndex.from_tuples(S0.columns)
print("same names as the tester:", set(S0.columns) == set(RR.columns), "| largest difference, million kroner: %.3f" % (S0[RR.columns].astype(float) - RR.astype(float)).abs().max().max())
print("MAIN FORM:", both(ours, h1b[1], h2b[1]))

print("\n== 3. What each measure gives, and how near the bar ==")
print("worth building needs, of 17 with one flipped win to spare: wins", min(w for w in range(18) if word(w, 17, 8, 1, 2) == "worth building"), "and wins in the last 8:", min(l for l in range(9) if word(17, 17, l, 1, 2) == "worth building"))
def margin(f, g): x = np.abs(f - A) - np.abs(g - A); return int(((x > 0) & (x < 1)).sum()), int(((x > 0) & (x < 2)).sum()), int(((x < 0) & (x > -1)).sum())
for n, g in (("measure 1", h1b), ("measure 2", h2b)): print(n, "quarters lost by under 1 and under 2 million kroner, won by under 1:", margin(ours, g[1]))
def grade(col, lab): F = RR.loc[:, [c for c in RR.columns if col(c)]]; a, b = hardest(F, m1), hardest(F, m2); print(f"  {lab}: {both(ours, a[1], b[1])}")
print("against narrower lists of rivals:"); nor = lambda c: "normal" in c[1] or "river" in c[1]
grade(lambda c: not nor(c), "nothing from this gauge, past included"); grade(lambda c: not nor(c) and "zone" not in c[1], "the same, without zone output"); grade(lambda c: "zone" not in c[1] and c[1] not in ("reservoirs", "reservoirs x price"), "only what was surely in print on the day")
M1, M2 = m1(RR), m2(RR); W1 = pd.Series({c: int((np.abs(ours - A) < np.abs(RR[c] - A)).sum()) for c in RR.columns})
print("  all single forecasts: smallest number of wins for ours:", W1.min(), "of 17, its rival's misses %.1f%% and %.1f%%" % (M1[W1.idxmin()], M2[W1.idxmin()]), "| forecasts that hold ours below half:", int((W1 < 8.5).sum()), "| that miss less than ours on either measure:", int(((M1 < score(ours, ours)[0]) | (M2 < score(ours, ours)[2])).sum()))

print("\n== 4. Extra simple forecasts of the reviewer ==")
def norm(x, q, n=10): v = [x[q - 4 * i] for i in range(1, n + 1) if q - 4 * i in x.index]; return x[q] / np.mean(v)
def dayval(q):
    """normal water by calendar day at the day's price"""
    d = days[dq == q]; m = np.zeros(len(d))
    for i in range(1, 11):
        b = [t - pd.DateOffset(years=i) for t in d]; m += 24 * energy(Fd[b].values, W[d].values) / 10
    return (m * PK[d].values).sum() / 1e9
def last30(q): s = q.start_time.normalize(); f = lambda y: energy(Fd[s - pd.DateOffset(years=y) - pd.Timedelta(days=30): s - pd.DateOffset(years=y) - pd.Timedelta(days=1)], 1.).mean(); return f(0) / np.mean([f(i) for i in range(1, 11)])
twh = lambda nr: res("EL", nr, "fylling_TWh"); chg = qs(twh(2)).shift(-1) - qs(twh(2)); chg[Q("2026Q3")] = twh(2).iloc[-1] - qs(twh(2))[Q("2026Q3")]; infl = (zone / 1e6 + chg).dropna()
U = {"reservoirs at start": lambda q: norm(qs(NO2), q), "reservoirs during": lambda q: norm(qm(NO2), q), "reservoirs at start, zone NO1": lambda q: norm(qs(res("EL", 1)), q), "reservoirs during, zone NO1": lambda q: norm(qm(res("EL", 1)), q), "reservoirs at start, country": lambda q: norm(qs(res("NO", 0)), q), "reservoirs during, country": lambda q: norm(qm(res("NO", 0)), q),
     "river of the 30 days before": last30, "river of the quarter before": lambda q: norm(Eq, q - 1), "zone output": lambda q: norm(zone, q) if q.year >= 2024 else 1., "zone inflow": lambda q: norm(infl, q) if q.year >= 2024 else 1.}
VG = {"normal water": {q: NW[q] * Pq[q] / 1e3 for q in K}, "normal water, middle year": {q: NWm[q] * Pq[q] / 1e3 for q in K}, "normal water by day": {q: dayval(q) for q in K}}
for n, f in U.items():
    r = {q: f(q) for q in K}
    for p, t in ((1, "full"), (.5, "half")): VG[f"{n} ({t})"] = {q: VG["normal water"][q] * r[q] ** p for q in K}
for t in ("full", "half"): VG[f"average of three ({t})"] = {q: np.mean([VG[f"{n} ({t})"][q] for n in ("reservoirs at start", "river of the quarter before", "zone output")]) for q in K}
X = {}
for n, g in VG.items():
    past = Vday if "by day" in n else Eq * Pq / 1e3
    for q in K:
        old = known(q); pool = lambda k: (lambda L: rev[L].sum() / past[L].sum())([x for x in old if x >= q - k]); a = rev[q - 4] / past[q - 4]
        for b, v in (("no base", 1), ("year ago", a), ("last quarter", rev[max(old)] / past[max(old)]), ("last 4 pooled", pool(4)), ("last 8 pooled", pool(8)), ("half year ago, half last 4 pooled", (a + pool(4)) / 2)): X.setdefault((n, b), {})[q] = v * g[q]
X = pd.DataFrame(X).loc[K]; C = {}
for lab, m, hb in (("1", m1, h1b), ("2", m2, h2b)):
    r = m(RR).sort_values(kind="stable"); pick = []
    for c in r.index:
        if all(c[0] != p[0] and c[1] != p[1] or (c[1] != p[1]) for p in pick): pick.append(c)
        if len(pick) == 5: break
    C["best three, different movers", lab] = RR[pick[:3]].mean(axis=1); C["best five, different movers", lab] = RR[pick].mean(axis=1); x = m(X).sort_values(); C["best of the tester's and best of mine", lab] = (X[x.index[0]] + pd.Series(hb[1], K)) / 2; C["my best two", lab] = (X[x.index[0]] + X[next(c for c in x.index if c[0] != x.index[0][0])]) / 2
C["middle value of all", ""] = RR.astype(float).median(axis=1); C = pd.DataFrame(C); N = pd.concat([X, C], axis=1).astype(float)
print("worked out:", N.shape[1])
for lab, m in (("measure 1", m1), ("measure 2", m2)): r = m(N).sort_values(); print(f"{lab}, hardest eight:", "; ".join(f"{v:.1f}% {' | '.join(c)}" for c, v in r.head(8).items()))
e1, e2 = m1(N).idxmin(), m2(N).idxmin(); print("MAIN FORM against the hardest of both lists:", both(ours, N[e1].values if m1(N)[e1] < h1b[0] else h1b[1], N[e2].values if m2(N)[e2] < h2b[0] else h2b[1]))
B = [(c, N[c].values) for c in N.columns if m1(N)[c] < 1.1 * min(h1b[0], m1(N)[e1]) or m2(N)[c] < 1.1 * min(h2b[0], m2(N)[e2])]
print("forecasts of mine within a tenth of the hardest:", len(B), "| wins of ours against them, lowest to highest:", min(score(ours, v)[4] for _, v in B), "to", max(score(ours, v)[4] for _, v in B), "of 17")
g1, g2 = (N[e1].values if m1(N)[e1] < h1b[0] else h1b[1]), (N[e2].values if m2(N)[e2] < h2b[0] else h2b[1])

print("\n== 5. Fragility ==")
i = [k for k, q in enumerate(K) if q != Q("2018Q1")]; w = [word(s[4], s[6], s[5], *p) for s, p in ((score(ours, h1b[1], i), score(ours, h1b[1], i)[:2]), (score(ours, h2b[1], i), score(ours, h2b[1], i)[2:4]))]
j = RR.loc[[K[k] for k in i]]; A0, K0 = A, K; A, K = A[i], [K[k] for k in i]; r1, r2 = hardest(j, m1), hardest(j, m2); o = ours[i]; w2 = [(lambda s: word(s[4], s[6], s[5], s[0], s[1]))(score(o, r1[1])), (lambda s: word(s[4], s[6], s[5], s[2], s[3]))(score(o, r2[1]))]; A, K = A0, K0
low = lambda w: min(w, key=["skip", "caution", "worth building"].index); print("without the quarter worked out by subtraction, lower word only (a number would give that quarter away):", low(w), "| rivals chosen again:", low(w2))
one = [[word(*(lambda s: (s[4], s[6], s[5], s[0], s[1]))(score(ours, h1b[1], np.delete(np.arange(17), k)))), word(*(lambda s: (s[4], s[6], s[5], s[2], s[3]))(score(ours, h2b[1], np.delete(np.arange(17), k))))] for k in range(17)]
print("leaving out each quarter in turn, lower word of the two measures:", pd.Series([min(x, key=["skip", "caution", "worth building"].index) for x in one]).value_counts().to_dict())
yd = lambda **k: (24 * energy(Fd, W if k.pop("stop", True) else 1., **k) * PK).groupby(dq).sum(min_count=80) / 1e9
def pooled(v): return np.array([rev[[x for x in known(q) if x >= q - 4]].sum() / v[[x for x in known(q) if x >= q - 4]].sum() * v[q] for q in K])
for n, f in {"no stops": yr(V(stop=False)), "daily, year ago": yr(Vday), "daily, no stops, year ago": yr(yd(stop=False)), "daily, last four pooled": pooled(Vday), "daily, no stops, last four pooled": pooled(yd(stop=False)), "daily, no stops, no area share, last four pooled": pooled(yd(stop=False, s=1)), "daily, Bøylefoss only, last four pooled": pooled(yd(ks=0)), "quarter averages, no stops, last four pooled": pooled(((24 * energy(Fd, 1.)).groupby(dq).sum() / 1e6) * Pq), "value of the river alone, daily, no stops": yd(stop=False)[K].values, "limits a tenth lower": yr(V(big=111.6, small=126)), "limits a tenth higher": yr(V(big=136.4, small=154))}.items(): print(f"  {n}: {both(f, h1b[1], h2b[1])}")
print("  the same rivals with no stops at all:", both(yr(V(stop=False)), g1, g2))
rng = np.random.default_rng(7); base = {k: [] for k in (3, 6, 10)}
for sd in base:
    for _ in range(200):
        z = pd.Series(1 + rng.normal(0, sd / 100, 80), pd.period_range("2007Q1", periods=80, freq="Q"));
        ff = np.minimum(1.6, z[dq].values) * Fd; v = (24 * energy(ff, W) * PK).groupby(dq).sum(min_count=80) / 1e9; f = np.array([rev[q - 4] * v[q] / Vday[q - 4] for q in K]); s, t = score(f, h1b[1]), score(f, h2b[1]); base[sd].append((s[0], t[2], min((word(s[4], 17, s[5], s[0], s[1]), word(t[4], 17, t[5], t[2], t[3])), key=["skip", "caution", "worth building"].index)))
for sd, b in base.items(): print(f"  first river values off by {sd}% at random (one error a quarter, 200 draws, daily form): our miss {np.mean([x[0] for x in b]):.1f}%, {np.mean([x[1] for x in b]):.1f}%; words", pd.Series([x[2] for x in b]).value_counts().to_dict())
qn = fd.q.groupby(fd.index.to_period("Q")).agg(lambda x: (x < 3).mean()); print("share of days with a raw or only checked value, counted quarters before 2020 and from 2024: %.0f%% and %.0f%%" % (100 * qn[[q for q in K if q.year < 2020]].mean(), 100 * qn[[q for q in K if q.year > 2020]].mean()), "| quarters with no corrected value at all:", int((qn[K] == 1).sum()))
kil = .014 / (.146 + .0247); print("the third plant, Kilandsfoss: energy per m3 %.0f%% of the two plants together, a third of it %.1f%%" % (100 * kil, 100 * kil / 3))
hh = fh.v.copy(); best = {}
for off in range(-3, 4): d = hh.groupby((hh.index + pd.Timedelta(hours=off)).tz_localize(None).normalize()).agg(["mean", "size"]); d = d[d["size"] >= 23]["mean"]; c = d.index.intersection(fd.index); best[off] = (d[c] - fd.v[c]).abs().mean()
print("average gap between the day value and its hours, by the hour the day starts (UTC offset):", {k: round(float(v), 2) for k, v in best.items()})
G = pd.read_csv(D / "gwh.csv"); G.index = G.quarter.map(Q); print("our energy against the printed output, %d quarters: average gap %.1f%%" % (len(G), 100 * (Eq[G.index] / G.gwh - 1).abs().mean()))
