"""Independent review of the Cogra weather test. Written from frozen_choices.json; imports nothing from score.py or make_inputs.py.
Usage, from this folder: python -X utf8 review.py > out_review.txt      (about a minute, reads the raw station files; no web)
Sources: revenue from company notices in the French state archive (DILA), temperatures from Meteo-France (SYNOP), both open licence."""
import csv, itertools, json, math, random, re
import numpy as np, pandas as pd
rows = lambda f: list(csv.DictReader(open(f, encoding="utf-8")))
def q2i(q): return int(q[:4]) * 4 + int(q[5]) - 1
def i2q(i): return f"{i // 4}Q{i % 4 + 1}"

# ------------------------------------------------------------------ 1. notices, typed by the reviewer from the opened papers
print("1. NOTICES OPENED (own quarter as printed in the company's table, own day printed in the text, cross-sum)")
SEEN = [  # quarter, text file, pattern for the day, printed figure, sum check: parts, printed total
 ("2017Q1", "cg_170410", "11 avril 2017", 5.73, (3.35, 6.63, 5.73), 15.71), ("2018Q4", "FC122266653_20190108", "8 janvier 2018", 8.84, (4.94, 8.84), 13.78),
 ("2019Q1", "FC122274061_20190403", "3 avril 2019", 6.54, (4.94, 8.84, 6.54), 20.32), ("2019Q2", "FC122292381_20190704", "4 juillet 2019", 4.01, (4.94, 8.84, 6.54, 4.01), 24.36),
 ("2024Q1", "cg_240408", "8 avril 2024", 7.7, (13.1, 13.6, 7.7), 34.4), ("2024Q2", "FCEQS006145_20240708", "8 juillet 2024", 4.6, (13.1, 13.6, 7.7, 4.6), 39.0),
 ("2024Q3", "cg_241008", "8 octobre 2024", 8.5, (8.5,), 8.5), ("2025Q1", "FCECO078099_20250408", "8 avril 2025", 11.5, (8.5, 10.3, 11.5), 30.3),
 ("2025Q2", "FCECO079046_20250708", "8 juillet 2025", 4.1, (8.5, 10.3, 11.5, 4.1), 34.4), ("2025Q4", "cg_260106", "6 janvier 2026", 12.7, (9.9, 12.7), 22.6),
 ("2026Q1", "FCECO081534_20260408", "8 avril 2026", 13.6, (9.9, 12.7, 13.6), 36.2), ("2026Q2", "FCECO082566_20260708", "8 juillet 2026", 6.2, (9.9, 12.7, 13.6, 6.2), 42.4)]
REV = {r["q"]: r for r in rows("revenue.csv")}
Y = {q: float(r["eur_m"]) for q, r in REV.items()}
for q, f, day, v, parts, tot in SEEN:
    t = open(f"data/txt/{f}.txt", encoding="utf-8").read(); s = f"{v:.2f}".replace(".", ",") if q < "2020" else f"{v:.1f}".replace(".", ",")
    hour = re.search(re.escape(day) + r"[^0-9]{1,6}(\d+h\d\d)", t)
    d = pd.Timestamp(REV[q]["day_of_own_notice"]); e = pd.Period(q, "Q").end_time.normalize()
    print(f"  {q} printed {s:>5s}: in text {s in t}; equals revenue.csv {abs(Y[q] - v) < 1e-9}; day '{day}' in text {day in t}, {hour.group(1) if hour else '?'}; {(d - e).days} days after the end; parts add to printed total: {sum(parts):.2f} v {tot:.2f}")
STRICT = sorted(q for q in Y if REV[q]["view"] == "strict"); WIDE = sorted(q for q in Y if REV[q]["view"] in ("strict", "wide"))
fz = json.load(open("frozen_choices.json", encoding="utf-8")); g = fz["gate"]
assert re.findall(r"20\d\dQ\d", g["strict_12"]) == STRICT and sorted(set(re.findall(r"20\d\dQ\d", g["wide_20"])) | set(STRICT)) == WIDE
print(f"  counted quarters match the frozen list: {len(STRICT)} and {len(WIDE)}; all 12 own notices on disk")

