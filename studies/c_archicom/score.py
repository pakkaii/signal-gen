"""Scorer for c_archicom. Rules: frozen_choices.json. The formula and the first 18 simple forecasts are those of
../c_polish_flats/score.py; the others were named by the review of that study (../c_polish_flats/review.py).
Reads data/counts.csv, revenue.csv, targets.csv, land.csv. Run: python -I -X utf8 score.py > out_first.txt"""
import csv, datetime as dt, pathlib, statistics as st, sys
H = pathlib.Path(__file__).resolve().parent
HPI = H.parent / "c_dom_tvs_hypoport" / "data" / "hpi_pl_new.csv"
CUT = 5                                                   # days before the results: newest count in print by then is used
D = dt.date.fromisoformat
qi = lambda s: int(s[:4]) * 4 + int(s[-1]) - 1
qs = lambda i: f"{i // 4}Q{i % 4 + 1}"
rows = lambda f: list(csv.DictReader(open(H / "data" / f, encoding="utf8")))
SEEN = {qi(x) for x in "2018Q4 2019Q1 2020Q1 2024Q1 2024Q2 2024Q3 2024Q4 2025Q1 2025Q2 2025Q3 2025Q4 2026Q1 2026Q2 2026Q3".split()}
TAKEOVER = {qi(x) for x in "2024Q1 2024Q2 2024Q3".split()}

counts, rev, targ, lands, price, plan = {}, {}, {}, [], {}, {}
for r in rows("counts.csv"):                              # quarter,total,echo,printed,kind(notice|results|later),source
    counts.setdefault(qi(r["quarter"]), []).append((D(r["printed"]), float(r["total"]) - float(r["echo"]), r["kind"], float(r["total"])))
for r in rows("revenue.csv"): rev[qi(r["quarter"])] = (float(r["revenue"]), D(r["results_date"]))
for r in rows("targets.csv"):                             # year,scope(own|all),low,high,printed,source  (flats)
    targ.setdefault(int(r["year"]), []).append((D(r["printed"]), r["scope"], (float(r["low"]) + float(r["high"])) / 2))
for r in rows("quarter_plans.csv"):                      # quarter,low,high,printed,source: flats with Echo's (added by frozen_amendment.json)
    plan.setdefault(qi(r["quarter"]), []).append((D(r["printed"]), (float(r["low"]) + float(r["high"])) / 2))
for r in rows("land.csv"): lands.append((qi(r["quarter"]), float(r["value"]), D(r["printed"])))     # quarter,value,printed,source
for r in csv.DictReader(open(HPI, encoding="utf8")):
    if r["OBS_VALUE"]: price[qi(r["TIME_PERIOD"].replace("-", ""))] = float(r["OBS_VALUE"])
land = lambda q, on: sum(v for k, v, d in lands if k == q and d <= on)
div = lambda a, b: a / b if a is not None and b else None
half = lambda a, b: (a + b) / 2 if None not in (a, b) else None

