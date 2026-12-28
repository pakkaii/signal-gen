"""Scorer for c_beijing_energy. Rules: frozen_choices.json. Prints percentages only, never a reported figure.
Reads data/notices.csv, data/tariffs.csv, data/revenue.csv, data/fx.csv (and data/ks_*.csv for Kong Sun).
Run: python -I -X utf8 score.py > out_first.txt"""
import csv, datetime as dt, math, pathlib, statistics as st
H = pathlib.Path(__file__).resolve().parent
D = lambda s: dt.date(int(s[:4]), int(s[4:6]), int(s[6:8]))
hi = lambda s: int(s[:4]) * 2 + int(s[-1]) - 1                # half-year number
hs = lambda i: f"{i // 2}H{i % 2 + 1}"
rows = lambda f: list(csv.DictReader(open(H / "data" / f, encoding="utf8")))
LEAD, FIRST = 5, hi("2014H2")
# Part of each quarter's printed output that belongs to subsidiaries, 2014Q1 to 2016Q4: capacity x days owned (frozen_choices.json, "ownership")
S = {"2014Q1": {"Qinghai": 20 / 200, "Inner Mongolia": 45 * (5 + 4) / 90 / 195}, "2014Q2": {"Qinghai": (20 + 180 * 18 / 91) / 200, "Inner Mongolia": (90 + 40 * 88 / 91) / 195},
     "2014Q3": {"Inner Mongolia": 130 / 235}, "2014Q4": {"Inner Mongolia": 130 / 235}, "2015Q1": {"Inner Mongolia": 130 / 170, "Xinjiang": 0},
     "2015Q2": {"Inner Mongolia": 130 / 170, "Xinjiang": (80 * 90 / 91 + 20 * 33 / 91) / 100}, "2015Q3": {"Inner Mongolia": (130 + 140 * 7 / 92) / 330, "Zhejiang": 0},
     "2015Q4": {"Inner Mongolia": 270 / 330, "Hubei": 64 / 92}, **{f"2016Q{i}": {"Inner Mongolia": 270 / 330} for i in (1, 2, 3, 4)}}
def share(q, prov):
    if q >= "2017": return 1.0
    return 0.0 if prov in ("Fujian", "Jiangsu", "Ningxia") else S[q].get(prov, 1.0)

N, NDATE, CAP = {}, {}, {}                                     # notice -> province -> [quarter, year to date]; subsidiaries' MW, British plants apart
for r in rows("notices.csv"):
    if r["name"].endswith("c") or r["held"] == "other": continue
    q = r["period"]; NDATE[q] = D(r["date"]); x = N.setdefault(q, {}).setdefault(r["province"], [0.0, 0.0])
    x[0] += float(r["quarter"]); x[1] += float(r["ytd"])
    CAP[q, r["province"] == "UK"] = CAP.get((q, r["province"] == "UK"), 0) + float(r["capacity"]) * share(q, r["province"])
def mwh(h):
    """subsidiaries' output by province in half-year h, from the notices alone"""
    y, a, b = h // 2, *(("Q1", "Q2") if h % 2 == 0 else ("Q3", "Q4")); b, a = f"{y}{b}", f"{y}{a}"
    if b not in N or (h % 2 and f"{y}Q2" not in N): return None
    prev = N[f"{y}Q2"] if h % 2 else {}
    out = {}
    for p in set(N[b]) | set(prev):
        q2, ytd = N[b].get(p, (0.0, 0.0)); total = ytd - prev.get(p, (0.0, 0.0))[1]
        if p in ("Fujian", "Zhejiang") and y == 2015: total = 0.0
        out[p] = q2 * share(b, p) + (total - q2) * share(a, p)
    return out
def capm(h, both, asof):
    y, a, b = h // 2, *(("Q1", "Q2") if h % 2 == 0 else ("Q3", "Q4")); get = lambda q: None if (q, False) not in CAP else CAP[q, False] + (CAP.get((q, True), 0) if asof < UK_OUT else 0)
    v = [get(f"{y}{a}")] + ([get(f"{y}{b}")] if both else [])
    return None if None in v else sum(v) / len(v)

