"""Scores the frozen formula. Reads reported.csv, outlook.csv, purchases.csv, snow_months.csv. No choices are made here."""
import csv, datetime as dt, functools, pathlib, statistics as st
cache = functools.lru_cache(maxsize=None)
H = pathlib.Path(__file__).resolve().parent
rd = lambda f: list(csv.DictReader(open(H / f, encoding="utf-8")))
A = {r["period"]: float(r["net_sales_usd_m"]) for r in rd("reported.csv")}
REL = {r["period"]: r["company_release_date"] for r in rd("reported.csv")}
OUT = {(r["for_period"]): (float(r["low_usd_m"]), float(r["high_usd_m"]), r["printed"]) for r in rd("outlook.csv")}
BUY = [(r["name"], dt.date.fromisoformat(r["completed"]), float(r["yearly_sales_usd_m"])) for r in rd("purchases.csv") if r["yearly_sales_usd_m"]]
SNOW = {}
for r in rd("snow_months.csv"): SNOW[(r["city"], r["month"])] = float(r["snow"])
CITIES = sorted({c for c, _ in SNOW})

def yq(p): return int(p[:4]), int(p[-1])
def lag(p, k):
    y, q = yq(p); n = y * 4 + q - 1 - k
    return f"{n // 4}Q{n % 4 + 1}"
def span(p):
    y, q = yq(p); a = dt.date(y, 3 * q - 2, 1); b = dt.date(y + (q == 4), 1 if q == 4 else 3 * q + 1, 1)
    return a, b
def cut(p):
    y, q = yq(p); return dt.date(y + 1, 1, 10) if q == 4 else dt.date(y, 4, 10)

# ---- snow
def months(p):
    y, q = yq(p); return [f"{y}-{m:02d}" for m in ((10, 11, 12) if q == 4 else (1, 2, 3))]
@cache
def city_q(c, p):
    v = [SNOW.get((c, m)) for m in months(p)]
    return None if None in v else v
@cache
def snow(p, how="mean", skip=None, two=False):
    pct, tot, nor = [], 0, 0
    for c in CITIES:
        if c == skip: continue
        v = city_q(c, p)
        past = [w for k in range(1, 11) if (w := city_q(c, lag(p, 4 * k)))]
        if v is None or len(past) < 5: continue
        n = st.mean(sum(w) for w in past)
        x = sum(v) if not two else v[0] + v[1] + st.mean(w[2] for w in past)
        pct.append(x / n - 1); tot += x; nor += n
    if len(pct) < 9: return None
    return st.mean(pct) if how == "mean" else tot / nor - 1

# ---- purchases added back, seen from forecast date d
@cache
def pf(q, d):
    if q not in A: return None
    a, b = span(q); add = 0
    for _, done, yearly in BUY:
        if done <= d:
            off = max(0, min((b - a).days, (done - a).days)); add += yearly / 4 * off / (b - a).days
    return A[q] + add
def raw(q, d): return A.get(q)

def share(p, n, f):
    d = cut(p); y = yq(p)[0]; s = []
    for k in range(1, n + 1):
        v = [f(f"{y - k}Q{i}", d) for i in (1, 2, 3, 4)]
        if None not in v: s.append(v[0] / sum(v))
    return st.mean(s) if s else None
@cache
def base(p, lvl=0.5, n=3, f=pf):
    if p not in OUT: return None
    lo, hi, _ = OUT[p]; o = lo + lvl * (hi - lo); y, q = yq(p)
    if q == 4: return o - A[f"{y}9M"]
    s = share(p, n, f); return None if s is None else o * s

PERIODS = [f"{y}Q{q}" for y in range(2010, 2027) for q in (1, 4) if f"{y}Q{q}" in A]
def odd(p): return 2020 <= yq(p)[0] <= 2023

def learn(p, X, Y, same=False, keep_odd=False, minimum=3):
    """slope through zero of Y on X over earlier periods"""
    t = [q for q in PERIODS if q < p and (keep_odd or not odd(q)) and (not same or q[-1] == p[-1]) and X(q) is not None and Y(q) is not None]
    if len(t) < minimum: return None
    return max(0.0, sum(X(q) * Y(q) for q in t) / sum(X(q) ** 2 for q in t))
def gap(q):
    b = base(q); return None if b is None else A[q] - b

def main(p, S=snow, keep_odd=False, same=False, asof=None):
    b, s = base(p), (asof or S)(p)
    if b is None or s is None: return None
    B = learn(p, S, gap, same, keep_odd)
    if B is None and same: B = learn(p, S, gap)
    return None if B is None else b + B * s