def forecasts(q, on, n, tot, strip=False):
    """Everything an outsider could work out on the day `on`: n own flats handed over in quarter q, tot with Echo's."""
    def newest(k, i):
        v = [x for x in counts.get(k, []) if x[0] <= on]
        return max(v)[i] if v else None
    R0 = lambda k: rev[k][0] if k in rev and rev[k][1] < on else None
    R = lambda k: (lambda x: x - land(k, on) if x is not None and strip else x)(R0(k))
    F, A = (lambda k: newest(k, 1)), (lambda k: newest(k, 3))
    L = max((k for k in rev if k < q and rev[k][1] < on), default=None)
    if L is None: return None
    def per(m, f=F):
        a, b = [R(L - i) for i in range(m)], [f(L - i) for i in range(m)]
        return sum(a) / sum(b) if None not in a and None not in b and sum(b) else None
    av = lambda ks: (lambda v: sum(v) / len(v) if v and None not in v else None)([R(k) for k in ks])
    back = lambda m, e=L: range(e - m + 1, e + 1)
    p4, ya = per(4), R(q - 4)
    out = {"L": L, "ours": n * p4 if p4 else None}
    s = {"last quarter": R(L), "year ago": ya}
    g = div(R(L), R(L - 4)); s["year ago x latest growth"] = ya * g if None not in (ya, g) else None
    a = {m: av(back(m)) for m in (2, 3, 4, 5, 6, 8)}
    for m in (3, 4, 6): s[f"average of last {m}"] = a[m]
    s["half last, half year ago"] = half(R(L), ya)
    s["same quarter, last 2 years"] = half(ya, R(q - 8))
    b4 = av(back(4, L - 4)); s["year ago x yearly growth"] = ya * a[4] / b4 if None not in (ya, a[4], b4) else None
    s["half year ago, half last 4"] = half(ya, a[4])
    hp = q - 10 in price
    up = price[q - 6] / price[q - 10] if hp else None
    up4 = price[q - 6] / (sum(price[q - 6 - i] for i in range(1, 5)) / 4) if hp else None
    s["year ago x flat prices"] = ya * up if ya is not None and up else None
    s["last 4 x flat prices"] = a[4] * up4 if a[4] is not None and up4 else None
    y, k = divmod(q, 4)                                   # the company's own yearly target of flats handed over, newest in print
    t = sorted(x for x in targ.get(y, []) if x[0] <= on)
    G, left = {}, None
    if t:
        T = t[-1][2]
        if t[-1][1] == "all":                             # target printed with Echo's flats only: own share of the last four reported quarters
            f4, a4 = [F(L - i) for i in range(4)], [A(L - i) for i in range(4)]
            T = T * sum(f4) / sum(a4) if None not in f4 + a4 and sum(a4) else None
        done = [F(y * 4 + i) if R0(y * 4 + i) is not None else None for i in range(k)]
        if T is not None and None not in done:
            left = max(T - sum(done), 0)
            ly = [F((y - 1) * 4 + i) for i in range(k, 4)]
            for nm, sh in (("even split", 1 / (4 - k)), ("last year's split", ly[0] / sum(ly) if None not in ly and sum(ly) else None)):
                if sh is not None: G[nm] = left * sh * (p4 or 0) or None
    for nm in ("even split", "last year's split"):
        for fb in ("year ago", "average of last 4", "same quarter, last 2 years"): s[f"target ({nm}), else {fb}"] = G.get(nm) or s[fb]
    # ---- named by the review of the Lokum, Atal and Develia test
    E, u = G.get("even split"), {}
    for m in (2, 5, 8): u[f"average of last {m}"] = a[m]
    for f, v in (("last quarter", R(L)), ("average of last 3", a[3]), ("average of last 6", a[6]), ("last 4 x flat prices", s["last 4 x flat prices"]), ("half year ago, half last 4", s["half year ago, half last 4"])):
        u[f"target (even split), else {f}"] = E or v
    u["half target, half average of last 4"] = half(E, a[4]) if E else a[4]
    u["half target, half year ago"] = half(E, ya) if E else half(ya, a[4])
    lq = div(R(L), F(L))
    u["target at last quarter's revenue per flat, else average of last 4"] = left / (4 - k) * lq if E and lq else a[4]
    u["target x flat prices, else average of last 4"] = E * up4 if E and up4 else a[4]
    sh = []
    for j in (1, 2, 3):
        v = [R((y - j) * 4 + i) for i in range(k, 4)]
        if None not in v and sum(v): sh.append(v[0] / sum(v))
    share = st.mean(sh) if len(sh) >= 2 else None
    ts = left * share * p4 if left and share and p4 else None
    u["target x average seasonal share, else average of last 4"] = ts or a[4]
    u["target x average seasonal share, else last 4 x flat prices"] = ts or s["last 4 x flat prices"]
    idx = []
    for j in (1, 2, 3):
        fy = av(range((y - j) * 4, (y - j) * 4 + 4))
        if fy: idx.append(R((y - j) * 4 + k) / fy)
    u["average of last 4 x usual season"] = a[4] * st.mean(idx) if a[4] and len(idx) >= 2 else a[4]
    v, d = [R((y - 1) * 4 + i) for i in range(4)], [R(y * 4 + i) for i in range(k)]
    u["last year's revenue less what is done, split evenly"] = max(sum(v) - sum(d), 0) / (4 - k) if None not in v + d else a[4]
    w6 = [R(L - i) for i in range(6)]
    u["weighted average, half as much weight each quarter back"] = sum(x * .5 ** (i + 1) for i, x in enumerate(w6)) / (1 - .5 ** 6) if None not in w6 else a[4]
    # ---- added by frozen_amendment.json: the company's own plan for this very quarter, printed with earlier results
    P, pl = None, sorted(x for x in plan.get(q, []) if x[0] <= on)
    if pl and p4:
        f4, a4 = [F(L - i) for i in range(4)], [A(L - i) for i in range(4)]
        P = pl[-1][1] * sum(f4) / sum(a4) * p4 if None not in f4 + a4 else None
    for f, v in (("last quarter", R(L)), ("average of last 3", a[3]), ("average of last 4", a[4]), ("average of last 5", a[5]), ("average of last 6", a[6]), ("year ago", ya), ("last 4 x flat prices", s["last 4 x flat prices"]), ("half year ago, half last 4", s["half year ago, half last 4"])):
        u[f"plan for the quarter, else target (even split), else {f}"] = P or E or v
        u[f"plan for the quarter, else {f}"] = P or v
    b = P or E
    u["half plan or target, half average of last 4"] = half(b, a[4]) if b else a[4]
    nn = [x for x in s.values() if x is not None]
    if nn: u["average of the first 18"], u["middle one of the first 18"] = st.mean(nn), st.median(nn)
    out["simple"], out["target"] = {**s, **u}, G
    p8, pall = per(8), per(4, A)
    out["short"] = {"flats x last quarter's revenue per flat": n * lq if lq else None,
                    "year ago x growth in flats": ya * n / F(q - 4) if ya is not None and F(q - 4) else None,
                    "flats x 8-quarter revenue per flat": n * p8 if p8 else None,
                    "same formula with Echo's flats left in": tot * pall if pall else None}
    out["prices"] = out["ours"] * up4 if p4 and up4 else None
    if strip:                                             # a sale already announced for this quarter goes to ours and to every rival
        x = land(q, on)
        for z in (out["simple"], out["short"], out["target"]):
            for k2 in z: z[k2] = z[k2] + x if z[k2] is not None else None
        out["ours"] = out["ours"] + x if out["ours"] is not None else None
    return out