FX = {hi(r["half"]): float(r["cny_per_hkd"]) for r in rows("fx.csv")}
fx = lambda cur, h, year: 1.0 if cur == "RMB" else (FX[h] + FX[h - 1]) / 2 if year else FX[h]
P = {}                                                         # report -> (date, currency, year to date)
for r in rows("revenue.csv"): P[hi(r["report"])] = (D(r["date"]), r["currency"], float(r["ytd"]))
T, TD = {}, {}                                                 # report -> province -> [MWh or None, revenue]; the report covers the half (H1) or the year (H2)
for r in rows("tariffs.csv"):
    h = hi(r["report"]); TD[h] = D(r["date"]); x = T.setdefault(h, {}).setdefault(r["province"], [0.0, 0.0])
    x[0] = None if r["mwh"] == "" else x[0] + float(r["mwh"]); x[1] += float(r["revenue"]) * fx(r["currency"], h, h % 2 == 1)
def tariffs(h):
    """RMB per MWh by province and on average in report h; output from the report if it splits subsidiaries, else from the notices"""
    m = {p: v[0] for p, v in T[h].items()}
    if None in m.values():
        a = mwh(h); b = mwh(h - 1) if h % 2 else {}
        m = {p: a.get(p, 0) + b.get(p, 0) for p in T[h]}
    good = {p: (m[p], T[h][p][1]) for p in T[h] if m[p] > 0 and T[h][p][1] > 0}
    return {p: r / x for p, (x, r) in good.items()}, sum(r for _, r in good.values()) / sum(x for x, _ in good.values())

UK_OUT, OUT26 = hi("2019H1"), hi("2026H1")
def rev(h, asof=None):
    """half-year revenue in RMB million as first printed; for forecasts from the first half of 2019 the British plants, sold in March 2019, are taken out"""
    if h not in P or (h % 2 and h - 1 not in P): return None
    d, c, y = P[h]; k = fx(c, h, False)
    v = y * k if h % 2 == 0 else (y - P[h - 1][2]) * k if c == P[h - 1][1] else None
    if v is None: return None
    if h == hi("2014H2"): v += T[h - 1].get("Fujian", [0, 0])[1] / (FX[h - 1] / FX[h])        # Fujian's roof plant was still in the first half
    if asof is not None and asof >= UK_OUT and h in T:
        uk = T[h].get("UK", [0, 0])[1] - (T.get(h - 1, {}).get("UK", [0, 0])[1] if h % 2 else 0); v -= uk
    return v
def scope(h):
    """2026: plants handed over in December 2025; last year's output as reprinted in the 2026 notices over last year's as first printed"""
    return SC26 if h in (OUT26, OUT26 + 1) else 1.0
try: SC26 = float(rows("scope2026.csv")[0]["ratio"])
except FileNotFoundError: SC26 = 1.0

try: ALERT = float(rows("alert2019.csv")[0]["growth_factor"])
except FileNotFoundError: ALERT = None

