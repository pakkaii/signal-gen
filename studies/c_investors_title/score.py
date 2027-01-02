"""Scorer for c_investors_title. Rules: frozen_choices.json.
Run: python -I -X utf8 score.py --layout   (dates and which rivals are out in time only, no money)
     python -I -X utf8 score.py --dry      (invented money, tries the code)
     python -I -X utf8 score.py > out_first.txt
Reads data/facts_*.json and data/sub_*.json (data.sec.gov), data/h15_treasury.csv (Federal Reserve Board) and
data/redfin_monthly_*.csv (home sales, private use, never printed by period). Money in millions of US dollars."""
import csv, datetime as dt, json, math, pathlib, random, statistics as st, sys
import numpy as np
H = pathlib.Path(__file__).resolve().parent; DATA = H / "data"
D, day = dt.date.fromisoformat, dt.timedelta
CUT = 5                                                    # a rival's results must be out at least this many days before Investors Title's first print
CAP = (.5, 2.0)                                            # limits for one rival's growth
qi = lambda y, n: y * 4 + n - 1
qs = lambda i: f"{i // 4}Q{i % 4 + 1}"
qe = lambda i: dt.date(i // 4 + (i % 4 == 3), (i % 4 * 3 + 3) % 12 + 1, 1) - day(1)
RIV = {"stc": "Stewart", "faf": "First American"}
START = qi(2013, 1)                                        # first counted quarter
# purchases worth 5% or more of the buyer's revenue of the year before: out from the quarter of closing to the same quarter a year later
BOUGHT = {"stc": [*range(qi(2020, 3), qi(2022, 4) + 1), *range(qi(2025, 4), qi(2026, 4) + 1)], "faf": [*range(qi(2020, 1), qi(2021, 1) + 1)]}
OWN = range(qi(2016, 4), qi(2017, 3) + 1)                  # University Title, October 2016: these quarters are not counted
SEEN = {qi(2026, 2), qi(2026, 3)}
DRY = "--dry" in sys.argv
GAINS = {"stc": lambda f: ("OtherNonoperatingGainsLosses", "GainLossOnInvestments", "RealizedInvestmentGainsLosses"),
         "faf": lambda f: ("GainLossOnInvestments", "RealizedInvestmentGainsLosses") if f >= dt.date(2023, 7, 1) else ("RealizedInvestmentGainsLosses",)}
NII = ("NetInvestmentIncome", "InvestmentIncomeNet")
TAGS = ("Revenues", "PremiumsWrittenNet", "InsuranceCommissions", "OtherNonoperatingGainsLosses", "GainLossOnInvestments", "RealizedInvestmentGainsLosses") + NII

def q_of(end):
    for i in range(end.year * 4 - 1, end.year * 4 + 4):
        if abs((end - qe(i)).days) <= 8: return i
def facts(k):
    """(filed, form, report number, line, kind, quarter, value)"""
    f, out = json.load(open(DATA / f"facts_{k}.json", encoding="utf8"))["facts"]["us-gaap"], []
    for t in TAGS:
        for x in f.get(t, {}).get("units", {}).get("USD", []):
            s, e = D(x["start"]), D(x["end"]); n, q = (e - s).days + 1, q_of(e)
            kind = "Q" if 80 <= n <= 100 else "9M" if 260 <= n <= 290 and q is not None and q % 4 == 2 else "Y" if 340 <= n <= 375 and q is not None and q % 4 == 3 else None
            if kind and q is not None and D(x["filed"]) > e and x["form"] in ("10-Q", "10-K", "10-Q/A", "10-K/A"):
                big = 1 if t in ("Revenues", "PremiumsWrittenNet") else .3 if t == "InsuranceCommissions" else .01
                out.append((D(x["filed"]), x["form"], x["accn"], t, kind, q, x["val"] / 1e6 if not DRY else big * random.Random(x["start"] + x["end"] + k + t).uniform(45, 55) * n / 91))
    return sorted(out, key=lambda r: (r[0], r[2], r[3], r[5]))
def subs(k):
    o = []
    for p in (f"sub_{k}.json", f"sub_{k}_old.json"):
        if (DATA / p).exists():
            j = json.load(open(DATA / p, encoding="utf8")); r = j["filings"]["recent"] if "filings" in j else j
            o += list(zip(r["form"], r["filingDate"], r["reportDate"], r["items"], r["acceptanceDateTime"]))
    return sorted(set(o), key=lambda r: r[1])

def rival(k):
    """quarter -> (results day, {form of revenue: (this year, a year ago, same report)}, notes)"""
    F, S, out = facts(k), subs(k), {}
    res = sorted({D(r[1]) for r in S if r[0].startswith("8-K") and "2.02" in r[3]})
    rep, anyw = {}, {}
    for fd, form, a, t, kd, q, v in F: rep.setdefault((a, t, kd), {})[q] = v; anyw.setdefault((t, kd, q), []).append((fd, v))
    def lines(kind, q):                                    # earliest report holding this period and the one a year before
        for fd, form, a, t, kd, qq, v in F:
            if t == "Revenues" and kd == kind and qq == q and form in ("10-Q", "10-K") and q - 4 in rep[a, t, kd]:
                def two(ts):
                    for u in ts:                           # the same report first, then any other report for both years, else not taken out
                        z = rep.get((a, u, kd), {})
                        if q in z and q - 4 in z: return z[q], z[q - 4], ""
                    for u in ts:
                        if (u, kd, q) in anyw and (u, kd, q - 4) in anyw: return anyw[u, kd, q][0][1], anyw[u, kd, q - 4][-1][1], "from another report"
                    return 0., 0., "not readable, left in"
                g, n, c = two(GAINS[k](fd)), two(NII), two(("InsuranceCommissions",)); z = rep[a, t, kd]
                return fd, [(z[x] - 0, g[i], n[i], c[i]) for i, x in ((0, q), (1, q - 4))], [f"gains {g[2]}"] * bool(g[2]) + [f"investment income {n[2]}"] * bool(n[2])
    for q in range(qi(2010, 1), qi(2026, 4)):
        if q % 4 < 3: p = lines("Q", q)
        else:
            y, m = lines("Y", q), lines("9M", q - 1)
            p = None
            if y and m:                                    # gains or investment income come out only if readable for the year AND the nine months
                keep = [1, *(not any(w in n and "left in" in n for n in y[2] + m[2]) for w in ("gains", "investment income")), 1]
                p = (y[0], [tuple((a - b) * z for a, b, z in zip(y[1][i], m[1][i], keep)) for i in (0, 1)], y[2] + m[2])
        if p:
            d = [x for x in res if p[0] - day(28) <= x <= p[0]]; (r, g, n, c), (r0, g0, n0, c0) = p[1]
            out[q] = ((d or [p[0]])[-1], {"customers": (r - g - n, r0 - g0 - n0), "less gains": (r - g, r0 - g0), "total": (r, r0), "agents": (c, c0)}, p[2])
    return out

def own():
    """prints[q] = [(filed, net premiums written)], oldest first; first[q] = first day out"""
    F, S, P = facts("itic"), subs("itic"), {}
    for a in dict.fromkeys(r[2] for r in F):
        R = [r for r in F if r[2] == a and r[3] == "PremiumsWrittenNet"]
        direct = {r[5]: r for r in R if r[4] == "Q"}
        for q, r in direct.items(): P.setdefault(q, []).append((r[0], r[6], r[1]))
        for r in R:
            if r[4] == "Y" and r[5] not in direct:
                nine = [x for x in F if x[3] == "PremiumsWrittenNet" and x[4] == "9M" and x[5] == r[5] - 1 and x[0] <= r[0]]
                if nine: P.setdefault(r[5], []).append((r[0], r[6] - nine[-1][6], r[1]))
    first = {}
    for q in P:
        P[q].sort(key=lambda r: r[0]); f = P[q][0][0]; form = "10-K" if q % 4 == 3 else "10-Q"; c = []
        for fm, fd, rd, it, acc in S:
            if not qe(q) < D(fd) <= qe(q) + day(100): continue
            if fm.startswith("8-K") and "2.02" in it: c += [D(fd)] + ([D(rd)] if rd and qe(q) < D(rd) <= D(fd) else [])
            if fm in (form, "NT " + form): c.append(D(fd))
        first[q] = min(c or [f])
    return P, first

def homes():
    """money spent on homes per quarter: {area: {quarter: number sold x middle price}}, not seasonally adjusted"""
    o = {}
    for p, names in (("redfin_monthly_country.csv", {"National"}), ("redfin_monthly_states.csv", {"North Carolina", "Texas", "South Carolina", "Georgia"})):
        for r in csv.DictReader(open(DATA / p, encoding="utf8")):
            if r["REGION NAME"] in names and r["IS SEASONALLY ADJUSTED"] == "false":
                d = D(r["PERIOD BEGIN"]); o.setdefault(r["REGION NAME"], {}).setdefault(d.year * 4 + (d.month - 1) // 3, {})[d.month] = float(r["HOMES SOLD"]) * float(r["MEDIAN SALE PRICE NSA ($)"])
    return {a: {q: sum(m.values()) for q, m in v.items() if len(m) == 3} for a, v in o.items()}
def rate():
    s = {}; rows = list(csv.reader(open(DATA / "h15_treasury.csv", encoding="utf8"))); c = rows[5].index("RIFLGFCY10_N.B")
    for r in rows[6:]:
        try: v = float(r[c])
        except ValueError: continue
        d = D(r[0]); s.setdefault(d.year * 4 + (d.month - 1) // 3, []).append(v)
    return {q: st.mean(v) for q, v in s.items()}

HS, TY = homes(), rate()
ST4 = {"North Carolina": .5, "Texas": .25, "South Carolina": .125, "Georgia": .125}
us = lambda q, k: HS["National"][q] / HS["National"][k] if q in HS["National"] and k in HS["National"] else None
s4 = lambda q, k: sum(w * HS[a][q] / HS[a][k] for a, w in ST4.items()) if all(q in HS[a] and k in HS[a] for a in ST4) else None
C = {k: rival(k) for k in RIV}
clip = lambda g: min(max(g, CAP[0]), CAP[1])
growth = lambda k, q, f="customers": clip(C[k][q][1][f][0] / C[k][q][1][f][1])
mean = lambda v: sum(v) / len(v) if v and None not in v else None
half = lambda a, b: (a + b) / 2 if None not in (a, b) else None
times = lambda a, b: a * b if None not in (a, b) else None

def out_rivals(q, limit, buy=False):
    return sorted((k for k in RIV if q in C[k] and C[k][q][0] <= limit and (buy or q not in BOUGHT[k])), key=lambda k: (C[k][q][0], k))

def bases(X, q):
    """every simple forecast from Investors Title's own past; X(k) = premiums of quarter k, brought to this quarter's level or not"""
    av = {m: mean([X(q - i) for i in range(1, m + 1)]) for m in (2, 3, 4, 6, 8)}
    y, y2, y3, l = X(q - 4), X(q - 8), X(q - 12), X(q - 1); two = half(y, y2); three = mean([y, y2, y3]) or two
    s = {"last quarter": l, "year ago": y, "same quarter, two years": two, "same quarter, three years": three}
    for m, v in av.items(): s[f"average of last {m}"] = v
    s["half last, half year ago"] = half(l, y); s["half last, half two years"] = half(l, two)
    for m, v in av.items():
        s[f"half year ago, half average of last {m}"] = half(y, v); s[f"half two years, half average of last {m}"] = half(two, v)
    if None in (l, y, X(q - 5)): return s
    g1 = l / X(q - 5); g4 = times(av[4], 1 / m4 if (m4 := mean([X(q - i) for i in range(5, 9)])) else None)
    s["year ago x latest growth"] = y * g1; s["year ago x half the latest growth"] = y * (1 + g1) / 2
    s["half year ago x latest growth, half average of last 4"] = half(y * g1, av[4])
    if g4: s["year ago x growth of the last four"] = y * g4; s["year ago x half the growth of the last four"] = y * (1 + g4) / 2
    s["last quarter x last year's step"] = l * y / X(q - 5)
    steps = [X(q - i) / X(q - i - 1) for i in (4, 8, 12) if X(q - i) and X(q - i - 1)]; s["last quarter x usual step, up to three years"] = l * mean(steps)
    if (m4 := mean([X(q - i) for i in range(4, 8)])): s["average of last 4 x usual season"] = times(av[4], y / m4)
    return s

def forecasts(q, limit, P, ks):
    def R(k):
        v = [x for x in P.get(k, []) if x[0] <= limit]
        return v[-1][1] if v else None
    gs = {k: growth(k, q) for k in ks}; g, ya = mean(list(gs.values())), R(q - 4)
    o = {"ours": ya * g, "g": g}; alone = lambda k: ya * gs.get(k, g)
    f = lambda form: ya * mean([growth(k, q, form) for k in ks])
    o["short"] = {"total revenue, gains and investment income left in": f("total"), "only gains taken out": f("less gains"), "what agents kept (share of premiums), both rivals": f("agents"),
                  "Stewart alone where usable, else the average": alone("stc"), "First American alone where usable, else the average": alone("faf"),
                  "first rival out only": ya * gs[ks[0]], "latest rival out only": ya * gs[ks[-1]], "smaller growth of the two": ya * min(gs.values()), "larger growth of the two": ya * max(gs.values()),
                  "purchases kept in": ya * mean([growth(k, q) for k in out_rivals(q, limit, True)])}
    pk = [k for k in out_rivals(q - 1, limit)]; gp = mean([growth(k, q - 1) for k in pk])          # rivals' growth of the quarter before
    lv = lambda fn: (lambda k: times(R(k), fn(q, k)))
    hot = lambda b: (lambda a, k: math.exp(-b * (TY[a] - TY[k])))
    sets = {"": R, ", with US home sales": lv(us), ", with half the change in US home sales": lv(lambda a, k: half(1, us(a, k))),
            ", with home sales of its four states": lv(s4), ", with ten-year rate (10% a point)": lv(hot(.1)), ", with ten-year rate (20% a point)": lv(hot(.2)),
            ", with US home sales and rate (10% a point)": lv(lambda a, k: times(us(a, k), hot(.1)(a, k)))}
    s = {}
    for n, X in sets.items(): s.update({b + n: v for b, v in bases(X, q).items()})
    for b, v in bases(R, q).items():
        s[b + ", x the rivals' growth of the quarter before"] = times(v, gp); s[b + ", x half the rivals' growth of the quarter before"] = times(v, half(1, gp))
    for nm, extra in (("fitted on past quarters: home sales and rate", False), ("fitted on past quarters: home sales, rate and own latest growth", True)):
        rows = []
        for j in range(START, q + 1):
            need = [R(j - 4), us(j, j - 4)] + ([R(j - 1), R(j - 5)] if extra else [])
            if None in need: continue
            x = [1, math.log(us(j, j - 4)), TY[j] - TY[j - 4]] + ([math.log(R(j - 1) / R(j - 5))] if extra else [])
            if j < q and R(j): rows.append((x, math.log(R(j) / R(j - 4))))
            if j == q: now = x
        s[nm] = ya * math.exp(float(np.dot(np.linalg.lstsq(np.array([r[0] for r in rows]), np.array([r[1] for r in rows]), rcond=None)[0], now))) if len(rows) >= 12 else times(ya, us(q, q - 4))
    v = [x for b, x in bases(R, q).items() if x is not None]; s["average of all own-past forecasts"], s["middle one of all own-past forecasts"] = mean(v), st.median(v)
    o["simple"] = s; gap = []
    for j in range(q - 4, q):
        kk = out_rivals(j, limit)
        if kk and R(j) and R(j - 4): gap.append(R(j) / R(j - 4) / mean([growth(k, j) for k in kk]))
    step = [C[k][q][1]["customers"][0] / C[k][q - 1][1]["customers"][0] for k in ks if q - 1 in C[k] and (q - 1 not in BOUGHT[k])]
    o["side"] = {"1: ours x its gap to the rivals, last four quarters": o["ours"] * (st.geometric_mean(gap) if len(gap) > 1 else 1),
                 "2: last quarter x the rivals' step since last quarter": R(q - 1) * clip(mean(step)) if step else None,
                 "3: half ours, half year ago": half(o["ours"], ya)}
    return o

def cases(cut=CUT, layout=False, both=False):
    P, first = own(); out = []
    for q in sorted(P):
        if q < START or q - 8 not in P: continue
        lim = first[q] - day(cut); ks = out_rivals(q, lim)
        if layout: print(qs(q), "first out", first[q], "| used:", ", ".join(f"{RIV[k]} {C[k][q][0]} ({(first[q] - C[k][q][0]).days})" for k in ks) or "NONE", "| not used:", ", ".join(f"{RIV[k]} {C[k][q][0]} ({(first[q] - C[k][q][0]).days})" + (" purchase" if q in BOUGHT[k] else "") for k in RIV if q in C[k] and k not in ks), "| own purchase, not counted" if q in OWN else "", "|", "; ".join(f"{RIV[k]}: {n}" for k in ks for n in C[k][q][2]))
        if ks and (not both or len(ks) == 2): out.append(dict(q=q, lead=(first[q] - C[ks[-1]][q][0]).days, ks=ks, a=P[q][0][1], **({} if layout else forecasts(q, lim, P, ks))))
    return out

out23 = lambda q: not 2020 <= q // 4 <= 2023
count = lambda q: out23(q) and q not in OWN
def grade(w, n, w8, mo, mr):
    if n < 12: return "too few"
    if w / n >= .7 and w8 >= 5 and mo < mr: return "worth building"
    if mo <= .9 * mr and w / n >= .5: return "caution"
    return "skip"
RANK = {"too few": 0, "skip": 1, "caution": 2, "worth building": 3}

def compare(cs, key="simple", fc=lambda r: r["ours"]):
    """measure -> list of (rival's miss, name, n, won, won of last 8, of, our miss, lost quarters, ties), hardest first"""
    avg = st.mean(r["a"] for r in cs); last8 = {r["q"] for r in sorted(cs, key=lambda r: r["q"])[-8:]}; ans = {}
    for me in ("percent", "scaled"):
        den = lambda r: r["a"] if me == "percent" else avg
        def line(nm, g):
            use = [r for r in cs if g(r) is not None and fc(r) is not None]
            if not use or len(use) < .9 * len(cs): return None
            o, s = [abs(fc(r) - r["a"]) / den(r) for r in use], [abs(g(r) - r["a"]) / den(r) for r in use]
            w = [x < y - 1e-12 for x, y in zip(o, s)]; tie = sum(abs(x - y) <= 1e-12 for x, y in zip(o, s))
            return (st.mean(s), nm, len(use), sum(w), sum(x for x, r in zip(w, use) if r["q"] in last8), sum(r["q"] in last8 for r in use), st.mean(o), [qs(r["q"]) for x, r in zip(w, use) if not x], tie)
        res = [x for nm in dict.fromkeys(k for r in cs for k in r[key]) if (x := line(nm, lambda r: r[key].get(nm)))]
        res.sort(key=lambda r: r[:2])
        if key == "simple" and len(res) > 1:
            p, z = res[0][1], res[1][1]
            if x := line(f"average of the two hardest ({p}; {z})", lambda r: half(r[key].get(p), r[key].get(z))): res.append(x); res.sort(key=lambda r: r[:2])
        ans[me] = res
    return ans

def table(cs, title, key="simple", fc=lambda r: r["ours"], top=12):
    ql = sorted(r["q"] for r in cs); verd = []
    if not cs: print(title, "- none"); return
    print(f"\n### {title}: {len(cs)} quarters {qs(ql[0])} to {qs(ql[-1])}, lead {st.median(r['lead'] for r in cs)} days in the middle ({min(r['lead'] for r in cs)} to {max(r['lead'] for r in cs)})")
    for me, res in compare(cs, key, fc).items():
        h = res[0]; g, g1 = grade(h[3], h[2], h[4], h[6], h[0]), grade(h[3] - 1, h[2], h[4] - 1, h[6], h[0])
        held = g == "worth building" and g1 != g; verd.append("caution" if held else g)
        print(f"  miss as {'% of the quarter itself' if me == 'percent' else '% of the average quarter'}: hardest of {len(res)} = {h[1]}; ours {h[6]:.2%} / {h[0]:.2%}; won {h[3]} of {h[2]}; last 8: {h[4]} of {h[5]} -> {g}"
              + (" but held at caution: one more lost quarter undoes it" if held else "") + f"; lost: {h[7]}")
        for r in res[:top]: print(f"      {r[1][:170]:100s} n={r[2]:3d} won {r[3]:3d} last8 {r[4]}/{r[5]} ours {r[6]:7.2%} rival {r[0]:7.2%}" + (f"  (same in {r[8]})" if r[8] else ""))
    v = min(verd, key=RANK.get); print("  GRADE (lower of the two):", v)
    return v

if __name__ == "__main__":
    if "--layout" in sys.argv:
        z = cases(layout=True); c = [r for r in z if count(r["q"])]
        print(len(z), "quarters with a rival out in time;", len(c), "counted;", sum(r["q"] < qi(2020, 1) for r in c), "up to 2019;", sum(len(r["ks"]) == 2 for r in c), "with both rivals"); sys.exit()
    ALL = cases(); K = [r for r in ALL if count(r["q"])]; T = "net premiums written"
    print(f"forecast possible in {len(ALL)} quarters, counted {len(K)}")
    print("\n================ GRADE A: against forecasts that do not use the rivals' results of the quarter"); V = table(K, T, top=40)
    print("\n================ GRADE B: against shorter forms of our own formula"); table(K, T, "short", top=99)
    print("\n================ Parts (for information)")
    table([r for r in K if r["q"] < qi(2020, 1)], "up to 2019", top=4); table([r for r in K if r["q"] >= qi(2015, 1)], "from 2015", top=4); table([r for r in K if r["q"] >= qi(2024, 1)], "since 2024", top=4)
    table([r for r in K if r["q"] not in SEEN], "without the two quarters partly seen", top=2); table([r for r in ALL if not out23(r["q"])], "2020 to 2023", top=2); table([r for r in ALL if out23(r["q"])], "own purchase quarters counted too", top=2)
    table([r for r in cases(both=True) if count(r["q"])], "only quarters with both rivals", top=2); table([r for r in cases(cut=1) if count(r["q"])], "rivals out one day before or more", top=2)
    table([r for r in K if r["q"] % 4 < 3], "without October to December", top=2); table([r for r in K if r["q"] % 4 == 3], "October to December only", top=1)
    print("\n================ Side versions (never decide)")
    for n in K[0]["side"]: table([r for r in K if r["side"][n]], "side version " + n, fc=lambda r: r["side"][n], top=1)
    print("\nquarter  rivals  lead  reported  ours  miss | growth of rivals")
    for r in ALL: print(f"{qs(r['q'])}{' ' if count(r['q']) else '*'} {'+'.join(r['ks']):8s} {r['lead']:3d} {r['a']:7.2f} {r['ours']:7.2f} {r['ours'] / r['a'] - 1:+7.1%} | {r['g'] - 1:+.1%}")
    print("* not counted (2020 to 2023, or own purchase)\nVERDICT by the written rule:", V)