# ------------------------------------------------------------------ 2. weather from the raw station files
SEA = {"07100", "07203", "07207", "07314", "07316", "07678"}
pos = {f["properties"]["Id"]: f["properties"] for f in json.load(open("data/postes_synop.geojson", encoding="utf-8"))["features"]}
T, LATE = {}, {}
for y in range(2010, 2027):
    d = pd.read_csv(f"data/synop/synop_{y}.csv.gz", sep=";", dtype=str, usecols=["geo_id_wmo", "insert_time", "validity_time", "t"])
    d = d[d.geo_id_wmo.fillna("").str.fullmatch(r"07[0-7]\d\d") & d.t.notna() & (d.validity_time < "2026-10-01")]
    d = d[~d.geo_id_wmo.isin(SEA) & ~d.geo_id_wmo.between("07750", "07799")]
    d = d[d.validity_time.str.slice(11, 19).isin([f"{h:02d}:00:00" for h in range(0, 24, 3)])]
    k = d.insert_time.notna()
    if k.any():
        x = d[k]; lag = (pd.to_datetime(x.insert_time, utc=True) - pd.to_datetime(x.validity_time, utc=True)).dt.total_seconds() / 3600
        for q, l in lag.groupby(pd.PeriodIndex(x.validity_time.str[:10], freq="Q").astype(str)): LATE[q] = (len(l), l.median(), l.quantile(.99), l.max())
    d["c"] = d.t.astype(float) - 273.15
    d = d[d.c.between(-40, 48)].drop_duplicates(["geo_id_wmo", "validity_time"])
    for (s, day), v in d.groupby(["geo_id_wmo", d.validity_time.str[:10]]).c.agg(["sum", "size"]).iterrows():
        if v["size"] >= 5: T[s, day] = v["sum"] / v["size"]
QS = [i2q(i) for i in range(q2i("2010Q1"), q2i("2026Q3") + 1)]
days = {q: [str(x)[:10] for x in pd.date_range(pd.Period(q, "Q").start_time, periods=(pd.Period(q, "Q").end_time.normalize() - pd.Period(q, "Q").start_time).days + 1)] for q in QS}
allst = sorted({s for s, _ in T}); H = {}
for s in allst:
    for q in QS:
        v = [(i, max(0., 17 - T[s, x])) for i, x in enumerate(days[q]) if (s, x) in T]; n = len(days[q])
        if v: a = [h for _, h in v]; c = [h for i, h in v if i < n - 10]; H[s, q] = (len(v) / n, sum(a) / len(a) * n, (sum(c) / len(c) if c else float("nan")) * (n - 10))
KEEP = [s for s in allst if all(H.get((s, q), (0,))[0] >= .9 for q in QS) and pos.get(s, {"Altitude": 0})["Altitude"] < 1000]
def series(S, k=1): return {q: float(np.mean([H[s, q][k] for s in S])) for q in QS}
D, DC = series(KEEP), series(KEEP, 2); OLD = {(r["set"], r["q"]): (float(r["full"]), float(r["cut10"])) for r in rows("degree_days.csv")}
NEAR = [r["wmo_number"] for r in rows("stations.csv") if r["near_mende"] == "1"]; DN = series(NEAR)
print(f"\n2. WEATHER REBUILT FROM THE RAW FILES: {len(KEEP)} stations kept, same list as stations.csv: {KEEP == [r['wmo_number'] for r in rows('stations.csv')]}")
print(f"  largest difference from degree_days.csv over {len(QS)} quarters: whole quarter {max(abs(D[q] - OLD['all', q][0]) for q in QS):.2f}, without last 10 days {max(abs(DC[q] - OLD['all', q][1]) for q in QS):.2f}, three stations {max(abs(DN[q] - OLD['near', q][0]) for q in QS):.2f} degree days")
for q in ("2017Q1", "2019Q2", "2024Q1", "2026Q1"):
    s = "07460"; v = [T[s, x] for x in days[q] if (s, x) in T]
    print(f"  {q}: Clermont-Ferrand {len(v)} of {len(days[q])} days, mean {np.mean(v):.2f} C, degree days {sum(max(0, 17 - t) for t in v):.1f}; lowest coverage of the 28 stations {min(H[x, q][0] for x in KEEP):.1%}; 28-station mean {D[q]:.1f} (file {OLD['all', q][0]})")