def forecasts(h, scoped=True):
    m = mwh(h); y, e = h // 2, "Q2" if h % 2 == 0 else "Q4"
    if m is None: return None
    on = NDATE[f"{y}{e}"]; rep = max(k for k in TD if TD[k] <= on and k < h)
    if rep != h - 1: return None
    t, avg = tariffs(rep); tot = sum(m.values()); f = scope(h) if scoped else 1.0
    ours = sum(x * t.get(p, avg) for p, x in m.items())
    val = lambda k: None if rev(k, h) is None else rev(k, h) * f
    raw = lambda k: rev(k, h)
    B, Y, B4 = val(h - 1), val(h - 2), val(h - 3)
    g = B / B4 if B4 and B4 > 0 else None
    yr = [val(h - i) for i in range(1, 5)]; g12 = (yr[0] + yr[1]) / (yr[2] + yr[3]) if None not in yr else None
    def mean(n):
        v = [val(h - i) for i in range(1, n + 1)]; v = [x for x in v if x is not None]; return sum(v) / len(v)
    steps = [math.log(val(h - 2 * n) / val(h - 2 * n - 1)) for n in (1, 2, 3) if (val(h - 2 * n) or 0) > 0 and (val(h - 2 * n - 1) or 0) > 0]
    s = {"last half-year": B, "year ago": Y, "year ago x latest yearly growth": Y * g if Y and g else None, "year ago x 12-month growth": Y * g12 if Y and g12 else None,
         "last half-year x usual season (up to 3 years)": B * math.exp(sum(steps) / len(steps)) if steps else None,
         "same half-year, mean of last 2 years": (Y + val(h - 4)) / 2 if Y and val(h - 4) else None}
    for n in (3, 4, 6, 8): s[f"average of last {n}"] = mean(n)
    p4 = [val(h - 2 - i) for i in (1, 2)]; s["average of last 4 x usual season"] = mean(4) * math.exp(sum(steps) / len(steps) / 2) if steps else None
    capr = {}
    for both, nm in ((False, "opening-quarter capacity"), (True, "average capacity")):
        c0, c1, c2 = capm(h, both, h), capm(h - 1, both, h), capm(h - 2, both, h); f_ = scope(h) if scoped else 1.0
        # with plants gone from the capacity table, last year's capacity already includes them, so the scope step is not applied twice
        if Y and c0 and c2: s[f"year ago x growth in {nm}"] = capr[both, "y"] = Y / f_ * c0 / c2
        else: s[f"year ago x growth in {nm}"] = None
        if c0 and c1: s[f"last half-year x growth in {nm}"] = capr[both, "l"] = B / f_ * c0 / c1
        else: s[f"last half-year x growth in {nm}"] = None
        s[f"last half-year x growth in {nm} x usual season"] = capr[both, "l"] * math.exp(sum(steps) / len(steps)) if (both, "l") in capr and steps else None
        old = tariffs(rep - 2)[1] if rep - 2 in T else None
        s[f"year ago x growth in {nm} x newest yearly tariff change"] = capr[both, "y"] * avg / old if (both, "y") in capr and old else None
    z = lambda k: s[k] if s[k] is not None else B
    mix = lambda a, b: (z(a) + z(b)) / 2
    A = [f"average of last {n}" for n in (3, 4, 6, 8)]; G = "year ago x latest yearly growth"
    pairs = [("last half-year", "year ago"), ("last half-year", G), ("year ago", G), (G, "last half-year x usual season (up to 3 years)"), ("year ago", "last half-year x usual season (up to 3 years)")]
    pairs += [(b, a) for b in ("last half-year", "year ago", G) for a in A]
    for nm in ("opening-quarter capacity", "average capacity"):
        pairs += [(f"year ago x growth in {nm}", b) for b in ("last half-year", "year ago", G, "average of last 4", f"last half-year x growth in {nm} x usual season")]
    for a, b in pairs: s[f"half: {a} / half: {b}"] = mix(a, b)
    fell = [n for n in s if s[n] is None]; s = {n: (B if v is None else v) for n, v in s.items()}
    # amendment 1: on 15 January 2019, the day of the notice, the company said how much revenue of 2018 would grow at least; every rival also in a form that uses it
    al = ALERT * P[h - 2][2] - P[h - 1][2] if h == hi("2018H2") and ALERT else None
    s |= {n + " (alert of January 2019 used)": al if al is not None else v for n, v in list(s.items())}
    lm = lambda k: sum(mwh(k).values()) if mwh(k) else None
    def unit(ks):
        a = [(raw(k), lm(k)) for k in ks]; return None if any(None in x for x in a) else sum(x for x, _ in a) / sum(x for _, x in a)
    u1, u2, uy = unit([h - 1]), unit([h - 1, h - 2]), unit([h - 2])
    short = {"S1 total output x average tariff of the newest report": tot * avg, "S2 total output x revenue per MWh of the same half a year ago": tot * (uy or avg),
             "S3 total output x revenue per MWh of the last two half-years": tot * (u2 or avg), "total output x revenue per MWh of the last half-year": tot * (u1 or avg)}
    return dict(on=on, ours=ours, base=B, simple=s, short=short, fell=fell, new=sum(x for p, x in m.items() if p not in t) / tot)

