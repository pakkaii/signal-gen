"""Scorer for c_hk_insurers. Rules: frozen_choices.json. Reads reported.csv, data/arms.csv, data/peers.csv, data/shares.csv.
Run once: python -X utf8 score.py > out_first.txt
Prints no figure of an arm, no forecast and no signed miss: only averages, wins and the periods lost."""
import csv, datetime as dt, json, pathlib, statistics as st
import fx
H = pathlib.Path(__file__).resolve().parent
D = dt.date.fromisoformat
rows = lambda f: list(csv.DictReader(open(H / f, encoding="utf8")))
num = lambda x: float(x) if x not in ("", None) else None
W = json.load(open(H / "frozen_choices.json", encoding="utf8"))["owners_share"]        # arm -> [[from year, share], ...]
NAME = {"tai": "China Taiping", "re": "China Re", "za": "ZhongAn"}
def share(co, arm, y, m2): return [s for a, s in W[co][arm] if a <= y + (.5 if m2 > 6 else 0)][-1]      # from a year, or from its middle (.5)

G, PRIOR, PRN, CUR = {}, {}, {}, {}                                 # (company, kind, year) -> first-printed profit; the year-ago figure printed beside it; day; currency
for r in rows("reported.csv"):
    k = r["company"], r["kind"], int(r["year"]); G[k], PRIOR[k], PRN[k], CUR[k] = num(r["owners_profit"]), num(r["year_ago_beside_it"]), D(r["printed"]), r["currency"]
A = {}                                                               # (company, arm, from month, to month, year) -> [(day, RMB million)]
for r in rows("data/arms.csv"): A.setdefault((r["company"], r["arm"], int(r["from_month"]), int(r["to_month"]), int(r["year"])), []).append((D(r["printed"]), num(r["rmb_million"])))
PEER = {(r["peer"], r["span"], int(r["year"])): (num(r["profit"]), num(r["year_ago"]), D(r["printed"])) for r in rows("data/peers.csv")}   # span 3, 9 or q3
IDX = {(int(r["year"]), int(r["month"])): num(r["index"]) for r in rows("data/shares.csv")}
PEERS = sorted({p for p, _, _ in PEER})

add = lambda *v: sum(v) if None not in v else None
neg = lambda a: None if a is None else -a
mean = lambda v: sum(v) / len(v) if v and None not in v else None
clip = lambda g: min(3.0, max(1 / 3, g))
def ratio(a, b):                                                     # growth factor; no growth step where the base is a loss
    if a is None or b is None: return None
    return clip(a / b) if b > 0 else 1.0
def grow(base, g): return None if None in (base, g) else base * g if base > 0 else base
half = lambda g: None if g is None else (1 + g) / 2
mix = lambda a, b: None if None in (a, b) else (a + b) / 2

def cut(kind, y): return dt.date(y, 4, 30) if kind == "H" else dt.date(y, 10, 31)
def arm(co, a, m1, m2, y, on):
    v = [x for x in A.get((co, a, m1, m2, y), []) if x[0] <= on]
    return max(v)[1] if v else None
def rate(co, k, m1, m2, y):
    return fx.avg(dt.date(y, m1, 1), dt.date(y, m2, 30 if m2 in (6, 9) else 31)) if CUR.get(k) == "HKD" else 1.0
ARMS = {"tai": ["life", "general", "pension", "reinsurance"], "re": ["p&c", "life", "continent"], "za": ["company"]}
MAIN_ARM = {"tai": ["life"], "re": ["p&c"], "za": ["company"]}

def armsum(co, k, m1, m2, y, on, use=None, weigh=True, fixed=None):
    t = 0
    for a in use or ARMS[co]:
        v = arm(co, a, m1, m2, y, on)
        if v is None: return None
        t += v * (share(co, a, y, m2) if weigh and a not in ("group", "parent") else 1)
    return t * (rate(co, k, m1, m2, y) if fixed is None else rate(co, k, m1, m2, fixed))

