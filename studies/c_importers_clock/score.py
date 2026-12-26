"""Scores the frozen forecast of gross margin for Clas Ohlson, Kid and Europris. Rules: frozen_choices.json.
Reads fx.csv (committed), data/figures.csv and data/company_numbers.csv (local, fingerprints committed).
Prints totals only; the quarter-by-quarter list goes to data/out_detail.csv (local)."""
import csv, datetime as dt, math, statistics as st, sys
sys.stdout.reconfigure(encoding="utf-8")
FX = {r["month"]: r for r in csv.DictReader(open("fx.csv", encoding="utf-8"))}
FIRMS = {  # w = dollar share of cost of goods, h = share hedged, H = months hedged ahead, n = share of sales in Norwegian kroner when the home currency is the krona
    "clas": dict(w=0.32, h=0.5, H=6, n=0.40, usd="sek_per_usd", cur="SEK"),
    "kid": dict(w=0.90, h=1.0, H=9, n=0.0, usd="nok_per_usd", cur="NOK"),
    "europris": dict(w=0.334, h=1.0, H=6, n=0.0, usd="nok_per_usd", cur="NOK")}
K0, NPRIOR, CARRY, SHIP = 0.35, 8, 0.5, 2.0
LAGS = (0, 3, 6, 9, 12, 15, 18)


def mi(s): return int(s[:4]) * 12 + int(s[5:7]) - 1
def ms(i): return f"{i // 12}-{i % 12 + 1:02d}"


def rate(col, t):
    """monthly average at a possibly fractional month index"""
    a = math.floor(t); f = t - a
    g = lambda i: float(FX[ms(i)][col])
    return g(a) if f < 1e-9 else (1 - f) * g(a) + f * g(a + 1)


def load():
    D = {f: {} for f in FIRMS}
    for r in csv.DictReader(open("data/figures.csv", encoding="utf-8")):
        D[r["firm"]][mi(r["period_end"])] = dict(
            gm=float(r["gm"]) if r["gm"] else None, inv=float(r["inventory"]) if r["inventory"] else None,
            cogs=float(r["cogs"]) if r["cogs"] else None, rel=dt.date.fromisoformat(r["release_date"]) if r["release_date"] else None,
            broken=r["broken"] == "1", first=r["first_print"] == "1")
    return D


D = load()