def cases(first=FIRST, last=hi("2026H1"), scoped=True):
    out = []
    for h in range(first, last + 1):
        a = rev(h); f = forecasts(h, scoped)
        if a is None or f is None or f["base"] is None: print("  (no forecast for", hs(h) + ")"); continue
        lead = (P[h][0] - f["on"]).days
        if lead < LEAD: print("  (no lead for", hs(h) + ")"); continue
        out.append(dict(h=h, a=a, lead=lead, **f))
    return out

outside = lambda h: not 2020 <= h // 2 <= 2023
def misses(C, fn, how):
    m = st.mean(c["a"] for c in C); return [abs(fn(c) - c["a"]) / (c["a"] if how == "own" else m) * 100 for c in C]
def grade(w, n, w8, mo, mr):
    if n < 12: return "too few"
    if w / n >= .7 and w8 >= 5 and mo < mr: return "worth building"
    if mo <= .9 * mr and w / n >= .5: return "caution"
    return "skip"
RANK = {"too few": 0, "skip": 1, "caution": 2, "worth building": 3}
def compare(C, a, b, how):
    x, y = misses(C, a, how), misses(C, b, how); win = [i < j for i, j in zip(x, y)]
    return sum(win), len(C), sum(win[-8:]), st.mean(x), st.mean(y), st.mean(x[-8:]), st.mean(y[-8:])
def line(nm, C, a, b, how):
    if not C: return
    w, n, w8, mo, mr, m8, r8 = compare(C, a, b, how)
    print(f"  {nm[:104]:104} won {w:2}/{n:<2} ours {mo:6.1f}%  rival {mr:6.1f}%  last 8: {w8} ({m8:.1f}% v {r8:.1f}%)  {grade(w, n, w8, mo, mr)}")