print("  lowest coverage of any kept station in any counted quarter:", f"{min(H[s, q][0] for s in KEEP for q in WIDE):.1%}")
print("  entry stamp in the file, hours after the reading (readings, middle, 99 in 100, latest):"); [print(f"    {q}: {v[0]}, {v[1]:.2f}, {v[2]:.2f}, {v[3]:.1f}") for q, v in sorted(LATE.items())]
print("  quarters without any entry stamp:", ", ".join(q for q in STRICT if q not in LATE))

# ------------------------------------------------------------------ 3. the frozen score, own code
P = {r["q"]: r for r in rows("prices.csv")}; PEL = {q: float(r["pellet_eur_t"]) for q, r in P.items() if r["pellet_eur_t"]}; GAS = {q: float(r["gas_eu"]) for q, r in P.items() if r["gas_eu"]}
back = lambda q, n: i2q(q2i(q) - n)
def normal(q, D=D): return sum(D[back(q, 4 * k)] for k in range(1, 6)) / 5
def floor(q, D=D): return sum(normal(back(q, j), D) for j in range(4)) / 4
def factor(q, slope=.8, D=D, fl=True, now=None):
    b = D[back(q, 4)]; return 1 + slope * ((D[q] if now is None else now) - b) / (max(b, floor(q, D)) if fl else b)
def gr(q, n):
    ok = [back(q, k) for k in range(1, n + 1) if back(q, k) in Y and back(q, k + 4) in Y]
    return sum(Y[x] for x in ok) / sum(Y[back(x, 4)] for x in ok) if ok else 1.
def singles(q, move, seasonal_only=False):
    """the 13 plain rules; move(k) is what a quarter k back is multiplied by"""
    val = lambda k: Y[back(q, k)] * move(k) if back(q, k) in Y else None
    def mean(ks): v = [val(k) for k in ks]; v = [x for x in v if x is not None]; return sum(v) / len(v)
    o = {} if seasonal_only else {"last": val(1), **{f"avg{n}": mean(range(1, n + 1)) for n in (2, 3, 4, 6, 8)}}
    o.update(ya=val(4), same2=mean((4, 8)), same3=mean((4, 8, 12))); a = val(4)
    o.update(ya_g1=a * gr(q, 1), ya_half=a * (1 + (gr(q, 1) - 1) / 2), ya_g2=a * gr(q, 2), ya_g4=a * gr(q, 4)); return o
def moves(q, lag=1, text=False):
    """lag: how many quarters back the newest known import price is; text: price change counted from the base quarter itself"""
    n = back(q, lag); b = lambda k: PEL[back(q, k)] if text else PEL[back(q, lag + k)]
    return {"none": (lambda k: 1., False), "pellet": (lambda k: PEL[n] / b(k), False), "pellet half": (lambda k: (PEL[n] / b(k)) ** .5, False),
            "gas": (lambda k: (GAS[q] / GAS[back(q, k)]) ** .25, False), "normal weather": (lambda k: 1 + .8 * (normal(q) - D[back(q, k)]) / max(D[back(q, k)], floor(q)), True)}
def rivals(q, **kw):
    o = {}
    for nm, (mv, so) in moves(q, **kw).items():
        s = singles(q, mv, so); o.update({(nm, k): v for k, v in s.items()}); o.update({(nm, a + "+" + b): (s[a] + s[b]) / 2 for a, b in itertools.combinations(s, 2)})
    return o
