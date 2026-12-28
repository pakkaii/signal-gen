"""Scorer for c_dpm_metals. Rules: frozen_choices.json. Reads data/units.csv, revenue.csv, guidance.csv, prices.csv.
Run: python -I -X utf8 score.py > data/out_first.txt   (figures by quarter are written to data/ only)"""
import csv, datetime as dt, pathlib, statistics as st, sys
H = pathlib.Path(__file__).resolve().parent
D = dt.date.fromisoformat
qi = lambda s: int(s[:4]) * 4 + int(s[-1]) - 1
qs = lambda i: f"{i // 4}Q{i % 4 + 1}"
rows = lambda f: list(csv.DictReader(open(H / "data" / f, encoding="utf8")))
LEFT_OUT = {qi("2018Q3")}                                  # metal sold and mine revenue were seen side by side before the freeze
SEEN = {qi(x) for x in "2017Q1 2017Q3 2024Q3 2024Q4 2026Q3".split()}
SCALE = {"gold": 1e-3, "silver": 1e-3, "copper": 1.0, "zinc": 1.0, "lead": 1.0}      # thousand ounces or million pounds x dollars -> million dollars

units, made, notice, rev, rday, price, guide = {}, {}, {}, {}, {}, {}, []
for r in rows("units.csv"):                                # quarter,mine,metal,sold,produced,booked(y|n),printed,kind(notice|report),source
    q, k, v = qi(r["quarter"]), (r["mine"], r["metal"]), float(r["sold"] or 0)
    units.setdefault(q, {}); made.setdefault(q, {})
    units[q].setdefault(k, {})[r["booked"]] = v
    if r["produced"]: made[q][k] = float(r["produced"])
    if r["kind"] == "notice": notice[q] = D(r["printed"])
BY, SCOPE = {}, [False]
VARES_FROM = qi("2026Q1")                                  # first notice that prints metal sold by Vares (frozen_amendment.json)
for r in rows("revenue.csv"):                              # quarter,mine,revenue (million dollars),results_date,source
    q = qi(r["quarter"]); rday[q] = D(r["results_date"]); BY.setdefault(q, {})[r["mine"]] = float(r["revenue"])
def scope(vares):
    """Past and present quarters cover the mines that the notice of the forecast quarter covers: with Vares from 2026Q1, without it before."""
    rev.clear(); rev.update({q: sum(v for m, v in d.items() if vares or m != "Vares") for q, d in BY.items()}); SCOPE[0] = vares
for r in rows("prices.csv"): price[(r["metal"], qi(r["quarter"]))] = float(r["average"])
for r in rows("guidance.csv"): guide.append((int(r["year"]), D(r["printed"]), r["mine"], r["metal"], float(r["low"]), float(r["high"])))
inn = lambda k: SCOPE[0] or k[0] != "Vares"
booked = lambda q: {k: v.get("y", 0) for k, v in units[q].items() if inn(k)}
allsold = lambda q: {k: sum(v.values()) for k, v in units[q].items() if inn(k)}
madein = lambda q: {k: v for k, v in made.get(q, {}).items() if inn(k)}
def value(u, q): return sum(v * SCALE[k[1]] * price[(k[1], q)] for k, v in u.items())
div = lambda a, b: a / b if a is not None and b else None
half = lambda a, b: (a + b) / 2 if None not in (a, b) else None

