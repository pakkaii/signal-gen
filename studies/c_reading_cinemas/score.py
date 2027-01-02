"""Scorer for c_reading_cinemas. Rules: frozen_choices.json.
Run: python -I -X utf8 score.py --layout   (dates and chain availability only, no money)
     python -I -X utf8 score.py --dry      (invented numbers, tries the code)
     python -I -X utf8 score.py > out_first.txt
Reads data/facts_*.json, data/sub_*.json (data.sec.gov) and the ECB rate file. Money in millions of US dollars."""
import csv, datetime as dt, io, json, pathlib, random, statistics as st, sys, zipfile
H = pathlib.Path(__file__).resolve().parent; DATA = H / "data"
D, day = dt.date.fromisoformat, dt.timedelta
CUT = 5                                                    # a chain's results must be out at least this many days before Reading's first print
W_US, W_AU, W_NZ = .50, .42, .08                           # fixed shares of Reading's revenue
CAP = (.5, 2.0)                                            # limits for one chain's growth ratio
qi = lambda y, n: y * 4 + n - 1
qs = lambda i: f"{i // 4}Q{i % 4 + 1}"
qe = lambda i: dt.date(i // 4 + (i % 4 == 3), (i % 4 * 3 + 3) % 12 + 1, 1) - day(1)
CHAINS = {"mcs": "Marcus", "cnk": "Cinemark", "amc": "AMC"}
BOUGHT = {"amc": range(qi(2016, 4), qi(2018, 1) + 1),      # Odeon 30 Nov 2016, Carmike 21 Dec 2016, Nordic 28 Mar 2017
          "mcs": range(qi(2019, 1), qi(2020, 1) + 1)}      # Movie Tavern 1 Feb 2019
TAGS = ("Revenues", "SalesRevenueNet", "RevenueFromContractWithCustomerExcludingAssessedTax")
SEEN = {qi(2026, 3)}
DRY = "--dry" in sys.argv                                # invented numbers instead of money, to try the code before the freeze

def q_of(end):                                             # calendar quarter a period belongs to (ends within 8 days of the quarter's end)
    for i in range(end.year * 4 - 1, end.year * 4 + 4):
        if abs((end - qe(i)).days) <= 8: return i
def facts(k):
    f, out = json.load(open(DATA / f"facts_{k}.json"))["facts"]["us-gaap"], []
    for t in TAGS:
        for x in f.get(t, {}).get("units", {}).get("USD", []):
            s, e = D(x["start"]), D(x["end"]); n, q = (e - s).days + 1, q_of(e)
            kind = "Q" if 80 <= n <= 100 else "9M" if 260 <= n <= 290 and q is not None and q % 4 == 2 else "Y" if 340 <= n <= 375 and q is not None and q % 4 == 3 else None
            if kind and q is not None and D(x["filed"]) > e: out.append((D(x["filed"]), x["form"], x["accn"], t, kind, q, x["val"] / 1e6 if not DRY else random.Random(x["start"] + x["end"] + k).uniform(49, 51) * n / 91, n))
    return sorted(out, key=lambda r: r[0])
def subs(k):
    o = []
    for p in (f"sub_{k}.json", f"sub_{k}_old.json"):
        if (DATA / p).exists():
            j = json.load(open(DATA / p)); r = j["filings"]["recent"] if "filings" in j else j
            o += list(zip(r["form"], r["filingDate"], r["reportDate"], r["items"], r["acceptanceDateTime"]))
    return sorted(set(o), key=lambda r: r[1])

def chain(k):
    """quarter -> (results day, revenue, year-ago revenue in the same report, days, days a year ago)"""
    F, S, out = facts(k), subs(k), {}
    res = sorted({D(r[1]) for r in S if r[0].startswith("8-K") and "2.02" in r[3]})
    def pair(kind, q):                                     # earliest report that holds both this period and the one a year before, same line
        for fd, form, a, t, kd, qq, v, n in F:
            if kd == kind and qq == q and form in ("10-Q", "10-K"):
                c = [x for x in F if x[2] == a and x[3] == t and x[4] == kind and x[5] == q - 4]
                if c: return fd, v, c[0][6], n, c[0][7]
    for q in range(qi(2010, 1), qi(2026, 4)):
        if q % 4 < 3: p = pair("Q", q)
        else:
            y, m = pair("Y", q), pair("9M", q - 1)
            p = (y[0], y[1] - m[1], y[2] - m[2], y[3] - m[3], y[4] - m[4]) if y and m else None
        if p:
            d = [x for x in res if p[0] - day(28) <= x <= p[0]]
            out[q] = ((d or [p[0]])[-1],) + p[1:]
    return out

def reading():
    """prints[q] = [(filed, revenue)], oldest first; first[q] = first day anything about the quarter could be out"""
    F, S, P = facts("rdi"), subs("rdi"), {}
    for a in dict.fromkeys(r[2] for r in F):
        R = [r for r in F if r[2] == a and r[3] == "Revenues"]
        direct = {r[5]: r for r in R if r[4] == "Q"}
        for q, r in direct.items(): P.setdefault(q, []).append((r[0], r[6], r[1]))
        for r in R:
            if r[4] == "Y" and r[5] not in direct:
                nine = [x for x in F if x[4] == "9M" and x[5] == r[5] - 1 and x[0] <= r[0]]
                if nine: P.setdefault(r[5], []).append((r[0], r[6] - nine[-1][6], r[1]))
    first = {}
    for q in P:
        P[q].sort(key=lambda r: r[0]); f = P[q][0][0]
        own = "10-K" if q % 4 == 3 else "10-Q"               # the first report may be older than the first one with data tags (August 2012)
        c = [f]
        for form, fd, rd, it, acc in S:
            fd2 = min(D(fd), (dt.datetime.fromisoformat(acc.replace("Z", "+00:00")) - dt.timedelta(hours=5)).date())
            if form.startswith("8-K") and "2.02" in it and f - day(6) <= D(fd) <= f + day(6): c += [fd2] + ([D(rd)] if rd and D(rd) >= f - day(6) else [])
            if form == own and qe(q) < D(fd) <= f: c.append(fd2)
            if form.startswith("NT " + own) and qe(q) < D(fd) <= f: c.append(fd2)
        first[q] = min(c)
    return P, first

def rates():
    z = zipfile.ZipFile(DATA / "eurofxref-hist-2026-12-23.zip"); s = {}
    for r in csv.DictReader(io.StringIO(z.read(z.namelist()[0]).decode())):
        try: u, a, n = (float(r[c]) for c in ("USD", "AUD", "NZD"))
        except ValueError: continue
        d = D(r["Date"]); s.setdefault(d.year * 4 + (d.month - 1) // 3, []).append((u / a, u / n))
    return {q: (st.mean(x[0] for x in v), st.mean(x[1] for x in v)) for q, v in s.items()}

FX = rates()
fx = lambda q, k: W_US + W_AU * FX[q][0] / FX[k][0] + W_NZ * FX[q][1] / FX[k][1]
C = {k: chain(k) for k in CHAINS}
clip = lambda g: min(max(g, CAP[0]), CAP[1])
def growth(k, q, cap=True, days=True):
    _, v, c, n, m = C[k][q]
    g = v / c
    if days and k == "mcs" and abs(n - m) >= 4: g *= m / n
    return clip(g) if cap else g
mean = lambda v: sum(v) / len(v) if v and None not in v else None
half = lambda a, b: (a + b) / 2 if None not in (a, b) else None

def out_chains(q, limit, buy=False):
    """chains whose results for quarter q were out on or before `limit`, earliest first"""
    return sorted((k for k in CHAINS if q in C[k] and C[k][q][0] <= limit and (buy or q not in BOUGHT.get(k, ()))), key=lambda k: (C[k][q][0], list(CHAINS).index(k)))

def forecasts(q, limit, P, ks, buy=False):
    def R(k):                                              # newest print of quarter k that was out by then
        v = [x for x in P.get(k, []) if x[0] <= limit]
        return v[-1][1] if v else None
    gs = {k: growth(k, q) for k in ks}; g, ya = mean(list(gs.values())), R(q - 4)
    f = fx(q, q - 4); o = {"ours": ya * g * f, "g": g}
    o["short"] = {"no currency step": ya * g, "first chain out only": ya * gs[ks[0]] * f, "latest chain out only": ya * gs[ks[-1]] * f,
                  "no cap": ya * mean([growth(k, q, cap=False) for k in ks]) * f, "no correction for days": ya * mean([growth(k, q, days=False) for k in ks]) * f,
                  "chains with purchases kept in": ya * mean([growth(k, q) for k in out_chains(q, limit, True)]) * f,
                  "smallest growth among the chains": ya * min(gs.values()) * f}
    for k in CHAINS: o["short"][f"{CHAINS[k]} alone where out, else the average"] = ya * gs.get(k, g) * f
    def simple(c):                                         # c: with the currency step or not
        X = lambda k: None if R(k) is None else R(k) * (fx(q, k) if c else 1)
        av = {m: mean([X(q - i) for i in range(1, m + 1)]) for m in (2, 3, 4, 6, 8)}
        y, y2, l = X(q - 4), X(q - 8), X(q - 1)
        y3 = X(q - 12); two = half(y, y2); three = mean([y, y2, y3]) or two
        gr = lambda i: X(q - i) / X(q - i - 4) if X(q - i) and X(q - i - 4) else None      # both at this quarter's rates
        s = {"last quarter": l, "year ago": y, "same quarter, two years": two, "same quarter, three years": three}
        for m, v in av.items(): s[f"average of last {m}"] = v
        s["half last, half year ago"] = half(l, y)
        s["half last, half two years"] = half(l, two)
        for m, v in av.items():
            s[f"half year ago, half average of last {m}"] = half(y, v)
            s[f"half two years, half average of last {m}"] = half(two, v)
        s["half three years, half average of last 4"] = half(three, av[4])
        s["year ago x latest growth"] = y * gr(1)
        s["year ago x half the latest growth"] = y * (1 + gr(1)) / 2
        g4 = av[4] / mean([X(q - i) for i in range(5, 9)])
        s["year ago x growth of the last four"] = y * g4
        s["year ago x half the growth of the last four"] = y * (1 + g4) / 2
        s["two years x growth of the last four, halved"] = two * (1 + g4) / 2
        s["last quarter x last year's step"] = l * X(q - 4) / X(q - 5)
        s["average of last 4 x usual season"] = av[4] * X(q - 4) / mean([X(q - i) for i in range(4, 8)])
        s["weighted average, half as much each quarter back"] = sum(X(q - i) * .5 ** i for i in range(1, 7)) / sum(.5 ** i for i in range(1, 7)) if X(q - 6) else av[4]
        v = [x for x in s.values() if x is not None]; s["average of all simple ones"], s["middle one of all simple ones"] = mean(v), st.median(v)
        return s
    o["simple"] = {**simple(False), **{n + ", with currency": v for n, v in simple(True).items()}}
    gap = []                                               # side version 1: how far Reading ran behind or ahead of the chains lately
    for j in range(q - 4, q):
        kk = out_chains(j, limit)
        if kk and R(j) and R(j - 4): gap.append(R(j) / (R(j - 4) * fx(j, j - 4)) / mean([growth(k, j) for k in kk]))
    step = [C[k][q][1] / C[k][q - 1][1] for k in ks if q - 1 in C[k] and C[k][q - 1][0] <= limit]
    a4 = o["simple"]["average of last 4, with currency"]
    o["side"] = {"1: ours x Reading's gap to the chains, last four quarters": o["ours"] * (st.geometric_mean(gap) if len(gap) > 1 else 1),
                 "2: last quarter x the chains' step since last quarter": R(q - 1) * clip(mean(step)) * fx(q, q - 1) if step else None,
                 "3: half ours, half average of last 4": half(o["ours"], a4)}
    return o

def cases(buy=False, cut=CUT, layout=False):
    P, first = reading(); out = []
    for q in sorted(P):
        if q - 8 not in P: continue
        lim = first[q] - day(cut); ks = out_chains(q, lim, buy)
        if layout: print(qs(q), "Reading first out", first[q], "| used:", ", ".join(f"{CHAINS[k]} {C[k][q][0]} ({(first[q] - C[k][q][0]).days})" for k in ks) or "NONE", "| not used:", ", ".join(f"{CHAINS[k]} {C[k][q][0]} ({(first[q] - C[k][q][0]).days})" + (" purchase" if q in BOUGHT.get(k, ()) else "") for k in CHAINS if q in C[k] and k not in ks))
        if ks: out.append(dict(q=q, lead=(first[q] - C[ks[-1]][q][0]).days, ks=ks, a=P[q][0][1], **({} if layout else forecasts(q, lim, P, ks, buy))))
    return out

out23 = lambda q: not 2020 <= q // 4 <= 2023
def grade(w, n, w8, mo, mr):
    if n < 12: return "too few"
    if w / n >= .7 and w8 >= 5 and mo < mr: return "worth building"
    if mo <= .9 * mr and w / n >= .5: return "caution"
    return "skip"
RANK = {"too few": 0, "skip": 1, "caution": 2, "worth building": 3}

def compare(cs, key="simple", fc=lambda r: r["ours"]):
    """measure -> list of (rival's miss, name, n, won, won of last 8, of, our miss, lost quarters), hardest first"""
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
        print(f"  miss as {'% of the quarter itself' if me == 'percent' else '% of the average quarter'}: hardest = {h[1]}; ours {h[6]:.1%} / {h[0]:.1%}; won {h[3]} of {h[2]}; last 8: {h[4]} of {h[5]} -> {g}"
              + (" but held at caution: one more lost quarter undoes it" if held else "") + f"; lost: {h[7]}")
        for r in res[:top]: print(f"      {r[1][:150]:84s} n={r[2]:3d} won {r[3]:3d} last8 {r[4]}/{r[5]} ours {r[6]:7.1%} rival {r[0]:7.1%}" + (f"  (same in {r[8]})" if r[8] else ""))
    v = min(verd, key=RANK.get); print("  GRADE (lower of the two):", v)
    return v

if __name__ == "__main__":
    if "--layout" in sys.argv:
        z = cases(layout=True); c = [r for r in z if out23(r["q"])]
        print(len(z), "quarters with a chain out in time;", len(c), "counted (outside 2020 to 2023);", sum(r["q"] < qi(2020, 1) for r in c), "up to 2019"); sys.exit()
    ALL = cases(); K = [r for r in ALL if out23(r["q"])]
    print(f"forecast possible in {len(ALL)} quarters, counted {len(K)}")
    print("\n================ GRADE A: against forecasts that do not use the chains"); V = table(K, "Reading revenue", top=99)
    print("\n================ GRADE B: against shorter forms of our own formula"); table(K, "Reading revenue", "short", top=99)
    print("\n================ Parts (for information)")
    table([r for r in K if r["q"] < qi(2020, 1)], "up to 2019", top=4); table([r for r in K if r["q"] >= qi(2024, 1)], "since 2024", top=4)
    table([r for r in K if r["q"] not in SEEN], "without the quarter the scout saw", top=2); table([r for r in ALL if not out23(r["q"])], "2020 to 2023", top=2); table(ALL, "all", top=2)
    table([r for r in cases(buy=True) if out23(r["q"])], "chains kept in despite purchases", top=2)
    table([r for r in cases(cut=1) if out23(r["q"])], "chains out one day before Reading or more", top=2)
    print("\n================ Side versions (never decide)")
    for n in K[0]["side"]: table([r for r in K if r["side"][n]], "side version " + n, fc=lambda r: r["side"][n], top=1)
    print("\nquarter  chains  lead  reported  ours  miss | growth of chains")
    for r in ALL: print(f"{qs(r['q'])}{' ' if out23(r['q']) else '*'} {'+'.join(r['ks']):12s} {r['lead']:3d} {r['a']:7.2f} {r['ours']:7.2f} {r['ours'] / r['a'] - 1:+7.1%} | {r['g'] - 1:+.1%}")
    print("* 2020 to 2023, not counted\nVERDICT by the written rule:", V)