own = lambda F, Q: 100 * np.mean([abs(F[q] / Y[q] - 1) for q in Q]); pool = lambda F, Q: 100 * sum(abs(F[q] - Y[q]) for q in Q) / sum(Y[q] for q in Q); M = {"own": own, "pool": pool}
won = lambda F, R, Q: sum(abs(F[q] - Y[q]) < abs(R[q] - Y[q]) - 1e-9 for q in Q)
LV = ["skip", "caution", "worth building"]
def verdict(F, R, Q, m, least=12):
    n, w, l = len(Q), won(F, R, Q), won(F, R, Q[-8:]); a, b = M[m](F, Q), M[m](R, Q)
    if n < least: return "too few"
    if w / n >= .7 and l >= 5 and a < b: return LV[2] if (w - 1) / n >= .7 and l >= 6 else LV[1]
    return LV[1] if a <= .9 * b and w * 2 >= n else LV[0]
def hardest(Q, m, RV=None, keep=lambda r: True):
    RV = RV or {q: rivals(q) for q in Q}; R = {r: {q: RV[q][r] for q in Q} for r in RV[Q[0]] if keep(r)}; h = min(R, key=lambda r: M[m](R[r], Q)); return h, R[h], len(R)
MAIN = {q: Y[back(q, 4)] * factor(q) for q in WIDE}
CUT = {q: Y[back(q, 4)] * (1 + .8 * (DC[q] - DC[back(q, 4)]) / max(D[back(q, 4)], floor(q))) for q in WIDE}
print("\n3. FROZEN SCORE REBUILT (miss as share of the quarter itself = own, of the average quarter = pool)")
RVA = {q: rivals(q) for q in WIDE}; words = []; HARD = {}
for nm, Q in (("strict 12", STRICT), ("wide 20", WIDE)):
    for m in M:
        h, R, n = hardest(Q, m, RVA); HARD[nm, m] = (h, R); pl, RP, _ = hardest(Q, m, RVA, lambda r: r[0] == "none" and "+" not in r[1]); np_, RN, _ = hardest(Q, m, RVA, lambda r: r[0] == "none")
        words.append(verdict(MAIN, R, Q, m))
        print(f"  {nm} {m:4s}: main {M[m](MAIN, Q):.1f}, hardest of {n} {h} {M[m](R, Q):.1f}, won {won(MAIN, R, Q)}/{len(Q)}, last 8: {won(MAIN, R, Q[-8:])} -> {words[-1]} | plain single {pl[1]} {M[m](RP, Q):.1f}, won {won(MAIN, RP, Q)} | no price step {np_[1]} {M[m](RN, Q):.1f} | year ago {M[m]({q: Y[back(q, 4)] for q in Q}, Q):.1f} | weather to 10 days before the end {M[m](CUT, Q):.1f} -> {verdict(CUT, R, Q, m)}")
print("  word:", min(words, key=LV.index))
APART = [q for q in Y if REV[q]["view"] == "apart"]; MA = {q: Y[back(q, 4)] * factor(q) for q in WIDE + APART}; RVB = {q: rivals(q) for q in WIDE + APART}
for nm, Q in (("winters, strict", [q for q in STRICT if q[5] in "14"]), ("winters, wide", [q for q in WIDE if q[5] in "14"]), ("to 2019, wide", [q for q in WIDE if q < "2020"]), ("from 2024, wide", [q for q in WIDE if q > "2024"]), ("2023 apart", APART)):
    h, R, _ = hardest(Q, "own", RVB); print(f"  second view, {nm} ({len(Q)}): main {own(MA, Q):.1f}, hardest {own(R, Q):.1f}, won {won(MA, R, Q)}")

# ------------------------------------------------------------------ 4. errors that could work against the idea, put right under the frozen words
print("\n4. READINGS OF THE FROZEN WORDS AND DATA DOUBTS: word of the main formula (strict own, strict pool, wide own, wide pool)")
def four(F, RV):
    o = []
    for Q in (STRICT, WIDE):
        for m in M: h, R, _ = hardest(Q, m, RV); o.append(f"{M[m](F, Q):.1f} v {M[m](R, Q):.1f} {verdict(F, R, Q, m)}")
    return "; ".join(o)