def main():
    ALL = cases(); C = [c for c in ALL if outside(c["h"])]; ours = lambda c: c["ours"]; names = list(C[0]["simple"])
    print(f"Beijing Energy International, half-year revenue. Counted half-years outside 2020 to 2023: {len(C)}: " + " ".join(hs(c["h"]) for c in C))
    print("days of lead:", " ".join(str(c["lead"]) for c in C), "| middle", st.median(c["lead"] for c in C)); G = {}
    for how, nm in (("own", "share of the half-year itself"), ("avg", "share of the average half-year")):
        rk = sorted(names, key=lambda n: st.mean(misses(C, lambda c: c["simple"][n], how)))
        print(f"\nGRADE A, miss as a {nm} (hardest first)")
        for n in rk: line(n + (f" [{sum(n in c['fell'] for c in C)} fell back]" if any(n in c["fell"] for c in C) else ""), C, ours, lambda c: c["simple"][n], how)
        hard = rk[0]; rv = lambda c: c["simple"][hard]; w, n, w8, mo, mr, *_ = compare(C, ours, rv, how); g = grade(w, n, w8, mo, mr)
        fl = [grade(w - 1, n, w8 - d, mo, mr) for d in (0, 1)]
        if g == "worth building" and any(x != g for x in fl): g = "caution"
        G[how] = g; print(f"hardest: {hard}\n=> {g}: {w} of {n}, {mo:.2f}% against {mr:.2f}%, last 8: {w8}. One win flipped (outside, inside the last 8): {fl}")
        print("GRADE B, ours against other uses of the same output"); [line(k, C, ours, lambda c: c["short"][k], how) for k in C[0]["short"]]
        print("other uses against the hardest simple forecast"); [line(k, C, lambda c: c["short"][k], rv, how) for k in C[0]["short"]]
        print("VIEWS against the hardest simple forecast; (own) = hardest picked again on that view")
        no = lambda *L: [c for c in C if hs(c["h"]) not in L]
        X = {"all, 2020 to 2023 included": ALL, "2020 to 2023 only": [c for c in ALL if not outside(c["h"])], "before 2020": [c for c in C if c["h"] < hi("2020H1")], "from 2024": [c for c in C if c["h"] >= hi("2024H1")],
             "without 2014H2": no("2014H2"), "without 2014H2 to 2015H2 (ownership by capacity and days)": no("2014H2", "2015H1", "2015H2"), "without 2026H1": no("2026H1"), "without 2019H1 (British plants)": no("2019H1"),
             "without 2024 (base inside 2020 to 2023)": no("2024H1", "2024H2")}
        for k, v in X.items():
            line(k, v, ours, rv, how)
            if v:
                q = min(names, key=lambda n: st.mean(misses(v, lambda c: c["simple"][n], how)))
                if q != hard: line(f"   (own: {q})", v, ours, lambda c: c["simple"][q], how)
        E = [c for c in cases(scoped=False) if outside(c["h"])]; line("2026H1 rivals without the December 2025 step", E, ours, rv, how)
        ch = {}
        for c in C:
            D_ = [x for x in C if x is not c]; r = min(names, key=lambda n: st.mean(misses(D_, lambda c: c["simple"][n], how)))
            w, n, w8, mo, mr, *_ = compare(D_, ours, lambda c: c["simple"][r], how); ch[hs(c["h"])] = grade(w, n, w8, mo, mr)
        print("LEAVE ONE OUT (hardest picked again):", ch)
    print("\nVERDICT (lower of the two):", min(G.values(), key=RANK.get))
    print("\nHALF-YEAR BY HALF-YEAR, signed miss in % of the half-year itself")
    h1 = min(names, key=lambda n: st.mean(misses(C, lambda c: c["simple"][n], "own")))
    for c in ALL:
        x, y, z = ((v / c["a"] - 1) * 100 for v in (c["ours"], c["simple"][h1], c["short"]["S1 total output x average tariff of the newest report"]))
        print(f"  {hs(c['h'])} lead {c['lead']:2}  moved {(c['a'] / c['base'] - 1) * 100:+7.1f}  ours {x:+6.1f}  S1 {z:+6.1f}  hardest {y:+6.1f}  {'won' if abs(x) < abs(y) else 'lost'}{'' if outside(c['h']) else '  (not counted)'}  new provinces {c['new'] * 100:.0f}% of output")
    e = [(c["ours"] / c["a"] - 1) * 100 for c in C]; print(f"average signed miss {st.mean(e):+.1f}%, last 5 {st.mean(e[-5:]):+.1f}%")
    d = [(c["ours"] > c["base"]) == (c["a"] > c["base"]) for c in C]; print("direction from the last half-year right:", sum(d), "of", len(d))
    big = sorted(C, key=lambda c: -abs(c["a"] / c["base"] - 1))[:len(C) // 3]; line("third of half-years that moved most", big, ours, lambda c: c["simple"][h1], "own")
    return ALL

# ---------------------------------------------------------------- Kong Sun, second member (its reports give no revenue by province)
def kongsun():
    M = {hi(r["period"]): (D(r["date"]), float(r["ytd"])) for r in rows("ks_notices.csv")}; R = {hi(r["report"]): (D(r["date"]), float(r["ytd"])) for r in rows("ks_revenue.csv")}
    half = lambda X, h: None if h not in X or (h % 2 and h - 1 not in X) else X[h][1] - (X[h - 1][1] if h % 2 else 0)
    out = []
    for h in range(hi("2017H2"), hi("2026H1") + 1):
        a, m = half(R, h), half(M, h)
        if None in (a, m) or h - 1 not in R or h - 1 not in M or (R[h][0] - M[h][0]).days < LEAD: print("  (Kong Sun: no forecast for", hs(h) + ")"); continue
        val = lambda k: half(R, k); B, Y, B4 = val(h - 1), val(h - 2), val(h - 3); g = B / B4 if B4 else None
        mean = lambda n: (lambda v: sum(v) / len(v))([x for x in (val(h - i) for i in range(1, n + 1)) if x is not None])
        steps = [math.log(val(h - 2 * n) / val(h - 2 * n - 1)) for n in (1, 2, 3) if val(h - 2 * n) and val(h - 2 * n - 1)]
        s = {"last half-year": B, "year ago": Y or B, "year ago x latest yearly growth": Y * g if Y and g else B, "last half-year x usual season (up to 3 years)": B * math.exp(sum(steps) / len(steps)) if steps else B,
             "same half-year, mean of last 2 years": (Y + val(h - 4)) / 2 if Y and val(h - 4) else B, **{f"average of last {n}": mean(n) for n in (3, 4, 6, 8)}}
        for x, y in [("last half-year", "year ago"), ("last half-year", "year ago x latest yearly growth"), ("year ago", "year ago x latest yearly growth"), ("year ago", "last half-year x usual season (up to 3 years)")] + [(b, f"average of last {n}") for b in ("last half-year", "year ago", "year ago x latest yearly growth") for n in (3, 4, 6, 8)]:
            s[f"half: {x} / half: {y}"] = (s[x] + s[y]) / 2
        out.append(dict(h=h, a=a, base=B, lead=(R[h][0] - M[h][0]).days, ours=m * R[h - 1][1] / M[h - 1][1], simple=s))     # newest report: its revenue over the same months' output
    return out

def second(ALL):
    K = kongsun(); C = [c for c in K if outside(c["h"])]; ours = lambda c: c["ours"]
    print(f"\n==== KONG SUN alone (side result): {len(C)} counted half-years: " + " ".join(hs(c["h"]) for c in C), "| lead", " ".join(str(c["lead"]) for c in C))
    for how in ("own", "avg"):
        for n in sorted(C[0]["simple"], key=lambda n: st.mean(misses(C, lambda c: c["simple"][n], how)))[:5]: line(f"[{how}] {n}", C, ours, lambda c: c["simple"][n], how)
    for c in K: print(f"  {hs(c['h'])} moved {(c['a'] / c['base'] - 1) * 100:+6.1f}  ours {(c['ours'] / c['a'] - 1) * 100:+6.1f}{'' if outside(c['h']) else '  (not counted)'}")
    print("\n==== BOTH, one half-year = one period: each company's miss as a share of its own half-year, averaged")
    B = {c["h"]: c for c in ALL if outside(c["h"])}; KK = {c["h"]: c for c in C}; m = lambda c, v: abs(v / c["a"] - 1) * 100
    def pool(fn): return [st.mean(m(c, fn(c)) for c in (B.get(h), KK.get(h)) if c) for h in sorted(set(B) | set(KK))]
    x = pool(ours); r = {n: pool(lambda c: c["simple"][n]) for n in C[0]["simple"]}
    for n in sorted(r, key=lambda n: st.mean(r[n]))[:5]:
        w = [i < j for i, j in zip(x, r[n])]; print(f"  {n[:90]:90} won {sum(w)}/{len(w)} ours {st.mean(x):.1f}% rival {st.mean(r[n]):.1f}% last 8: {sum(w[-8:])}  {grade(sum(w), len(w), sum(w[-8:]), st.mean(x), st.mean(r[n]))}")

if __name__ == "__main__":
    ALL = main()
    if (H / "data/ks_revenue.csv").exists(): second(ALL)