def cases(first=False, strip=False, refresh=False):
    """One row per quarter with an early notice. first: first count printed. refresh: forecast made again five days before the results."""
    out = []
    for q, v in sorted(counts.items()):
        if q not in rev: continue
        a, rd = rev[q]
        no = sorted(x for x in v if x[2] == "notice" and x[0] <= rd - dt.timedelta(CUT))
        if not no: continue
        x = no[0] if first else no[-1]
        on = rd - dt.timedelta(CUT) if refresh else x[0]
        f = forecasts(q, on, x[1], x[3], strip)
        if not f or f["ours"] is None: continue
        out.append(dict(q=q, a=a, on=on, lead=(rd - on).days, n=x[1], tot=x[3], **f))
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
    avg = st.mean(r["a"] for r in cs); last8 = {r["q"] for r in sorted(cs, key=lambda r: r["q"])[-8:]}
    ql = sorted(r["q"] for r in cs)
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
            res.append((st.mean(s), nm, len(use), sum(w), sum(x for x, r in zip(w, use) if r["q"] in last8), sum(r["q"] in last8 for r in use), st.mean(o), st.median(o), st.median(s), [qs(r["q"]) for x, r in zip(w, use) if not x]))
        if not res: continue
        res.sort(key=lambda r: r[:2]); h = res[0]
        g = grade(h[3], h[2], h[4], h[6], h[0]); g1 = grade(h[3] - 1, h[2], h[4] - 1, h[6], h[0]); held = g == "worth building" and g1 != g
        verd.append("caution" if held else g)
        say(f"  miss as {'% of the quarter itself' if me == 'percent' else '% of the average quarter'}: hardest = {h[1]}; ours {h[6]:.1%} / {h[0]:.1%}; won {h[3]} of {h[2]}; last 8: {h[4]} of {h[5]}; medians {h[7]:.1%} / {h[8]:.1%} -> {g}"
            + (" but held at caution: one more lost quarter undoes it" if held else "") + (f"; lost: {h[9]}" if show else ""))
        if show:
            for r in res: say(f"      {r[1]:68s} n={r[2]:3d} won {r[3]:3d} last8 {r[4]}/{r[5]} ours {r[6]:7.1%} rival {r[0]:7.1%}")
    if not verd: say("  nothing to compare"); return None
    v = min(verd, key=RANK.get); say("  GRADE (lower of the two):", v)
    return v

