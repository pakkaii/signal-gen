"""score.py: reads signal.csv, data/figures.csv (and data/losses.csv, data/revisions.csv if present) and scores the frozen formula once."""
import csv, datetime as dt, json, pathlib, statistics as st, sys
H = pathlib.Path(__file__).resolve().parent; D = H / "data"
def rd(p): return list(csv.DictReader(open(p, encoding="utf8"))) if pathlib.Path(p).exists() else []
def num(x): return None if x in ("", None) else float(x)
def date(x): return dt.date.fromisoformat(x)
def qend(y, m): return (dt.date(y + (m == 12), m % 12 + 1, 1) - dt.timedelta(1))
def shift(q, n):                                    # n quarters later
    i = q.year * 4 + q.month // 3 - 1 + n; return qend(i // 4, (i % 4 + 1) * 3)
def fy(q): return q.year + (q.month > 3)            # fiscal year by the March it ends in
FIG = sys.argv[1] if len(sys.argv) > 1 else D / "figures.csv"
S = {date(r["calendar_quarter_end"]): r for r in rd(H / "signal.csv")}
N = {shift(q, 1): float(r["nucor_partner_line_usd"]) / 1e6 for q, r in S.items()}      # keyed by YAMATO's quarter
FX = {shift(q, 1): float(r["yen_per_dollar"]) for q, r in S.items()}
FILED = {shift(q, 1): date(r["filed"]) for q, r in S.items()}
P0 = {}
for r in rd(H.parent / "c_stock_clock" / "prices.csv"):
    if r["ippi_hot_rolled_USD"]:
        y, m = map(int, r["month"].split("-")); P0.setdefault(shift(qend(y, (m - 1) // 3 * 3 + 3), 1), []).append(float(r["ippi_hot_rolled_USD"]))
PR = {q: sum(v) / 3 for q, v in P0.items() if len(v) == 3}
F = {date(r["quarter_end"]): r for r in rd(FIG)}
LOSS = [(date(r["quarter_end"]), float(r["amount"]), date(r["announced"])) for r in rd(D / "losses.csv")]
REV = [(date(r["date"]), r) for r in rd(D / "revisions.csv")]

def single(field, prior=False):
    """single-quarter values: {quarter: (value, day in print)} from the year-to-date column"""
    o = {}
    for q, r in F.items():
        c = num(r[field]); rel = date(r["release_date"]); k = shift(q, -4) if prior else q
        if c is None: continue
        if q.month == 6: o[k] = (c, rel); continue
        b = F.get(shift(q, -1)); b = num(b[field]) if b else None
        if b is not None: o[k] = (c - b, rel)
    return o
E = single("cum_equity"); ORD = single("cum_ordinary"); OP = single("cum_operating")
OWN = set(E)                                        # quarters with their own first print: only these are scored
for q, v in single("cum_equity_prior", True).items(): E.setdefault(q, v)

def guide(t):
    """(ordinary, operating) still to come in quarter t by the newest company forecast in print the day before t's results"""
    rel = date(F[t]["release_date"]) if t in F else dt.date(2100, 1, 1)
    p = shift(t, -1); src = F.get(p)
    if not src: return None, None
    g = {k: num(src[k]) for k in ("g_half_ord", "g_half_op", "g_full_ord", "g_full_op")}
    for d, r in sorted(REV, key=lambda x: x[0]):
        if date(src["release_date"]) < d < rel and int(r["fiscal_year"]) == fy(t):
            for k in g:
                if num(r[k]) is not None: g[k] = num(r[k])
    out = []
    for half, full, cum in (("g_half_ord", "g_full_ord", "cum_ordinary"), ("g_half_op", "g_full_op", "cum_operating")):
        h, f, c = g[half], g[full], num(src[cum]); v = None
        if t.month == 6: v = h / 2 if h is not None else (f / 4 if f is not None else None)
        elif c is None: v = None
        elif t.month == 9: v = h - c if h is not None else ((f - c) / 3 if f is not None else None)
        elif t.month == 12: v = (f - c) / 2 if f is not None else None
        else: v = f - c if f is not None else None
        out.append(v)
    return tuple(out)

def w(q, s1): return 0.8 if s1 and q >= dt.date(2022, 6, 30) else 1.0
def forecasts(t, E=E):
    """every forecast of quarter t, from what was in print on the forecast day"""
    if t not in N: return None
    p1 = shift(t, -1)
    if p1 not in E: return None
    day = max(FILED[t], E[p1][1])
    has = {q: v for q, (v, d) in E.items() if d <= day and q < t}
    if p1 not in has: return None
    last4 = [shift(t, -i) for i in range(1, 5) if shift(t, -i) in has]
    x = lambda q: N[q] * FX[q]
    o = {"day": day}
    o["MAIN"] = x(t) + st.median(has[q] - x(q) for q in last4)
    o["S1"] = w(t, 1) * x(t) + st.median(has[q] - w(q, 1) * x(q) for q in last4)
    o["S2"] = x(t) + has[p1] - x(p1)
    lost = {}; known = 0.0
    for q, a, d in LOSS:
        if q < t and d <= day: lost[q] = lost.get(q, 0) + a
        if q == t and d <= day: known += a
    o["S3"] = x(t) + st.median(has[q] - lost.get(q, 0) - x(q) for q in last4) + known
    a, b, c5 = has[p1], has.get(shift(t, -4)), has.get(shift(t, -5))
    o["R1"] = a; o["R2"] = b
    o["R4"] = b + a - c5 if b is not None and c5 is not None else None
    o["R3"] = (b * a / c5 if a > 0 and c5 > 0 else o["R4"]) if o["R4"] is not None else None
    o["R5"] = (a + b) / 2 if b is not None else None
    o["R6"] = sum(has[q] for q in last4) / len(last4); o["R7"] = st.median(has[q] for q in last4)
    o["R8"] = a * FX[t] / FX[p1]; o["R9"] = FX[t] * st.median(has[q] / FX[q] for q in last4)
    if t in PR and p1 in PR:
        o["R10"] = a * PR[t] / PR[p1] * FX[t] / FX[p1]
        y = lambda q: PR[q] * FX[q]
        pair = [(y(q) - y(shift(q, -1)), has[q] - has[shift(q, -1)]) for q in has if shift(q, -1) in has and q in PR and shift(q, -1) in PR]
        k = sum(u * v for u, v in pair) / sum(u * u for u, v in pair) if len(pair) >= 6 else 0
        o["R11"] = a + k * (y(t) - y(p1))
    else: o["R10"] = o["R11"] = None
    go, gp = guide(t); o["G1"] = o["G2"] = o["G3"] = o["_ord"] = None
    if go is not None and p1 in OP and p1 in ORD:
        o["G1"] = go - OP[p1][0]; o["G2"] = go - (ORD[p1][0] - a); o["_ord"] = go
        if gp is not None: o["G3"] = go - gp - (ORD[p1][0] - OP[p1][0] - a)
    return o
RIV = ["R1", "R2", "R3", "R4", "R5", "R6", "R7", "R8", "R9", "R10", "R11"]; GUI = ["G1", "G2", "G3"]
def miss(T, k, act, fc): return sum(abs(fc[t][k] - act[t]) for t in T) / len(T)
def won(T, a, b, act, fc): return sum(abs(fc[t][a] - act[t]) < abs(fc[t][b] - act[t]) for t in T)
def pick(T, act, fc):
    full = {k: miss(T, k, act, fc) for k in RIV if all(fc[t].get(k) is not None for t in T)}
    h = min(full, key=full.get); TT = T; part = [k for k in RIV if k not in full] + GUI
    for k in part:
        G = [t for t in T if fc[t].get(k) is not None]
        if len(G) >= 12 and miss(G, k, act, fc) < min(miss(G, r, act, fc) for r in list(full)) and (h not in part or miss(G, k, act, fc) < miss(TT, h, act, fc)): h, TT = k, G
    return h, TT
def verdict(T, h, act, fc):
    n = len(T); a, b = miss(T, "MAIN", act, fc), miss(T, h, act, fc); W = won(T, "MAIN", h, act, fc); L = T[-8:]
    if n < 12: return "too few quarters"
    if a < b and W >= .7 * n and won(L, "MAIN", h, act, fc) >= 5: return "worth building"
    if a <= .9 * b and W >= n / 2: return "build with caution"
    return "skip"
def line(name, T, h, act, fc):
    if not T: print(f"{name:42s} none"); return
    print(f"{name:42s} n={len(T):2d}  main {miss(T,'MAIN',act,fc):7.0f}  {h} {miss(T,h,act,fc):7.0f}  won {won(T,'MAIN',h,act,fc)}/{len(T)}")
def table(T, act, fc):
    for k in ["MAIN", "S1", "S2", "S3"] + RIV + GUI:
        G = [t for t in T if fc[t].get(k) is not None]
        if G: print(f"  {k:5s} n={len(G):2d}  miss {miss(G,k,act,fc):7.0f}  main on the same quarters {miss(G,'MAIN',act,fc):7.0f}  main closer in {won(G,'MAIN',k,act,fc) if k!='MAIN' else '-'}")
def report(act, fc, title):
    A = sorted(t for t in act if t in OWN and fc.get(t))
    C = [t for t in A if t >= dt.date(2015, 3, 31) and not 2020 <= t.year <= 2023]
    print(f"\n==== {title} (million yen) ====\nscored quarters {len(A)}, counted {len(C)}: {C[0]} to {C[-1]}")
    table(C, act, fc); h, TT = pick(C, act, fc)
    print("hardest rival:", h, "| VERDICT:", verdict(TT, h, act, fc)); line("counted", TT, h, act, fc); line("last 8 counted", TT[-8:], h, act, fc)
    line("2015 to 2019", [t for t in TT if t.year < 2020], h, act, fc); line("2024 on", [t for t in TT if t.year > 2023], h, act, fc)
    ok = lambda T: [t for t in T if fc[t].get(h) is not None]
    line("all, with 2020 to 2023", ok([t for t in A if t >= dt.date(2015, 3, 31)]), h, act, fc); line("2020 to 2023 only", ok([t for t in A if 2020 <= t.year <= 2023]), h, act, fc)
    line("before 2015", ok([t for t in A if t < dt.date(2015, 3, 31)]), h, act, fc)
    line("cut by the US quarter", ok([t for t in A if t >= dt.date(2015, 3, 31) and not 2020 <= shift(t, -1).year <= 2023]), h, act, fc)
    line("without US calendar 2018", [t for t in TT if shift(t, -1).year != 2018], h, act, fc)
    seen = {dt.date(2017, 6, 30), dt.date(2025, 6, 30), dt.date(2025, 9, 30), dt.date(2025, 12, 31), dt.date(2024, 6, 30), dt.date(2024, 9, 30), dt.date(2024, 12, 31), dt.date(2025, 3, 31), dt.date(2026, 6, 30)}
    line("without every seen quarter", [t for t in TT if shift(t, -1).year != 2018 and t not in seen], h, act, fc)
    v = {}
    for t in C:
        T = [q for q in C if q != t]; hh, X = pick(T, act, fc); v.setdefault(verdict(X, hh, act, fc) + " against " + hh, []).append(str(t))
    print("leave one quarter out:", {k: (len(x), x if len(x) < 8 else "") for k, x in v.items()})
    up = [t for t in TT if act[t] != E[shift(t, -1)][0]]
    print("right direction against last quarter:", sum((fc[t]["MAIN"] > fc[t]["R1"]) == (act[t] > fc[t]["R1"]) for t in up), "of", len(up))
    return C, h
if __name__ == "__main__":
    fc = {t: forecasts(t) for t in E if t in OWN}; act = {t: E[t][0] for t in E}
    C, h = report(act, fc, "EQUITY INCOME AS PRINTED")
    lead = sorted((date(F[t]["release_date"]) - fc[t]["day"]).days for t in C); print("lead in days: smallest", lead[0], "middle", st.median(lead), "largest", lead[-1])
    if LOSS:
        L = {}
        for q, a, d in LOSS: L[q] = L.get(q, 0) + a
        E2 = {q: (v - L.get(q, 0), d) for q, (v, d) in E.items()}
        report({q: v for q, (v, d) in E2.items()}, {t: forecasts(t, E2) for t in E2 if t in OWN}, "INFORMATION: WITHOUT NAMED LOSSES")
    print("\n==== INFORMATION: ORDINARY PROFIT (million yen) ====")
    o = {}
    for t in C:
        p = shift(t, -1); y = shift(t, -4)
        if t in ORD and p in ORD: o[t] = {"main": fc[t]["MAIN"] + ORD[p][0] - E[p][0], "last quarter": ORD[p][0], "year ago": ORD[y][0] if y in ORD else None, "company forecast": fc[t]["_ord"]}
    for k in ("main", "last quarter", "year ago", "company forecast"):
        G = [t for t in o if o[t][k] is not None]
        if G: print(f"  {k:17s} n={len(G):2d} miss {sum(abs(o[t][k]-ORD[t][0]) for t in G)/len(G):7.0f}  main there {sum(abs(o[t]['main']-ORD[t][0]) for t in G)/len(G):7.0f}  main closer in {sum(abs(o[t]['main']-ORD[t][0])<abs(o[t][k]-ORD[t][0]) for t in G)}")
    with open(D / "out_detail.csv", "w", newline="", encoding="utf8") as g:
        k = ["MAIN", "S1", "S2", "S3"] + RIV + GUI; wr = csv.writer(g); wr.writerow(["quarter_end", "forecast_day", "release", "actual"] + k)
        for t in sorted(fc):
            if fc[t]: wr.writerow([t, fc[t]["day"], F[t]["release_date"], act[t]] + ["" if fc[t].get(i) is None else round(fc[t][i]) for i in k])