print("  import price counted from the base quarter itself ('price_detail' read word for word):", four(MAIN, {q: rivals(q, text=True) for q in WIDE}))
print("  import price one more quarter late:", four(MAIN, {q: rivals(q, lag=2) for q in WIDE}))
print("  no prices at all, no 'normal weather':", four(MAIN, {q: {r: v for r, v in RVA[q].items() if r[0] == "none"} for q in WIDE}))
print("  only the 13 plain rules:", four(MAIN, {q: {r: v for r, v in RVA[q].items() if r[0] == "none" and "+" not in r[1]} for q in WIDE}))
keep_ = dict(Y); Y["2025Q2"] = 4.0; print("  April to June 2025 = 4.0:", four({q: Y[back(q, 4)] * factor(q) for q in WIDE}, {q: rivals(q) for q in WIDE})); Y.update(keep_)
Y["2017Q4"] = 7.82; print("  October to December 2017 = 7.82:", four({q: Y[back(q, 4)] * factor(q) for q in WIDE}, {q: rivals(q) for q in WIDE})); Y.update(keep_)
print("  each quarter left out in turn, both views: words", {tuple(verdict(MAIN, hardest([x for x in Q if x != q], m, RVA)[1], [x for x in Q if x != q], m, least=11) for m in M) for Q in (STRICT, WIDE) for q in Q}, "(bar applied to 11 and to 19 quarters)")

# ------------------------------------------------------------------ 5. hindsight: would any sensible version have reached caution?
print("\n5. HINDSIGHT, MAY NOT RAISE THE WORD")
ya = lambda q: Y[back(q, 4)]
GROW = {"no growth": lambda q, f: 1., "half latest": lambda q, f: 1 + (gr(q, 1) - 1) / 2, "latest": lambda q, f: gr(q, 1), "two-quarter": lambda q, f: gr(q, 2), "four-quarter": lambda q, f: gr(q, 4), "latest, cleaned of its weather": lambda q, f: gr(q, 1) / f(back(q, 1))}
GEO = {"28 stations": KEEP, "3 near Mende": NEAR, "south (below 46 N)": ["07434", "07460", "07481", "07510", "07577", "07591", "07607", "07627", "07630", "07650", "07690", "07747"], "east": ["07168", "07181", "07190", "07280", "07299", "07481", "07591"]}
SER = {g_: series(S) for g_, S in GEO.items()}; res = []
for (gn, gf), (sn, DS), sl, fl in itertools.product(GROW.items(), SER.items(), (.4, .6, .8, 1., 1.25, 1.5), (True, False)):
    f = lambda q: factor(q, sl, DS, fl)
    F = {q: ya(q) * f(q) * gf(q, f) for q in WIDE}
    res.append((gn, sn, sl, fl, F, [verdict(F, HARD[nm, m][1], Q, m) for nm, Q in (("strict 12", STRICT), ("wide 20", WIDE)) for m in M]))
print(f"  grid of {len(res)} versions (6 kinds of growth x 4 station sets x 6 slopes x with/without floor) against the hardest rival:")
for i, nm in enumerate(("strict own", "strict pool", "wide own", "wide pool")): print(f"    {nm}: {sum(r[5][i] != 'skip' for r in res)} reach caution")
print(f"    all four: {sum(all(w != 'skip' for w in r[5]) for r in res)}; both strict measures: {sum(all(w != 'skip' for w in r[5][:2]) for r in res)}")
for gn in GROW:
    b = min((r for r in res if r[0] == gn), key=lambda r: own(r[4], STRICT)); print(f"    best with {gn:30s}: {b[1]}, slope {b[2]}, floor {b[3]}: strict {own(b[4], STRICT):.1f}/{pool(b[4], STRICT):.1f}, wide {own(b[4], WIDE):.1f}/{pool(b[4], WIDE):.1f}, won {won(b[4], HARD['strict 12', 'own'][1], STRICT)}/12, {won(b[4], HARD['wide 20', 'own'][1], WIDE)}/20")