if __name__ == "__main__":
    ALL = cases(); C = [r for r in ALL if out23(r["q"])]
    print(f"early notice and forecast possible in {len(ALL)} quarters, counted (outside 2020 to 2023) {len(C)}")
    print("\n================ GRADE A: against forecasts that do not use the count"); V = table(C, "Archicom")
    print("\n================ GRADE B: against shorter forms of our own formula"); table(C, "Archicom", "short"); table([r for r in C if r["q"] >= 2024 * 4], "2024 on (Echo's flats are in the notices only since the takeover)", "short")
    print("\n================ SIDE VIEWS (they never change the verdict)")
    side = lambda x, t, **k: table(x, t, show=False, **k)
    side([r for r in C if r["q"] not in SEEN], "without quarters of which any revenue figure had been seen")
    side([r for r in C if r["q"] < 2020 * 4], "2017 to 2019")
    side([r for r in C if r["q"] >= 2024 * 4], "2024 on")
    side([r for r in C if r["q"] not in TAKEOVER], "without the three quarters whose base reaches back before the takeover")
    side([r for r in cases(strip=True) if out23(r["q"])], "announced land sale taken out of the past and added to ours and every rival")
    side([r for r in cases(first=True) if out23(r["q"])], "first count printed instead of newest")
    side([r for r in cases(refresh=True) if out23(r["q"])], "forecast made again five days before the results, with everything in print then")
    side(C, "with flat prices in our formula", fc=lambda r: r["prices"])
    side(ALL, "all quarters, 2020 to 2023 too")
    t = [r for r in C if r["target"]]
    if t: side([dict(r, simple={"target, " + k: v for k, v in r["target"].items()}) for r in t], "only quarters with a company target")
    ch = [f"{qs(r['q'])} -> {g}" for r in C for g in [table([x for x in C if x is not r], "", quiet=True)] if g != V]
    print("\nleaving out one quarter changes the grade:", ch or "never")
    with open(H / "data" / "forecasts.csv", "w", newline="", encoding="utf8") as f:   # local only
        w = csv.writer(f); names = list(dict.fromkeys(k for r in ALL for k in r["simple"]))
        w.writerow(["quarter", "counted", "notice", "lead", "own_flats", "all_flats", "actual", "ours", *names])
        for r in ALL: w.writerow([qs(r["q"]), out23(r["q"]), r["on"], r["lead"], r["n"], r["tot"], r["a"], round(r["ours"], 2), *[r["simple"].get(k) and round(r["simple"][k], 2) for k in names]])
    f = forecasts(qi("2026Q4"), D("2027-01-15"), 1.0, 1.0)
    if f and f["ours"]: print(f"\nNEXT, 2026Q4: {f['ours']:.4f} million zloty per own flat; last results used {qs(f['L'])}; rivals:", {k: round(v, 1) for k, v in f["simple"].items() if v is not None})
    print("\nVERDICT:", V)