def fday(q): return dt.date((q + 1) // 12, (q + 1) % 12 + 1, 7)          # 7th of the month after the quarter
def gm(f, q): return D[f][q]["gm"] if q in D[f] else None
def avg3(col, q, lag): return st.mean(rate(col, q - j - lag) for j in range(3))


def stock_months(f, q):
    r = [D[f][p] for p in range(q - 12, q, 3) if p in D[f] and D[f][p]["inv"] and D[f][p]["cogs"]]
    return st.mean(x["inv"] for x in r) / (st.mean(x["cogs"] for x in r) / 3) if r else None


class Model:
    def __init__(s, hedge=True, carry=CARRY, k=None, age=None, dollar=True, nok=True, skip2020=False):
        s.hedge, s.carry, s.k, s.age, s.dollar, s.nok, s.skip = hedge, carry, k, age, dollar, nok, skip2020
        s.cx, s.ck = {}, {}

    def x(s, f, q):
        """full effect of the currencies on the margin against a year ago, in points, if shelf prices did not react"""
        if (f, q) in s.cx: return s.cx[f, q]
        F = FIRMS[f]; L = s.age or stock_months(f, q); g = gm(f, q - 12); v = None
        if L and g is not None:
            L += SHIP; h = F["h"] if s.hedge else 0
            E = lambda p: (1 - h) * avg3(F["usd"], p, L) + (h * avg3(F["usd"], p, L + F["H"]) if h else 0)
            v = -F["w"] * math.log(E(q) / E(q - 12)) if s.dollar else 0.0
            if F["n"] and s.nok:
                N = lambda p: 0.5 * avg3("sek_per_nok", p, 0) + 0.5 * avg3("sek_per_nok", p, 6)
                v += F["n"] * math.log(N(q) / N(q - 12))
            v *= 100 - g
        s.cx[f, q] = v
        return v

    def kval(s, q):
        if s.k is not None: return s.k
        d = fday(q)
        if d not in s.ck:
            P = [(s.x(f, p), gm(f, p) - gm(f, p - 12)) for f, p in pairs(d, s.skip) if s.x(f, p) is not None]
            if P:
                mxx = st.mean(x * x for x, _ in P)
                s.ck[d] = min(1, max(0, (sum(x * y for x, y in P) + K0 * NPRIOR * mxx) / (sum(x * x for x, _ in P) + NPRIOR * mxx)))
            else: s.ck[d] = K0
        return s.ck[d]

    def f(s, f, q):
        g, x = gm(f, q - 12), s.x(f, q)
        if g is None or x is None: return None
        k, u = s.kval(q), 0.0
        if ok(f, q - 3) and s.x(f, q - 3) is not None: u = gm(f, q - 3) - gm(f, q - 15) - k * s.x(f, q - 3)
        return g + k * x + s.carry * u


def ok(f, p): return gm(f, p) is not None and gm(f, p - 12) is not None and not D[f][p]["broken"]
def pairs(d, skip=False):
    return [(f, p) for f in FIRMS for p in sorted(D[f]) if ok(f, p) and D[f][p]["rel"] and D[f][p]["rel"] < d and not (skip and 2020 <= p // 12 <= 2023)]


# --- simple forecasts
def last(f, q): return gm(f, q - 3)
def year(f, q): return gm(f, q - 12)
def avg4(f, q):
    v = [gm(f, q - i) for i in (3, 6, 9, 12)]
    return st.mean(v) if None not in v else None
def year_chg(f, q, c=1.0): return gm(f, q - 12) + (c * (gm(f, q - 3) - gm(f, q - 15)) if ok(f, q - 3) else 0) if gm(f, q - 12) is not None else None
def half_chg(f, q): return year_chg(f, q, 0.5)
def halfway(f, q): a = avg4(f, q); return None if a is None else (a + last(f, q)) / 2
def last_chg(f, q): return 2 * last(f, q) - gm(f, q - 6) if gm(f, q - 6) is not None else None
def avg4_season(f, q):
    a, v = avg4(f, q), [gm(f, q - i) for i in (12, 15, 18, 21)]
    return half_chg(f, q) if a is None or None in v or D[f][q - 12]["broken"] else a + v[0] - st.mean(v)  # amendment 1


def z(f, q, lag, back):
    F = FIRMS[f]
    g = lambda p: math.log(avg3(F["usd"], p, lag)) - (F["n"] * math.log(avg3("sek_per_nok", p, lag)) if F["n"] else 0)
    return 100 * (g(q) - g(q - back))


_c = {}
def fit(f, q, back, pooled):
    """lag and slope of the plain rate change, chosen by smallest squared error on earlier quarters"""
    key = (None if pooled else f, fday(q), back)
    if key in _c: return _c[key]
    P = [(g, p) for g, p in pairs(fday(q)) if gm(g, p - back) is not None]
    own = [a for a in P if a[0] == f]
    use = P if pooled or len(own) < 6 else own
    best = (1e9, 0, 0.0)
    if len(use) >= 6:
        for l in LAGS:
            xy = [(z(g, p, l, back), gm(g, p) - gm(g, p - back)) for g, p in use]
            b = sum(x * y for x, y in xy) / sum(x * x for x, _ in xy)
            e = sum((y - b * x) ** 2 for x, y in xy)
            if e < best[0]: best = (e, l, b)
    if not pooled and len(own) < 6: return best[1:]
    _c[key] = best[1:]
    return _c[key]


def fx_year(f, q, pooled=False):
    if gm(f, q - 12) is None: return None
    l, b = fit(f, q, 12, pooled); u = 0
    if ok(f, q - 3): u = gm(f, q - 3) - gm(f, q - 15) - b * z(f, q - 3, l, 12)
    return gm(f, q - 12) + b * z(f, q, l, 12) + 0.5 * u


def fx_last(f, q, pooled=False):
    l, b = fit(f, q, 3, pooled)
    return gm(f, q - 3) + b * z(f, q, l, 3)


RIVALS = {"last quarter": last, "year ago": year, "average of last four": avg4, "year ago + latest change": year_chg,
          "year ago + half the latest change": half_chg, "halfway last / average": halfway, "last + last change": last_chg,
          "average of last four with season": avg4_season,
          "plain dollar, on year ago, own fit": fx_year, "plain dollar, on year ago, pooled fit": lambda f, q: fx_year(f, q, True),
          "plain dollar, on last quarter, own fit": fx_last, "plain dollar, on last quarter, pooled fit": lambda f, q: fx_last(f, q, True)}
MAIN = Model()
SIDE = {"S1 no hedge, stock life + 60 days only": Model(hedge=False), "S2 nothing carried over": Model(carry=0), "S3 full effect, no price response": Model(k=1.0)}
FLAT = {f"flat stock age {a} months": Model(age=a) for a in (3, 4, 5, 6)}
INFO = {"main without the dollar": Model(dollar=False), "main without the krone sales term": Model(nok=False), "slope learned without 2020 to 2023": Model(skip2020=True)}


def numbers():
    try: return {(r["firm"], mi(r["period_end"])): float(r["number"]) for r in csv.DictReader(open("data/company_numbers.csv", encoding="utf-8")) if r["number"]}
    except FileNotFoundError: return {}


def table():
    T = []
    for f in FIRMS:
        for q in sorted(D[f]):
            r = D[f][q]
            if q < mi("2016-01") or r["gm"] is None or r["broken"] or not r["first"]: continue
            assert D[f][q - 3]["rel"] and D[f][q - 3]["rel"] < fday(q), (f, ms(q), "last quarter not in print")
            row = dict(firm=f, q=q, act=r["gm"], lead=(r["rel"] - fday(q)).days, inperiod=2020 <= q // 12 <= 2023, stock=stock_months(f, q), k=MAIN.kval(q), x=MAIN.x(f, q))
            row["main"] = MAIN.f(f, q)
            for n, g in RIVALS.items(): row[n] = g(f, q)
            for n, m in {**SIDE, **FLAT, **INFO}.items(): row[n] = m.f(f, q)
            assert all(v is not None for v in row.values()), (f, ms(q), [k for k, v in row.items() if v is None])
            T.append(row)
    return T


def miss(T, n): return st.mean(abs(r[n] - r["act"]) for r in T)
def firms(T): return [f for f in FIRMS if any(r["firm"] == f for r in T)]
def pmiss(T, n): return st.mean(miss([r for r in T if r["firm"] == f], n) for f in firms(T))
def wins(T, n, a="main"): return sum(abs(r[a] - r["act"]) < abs(r[n] - r["act"]) - 1e-9 for r in T)


def judge(T, a="main"):
    """whole verdict rule. Returns word and the numbers behind it"""
    fs = firms(T); hard = min(RIVALS, key=lambda n: pmiss(T, n)); ma, mr = pmiss(T, a), pmiss(T, hard); w = wins(T, hard, a) / len(T)
    last8 = [r for f in fs for r in [r for r in T if r["firm"] == f][-8:]]; w8 = wins(last8, hard, a) / len(last8)
    own = {}
    for f in fs:
        S = [r for r in T if r["firm"] == f]; h = min(RIVALS, key=lambda n: miss(S, n))
        own[f] = (h, miss(S, a), miss(S, h), wins(S, h, a), len(S))
    beat = sum(o[1] < o[2] and o[3] * 2 >= o[4] for o in own.values()); most = beat * 2 > len(fs)
    if len(T) < 12: word = "too few quarters"
    elif w >= 0.7 and w8 >= 0.625 and ma < mr and most: word = "worth building"
    elif ma <= 0.9 * mr and w >= 0.5 and most: word = "build with caution"
    else: word = "skip"
    return dict(word=word, hard=hard, main=ma, rival=mr, wins=wins(T, hard, a), n=len(T), w8=wins(last8, hard, a), n8=len(last8), own=own, beat=beat)


def line(lbl, T, a="main"):
    if not T: return
    j = judge(T, a)
    print(f"{lbl:42s} n={j['n']:3d} miss {j['main']:.3f} rival {j['rival']:.3f} ({j['hard']}) closer {j['wins']}/{j['n']} last8 {j['w8']}/{j['n8']} firms beating {j['beat']} -> {j['word']}")


if __name__ == "__main__":
    A = table(); C = [r for r in A if not r["inperiod"]]
    print("Gross margin, misses in percentage points; averages are the plain average of the firms' own averages\n")
    line("COUNTED (outside 2020 to 2023)", C); line("all quarters", A); line("2020 to 2023 only", [r for r in A if r["inperiod"]])
    line("2016 to 2019", [r for r in C if r["q"] // 12 < 2020]); line("2024 on", [r for r in C if r["q"] // 12 > 2023])
    print("\nPer firm, counted, against the firm's own hardest rival")
    for f, o in judge(C)["own"].items(): print(f"  {f:9s} miss {o[1]:.3f} rival {o[2]:.3f} ({o[0]}) closer {o[3]}/{o[4]}")
    hard = judge(C)["hard"]
    for cur in ("SEK", "NOK"):
        S = [r for r in C if FIRMS[r["firm"]]["cur"] == cur]; print(f"  sells in {cur}: closer than the pool's hardest rival {wins(S, hard)}/{len(S)}, miss {pmiss(S, 'main'):.3f} against {pmiss(S, hard):.3f}")
    print("\nEvery forecast, counted quarters: pool miss, miss per firm, how often the main formula was closer")
    for n in ["main", *RIVALS, *SIDE, *FLAT, *INFO]:
        print(f"  {n:42s} {pmiss(C, n):.3f}  " + "  ".join(f"{f} {miss([r for r in C if r['firm'] == f], n):.3f}" for f in FIRMS) + ("" if n == "main" else f"  {wins(C, n)}/{len(C)}"))
    same = [r for r in C if abs(r["act"] - r["year ago"]) > 1e-9]; print(f"\nRight direction against a year ago: {sum((r['main'] - r['year ago']) * (r['act'] - r['year ago']) > 0 for r in same)}/{len(same)}")
    same = [r for r in C if abs(r["act"] - r["last quarter"]) > 1e-9]; print(f"Right direction against last quarter: {sum((r['main'] - r['last quarter']) * (r['act'] - r['last quarter']) > 0 for r in same)}/{len(same)}")
    N = numbers()
    if N:
        G = [r for r in C if (r["firm"], r["q"]) in N]; print(f"Company gave a number in {len(G)} counted quarters; main closer in {sum(abs(r['main'] - r['act']) < abs(N[r['firm'], r['q']] - r['act']) for r in G)}")
        R = [dict(r) for r in C]
        for r in R:
            if (r["firm"], r["q"]) in N: r[hard] = N[r["firm"], r["q"]]
        print(f"  with the company number in place of the hardest rival: closer {wins(R, hard)}/{len(R)}, rival miss {pmiss(R, hard):.3f}")
    print(f"\nk by year end: " + ", ".join(f"{y} {MAIN.kval(mi(f'{y}-12')):.2f}" for y in range(2015, 2026)))
    for f in FIRMS:
        S = [r["stock"] for r in C if r["firm"] == f]; Lr = [r["lead"] for r in C if r["firm"] == f]
        print(f"  {f:9s} own stock months {min(S):.1f} to {max(S):.1f}; days from forecast to results: shortest {min(Lr)}, middle {st.median(Lr)}")
    print("\nWhole verdict rule with one piece left out")
    for lbl, key in (("quarter", lambda r: r["q"] // 3 if r["firm"] != "clas" else r["q"]), ("single result", lambda r: (r["firm"], r["q"])), ("year", lambda r: r["q"] // 12), ("firm", lambda r: r["firm"])):
        J = {k: judge([r for r in C if key(r) != k]) for k in sorted({key(r) for r in C}, key=str)}
        words = {}
        for j in J.values(): words[j["word"]] = words.get(j["word"], 0) + 1
        print(f"  each {lbl}: {words}; main miss {min(j['main'] for j in J.values()):.3f} to {max(j['main'] for j in J.values()):.3f}, rival {min(j['rival'] for j in J.values()):.3f} to {max(j['rival'] for j in J.values()):.3f}")
        if lbl in ("year", "firm"):
            for k, j in J.items(): print(f"     without {k}: {j['main']:.3f} against {j['rival']:.3f} ({j['hard']}), {j['wins']}/{j['n']}, firms {j['beat']} -> {j['word']}")
    with open("data/out_detail.csv", "w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); keys = [k for k in A[0] if k != "q"]; w.writerow(["period_end"] + keys)
        for r in A: w.writerow([ms(r["q"])] + [round(r[k], 3) if isinstance(r[k], float) else r[k] for k in keys])
