"""Scorer for c_china_gas. Rules: frozen_choices.json. Halves are numbered by their end: 2015-09 = April to September 2015, 2016-03 = October 2015 to March 2016.
Reads reported.csv and data/arm.csv, peers.csv, targets.csv, volumes.csv, oneoffs.csv. Run: python -X utf8 score.py > out_first.txt
Prints no figure of the arm: only our forecasts (rounded to HK$0.1bn), misses and wins."""
import csv, datetime as dt, pathlib, statistics as st
import fx
H = pathlib.Path(__file__).resolve().parent
D = dt.date.fromisoformat
def rows(f):
    p = H / f
    return [r for r in csv.DictReader(open(p, encoding="utf8"))] if p.exists() else []
hi = lambda s: int(s[:4]) * 2 + (s[5:] == "09")                     # number of a half from "2015-09"
hs = lambda h: f"{h // 2}-{'09' if h % 2 else '03'}"
num = lambda x: float(x) if x not in ("", None) else None
mean = lambda v: sum(v) / len(v) if v and None not in v else None
mul = lambda *v: (lambda p: p)(__import__("math").prod(v)) if None not in v else None
div = lambda a, b: a / b if None not in (a, b) and b > 0 else None
add = lambda *v: sum(v) if None not in v else None
neg = lambda a: -a if a is not None else None
span = lambda h: (dt.date(h // 2, 4, 1), dt.date(h // 2, 9, 30)) if h % 2 else (dt.date(h // 2 - 1, 10, 1), dt.date(h // 2, 3, 31))
rate = lambda h: fx.avg(*span(h))

G = {}                                                              # half -> owners' profit, profit with outside owners, revenue, date printed
for r in rows("reported.csv"): G[hi(r["half"])] = dict(owners=num(r["owners_profit"]), total=num(r["total_profit"]), revenue=num(r["revenue"]), d=D(r["printed"]))
ARM = [(D(r["printed"]), int(r["year"]), int(r["months"]), num(r["profit"]), num(r["revenue"])) for r in rows("data/arm.csv")]      # yuan million, year to date
PEER = [(r["peer"], hi(r["half"]), num(r["growth"]), D(r["printed"])) for r in rows("data/peers.csv")]                             # half: 2015-09 = January to June 2015, 2016-03 = July to December 2015
TARG = [(int(r["year"]), D(r["printed"]), r["kind"], num(r["value"])) for r in rows("data/targets.csv")]                           # year to March; kind profit, volume, margin
VOL = {hi(r["half"]): (num(r["gas_growth"]), num(r["margin"]), D(r["printed"])) for r in rows("data/volumes.csv")}
ONE = {hi(r["half"]): num(r["oneoffs"]) for r in rows("data/oneoffs.csv")}                                                           # HK$ million, gains positive

def ytd(y, m, on, i):
    v = [(r[0], r[i]) for r in ARM if r[1] == y and r[2] == m and r[0] <= on and r[i] is not None]
    return max(v)[1] if v else None
def arm6(h, on, i=3):
    """The arm's six months in yuan, from what was in print on the day."""
    y = h // 2
    return add(ytd(y, 9, on, i), neg(ytd(y, 3, on, i))) if h % 2 else add(ytd(y - 1, 12, on, i), neg(ytd(y - 1, 9, on, i)), ytd(y, 3, on, i))
def notice(h):
    y, m = h // 2, 9 if h % 2 else 3
    v = [r[0] for r in ARM if r[1] == y and r[2] == m]
    return min(v) if v else None

def forecasts(h, fig="owners"):
    on, i = notice(h), 3 if fig == "owners" else 4
    if on is None: return None
    g = lambda k: G[k][fig] if k in G and G[k]["d"] <= on else None
    L = max((k for k in G if G[k]["d"] <= on and k < h), default=None)
    if L != h - 1: return None
    ya, la = g(h - 2), g(L)
    A = {k: arm6(k, on, i) for k in range(h - 6, h + 1)}
    H6 = {k: mul(A[k], rate(k)) for k in A}
    ch = add(H6[h], neg(H6[h - 2]))
    a = {m: mean([g(L - j) for j in range(m)]) for m in (2, 3, 4, 6, 8)}
    gr = [div(g(L - j), g(L - j - 2)) for j in range(4)]
    hf = lambda x, y: (x + y) / 2 if None not in (x, y) else None
    s = {"last half": la, "year ago": ya, "mean of last half and year ago": hf(la, ya)}
    s["year ago x latest growth"] = mul(ya, gr[0]); s["year ago x half the latest growth"] = mul(ya, hf(gr[0], 1))
    s["year ago x mean growth of last 2 halves"] = mul(ya, mean(gr[:2])); s["year ago x mean growth of last 4 halves"] = mul(ya, mean(gr))
    for m in a: s[f"average of last {m}"] = a[m]
    for m in (2, 3): s[f"same half, last {m} years"] = mean([g(h - 2 * j) for j in range(1, m + 1)])
    s["average of last 4 x usual season"] = mul(a[4], mean([div(g(h - 2 * j), mean([g(h - 2 * j - n) for n in range(4)])) for j in (1, 2)]))
    s["last half x usual season"] = mul(la, mean([div(g(h - 2 * j), g(h - 2 * j - 1)) for j in (1, 2)]))
    for m in (3, 4, 6, 8): s[f"half year ago, half average of last {m}"] = hf(ya, a[m])
    yg = s["year ago x latest growth"]; s["half year ago x latest growth, half average of last 4"] = hf(yg, a[4])
    fy, fy0 = add(g(h - 2), g(h - 3)), add(g(h - 4), g(h - 5))
    s["last year x its growth less first half, else year ago x latest growth"] = add(mul(fy, div(fy, fy0)), neg(la)) if h % 2 == 0 and None not in (fy, fy0) else yg
    # ---- free steps
    s["year ago x change of the yuan"] = mul(ya, rate(h) / rate(h - 2))
    if fig == "owners":
        cl = lambda k: add(g(k), neg(ONE.get(k)))
        s["year ago without one-offs"] = cl(h - 2)
        s["year ago without one-offs x latest growth without one-offs"] = mul(cl(h - 2), div(cl(L), cl(L - 2)))
        s["half year ago without one-offs, half average of last 4"] = hf(cl(h - 2), a[4])
        pg = {p: x for p, k, x, d in PEER if k == h and d <= on and x is not None}
        pm = st.median(pg.values()) if len(pg) >= 2 else None
        s["year ago x middle peer growth"] = mul(ya, pm); s["year ago x half the middle peer growth"] = mul(ya, hf(pm, 1))
        for p in ("ENN Energy", "China Resources Gas"): s[f"year ago x growth of {p}"] = mul(ya, pg.get(p))
        s["half year ago x middle peer growth, half average of last 4"] = hf(mul(ya, pm), a[4])
        v = VOL.get(L); v0 = VOL.get(L - 2)
        if v and v[2] <= on:
            s["year ago x latest growth of gas sold"] = mul(ya, v[0])
            s["year ago x latest growth of gas sold x change of margin"] = mul(ya, v[0], div(v[1], v0[1] if v0 else None))
    # ---- targets for the year to March that holds this half
    if fig == "owners":
        Y = h // 2 + (h % 2)
        def T(kind, y=Y):
            x = [(d, v) for yy, d, k, v in TARG if yy == y and k == kind and d <= on]
            return max(x)[1] if x else None
        tp = T("profit"); tv, tm, m0 = T("volume"), T("margin"), T("margin_done", Y - 1)
        t = {"profit target": mul(ya, tp), "volume target": mul(ya, tv), "volume and margin target": mul(ya, tv, div(tm, m0))}
        t["profit target, year less first half"] = add(mul(fy, tp), neg(la)) if h % 2 == 0 else mul(ya, tp)
        for n, x in t.items():
            for fn, f in (("year ago", ya), ("average of last 4", a[4]), ("year ago x latest growth", yg)): s[f"{n}, else {fn}"] = x if x is not None else f
            for m in (3, 4, 6, 8): s[f"half {n}, half average of last {m}"] = hf(x if x is not None else ya, a[m])
    nn = [x for x in s.values() if x is not None]
    s["mean of all simple forecasts"], s["middle of all simple forecasts"] = st.mean(nn), st.median(nn)
    # ---- shorter forms and plain uses of the arm's figures
    y, m = h // 2, 9 if h % 2 else 3
    if h % 2: y1, y0 = ytd(y, 9, on, i), ytd(y - 1, 9, on, i)
    else: y1, y0 = ytd(y, 3, on, i), ytd(y - 1, 3, on, i)            # printed in the same notice: the new first quarter; the year it closes stands beside it
    q = lambda yy: add(ytd(yy, 9, on, i), neg(ytd(yy, 6, on, i))) if h % 2 else ytd(yy, 3, on, i)
    r1 = mul(y1, rate(h)); r0 = mul(y0, rate(h - 2))
    ra = lambda k: div(g(k), H6.get(k))
    own = div(G[h - 2]["owners"], G[h - 2]["total"]) if g(h - 2) is not None and G[h - 2].get("total") else None
    b = {"change at one fixed exchange rate": add(ya, mul(add(A[h], neg(A[h - 2])), rate(h - 2))),
         "change of the year-to-date figure as printed": add(ya, r1, neg(r0)),
         "change of the last quarter only": add(ya, mul(q(y), rate(h)), neg(mul(q(y - 1), rate(h - 2)))),
         "half the change": add(ya, mul(ch, .5)),
         "last half + arm's change since last half": add(la, H6[h], neg(H6[h - 1])),
         "year ago x arm's growth, same six months": mul(ya, div(H6[h], H6[h - 2])),
         "arm x ratio of the last half": mul(H6[h], ra(L)),
         "arm x mean ratio of last 2 halves": mul(H6[h], mean([ra(L), ra(L - 1)])),
         "change x owners' share": add(ya, mul(ch, own)) if fig == "owners" else None}
    rv = arm6(h, on, 4), arm6(h - 2, on, 4)
    p = {"year ago x growth of the year-to-date figure as printed": mul(ya, div(y1, y0)),
         "year ago x arm's growth, same six months": b["year ago x arm's growth, same six months"],
         "arm x ratio of the last half": b["arm x ratio of the last half"], "arm x mean ratio of last 2 halves": b["arm x mean ratio of last 2 halves"],
         "the arm's profit alone": H6[h], "year ago x growth of the arm's revenue": mul(ya, div(*rv))}
    return dict(h=h, on=on, lead=(G[h]["d"] - on).days if h in G else None, a=G[h][fig] if h in G else None, ours=add(ya, ch), simple=s, short=b, plain={**s, **{"ARM: " + k: x for k, x in p.items()}})

out23 = lambda h: not 2020 <= h // 2 <= 2023
RANK = {"too few": 0, "skip": 1, "caution": 2, "worth building": 3}
def grade(w, n, w8, mo, mr):
    if n < 12: return "too few"
    if w / n >= .7 and w8 >= 5 and mo < mr: return "worth building"
    return "caution" if mo <= .9 * mr and w / n >= .5 else "skip"

def table(cs, title, key="simple", show=False, quiet=False):
    say = (lambda *x: None) if quiet else print
    if not cs: say(title, "- no halves"); return None
    av = st.mean(r["a"] for r in cs); last8 = {r["h"] for r in sorted(cs, key=lambda r: r["h"])[-8:]}
    say(f"\n### {title}: {len(cs)} halves, {hs(min(r['h'] for r in cs))} to {hs(max(r['h'] for r in cs))}, lead {min(r['lead'] for r in cs)} to {max(r['lead'] for r in cs)} days, middle {st.median(r['lead'] for r in cs)}")
    vs = []
    for me in ("% of the average half", "% of the half itself"):
        base = cs if me[5] == "t" and "average" in me else [r for r in cs if r["a"] >= .2 * av]
        if len(base) < len(cs): say("  left out of this measure (loss or very small profit):", [hs(r["h"]) for r in cs if r not in base])
        res = []
        for nm in dict.fromkeys(k for r in base for k in r[key]):
            use = [r for r in base if r[key].get(nm) is not None]
            if len(use) < .9 * len(base): continue
            den = [av if "average" in me else r["a"] for r in use]
            o = [abs(r["ours"] - r["a"]) / d for r, d in zip(use, den)]; s = [abs(r[key][nm] - r["a"]) / d for r, d in zip(use, den)]
            w = [x < z for x, z in zip(o, s)]
            res.append((st.mean(s), nm, len(use), sum(w), sum(x for x, r in zip(w, use) if r["h"] in last8), st.mean(o), st.median(o), st.median(s), [hs(r["h"]) for x, r in zip(w, use) if not x]))
        if not res: continue
        res.sort(key=lambda r: r[:2]); t = res[0]
        v = grade(t[3], t[2], t[4], t[5], t[0]); v1 = grade(t[3] - 1, t[2], t[4] - 1, t[5], t[0]); held = v == "worth building" and v1 != v
        vs.append("caution" if held else v)
        say(f"  {me}: hardest = {t[1]}; ours {t[5]:.1%} / rival {t[0]:.1%}; won {t[3]} of {t[2]}; last 8: {t[4]}; middle miss {t[6]:.1%} / {t[7]:.1%} -> {v}" + (" (held at caution: one more lost half undoes it)" if held else "") + f"; lost {t[8]}")
        if show:
            for r in res: say(f"      {r[1]:78s} n={r[2]:2d} won {r[3]:2d} last8 {r[4]} ours {r[5]:6.1%} rival {r[0]:6.1%}")
    v = min(vs, key=RANK.get) if vs else None
    say("  GRADE (lower of the two):", v)
    return v

if __name__ == "__main__":
    ALL = [f for h in sorted(G) for f in [forecasts(h)] if f and f["ours"] is not None and f["a"] is not None]
    C = [r for r in ALL if out23(r["h"])]
    print(f"forecast possible for {len(ALL)} halves, counted {len(C)}")
    av = st.mean(r["a"] for r in C)
    for r in ALL: print(f"  {hs(r['h'])} {'counted' if out23(r['h']) else '       '} forecast on {r['on']}, {r['lead']} days before; reported {r['a']:8.0f}, ours {r['ours'] / 1000:5.1f}bn, off by {(r['ours'] - r['a']) / av:+.0%} of the average half, {(r['ours'] - r['a']) / r['a']:+.0%} of the half")
    print("\n======== READING 1 (grade A): the arm's figures are our signal"); V1 = table(C, "all counted halves", show=True)
    print("\n======== READING 2: rivals may use the arm's figures in simple forms"); V2 = table(C, "all counted halves", "plain")
    P = [dict(r, plain={k: v for k, v in r["plain"].items() if k.startswith("ARM")}) for r in C]; table(P, "the arm's simple forms only", "plain", show=True)
    print("\n======== GRADE B: against shorter forms of our own formula"); VB = table(C, "all counted halves", "short", show=True)
    print("\n======== SIDE VIEWS (they never change the verdict)")
    for t, f in (("without the half to March 2024", lambda h: h != hi("2024-03")), ("first halves", lambda h: h % 2 == 1), ("second halves", lambda h: h % 2 == 0), ("2015 to 2019", lambda h: h < hi("2020-03")), ("since 2024", lambda h: h > hi("2023-09"))):
        table([r for r in C if f(r["h"])], t)
    table(ALL, "with 2020 to 2023")
    print("\nleaving out one half changes reading 1:", [f"{hs(r['h'])} -> {v}" for r in C for v in [table([x for x in C if x is not r], "", quiet=True)] if v != V1] or "never")
    RV = [f for h in sorted(G) if out23(h) for f in [forecasts(h, "revenue")] if f and f["ours"] is not None and f["a"] is not None]
    print("\n======== SIDE FIGURE: revenue"); table(RV, "revenue, reading 1"); table(RV, "revenue, against shorter forms", "short")
    cap = lambda v: "caution" if v == "worth building" else v
    print(f"\nVERDICT before the cap: reading 1 {V1}; reading 2 {V2}; grade B {VB}")
    print(f"VERDICT, all of the last 8 seen before, so capped at caution: reading 1 {cap(V1)}; reading 2 {cap(V2)}; grade B {VB}")