def s1(p):
    b, s = base(p), snow(p)
    B = learn(p, snow, lambda q: None if base(q) is None else A[q] / base(q) - 1)
    return None if None in (b, s, B) else b * (1 + B * s)
def s2(p): return main(p, S=lambda q: snow(q, "total"))
def s3(p): return main(p, same=True)
def ds(q):
    a, b = snow(q), snow(lag(q, 4)); return None if None in (a, b) else a - b
def b_noout(p):
    f = lambda q: None if lag(q, 4) not in A else A[q] - pf(lag(q, 4), cut(q))
    B = learn(p, ds, f); return None if B is None or ds(p) is None else pf(lag(p, 4), cut(p)) + B * ds(p)
def b_nonorm(p):
    B = learn(p, ds, gap); return None if B is None or base(p) is None else base(p) + B * ds(p)
def b_fixed(p): return None if base(p) is None or snow(p) is None else base(p) * (1 + 0.25 * snow(p))

# ---- rivals without the signal
R = {}
for nm, l in (("low", 0), ("middle", .5), ("high", 1)):
    for sn, n in (("3-year share", 3), ("last-year share", 1)):
        for fn, f in (("added back", pf), ("as reported", raw)):
            R[f"outlook {nm}, {sn}, {fn}"] = lambda p, l=l, n=n, f=f: base(p, l, n, f)
def bias(p, same):
    t = [gap(q) for q in PERIODS if q < p and not odd(q) and (not same or q[-1] == p[-1]) and gap(q) is not None]
    return None if base(p) is None or not t else base(p) + st.mean(t)
R["outlook middle + usual miss"] = lambda p: bias(p, False)
R["outlook middle + usual miss, by season"] = lambda p: bias(p, True)
def g(q, k, f, d):
    a, b = f(q, d), f(lag(q, k), d); return None if None in (a, b) else a / b
def ya(p, f): return f(lag(p, 4), cut(p))
def mul(*v): 
    x = 1
    for i in v:
        if i is None: return None
        x *= i
    return x
def four(p, f):
    d = cut(p); a = [f(lag(p, k), d) for k in range(1, 9)]
    return None if None in a else sum(a[:4]) / sum(a[4:])
for fn, f in (("as reported", raw), ("added back", pf)):
    R[f"year ago, {fn}"] = lambda p, f=f: ya(p, f)
    R[f"year ago x latest growth, {fn}"] = lambda p, f=f: mul(ya(p, f), g(lag(p, 1), 4, f, cut(p)))
    R[f"year ago x four-quarter growth, {fn}"] = lambda p, f=f: mul(ya(p, f), four(p, f))
def two(p):
    v = [pf(lag(p, k), cut(p)) for k in (4, 8)]; return None if None in v else st.mean(v)
R["same quarter, last two years"] = two
R["last quarter"] = lambda p: A.get(lag(p, 1))
R["half year ago, half last quarter"] = lambda p: None if ya(p, pf) is None else (ya(p, pf) + A[lag(p, 1)]) / 2
def pattern(p):
    d = cut(p); s = [x for k in (4, 8, 12) if (x := g(lag(p, k), 1, pf, d))]
    return A[lag(p, 1)] * st.mean(s) if s else None
R["last quarter x usual step"] = pattern
SIDE = {"S1 percent": s1, "S2 total inches": s2, "S3 own B by season": s3}
SHORT = {"no outlook": b_noout, "no normal": b_nonorm, "no learning (0.25)": b_fixed, **SIDE}

def miss(f, p):
    v = f(p); return None if v is None else abs(v / A[p] - 1) * 100
def avg(f, P): return st.mean(miss(f, p) for p in P)
def table(D, P):
    return sorted(((avg(f, P), n) for n, f in D.items() if all(miss(f, p) is not None for p in P)))
def wins(f, h, P): return sum(miss(f, p) < miss(h, p) for p in P)
def verdict(w, n, m, h, w8, n8=8):
    if n < 12: return "too few"
    if w / n >= .7 and w8 >= 5 and m < h: return "worth building"
    if m <= .9 * h and w / n >= .5: return "build with caution"
    return "skip"
def grade(f, h, P):
    w, m, k = wins(f, h, P), avg(f, P), avg(h, P); L = P[-8:]; w8 = wins(f, h, L)
    return verdict(w, len(P), m, k, w8), w, len(P), m, k, w8, avg(f, L), avg(h, L)