print("  the scout's own form: year ago x (degree days now / a year ago) ^ power x growth; power learned from earlier quarters on file (0 to 1.5), 0.8 until 4 are there")
for wn, pick in (("winters only learned", lambda x: x[5] in "14"), ("all quarters learned", lambda x: True)):
    for gn, n in (("latest growth", 1), ("four-quarter growth", 4)):
        F = {}
        for q in WIDE:
            tr = [x for x in Y if q2i(x) < q2i(q) and pick(x) and back(x, 4) in Y and any(back(x, k) in Y and back(x, k + 4) in Y for k in range(1, n + 1))]
            p = .8 if len(tr) < 4 else min(np.arange(0, 1.51, .1), key=lambda p: np.mean([abs(ya(x) * (D[x] / D[back(x, 4)]) ** p * gr(x, n) / Y[x] - 1) for x in tr]))
            if q[5] not in "14" and wn[0] == "w": p = 0
            F[q] = ya(q) * (D[q] / D[back(q, 4)]) ** p * gr(q, n)
        print(f"    {wn}, {gn}: strict {own(F, STRICT):.1f}/{pool(F, STRICT):.1f}, wide {own(F, WIDE):.1f}/{pool(F, WIDE):.1f}, words {[verdict(F, HARD[nm, m][1], Q, m) for nm, Q in (('strict 12', STRICT), ('wide 20', WIDE)) for m in M]}")
for nm, Q in (("winters, strict", [q for q in STRICT if q[5] in "14"]), ("winters, wide", [q for q in WIDE if q[5] in "14"])):
    h, R, _ = hardest(Q, "own", RVA); b = min(res, key=lambda r: own(r[4], Q)); ok = sum(own(r[4], Q) <= .9 * own(R, Q) and won(r[4], R, Q) * 2 >= len(Q) for r in res)
    hp, RP_, _ = hardest(Q, "pool", RVA); okp = sum(own(r[4], Q) <= .9 * own(R, Q) and won(r[4], R, Q) * 2 >= len(Q) and pool(r[4], Q) <= .9 * pool(RP_, Q) and won(r[4], RP_, Q) * 2 >= len(Q) for r in res)
    print(f"  {nm} ({len(Q)}, under 12 so no word possible): hardest {own(R, Q):.1f}, best of the grid {own(b[4], Q):.1f} ({b[0]}, {b[1]}, {b[2]}), {ok} of {len(res)} would clear the caution bar on own, {okp} on both measures")

# ------------------------------------------------------------------ 6. weather on top of the hardest rival: real or luck?
print("\n6. WEATHER PUT ON TOP OF THE RIVALS (after the score)")
W = {q: factor(q) for q in WIDE}; top = {}
for nm, Q in (("strict 12", STRICT), ("wide 20", WIDE)):
    for m in M:
        h, R = HARD[nm, m]; F = {q: R[q] * W[q] for q in Q}; top[nm, m] = F
        print(f"  {nm} {m:4s} {h}: {M[m](R, Q):.1f} -> {M[m](F, Q):.1f} ({1 - M[m](F, Q) / M[m](R, Q):.0%} smaller; bar for caution 10%), better in {won(F, R, Q)}/{len(Q)}, word would be {verdict(F, R, Q, m)}")
h, R = HARD["strict 12", "own"]; gain = {q: 100 * (abs(R[q] / Y[q] - 1) - abs(R[q] * W[q] / Y[q] - 1)) for q in STRICT}
print("  gain by quarter, points:", ", ".join(f"{q} {v:+.1f}" for q, v in gain.items()), f"| total {sum(gain.values()):.1f}, largest two {sum(sorted(gain.values())[-2:]):.1f}")
for a, b in (("the strict view's rival on the wide 20", (h, WIDE)), ("on the 8 extra quarters alone", (h, [q for q in WIDE if q not in STRICT]))):
    R2 = {q: RVA[q][b[0]] for q in b[1]}; F2 = {q: R2[q] * W[q] for q in b[1]}; print(f"  {a}: {own(R2, b[1]):.1f} -> {own(F2, b[1]):.1f}, better in {won(F2, R2, b[1])}/{len(b[1])}")
base = [r for r in RVA[STRICT[0]] if r[0] != "normal weather"]
for nm, Q in (("strict", STRICT), ("wide", WIDE)):
    ch = [own({q: RVA[q][r] * W[q] for q in Q}, Q) - own({q: RVA[q][r] for q in Q}, Q) for r in base]; print(f"  {nm}: of {len(base)} rivals {sum(c < 0 for c in ch)} get better with weather on top; middle change {np.median(ch):+.1f} points")