def forecast(co, kind, y):
    k, on = (co, kind, y), cut(kind, y)
    g = lambda kd, yy: G[co, kd, yy] if (co, kd, yy) in G and PRN[co, kd, yy] <= on else (PRIOR[co, kd, yy + 1] if (co, kd, yy + 1) in G and PRN[co, kd, yy + 1] <= on else None)
    h1 = lambda yy: g("H", yy)
    h2 = lambda yy: add(g("Y", yy), neg(g("H", yy)))
    hv = lambda n: h1(n // 2) if n % 2 == 0 else h2(n // 2)           # halves numbered 2 x year (+1 for July to December)
    n = 2 * y + (kind == "Y"); base = 0 if kind == "H" else h1(y)     # the half that is not yet printed, and what is already printed of the period
    ya, la = hv(n - 2), hv(n - 1)
    if None in (base, ya): return None
    # ---------------- our formula
    m = (1, 3) if kind == "H" else (1, 9) if co == "re" else (7, 9)
    S = lambda yy, **o: armsum(co, k, *m, yy, on, **o)
    now, then = S(y), S(y - 1)
    if None in (now, then): return None
    start = ya if kind == "H" else g("Y", y - 1) if co == "re" else base + ya
    ours = start + now - then
    # ---------------- grade A: the half that is still open, by rules that do not use the notices
    av = {m_: mean([v for v in (hv(n - j) for j in range(1, m_ + 1)) if v is not None][:m_]) if hv(n - 2) is not None else None for m_ in (2, 3, 4, 6, 8)}
    lg = ratio(la, hv(n - 3));
    f = {"a year ago": ya, "last half": la}
    for m_ in (2, 3, 4, 6, 8): f[f"average of last {m_} halves"] = av[m_]
    for m_ in (2, 3): f[f"same half, last {m_} years"] = mean([v for v in (hv(n - 2 * j) for j in range(1, m_ + 1)) if v is not None])
    f["a year ago x latest growth"] = grow(ya, lg); f["a year ago x half the latest growth"] = grow(ya, half(lg))
    f["a year ago + latest change"] = add(ya, la, neg(hv(n - 3))) if hv(n - 3) is not None else ya
    s_ = [ratio(hv(n - 2 * j), mean([hv(n - 2 * j), hv(n - 2 * j - 1)])) for j in (1, 2) if None not in (hv(n - 2 * j), hv(n - 2 * j - 1))]
    f["average of last 4 halves x usual season"] = grow(av[4], mean(s_)) if s_ else av[4]
    for m_ in (3, 4, 6, 8): f[f"half a year ago, half average of last {m_}"] = mix(ya, av[m_])
    f["half last half, half average of last 4"] = mix(la, av[4])
    f["half a year ago x latest growth, half average of last 4"] = mix(grow(ya, lg), av[4])
    sp = ("3",) if kind == "H" else ("9", "q3"); pg = {}
    for s in sp:
        t = "" if kind == "H" else " (nine months)" if s == "9" else " (third quarter)"
        v = {p: PEER[p, s, y] for p in PEERS if (p, s, y) in PEER and PEER[p, s, y][2] <= on and None not in PEER[p, s, y][:2]}
        if len(v) < 3: continue
        each = {p: ratio(a, b) for p, (a, b, _) in v.items()}
        pg[s] = {"middle of the five": st.median(each.values()), "the five added up": ratio(sum(a for a, _, _ in v.values()), sum(b for _, b, _ in v.values())), **each}
    def peer(b, tag, fn):                                             # nine months and third quarter are two rivals for years; one and the same for halves
        out = {}
        for s, lab in (("9", "to date"), ("q3", "latest quarter")):
            q = pg.get("3" if kind == "H" else s)
            if q is None: continue
            for p, x in q.items(): out[f"{tag} x growth of {p}, {lab}"] = fn(b, x)
        return out
    f |= peer(ya, "a year ago", grow)
    f |= {k_ + " (half of it)": v for k_, v in peer(ya, "a year ago", lambda b, x: grow(b, half(x))).items() if "five" in k_}
    f |= {"half average of last 4, half " + k_: v for k_, v in peer(ya, "a year ago", lambda b, x: mix(av[4], grow(b, x))).items() if "five" in k_}
    f |= {"half last half, half " + k_: v for k_, v in peer(ya, "a year ago", lambda b, x: mix(la, grow(b, x))).items() if "five" in k_}
    e, c0 = (3, 12) if kind == "H" else (9, 6); i = lambda yy, mm: IDX.get((yy, mm))
    p0 = lambda yy: i(yy - 1, 12) if kind == "H" else i(yy, 6)
    level = ratio(i(y, e), i(y - 1, e)); move = ratio(i(y, e), p0(y)); move0 = ratio(i(y - 1, e), p0(y - 1))
    f["a year ago x share index against a year ago"] = grow(ya, level); f["a year ago x half the change of the share index"] = grow(ya, half(level))
    f["a year ago x quarter's move of the share index / that of a year ago"] = grow(ya, ratio(move, move0))
    f["last half x quarter's move of the share index"] = grow(la, move); f["average of last 4 halves x quarter's move of the share index"] = grow(av[4], move)
    f["half average of last 4, half a year ago x share index"] = mix(av[4], grow(ya, level))
    f = {k_: v for k_, v in f.items() if v is not None}
    F = {k_: base + v for k_, v in f.items()}
    # ---------------- rules for the whole year at once
    w = {}
    if kind == "Y":
        y1, y2, y3, y4 = (g("Y", y - j) for j in (1, 2, 3, 4)); hg = ratio(G[co, "H", y], PRIOR[co, "H", y]); av_ = lambda *v: mean([x for x in v if x is not None])
        shr = [h1(y - j) / g("Y", y - j) for j in (1, 2, 3) if None not in (h1(y - j), g("Y", y - j)) and g("Y", y - j) > 0 and h1(y - j) > 0]
        w = {"last year": y1, "last year x its growth": grow(y1, ratio(y1, y2)), "last year x growth of the printed half": grow(y1, hg), "last year x half the growth of the printed half": grow(y1, half(hg)),
             "average of last 2 years": av_(y1, y2), "average of last 3 years": av_(y1, y2, y3), "average of last 4 years": av_(y1, y2, y3, y4), "half last year, half average of last 3 years": mix(y1, av_(y1, y2, y3)),
             "twice the printed half": 2 * base, "half last year, half twice the printed half": mix(y1, 2 * base),
             "printed half / last year's share": base / shr[0] if shr and base > 0 else 2 * base, "printed half / usual share (3 years)": base / mean(shr) if shr and base > 0 else 2 * base,
             "printed half + last second half x growth of the printed half": base + grow(ya, hg), "half last year, half printed half + a year ago": mix(y1, base + ya),
             "last year x share index against a year ago": grow(y1, level)}
        for p, x in pg.get("9", {}).items(): w[f"last year x nine months' growth of {p}"] = grow(y1, x)
        if "9" in pg: w["half last year x growth of the printed half, half x nine months' growth of the middle of the five"] = mix(grow(y1, hg), grow(y1, pg["9"]["middle of the five"]))
        w = {k_: v for k_, v in w.items() if v is not None}
    F["mean of all simple forecasts"] = st.mean([*F.values(), *w.values()]); F["middle of all simple forecasts"] = st.median([*list(F.values())[:-1], *w.values()])
    # ---------------- shorter forms and plain uses of the notices (grade B, and open to rivals in the second reading)
    r = ratio(now, then); other = lambda: S(y, use=MAIN_ARM[co]),
    b1, b0 = S(y, use=MAIN_ARM[co]), S(y - 1, use=MAIN_ARM[co]); u1, u0 = S(y, weigh=False), S(y - 1, weigh=False)
    q_now = now if kind == "H" or co != "re" else now - (base - 0)     # China Re's third quarter: nine months less the group's printed half
    q_then = then if kind == "H" or co != "re" else then - h1(y - 1)
    B = {"without the owners' shares (arms simply added)": start + u1 - u0, "largest arm only": start + b1 - b0, "half the change": start + (now - then) / 2,
         "change at one exchange rate": start + S(y, fixed=y - 1) - then, "a year ago x growth of the arms": base + grow(ya, ratio(q_now, q_then)),
         "the arms' quarter doubled": base + 2 * q_now, "the arms' quarter + a year ago's other quarter of the arms' side": base + q_now + ya - q_then,
         "whole period a year ago x growth of the arms' printed months": grow(ya if kind == "H" else g("Y", y - 1), r),
         "last half + the arms' change": base + la + now - then if kind == "H" or co != "re" else base + la + q_now - q_then,
         "half ours, half average of last 4 halves": mix(ours, base + av[4]), "without the printed half (last year + change)": ya + now - then if kind == "H" else g("Y", y - 1) + q_now - q_then}
    if co == "re":
        gn, gt = armsum(co, k, *m, y, on, use=["group"]), armsum(co, k, *m, y - 1, on, use=["group"])
        pn, pt = S(y, use=["parent", *ARMS[co]]), S(y - 1, use=["parent", *ARMS[co]])
        B["with China Re's parent company as an arm"] = start + pn - pt if None not in (pn, pt) else ours
        B["China Re: the group's own printed months where both years are there"] = start + gn - gt if None not in (gn, gt) else ours
    else:
        B["with China Re's parent company as an arm"] = B["China Re: the group's own printed months where both years are there"] = ours
    B = {k_: v for k_, v in B.items() if v is not None}
    return dict(co=co, kind=kind, y=y, a=G[k], ours=ours, F=F, W=w, B=B, lead=(PRN[k] - on).days, printed=PRN[k])

lab = lambda r: f"{r['co']} {'Jan-Jun' if r['kind'] == 'H' else 'year'} {r['y']}"
out23 = lambda r: not 2020 <= r["y"] <= 2023
PART = ["a year ago", "last half", "a year ago x latest growth", "average of last 4 halves", "a year ago x growth of middle of the five, to date"]
def rivals(r, which):
    """named rivals. A rule for a whole year is paired with each of five rules for the half."""
    if which == "B": return r["B"]
    o = dict(r["F"])
    allw = YRULES
    for yr in allw:
        for p in PART:
            v = r["F"].get(p) if r["kind"] == "H" else r["W"].get(yr)
            if v is not None: o[f"years: {yr}; halves: {p}"] = v
    if which == "A+B":
        o |= {"NOTICE: " + k: v for k, v in r["B"].items()}
    return o
RANK = {"too few": 0, "skip": 1, "caution": 2, "worth building": 3}
def grade(w, n, w8, mo, mr, least=12):
    if n < least: return "too few"
    if w / n >= .7 and w8 >= 5 and mo < mr: return "worth building"
    return "caution" if mo <= .9 * mr and w / n >= .5 else "skip"
def scales(cs):
    return {(c, k): st.mean(abs(r["a"]) for r in cs if (r["co"], r["kind"]) == (c, k)) for c, k in {(r["co"], r["kind"]) for r in cs}}
MEAS = ("share of the company's average half or year", "share of the period itself")

def table(cs, title, which="A", show=0, quiet=False, SC=None, least=12):
    say = (lambda *x: None) if quiet else print
    if not cs: say(title, "- nothing"); return None, None
    SC = SC or SCALE; order = sorted(cs, key=lambda r: (r["printed"], r["co"])); last8 = {lab(r) for r in order[-8:]}
    say(f"\n### {title}: {len(cs)} company-periods in {len({(r['kind'], r['y']) for r in cs})} different periods; lead {min(r['lead'] for r in cs)} to {max(r['lead'] for r in cs)} days")
    vs, tops = [], []
    for me in MEAS:
        bs = cs if me == MEAS[0] else [r for r in cs if r["a"] >= .2 * SC[r["co"], r["kind"]]]
        if len(bs) < len(cs): say("  left out of this measure (loss or very small profit):", ", ".join(lab(r) for r in cs if r not in bs))
        if not bs: continue
        R = [(r, rivals(r, which), SC[r["co"], r["kind"]] if me == MEAS[0] else r["a"]) for r in bs]; res = []
        for nm in dict.fromkeys(k for _, q, _ in R for k in q):
            u = [(r, abs(r["ours"] - r["a"]) / d, abs(q[nm] - r["a"]) / d) for r, q, d in R if nm in q]
            if len(u) < .9 * len(bs): continue
            wn = [r for r, o, s in u if o < s]
            res.append((st.mean(s for _, _, s in u), nm, len(u), len(wn), sum(lab(r) in last8 for r in wn), st.mean(o for _, o, _ in u), st.median(o for _, o, _ in u), st.median(s for _, _, s in u), [lab(r) for r, o, s in u if o >= s]))
        res.sort(key=lambda t: t[:2]); t = res[0]; tops.append(t[1])
        v, v1 = grade(t[3], t[2], t[4], t[5], t[0], least), grade(t[3] - 1, t[2], t[4] - 1, t[5], t[0], least); held = v == "worth building" and v1 != v
        vs.append("caution" if held else v)
        say(f"  {me}: hardest = {t[1]}\n     ours {t[5]:.1%} / rival {t[0]:.1%}; won {t[3]} of {t[2]}; last 8: {t[4]}; middle miss {t[6]:.1%} / {t[7]:.1%} -> {v}" + (" (held at caution: one more lost undoes it)" if held else "") + f"\n     lost: {', '.join(t[8])}\n     named rivals that miss by less than we do: {sum(x[0] < x[5] for x in res)} of {len(res)}")
        for x in res[:show]: say(f"      {x[1][:110]:110s} n={x[2]:2d} won {x[3]:2d} last8 {x[4]} ours {x[5]:6.1%} rival {x[0]:6.1%}")
        for x in [x for x in res if x[1] in ("a year ago", "last half", "average of last 4 halves")] if show else []: say(f"      (plain) {x[1]:102s} n={x[2]:2d} won {x[3]:2d} last8 {x[4]} ours {x[5]:6.1%} rival {x[0]:6.1%}")
        # the same rival, one vote for each different period
        q = {}
        for r, o, s in [(r, abs(r["ours"] - r["a"]) / d, abs(qq[t[1]] - r["a"]) / d) for r, qq, d in R if t[1] in qq]: q.setdefault((r["y"], r["kind"]), []).append((o, s))
        wp = sum(st.mean(o for o, _ in v) < st.mean(s for _, s in v) for v in q.values()); say(f"     by different periods (companies averaged inside each): won {wp} of {len(q)}")
    v = min(vs, key=RANK.get) if vs else None
    say("  GRADE (lower of the two):", v)
    return v, tops

if __name__ == "__main__":
    ALL = [f for c, k, y in sorted(G, key=lambda t: (t[2], t[1], t[0])) for f in [forecast(c, k, y)] if f]
    YRULES = list(dict.fromkeys(k for r in ALL for k in r["W"]))
    C = [r for r in ALL if out23(r)]; SCALE = scales(C)
    np = len({(r["kind"], r["y"]) for r in C})
    print(f"forecast possible for {len(ALL)} company-periods, counted (outside 2020 to 2023) {len(C)}, in {np} different periods")
    print("counted:", ", ".join(lab(r) for r in C))
    print("\n======== READING 1 (grade A): the arms' figures are our signal"); V1, T1 = table(C, "all three companies, halves and years", show=12)
    print("\n======== READING 2: rivals may use the notices in simple forms"); V2, _ = table(C, "all three companies, halves and years", "A+B", show=6)
    print("\n======== GRADE B: against shorter forms of our own formula"); VB, _ = table(C, "all three companies, halves and years", "B", show=14)
    print("\n======== SIDE VIEWS, reading 1 (they never change the verdict)")
    for c in NAME: table([r for r in C if r["co"] == c], NAME[c] + " alone", least=1)
    for c in NAME: table([r for r in C if r["co"] != c], "without " + NAME[c])
    for kd, t in (("H", "halves only"), ("Y", "years only")): table([r for r in C if r["kind"] == kd], t, least=1)
    for c in NAME:
        for kd, t in (("H", "halves"), ("Y", "years")): table([r for r in C if r["co"] == c and r["kind"] == kd], f"{NAME[c]}, {t}", least=1)
    table([r for r in C if r["y"] < 2020], "2017 to 2019"); table([r for r in C if r["y"] > 2023], "since 2024")
    seen = {("tai", "Y", 2024), ("tai", "Y", 2025), ("tai", "H", 2026)}
    table([r for r in C if (r["co"], r["kind"], r["y"]) not in seen], "without the three China Taiping periods whose notice figures the scout had seen")
    table(ALL, "with 2020 to 2023", SC=scales(ALL))
    print("\nleaving out one company-period changes the grade of reading 1:", [f"{lab(r)} -> {v}" for r in C for v in [table([x for x in C if x is not r], "", quiet=True)[0]] if v != V1] or "never")
    # hardest pair, picked apart for halves and years with hindsight
    for i, me in enumerate(MEAS):
        tot, won, n = [0, 0], 0, 0
        for kd in "HY":
            bs = [r for r in C if r["kind"] == kd and (i == 0 or r["a"] >= .2 * SCALE[r["co"], kd])]; best = None
            d = lambda r: SCALE[r["co"], kd] if i == 0 else r["a"]
            for nm in {k for r in bs for k in (r["F"] | r["W"])}:
                u = [(r, (r["F"] | r["W"]).get(nm)) for r in bs]
                if any(v is None for _, v in u): continue
                s = sum(abs(v - r["a"]) / d(r) for r, v in u)
                if best is None or s < best[0]: best = (s, nm, sum(abs(r["ours"] - r["a"]) < abs(v - r["a"]) for r, v in u))
            tot[0] += sum(abs(r["ours"] - r["a"]) / d(r) for r in bs); tot[1] += best[0]; won += best[2]; n += len(bs); print(f"  hardest for {'halves' if kd == 'H' else 'years'}, {me}: {best[1]}")
        print(f"  best pair, {me}: ours {tot[0] / n:.1%} / pair {tot[1] / n:.1%}; won {won} of {n}")
    # does the arms' change follow the group's?
    def corr(p): x, y_ = zip(*p); mx, my = st.mean(x), st.mean(y_); return sum((a - mx) * (b - my) for a, b in p) / (sum((a - mx) ** 2 for a in x) * sum((b - my) ** 2 for b in y_)) ** .5
    pr = [((r["ours"] - r["F"]["a year ago"]) / SCALE[r["co"], r["kind"]], (r["a"] - r["F"]["a year ago"]) / SCALE[r["co"], r["kind"]]) for r in C]
    print(f"\narms' change against the group's change from 'a year ago': correlation {corr(pr):.2f}, same direction {sum(a * b > 0 for a, b in pr)} of {len(pr)}")
    for c in NAME:
        q = [p for p, r in zip(pr, C) if r["co"] == c]; print(f"   {NAME[c]}: {corr(q):.2f}, {sum(a * b > 0 for a, b in q)} of {len(q)}")
    print(f"\nGRADES OF THE POOL counted by company-periods: reading 1 {V1}; reading 2 {V2}; grade B {VB}")
    few = np < 12
    print(f"VERDICT: {'too few (' + str(np) + ' different periods, 12 needed); the grades above are for information' if few else V1}")