def show(t, g_): print(f"{t:46s} {g_[0]:19s} won {g_[1]}/{g_[2]}  miss {g_[3]:.2f}% v {g_[4]:.2f}%  last 8: {g_[5]} won, {g_[6]:.2f}% v {g_[7]:.2f}%")

if __name__ == "__main__":
    ALL = [p for p in PERIODS if main(p) is not None]
    C = [p for p in ALL if not odd(p)]
    T = table(R, C); hn = T[0][1]; h = R[hn]
    print("counted", len(C), C); print("\nGRADE A: rivals without snow, average miss on counted periods")
    for m, n in T: print(f"  {m:6.2f}  {n}")
    print("  not scorable on every counted period:", [n for n in R if n not in {x[1] for x in T}])
    G = grade(main, h, C); print("\nHardest:", hn); show("MAIN v hardest (VERDICT)", G)
    w = G[1] - 1; print("one win flipped:", verdict(w, len(C), G[3], G[4], G[5] - 1), f"({w}/{len(C)}, last eight {G[5]-1})")
    base_f = lambda p: base(p); show("main v plain outlook middle (what snow adds)", grade(main, base_f, C))
    print("\nGRADE B: shorter forms and side versions")
    TB = table(SHORT, C)
    for m, n in TB: print(f"  {m:6.2f}  {n}")
    show("main v best shorter form (" + TB[0][1] + ")", grade(main, SHORT[TB[0][1]], C))
    for n, f in SHORT.items():
        if miss(f, C[0]) is not None: show("  " + n + " v hardest", grade(f, h, C))
    print("\nBY SEASON")
    bs = {}
    for q, nm in (("4", "Oct-Dec"), ("1", "Jan-Mar")):
        P = [p for p in C if p[-1] == q]; t = table(R, P); bs[q] = R[t[0][1]]
        print(f"{nm}: n {len(P)}, main {avg(main,P):.2f}%, pooled hardest {avg(h,P):.2f}% won {wins(main,h,P)}, season's own hardest {t[0][0]:.2f}% ({t[0][1]}) won {wins(main,bs[q],P)}, plain outlook middle {avg(base_f,P):.2f}%")
    show("main v best rival of each season joined", grade(main, lambda p: bs[p[-1]](p), C))
    print("\nCHECKS")
    t = table(R, ALL)
    print("all scored periods", len(ALL)); show("  v hardest on all: " + t[0][1], grade(main, R[t[0][1]], ALL)); show("  v the counted hardest", grade(main, h, ALL))
    hint = {"2024Q1", "2024Q4"}
    for nm, X in (("without Q1 2024, Q4 2024", hint), ("without all five hinted", hint | {"2014Q4", "2025Q4", "2026Q1"})):
        P = [p for p in C if p not in X]; tt = table(R, P); show(nm + ": " + tt[0][1][:18], grade(main, R[tt[0][1]], P))
    vs = {}
    for x in C:
        P = [p for p in C if p != x]; tt = table(R, P); z = grade(main, R[tt[0][1]], P); vs.setdefault(z[0], []).append(f"{x} {z[1]}/{z[2]} {z[3]:.2f}v{z[4]:.2f}")
    for k, v in vs.items(): print("  leave one out ->", k, len(v), v)
    show("learning with 2020-2023 too", grade(lambda p: main(p, keep_odd=True), h, C))
    show("third month set to normal", grade(lambda p: main(p, asof=lambda q: snow(q, two=True)), h, C))
    print("each city left out, main's miss:", {c: round(avg(lambda p: main(p, S=lambda q: snow(q, skip=c)), C), 2) for c in CITIES})
    side = [(main(p) > base(p)) == (A[p] > base(p)) for p in C]; print("right side of the outlook middle:", sum(side), "of", len(side), "; actual above it:", sum(A[p] > base(p) for p in C))
    xs, ys = [snow(p) for p in C], [gap(p) / base(p) for p in C]; print("correlation of snow with the gap from the outlook, counted:", round(st.correlation(xs, ys), 2))
    print("\nPERIOD  snow%   B     base   main   rival  actual | main% rival% base% | release  days after cut-off")
    for p in ALL:
        B = learn(p, snow, gap); dd = (dt.date.fromisoformat(REL[p]) - cut(p)).days if REL.get(p) else ""
        print(f"{p}{'*' if odd(p) else ' '} {snow(p)*100:6.0f} {B:6.1f} {base(p):7.1f} {main(p):6.1f} {h(p):6.1f} {A[p]:7.1f} | " + " ".join(f"{(f(p)/A[p]-1)*100:6.1f}" for f in (main, h, base_f)) + f" | {REL.get(p,'')} {dd}")