random.seed(1); N = 20000
pools = {s: [1 + .8 * (D[i2q(i)] - D[i2q(i - 4)]) / max(D[i2q(i - 4)], floor(i2q(i))) for i in range(q2i("2016Q1"), q2i("2026Q3")) if i % 4 == s] for s in range(4)}
print(f"  luck test, {N} draws: the quarter gets the weather factor of a random other year of the same season (2016 to mid-2026); share of draws at least as good as the real weather")
for nm, Q in (("strict", STRICT), ("wide", WIDE)):
    for lab, key in (("hardest rival", HARD["strict 12" if nm == "strict" else "wide 20", "own"][0]), ("year ago x latest growth", ("none", "ya_g1")), ("year ago", ("none", "ya"))):
        a = np.array([RVA[q][key] for q in Q]); y = np.array([Y[q] for q in Q]); real = np.mean(abs(a * np.array([W[q] for q in Q]) / y - 1))
        dr = np.array([[random.choice(pools[q2i(q) % 4]) for q in Q] for _ in range(N)]); mm = np.mean(abs(a * dr / y - 1), axis=1)
        print(f"    {nm}, {lab}: {100 * np.mean(abs(a / y - 1)):.1f} -> {100 * real:.1f}; random weather gives {100 * mm.mean():.1f} on average; as good by luck {np.mean(mm <= real + 1e-12):.1%}")
print("  coin test, as many or more better quarters by chance:", ", ".join(f"{k}/{n} {sum(math.comb(n, i) for i in range(k, n + 1)) / 2 ** n:.0%}" for k, n in ((8, 12), (10, 20), (10, 12), (13, 20))))
best = [(r, [verdict({q: RVA[q][r] * W[q] for q in WIDE}, HARD[nm, m][1], Q, m) for nm, Q in (("strict 12", STRICT), ("wide 20", WIDE)) for m in M]) for r in base]
print(f"  any of the {len(base)} rivals with weather on top, against the hardest rival: {sum(all(w != 'skip' for w in b[1][:2]) for b in best)} reach caution on both strict measures, {sum(all(w != 'skip' for w in b[1]) for b in best)} on all four")
for r, w in best:
    if all(x != "skip" for x in w): print("    all four:", r, w, [round(float(M[m]({q: RVA[q][r] * W[q] for q in Q}, Q)), 1) for Q in (STRICT, WIDE) for m in M])
print("  the one version behind those lines (year ago x half latest growth and year ago + year ago x latest growth, halved, are the same sum): side version S1 moved by the import price")
for lab, kw in (("as frozen", {}), ("import price one more quarter late", {"lag": 2}), ("import price counted from the base quarter itself", {"text": True})):
    RX = {q: rivals(q, **kw) for q in WIDE}; F = {q: RX[q]["pellet", "ya_half"] * W[q] for q in WIDE}; G = {q: RX[q]["pellet", "ya_half"] for q in WIDE}; o = []
    for Q in (STRICT, WIDE):
        for m in M: h, R, _ = hardest(Q, m, RX); o.append(f"{M[m](F, Q):.1f} v {M[m](R, Q):.1f}, won {won(F, R, Q)}/{len(Q)}, last 8 {won(F, R, Q[-8:])}, {verdict(F, R, Q, m)}")
    print(f"    {lab}: " + "; ".join(o) + f" | same without weather {own(G, STRICT):.1f} and {own(G, WIDE):.1f}")
F = {q: RVA[q]["pellet", "ya_half"] * W[q] for q in WIDE}; drop = {Q_[0]: [q for q in Q_[1] if any(verdict(F, hardest([x for x in Q_[1] if x != q], m, RVA)[1], [x for x in Q_[1] if x != q], m, least=11) == "skip" for m in M)] for Q_ in (("strict", STRICT), ("wide", WIDE))}
print("    quarters whose removal turns it back to skip:", {k: f"{len(v)} of {12 if k == 'strict' else 20}" for k, v in drop.items()})
