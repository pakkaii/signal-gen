"""Scorer for c_murapol. Rules: frozen_choices.json. Formula and simple forecasts as in ../c_polish_flats/score.py and ../c_archicom/score.py.
Reads data/counts.csv, revenue.csv, targets.csv, quarter_plans.csv, prs.csv. Run: python -I -X utf8 score.py > out_first.txt"""
import csv, datetime as dt, pathlib, statistics as st
H = pathlib.Path(__file__).resolve().parent
HPI = H.parent / "c_dom_tvs_hypoport" / "data" / "hpi_pl_new.csv"
CUT, NEXT = 5, "2026Q4"
D = dt.date.fromisoformat
qi = lambda s: int(s[:4]) * 4 + int(s[-1]) - 1
qs = lambda i: f"{i // 4}Q{i % 4 + 1}"
start = lambda i: dt.date(i // 4, i % 4 * 3 + 1, 1)
def rows(f):
    p = H / "data" / f
    return list(csv.DictReader(open(p, encoding="utf8"))) if p.exists() else []
SEEN = {qi(x) for x in "2025Q1 2026Q3".split()}

counts, rev, targ, plan, prs, price = {}, {}, {}, {}, [], {}
for r in rows("counts.csv"):                              # quarter,flats,funds,printed,kind(notice|results|later|split),source ; funds = flats handed to rental funds, empty if not printed
    counts.setdefault(qi(r["quarter"]), []).append((D(r["printed"]), float(r["flats"]), r["kind"], float(r["funds"]) if r["funds"] else None))
for r in rows("revenue.csv"): rev[qi(r["quarter"])] = (float(r["revenue"]), D(r["results_date"]))
for r in rows("targets.csv"):                             # year,kind(flats|all|revenue),low,high,printed,source ; all = private and rental-fund flats together
    targ.setdefault(int(r["year"]), []).append((D(r["printed"]), r["kind"], (float(r["low"]) + float(r["high"])) / 2))
for r in rows("quarter_plans.csv"):                       # quarter,low,high,printed,source
    plan.setdefault(qi(r["quarter"]), []).append((D(r["printed"]), (float(r["low"]) + float(r["high"])) / 2))
for r in rows("prs.csv"):                                 # signed,sum,end,printed,source ; contracts with rental funds, millions of zloty without tax
    prs.append((D(r["signed"]), float(r["sum"]), D(r["end"]), D(r["printed"])))
for r in csv.DictReader(open(HPI, encoding="utf8")):
    if r["OBS_VALUE"]: price[qi(r["TIME_PERIOD"].replace("-", ""))] = float(r["OBS_VALUE"])
div = lambda a, b: a / b if a is not None and b else None
half = lambda a, b: (a + b) / 2 if None not in (a, b) else None

def funds(q, on):
    """part of the announced rental-fund contracts that falls in quarter q if the work goes evenly"""
    a, b, t = start(q), start(q + 1), 0.0
    for s, v, e, p in prs:
        if p <= on: t += v * max((min(b, e + dt.timedelta(1)) - max(a, s)).days, 0) / ((e - s).days + 1)
    return t

def forecasts(q, on, n, nf=None, sameday=False):
    """Everything an outsider could work out on the day `on`: n flats handed to private buyers in quarter q, nf to rental funds."""
    def newest(k, i):
        v = [x for x in counts.get(k, []) if x[0] <= on and x[i] is not None]
        return max(v, key=lambda x: x[0])[i] if v else None
    seen = (lambda d: d <= on) if sameday else (lambda d: d < on)
    R = lambda k: rev[k][0] if k in rev and seen(rev[k][1]) else None
    F = lambda k: newest(k, 1)
    L = max((k for k in rev if k < q and seen(rev[k][1])), default=None)
    if L is None: return None
    def per(m, f=F):
        a, b = [R(L - i) for i in range(m)], [f(L - i) for i in range(m)]
        return sum(a) / sum(b) if None not in a and None not in b and sum(b) else None
    av = lambda ks: (lambda v: sum(v) / len(v) if v and None not in v else None)([R(k) for k in ks])
    back = lambda m, e=L: range(e - m + 1, e + 1)
    base = next((m for m in (4, 3, 2) if per(m)), None)
    pb, ya = per(base) if base else None, R(q - 4)
    out = {"L": L, "base": base, "ours": n * pb if pb else None}
    s = {"last quarter": R(L), "year ago": ya}
    g = div(R(L), R(L - 4)); s["year ago x latest growth"] = ya * g if None not in (ya, g) else None
    a = {m: next((x for x in (av(back(j)) for j in range(m, least - 1, -1)) if x is not None), None) for m, least in ((2, 2), (3, 2), (4, 2), (5, 3), (6, 3), (8, 4))}
    for m in (3, 4, 6): s[f"average of last {m}"] = a[m]
    s["half last, half year ago"] = half(R(L), ya)
    s["same quarter, last 2 years"] = half(ya, R(q - 8)) or ya
    b4 = av(back(4, L - 4)); s["year ago x yearly growth"] = ya * a[4] / b4 if None not in (ya, a[4], b4) else None
    s["half year ago, half last 4"] = half(ya, a[4])
    hp = q - 10 in price and q - 6 in price
    up = price[q - 6] / price[q - 10] if hp else None
    up4 = price[q - 6] / (sum(price[q - 6 - i] for i in range(1, 5)) / 4) if hp else None
    s["year ago x flat prices"] = ya * up if ya is not None and up else None
    s["last 4 x flat prices"] = a[4] * up4 if a[4] is not None and up4 else None
    # the company's own yearly target, newest in print
    y, k = divmod(q, 4)
    t = sorted((x for x in targ.get(y, []) if x[0] <= on), key=lambda x: x[0])
    G, left, rf = {}, None, pb
    if t:
        t = [x for x in t if x[1] == "revenue"][-1:] or t[-1:]
        kind, T = t[0][1], t[0][2]
        if kind == "all" and base:
            f4, a4 = [F(L - i) for i in range(base)], [newest(L - i, 3) for i in range(base)]
            if None not in f4 + a4: T = T * sum(f4) / (sum(f4) + sum(a4))
        val = R if kind == "revenue" else (lambda j: F(j) if R(j) is not None else None)
        if kind == "revenue": rf = 1
        done, ly = [val(y * 4 + i) for i in range(k)], [val((y - 1) * 4 + i) for i in range(k, 4)]
        if k and None in done and L < y * 4: done = []    # nothing of this year reported yet: the whole target is spread over the whole year
        if None not in done and rf:
            m = 4 - len(done); left = max(T - sum(done), 0)
            G["even split"] = left / m * rf or None
            if len(done) == k and None not in ly and sum(ly): G["last year's split"] = left * ly[0] / sum(ly) * rf or None
    for nm in ("even split", "last year's split"):
        for fb in ("year ago", "average of last 4", "same quarter, last 2 years"): s[f"target ({nm}), else {fb}"] = G.get(nm) or s[fb]
    E, u = G.get("even split"), {}
    for m in (2, 5, 8): u[f"average of last {m}"] = a[m]
    for f, v in (("last quarter", R(L)), *((f"average of last {m}", a[m]) for m in (3, 6, 8)), ("last 4 x flat prices", s["last 4 x flat prices"]), ("half year ago, half last 4", s["half year ago, half last 4"])):
        u[f"target (even split), else {f}"] = E or v
    for m in (3, 4, 6, 8):
        u[f"half target, half average of last {m}"] = half(E, a[m]) if E else a[m]
        if m != 4: u[f"half year ago, half average of last {m}"] = half(ya, a[m])
    u["half target, half year ago"] = half(E, ya) if E else half(ya, a[4])
    lq = div(R(L), F(L))
    u["target at last quarter's revenue per flat, else average of last 4"] = E / rf * lq if E and lq and rf != 1 else a[4]
    u["target x flat prices, else average of last 4"] = E * up4 if E and up4 else a[4]
    idx = []
    for j in (1, 2, 3):
        fy = av(range((y - j) * 4, (y - j) * 4 + 4))
        if fy: idx.append(R((y - j) * 4 + k) / fy)
    u["average of last 4 x usual season"] = a[4] * st.mean(idx) if a[4] and idx else a[4]
    v, d = [R((y - 1) * 4 + i) for i in range(4)], [R(y * 4 + i) for i in range(k)]
    u["last year's revenue less what is done, split evenly"] = max(sum(v) - sum(d), 0) / (4 - k) if None not in v + d else a[4]
    w = [x for x in (R(L - i) for i in range(6))]
    w = w[:w.index(None)] if None in w else w
    u["weighted average, half as much weight each quarter back"] = sum(x * .5 ** i for i, x in enumerate(w)) / sum(.5 ** i for i in range(len(w)))
    P = max((x for x in plan.get(q, []) if x[0] <= on), default=(0, None), key=lambda x: x[0])[1]
    P = P * pb if P and pb else None
    if plan:
        u["plan for the quarter, else target (even split), else average of last 4"] = P or E or a[4]
        u["half plan or target, half average of last 4"] = half(P or E, a[4]) if P or E else a[4]
    if prs and any(p <= on for *_, p in prs):             # rental-fund contracts the company had announced
        c4 = funds(q, on) - st.mean(funds(L - i, on) for i in range(4)); cy = funds(q, on) - funds(q - 4, on)
        plus = lambda x, c: max(x + c, 0) if x is not None else None
        u["average of last 4 + change in rental-fund contracts"] = plus(a[4], c4)
        u["year ago + change in rental-fund contracts"] = plus(ya, cy)
        u["target (even split), else average of last 4, + change in rental-fund contracts"] = plus(E or a[4], c4)
        u["half year ago, half last 4, + change in rental-fund contracts"] = half(plus(ya, cy), plus(a[4], c4))
        out["with_funds"] = max(out["ours"] + c4, 0) if out["ours"] else None
    nn = [x for x in s.values() if x is not None]
    if nn: u["average of the first 18"], u["middle one of the first 18"] = st.mean(nn), st.median(nn)
    out["simple"], out["target"] = {**s, **u}, G
    p8 = next((x for x in (per(j) for j in range(8, 4, -1)) if x), None)
    out["short"] = {"flats x last quarter's revenue per flat": n * lq if lq else None,
                    "year ago x growth in flats": ya * n / F(q - 4) if ya is not None and F(q - 4) else None,
                    "flats x 5- to 8-quarter revenue per flat": n * p8 if p8 else out["ours"]}
    out["prices"] = out["ours"] * up4 if pb and up4 else None
    al = per(base, lambda k: (lambda x, z: x + z if None not in (x, z) else None)(F(k), newest(k, 3))) if base else None
    out["all_flats"] = (n + nf) * al if nf is not None and al else None
    return out

def cases(first=False, sameday=False, unproven=False):
    """One row per quarter with a proven early notice. unproven (frozen_amendment.json): adds the quarter whose early notice is not proven, for a side view only."""
    out, more = [], {}
    for r in rows("unproven.csv") if unproven else []: more.setdefault(qi(r["quarter"]), []).append((D(r["printed"]), float(r["flats"]), r["kind"], None))
    for q, v in sorted(counts.items()):
        if q not in rev: continue
        v = v + more.get(q, [])
        a, rd = rev[q]
        no = sorted((x for x in v if x[2] == "notice" and x[0] <= rd - dt.timedelta(CUT)), key=lambda x: x[0])
        if not no: continue
        x = no[0] if first else no[-1]
        f = forecasts(q, x[0], x[1], x[3], sameday)
        if not f or f["ours"] is None: continue
        out.append(dict(q=q, a=a, on=x[0], lead=(rd - x[0]).days, n=x[1], **f))
    return out

out23 = lambda q: not 2020 <= q // 4 <= 2023
def grade(w, n, w8, mo, mr):
    if n < 12: return "too few"
    if w / n >= .7 and w8 >= 5 and mo < mr: return "worth building"
    if mo <= .9 * mr and w / n >= .5: return "caution"
    return "skip"
RANK = {"too few": 0, "skip": 1, "caution": 2, "worth building": 3}
PAIR = "average of the two hardest"

def compare(cs, key="simple", fc=lambda r: r["ours"]):
    """measure -> list of (rival's miss, name, n, won, won of last 8, of, our miss, lost quarters), hardest first"""
    avg = st.mean(r["a"] for r in cs); last8 = {r["q"] for r in sorted(cs, key=lambda r: r["q"])[-8:]}; ans = {}
    for me in ("percent", "scaled"):
        den = lambda r: r["a"] if me == "percent" else avg
        def line(nm, g):
            use = [r for r in cs if g(r) is not None and fc(r) is not None]
            if not use or len(use) < .9 * len(cs): return None
            o, s = [abs(fc(r) - r["a"]) / den(r) for r in use], [abs(g(r) - r["a"]) / den(r) for r in use]
            w = [x < y for x, y in zip(o, s)]
            return (st.mean(s), nm, len(use), sum(w), sum(x for x, r in zip(w, use) if r["q"] in last8), sum(r["q"] in last8 for r in use), st.mean(o), [qs(r["q"]) for x, r in zip(w, use) if not x])
        res = [x for nm in dict.fromkeys(k for r in cs for k in r[key]) if (x := line(nm, lambda r: r[key].get(nm)))]
        res.sort(key=lambda r: r[:2])
        if key == "simple" and len(res) > 1:
            p, z = res[0][1], res[1][1]
            if x := line(f"{PAIR} ({p}; {z})", lambda r: half(r[key].get(p), r[key].get(z))): res.append(x); res.sort(key=lambda r: r[:2])
        ans[me] = res
    return ans

def table(cs, title, key="simple", fc=lambda r: r["ours"], show=True, quiet=False):
    say = (lambda *a: None) if quiet else print
    if not cs: say(title, "- no quarters"); return None
    ql = sorted(r["q"] for r in cs); verd = []
    say(f"\n### {title}: {len(cs)} quarters {qs(ql[0])} to {qs(ql[-1])}, median lead {st.median(r['lead'] for r in cs)} days ({min(r['lead'] for r in cs)} to {max(r['lead'] for r in cs)})")
    for me, res in compare(cs, key, fc).items():
        if not res: continue
        h = res[0]; g, g1 = grade(h[3], h[2], h[4], h[6], h[0]), grade(h[3] - 1, h[2], h[4] - 1, h[6], h[0])
        held = g == "worth building" and g1 != g; verd.append("caution" if held else g)
        say(f"  miss as {'% of the quarter itself' if me == 'percent' else '% of the average quarter'}: hardest = {h[1]}; ours {h[6]:.1%} / {h[0]:.1%}; won {h[3]} of {h[2]}; last 8: {h[4]} of {h[5]} -> {g}"
            + (" but held at caution: one more lost quarter undoes it" if held else "") + (f"; lost: {h[7]}" if show else ""))
        if show:
            for r in res: say(f"      {r[1][:150]:84s} n={r[2]:3d} won {r[3]:3d} last8 {r[4]}/{r[5]} ours {r[6]:7.1%} rival {r[0]:7.1%}")
    if not verd: say("  nothing to compare"); return None
    v = min(verd, key=RANK.get); say("  GRADE (lower of the two):", v)
    return v

if __name__ == "__main__":
    ALL = cases(); C = [r for r in ALL if out23(r["q"])]
    print(f"proven early notice and forecast possible in {len(ALL)} quarters, counted (outside 2020 to 2023) {len(C)}; base shorter than four quarters: {[qs(r['q']) for r in C if r['base'] < 4]}")
    print("\n================ GRADE A: against forecasts that do not use the count"); V = table(C, "Murapol")
    print("\n================ GRADE B: against shorter forms of our own formula"); table(C, "Murapol", "short")
    print("\n================ SIDE VIEWS (they never change the verdict)")
    side = lambda x, t, **k: table(x, t, show=False, **k)
    side([r for r in cases(first=True) if out23(r["q"])], "first count printed instead of newest")
    side([r for r in C if r["base"] == 4], "only quarters with a full four-quarter base")
    side(C, "with flat prices in our formula", fc=lambda r: r["prices"])
    side(C, "with the change in rental-fund contracts added to ours", fc=lambda r: r.get("with_funds"))
    side([r for r in C if r["all_flats"] is not None], "private and rental-fund flats together (only where both are printed)", fc=lambda r: r["all_flats"])
    side([r for r in cases(sameday=True) if out23(r["q"])], "results printed on the day of the notice allowed in the base")
    side([r for r in C if r["q"] not in SEEN], "without quarters partly seen beforehand")
    table([r for r in cases(unproven=True) if out23(r["q"])], "with January to March 2024, whose early notice is NOT proven (added by frozen_amendment.json)", show=True)
    print("\nleave one quarter out: wins / quarters, both measures")
    for r in C:
        x = compare([z for z in C if z is not r]); print(" ", qs(r["q"]), *[f"{k}: {v[0][3]}/{v[0][2]} ours {v[0][6]:.1%} rival {v[0][0]:.1%};" for k, v in x.items() if v])
    with open(H / "data" / "forecasts.csv", "w", newline="", encoding="utf8") as f:   # local only
        w = csv.writer(f); names = list(dict.fromkeys(k for r in ALL for k in r["simple"]))
        w.writerow(["quarter", "counted", "notice", "lead", "flats", "base", "actual", "ours", *names])
        for r in ALL: w.writerow([qs(r["q"]), out23(r["q"]), r["on"], r["lead"], r["n"], r["base"], r["a"], round(r["ours"], 2), *[r["simple"].get(k) and round(r["simple"][k], 2) for k in names]])
    print("\nVERDICT:", "too few quarters to judge" if V == "too few" else V)