def forecasts(q, on, u):
    """Everything an outsider could work out on the day `on`; u = metal sold in quarter q by the notice (used by ours and the shorter forms only)."""
    ok = lambda k: k in rev and k in units and rday[k] < on
    L = max((k for k in rev if k < q and ok(k)), default=None)
    if L is None: return None
    V = lambda k: value(booked(k), k)
    R = lambda k: rev[k] if ok(k) else None
    P = lambda k: rev[k] * value(booked(k), q) / V(k) if ok(k) and V(k) else None       # quarter k's revenue moved to quarter q's metal prices
    def ratio(m): return sum(rev[L - i] for i in range(m)) / sum(V(L - i) for i in range(m)) if all(ok(L - i) for i in range(m)) else None
    r4, r1, r8 = ratio(4), ratio(1), ratio(8)
    if r4 is None: return None
    av = lambda f, ks: (lambda v: sum(v) / len(v) if None not in v else None)([f(k) for k in ks])
    out = {"L": L, "ours": value(u, q) * r4}
    s = {}
    for nm, f in (("", R), (" x metal prices", P)):
        last, ya = f(L), f(q - 4)
        s["last quarter" + nm] = last; s["year ago" + nm] = ya
        s["half last, half year ago" + nm] = half(last, ya)
        s["same quarter, last 2 years" + nm] = half(ya, f(q - 8))
        a = {m: av(f, range(L - m + 1, L + 1)) for m in (2, 3, 4, 5, 6, 8)}
        for m in a: s[f"average of last {m}{nm}"] = a[m]
        for m in (3, 4, 6, 8): s[f"half year ago, half average of last {m}{nm}"] = half(ya, a[m])
        g = div(R(L), R(L - 4)); s["year ago x latest growth" + nm] = (ya * g if None not in (ya, g) else None) if not nm else (ya * div(R(L), R(L - 4) * value(booked(L - 4), L) / V(L - 4)) if ok(q - 4) and ok(L - 4) else None)
        idx = []
        for j in (1, 2, 3):
            fy = av(f, range((q // 4 - j) * 4, (q // 4 - j) * 4 + 4))
            if fy: idx.append(f((q // 4 - j) * 4 + q % 4) / fy)
        s["average of last 4 x usual season" + nm] = a[4] * st.mean(idx) if a[4] and len(idx) >= 2 else a[4]
        w = [f(L - i) for i in range(6)]
        s["weighted average, half as much weight each quarter back" + nm] = sum(x * .5 ** (i + 1) for i, x in enumerate(w)) / (1 - .5 ** 6) if None not in w else a[4]
        b4 = av(f, range(L - 7, L - 3)); s["year ago x yearly growth" + nm] = ya * a[4] / b4 if None not in (ya, a[4], b4) else None
    s["last quarter's metal x new prices x 4-quarter ratio"] = value(booked(L), q) * r4
    s["year-ago metal x new prices x 4-quarter ratio"] = value(booked(q - 4), q) * r4 if ok(q - 4) else None
    # the company's yearly plan for metal sold, less what is sold, at the quarter's prices
    y, k = divmod(q, 4)
    G = {}
    new = {}
    for g in sorted(x for x in guide if x[0] == y and x[1] <= on):                        # newest in print before the notice, by mine and metal
        new[(g[2], g[3])] = g
    if new and all(ok(y * 4 + i) for i in range(k)):
        mines = {m for m, _ in new}
        use = {x: g for x, g in new.items() if x[0] != "ALL" or mines == {"ALL"}}
        for end in ("middle", "low", "high"):
            for split in ("even split", "last year's split"):
                left = {}
                for (m, me), g in use.items():
                    t = {"low": g[4], "high": g[5], "middle": (g[4] + g[5]) / 2}[end]
                    got = lambda kk: sum(v for (a_, b_), v in allsold(kk).items() if b_ == me and m in ("ALL", a_)) if kk in units else 0
                    rest = max(t - sum(got(y * 4 + i) for i in range(k)), 0); sh = 1 / (4 - k)
                    if split != "even split":
                        ly = [got((y - 1) * 4 + i) for i in range(k, 4)]
                        if sum(ly) and all(ok((y - 1) * 4 + i) for i in range(4)): sh = ly[0] / sum(ly)
                    left[(m, me)] = rest * sh
                G[f"{end}, {split}"] = value(left, q) * r4 or None
    A4, YP = s["average of last 4 x metal prices"], s["year ago x metal prices"]
    for nm in [f"{e}, {x}" for e in ("middle", "low", "high") for x in ("even split", "last year's split")]:
        s[f"plan ({nm}), else average of last 4 x metal prices"] = G.get(nm) or A4
    for nm in ("even split", "last year's split"):
        g = G.get("middle, " + nm)
        for fb in ("last quarter x metal prices", "average of last 6 x metal prices", "year ago x metal prices"): s[f"plan (middle, {nm}), else {fb}"] = g or s[fb]
        for m in (3, 4, 6, 8):
            b = s[f"average of last {m} x metal prices"]; s[f"half plan ({nm}), half average of last {m} x metal prices"] = half(g, b) if g else b
        s[f"half plan ({nm}), half year ago x metal prices"] = half(g, YP) if g else half(A4, YP)
        s[f"half plan ({nm}), half last quarter x metal prices"] = half(g, s["last quarter x metal prices"]) if g else half(A4, s["last quarter x metal prices"])
    nn = [x for x in s.values() if x is not None]
    s["average of all the above"], s["middle one of all the above"] = st.mean(nn), st.median(nn)
    out["simple"], out["plan"] = s, G
    av_p = lambda x: {me: st.mean(price[(me, L - i)] for i in range(4)) for me in SCALE}[x]
    flat = lambda uu: sum(v * SCALE[a[1]] * av_p(a[1]) for a, v in uu.items())
    mk = madein(q)
    pr = sum(rev[L - i] for i in range(4)) / sum(value(madein(L - i), L - i) for i in range(4)) if all(madein(L - i) for i in range(4)) else None
    gold = lambda uu: {a: v for a, v in uu.items() if a[1] == "gold"}
    out["short"] = {"metal sold x prices, nothing else": value(u, q),
                    "metal sold x prices x last quarter's ratio": value(u, q) * r1,
                    "metal sold x prices x 8-quarter ratio": value(u, q) * r8 if r8 else None,
                    "metal sold x prices x year-ago ratio": value(u, q) * rev[q - 4] / V(q - 4) if ok(q - 4) else None,
                    "metal sold x recent revenue per unit (no new prices)": flat(u) * sum(rev[L - i] for i in range(4)) / sum(flat(booked(L - i)) for i in range(4)),
                    "gold sold only x price x 4-quarter ratio": value(gold(u), q) * sum(rev[L - i] for i in range(4)) / sum(value(gold(booked(L - i)), L - i) for i in range(4)),
                    "metal PRODUCED (same notice) x prices x 4-quarter ratio": value(mk, q) * pr if mk and pr else None}
    return out

def cases(all_mines=False):
    out = []
    for q in sorted(notice):
        if q not in BY or (rday[q] - notice[q]).days < 5: continue
        scope(q >= VARES_FROM)
        f = forecasts(q, notice[q], booked(q))
        if f: out.append(dict(q=q, a=sum(BY[q].values()) if all_mines else rev[q], on=notice[q], lead=(rday[q] - notice[q]).days, **f))
    return out

out23 = lambda q: not 2020 <= q // 4 <= 2023
def grade(w, n, w8, mo, mr):
    if n < 12: return "too few"
    if w / n >= .7 and w8 >= 5 and mo < mr: return "worth building"
    if mo <= .9 * mr and w / n >= .5: return "caution"
    return "skip"
RANK = {"too few": 0, "skip": 1, "caution": 2, "worth building": 3}

def table(cs, title, key="simple", fc=lambda r: r["ours"], show=True, quiet=False):
    """Both ways of measuring the miss; the grade is the lower of the two. A pass that one more lost quarter would undo is held at caution."""
    say = (lambda *a: None) if quiet else print
    if not cs: say(title, "- no quarters"); return None
    avg = st.mean(r["a"] for r in cs); last8 = {r["q"] for r in sorted(cs, key=lambda r: r["q"])[-8:]}; ql = sorted(r["q"] for r in cs)
    say(f"\n### {title}: {len(cs)} quarters {qs(ql[0])} to {qs(ql[-1])}, median lead {st.median(r['lead'] for r in cs)} days ({min(r['lead'] for r in cs)} to {max(r['lead'] for r in cs)})")
    verd = []
    for me in ("percent", "scaled"):
        res = []
        for nm in dict.fromkeys(k for r in cs for k in r[key]):
            use = [r for r in cs if r[key].get(nm) is not None and fc(r) is not None]
            if len(use) < .9 * len(cs): continue
            den = [r["a"] if me == "percent" else avg for r in use]
            o = [abs(fc(r) - r["a"]) / d for r, d in zip(use, den)]; s = [abs(r[key][nm] - r["a"]) / d for r, d in zip(use, den)]
            w = [x < y for x, y in zip(o, s)]
            res.append((st.mean(s), nm, len(use), sum(w), sum(x for x, r in zip(w, use) if r["q"] in last8), sum(r["q"] in last8 for r in use), st.mean(o), st.median(o), st.median(s), [qs(r["q"]) for x, r in zip(w, use) if not x],
                        st.mean(x for x, r in zip(o, use) if r["q"] in last8), st.mean(x for x, r in zip(s, use) if r["q"] in last8)))
        if not res: continue
        res.sort(key=lambda r: r[:2]); h = res[0]
        g = grade(h[3], h[2], h[4], h[6], h[0]); g1 = grade(h[3] - 1, h[2], h[4] - 1, h[6], h[0]); held = g == "worth building" and g1 != g
        verd.append("caution" if held else g)
        say(f"  miss as {'% of the quarter itself' if me == 'percent' else '% of the average quarter'}: hardest = {h[1]}; ours {h[6]:.1%} / {h[0]:.1%}; won {h[3]} of {h[2]}; last 8: {h[4]} of {h[5]}, misses {h[10]:.1%} / {h[11]:.1%}; medians {h[7]:.1%} / {h[8]:.1%} -> {g}"
            + (" but held at caution: one more lost quarter undoes it" if held else "") + (f"; lost: {h[9]}" if show else ""))
        if show:
            for r in res: say(f"      {r[1]:78s} n={r[2]:3d} won {r[3]:3d} last8 {r[4]}/{r[5]} ours {r[6]:7.1%} rival {r[0]:7.1%}")
    if not verd: say("  nothing to compare"); return None
    v = min(verd, key=RANK.get); say("  GRADE (lower of the two):", v)
    return v

if __name__ == "__main__":
    ALL = cases(); C = [r for r in ALL if out23(r["q"]) and r["q"] not in LEFT_OUT]
    print(f"early notice and forecast possible in {len(ALL)} quarters; counted (outside 2020 to 2023, without 2018Q3) {len(C)}; simple forecasts {len(C[0]['simple'])}")
    print("\n================ GRADE A: against forecasts that do not use the notice"); V = table(C, "DPM, mines' revenue")
    print("\n================ GRADE B: against shorter forms of our own formula"); table(C, "DPM", "short")
    print("\n================ SIDE VIEWS (they never change the verdict)")
    side = lambda x, t, **k: table(x, t, show=False, **k)
    side([r for r in C if r["q"] not in SEEN], "without quarters partly seen by the idea finder")
    side([r for r in ALL if out23(r["q"])], "with 2018Q3 put back")
    side([r for r in C if r["q"] < 2020 * 4], "2017 to 2019"); side([r for r in C if r["q"] >= 2024 * 4], "2024 on")
    side([r for r in C if r["q"] < qi("2025Q3")], "before Vares")
    side([r for r in C if r["q"] >= 2024 * 4], "2024 on, shorter forms", key="short")
    side(ALL, "all quarters, 2020 to 2023 too")
    side([r for r in ALL if not out23(r["q"])], "2020 to 2023 only")
    side([r for r in C if not (2020 <= (r["q"] - 4) // 4 <= 2023)], "without quarters whose base lies in 2023")
    side([r for r in cases(True) if out23(r["q"]) and r["q"] not in LEFT_OUT], "revenue of all mines, Vares of September to December 2025 put back in the figure")
    ch = [f"{qs(r['q'])} -> {g}" for r in C for g in [table([x for x in C if x is not r], "", quiet=True)] if g != V]
    print("\nleaving out one quarter changes the grade:", ch or "never")
    e = sorted(((r["ours"] / r["a"] - 1, qs(r["q"])) for r in C), key=lambda x: -abs(x[0]))
    print("average signed miss", f"{st.mean(x for x, _ in e):+.1%}", "; largest misses:", [f"{q} {x:+.1%}" for x, q in e[:5]], "; within 5%:", sum(abs(x) <= .05 for x, _ in e), "within 10%:", sum(abs(x) <= .1 for x, _ in e))
    with open(H / "data" / "forecasts.csv", "w", newline="", encoding="utf8") as f:   # local only
        w = csv.writer(f); names = list(dict.fromkeys(k for r in ALL for k in r["simple"]))
        w.writerow(["quarter", "counted", "notice", "lead", "actual", "ours", *names])
        for r in ALL: w.writerow([qs(r["q"]), r in C, r["on"], r["lead"], r["a"], round(r["ours"], 2), *[r["simple"].get(k) and round(r["simple"][k], 2) for k in names]])
    print("\nVERDICT:", V)
