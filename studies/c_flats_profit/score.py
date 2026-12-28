"""Scorer for c_flats_profit. Rules: frozen_choices.json. Inputs are local (data/): counts, money, targets, plans, goals, sold.
Run: python -I -X utf8 score.py > out_first.txt      (another folder of inputs, for a trial on invented numbers: score.py --data FOLDER)"""
import contextlib, csv, datetime as dt, io, json, pathlib, statistics as st, sys
H = pathlib.Path(__file__).resolve().parent
DATA = pathlib.Path(sys.argv[sys.argv.index("--data") + 1]) if "--data" in sys.argv else H / "data"
HPI = H.parent / "c_dom_tvs_hypoport" / "data" / "hpi_pl_new.csv"
CO = ["lokum", "atal", "archicom"]
CUT = 5                                                   # days before the results: newest count in print by then is used
D = dt.date.fromisoformat
qi = lambda s: int(s[:4]) * 4 + int(s[-1]) - 1
qs = lambda i: f"{i // 4}Q{i % 4 + 1}"
rows = lambda f: list(csv.DictReader(open(DATA / f, encoding="utf8")))
Z = json.load(open(H / "frozen_choices.json", encoding="utf8"))
SEEN = {c: {qi(x) for x in Z["seen_quarters"][c].split()} for c in CO}
counts, money, targ, plan, goal, sold, price = {}, {}, {}, {}, {}, {}, {}
for r in rows("counts.csv"):                              # company,quarter,flats(own),all_flats,printed,kind(notice|results|later)
    counts.setdefault((r["company"], qi(r["quarter"])), []).append((D(r["printed"]), float(r["flats"]), r["kind"], float(r["all_flats"])))
for r in rows("money.csv"):                               # company,quarter,revenue,gross,net,results_date
    money[(r["company"], qi(r["quarter"]))] = dict(g=float(r["gross"]), r=float(r["revenue"]), n=float(r["net"]), d=D(r["results_date"]))
for r in rows("targets.csv"):                             # company,year,kind(flats|flats_all|revenue|net|as_last_year),low,high,printed
    targ.setdefault((r["company"], int(r["year"])), []).append((D(r["printed"]), r["kind"], (float(r["low"]) + float(r["high"])) / 2))
for r in rows("plans.csv"): plan.setdefault((r["company"], qi(r["quarter"])), []).append((D(r["printed"]), (float(r["low"]) + float(r["high"])) / 2))
for r in rows("goals.csv"): goal.setdefault(r["company"], []).append((D(r["printed"]), (float(r["low"]) + float(r["high"])) / 200))   # gross margin goal, %
for r in rows("sold.csv"): sold[(r["company"], qi(r["quarter"]))] = float(r["flats"])
for r in csv.DictReader(open(HPI, encoding="utf8")):
    if r["OBS_VALUE"]: price[qi(r["TIME_PERIOD"].replace("-", ""))] = float(r["OBS_VALUE"])
div = lambda a, b: a / b if a is not None and b else None
half = lambda a, b: (a + b) / 2 if None not in (a, b) else None
def mul(*a):
    x = 1.0
    for v in a:
        if v is None: return None
        x *= v
    return x
def mean(v): v = list(v); return sum(v) / len(v) if v and None not in v else None
def total(v): v = list(v); return sum(v) if v and None not in v else None

def forecasts(c, q, on, n, tot):
    """Everything an outsider could work out on the day `on`: n own flats handed over in quarter q (tot with the partner's)."""
    def newest(k, i):
        v = [x for x in counts.get((c, k), []) if x[0] <= on]
        return max(v)[i] if v else None
    known = lambda k: (c, k) in money and money[(c, k)]["d"] < on
    G, R, N = ((lambda k, f=f: money[(c, k)][f] if known(k) else None) for f in "grn")
    F, A = (lambda k: newest(k, 1)), (lambda k: newest(k, 3))
    L = max((k for (cc, k) in money if cc == c and k < q and known(k)), default=None)
    if L is None: return None
    back = lambda m, e=L: range(e - m + 1, e + 1)
    per = lambda m, x=G, y=F: div(total(x(i) for i in back(m)), total(y(i) for i in back(m)))   # x per y over the last m reported quarters
    av = lambda m, x=G: mean(x(i) for i in back(m))
    g4, r4, m4, m1, ya = per(4), per(4, R), per(4, G, R), per(1, G, R), G(q - 4)
    ours = mul(n, g4)
    # ---------- forecasts that do not use the count of the quarter
    s, a = {}, {m: av(m) for m in (2, 3, 4, 5, 6, 8, 12)}
    s["last quarter"], s["year ago"] = G(L), ya
    s["year ago x latest growth"] = mul(ya, div(G(L), G(L - 4)))
    for m in a: s[f"average of last {m}"] = a[m]
    for m in (4, 6, 8):
        v = [G(i) for i in back(m)]; s[f"middle one of last {m}"] = st.median(v) if None not in v else None
    s["same quarter, last 2 years"], s["same quarter, last 3 years"] = half(ya, G(q - 8)), mean(G(q - j) for j in (4, 8, 12))
    s["year ago x yearly growth"] = mul(ya, div(a[4], mean(G(i) for i in back(4, L - 4))))
    s["half last, half year ago"] = half(G(L), ya)
    for m in (3, 4, 6, 8): s[f"half year ago, half last {m}"] = half(ya, a[m])
    for m in (4, 8): s[f"half last quarter, half last {m}"] = half(G(L), a[m])
    v = [G(L - i) for i in range(6)]
    s["weighted average, half as much weight each quarter back"] = sum(x * .5 ** (i + 1) for i, x in enumerate(v)) / (1 - .5 ** 6) if None not in v else a[4]
    y, k = divmod(q, 4); Y = y * 4
    idx = [div(G(Y - 4 * j + k), mean(G(Y - 4 * j + i) for i in range(4))) for j in (1, 2, 3)]; idx = [x for x in idx if x is not None]
    s["average of last 4 x usual season"] = mul(a[4], st.mean(idx)) if len(idx) >= 2 else a[4]
    ly, dn = total(G(Y - 4 + i) for i in range(4)), sum(x for x in (G(Y + i) for i in range(k)) if x is not None)
    done_ok = all(known(Y + i) for i in range(k))
    LY = max(ly - dn, 0) / (4 - k) if ly is not None and done_ok else None
    s["last year's profit less what is done, split evenly"] = LY if LY is not None else a[4]
    # free price step (Eurostat index of new flats, 5 to 7 quarters late, as in the revenue tests)
    up = lambda m: div(price.get(q - 6), mean(price.get(q - 6 - i) for i in range(1, m + 1)))
    s["year ago x flat prices"] = mul(ya, div(price.get(q - 6), price.get(q - 10)))
    for m in (3, 4, 6, 8): s[f"average of last {m} x flat prices"] = mul(a[m], up(m))
    s["average of last 4, flat prices on the revenue only"] = a[4] + av(4, R) * (up(4) - 1) if None not in (a[4], av(4, R), up(4)) else None
    # revenue guessed without the count, times recent margin
    for m in (3, 4, 6, 8): s[f"average revenue of last {m} x last quarter's margin"] = mul(av(m, R), m1)
    for m in (3, 6, 8): s[f"average revenue of last {m} x margin of last 4"] = mul(av(m, R), m4)
    s["year-ago revenue x margin of last 4"], s["year-ago revenue x last quarter's margin"] = mul(R(q - 4), m4), mul(R(q - 4), m1)
    # the company's own yearly target, newest in print: flats (or revenue) less what is reported
    t = [x for x in sorted(targ.get((c, y), []), key=lambda x: x[0]) if x[0] <= on]
    tf, tp = [x for x in t if x[1] in ("flats", "flats_all", "revenue")], [x for x in t if x[1] in ("net", "as_last_year")]
    E = S = W = Q = left = share = rE = None
    own = div(total(F(i) for i in back(4)), total(A(i) for i in back(4)))
    if tf and done_ok:
        tr = [x for x in tf if x[1] == "revenue"][-1:] or tf[-1:]
        kind, T = tr[0][1], tr[0][2]
        val, unit, ru = (R, m4, 1.0) if kind == "revenue" else (F, g4, r4)
        if kind == "flats_all": T = mul(T, own)
        done = [val(Y + i) for i in range(k)]
        if T is not None and None not in done:
            left = max(T - sum(done), 0)
            E, rE, Q = mul(left / (4 - k), unit) or None, mul(left / (4 - k), ru) or None, mul(T / 4, unit)
            lv = [val(Y - 4 + i) for i in range(k, 4)]
            S = (mul(left, lv[0] / sum(lv), unit) or None) if None not in lv and sum(lv) else None
            sh = [div(val(Y - 4 * j + k), total(val(Y - 4 * j + i) for i in range(k, 4))) for j in (1, 2, 3)]; sh = [x for x in sh if x is not None]
            W = (mul(left, st.mean(sh), unit) or None) if len(sh) >= 2 else None
    # the company's own yearly profit forecast (net profit x recent gross to net, or 'as last year')
    B = None
    if tp and done_ok:
        kind, T = tp[-1][1], tp[-1][2]
        if kind == "as_last_year": B = LY or None
        else:
            dnn, gn = [N(Y + i) for i in range(k)], per(4, G, N)
            B = (mul(max(T - sum(dnn), 0) / (4 - k), gn) or None) if None not in dnn and gn and gn > 0 else None
    # the company's plan for this very quarter (all flats, cut to own flats by the share of the last four quarters)
    pl = sorted(x for x in plan.get((c, q), []) if x[0] <= on)
    P = mul(pl[-1][1], own, g4) if pl else None
    avg = {f"average of last {m}": a[m] for m in (3, 4, 6, 8)}
    fb = {"last quarter": G(L), "year ago": ya, **avg, "same quarter, last 2 years": s["same quarter, last 2 years"], "half year ago, half last 4": half(ya, a[4])}
    for f, v in fb.items(): s[f"target (even split), else {f}"] = E or v
    for f, v in avg.items():
        s[f"target (last year's split), else {f}"] = S or v
        s[f"target (usual season), else {f}"] = W or v
        s[f"a quarter of the whole target, else {f}"] = Q or v
        s[f"profit forecast or target, else {f}"] = B or E or v
        s[f"plan for the quarter, else target, else {f}"] = P or E or v
    for m in (2, 3, 4, 5, 6, 8):
        for nm, x in (("target", E), ("profit forecast or target", B or E), ("plan or target", P or E)): s[f"half {nm}, half average of last {m}"] = half(x, a[m]) if x else a[m]
    s["half target, half year ago"] = half(E, ya) if E else half(ya, a[4])
    s["target at last quarter's profit per flat, else average of last 4"] = mul(E, div(per(1), g4)) or a[4]
    s["target x flat prices, else average of last 4"] = mul(E, up(4)) or a[4]
    mg = [x for x in sorted(goal.get(c, [])) if x[0] <= on]; mg = mg[-1][1] if mg else None      # the company's own gross margin goal
    s["target or average revenue x margin goal"] = mul(rE or av(4, R), mg or m4)
    s["half target, half average revenue of last 8, x margin goal"] = mul(half(rE, av(8, R)) if rE else av(8, R), mg or m4)
    if c == "archicom":                                   # flats sold earlier: only Archicom's are in a saved table
        for a0, b0 in ((4, 7), (4, 11)):
            s[f"flats sold {a0} to {b0} quarters before x profit per flat"] = mul(mean(sold.get((c, q - i)) for i in range(a0, b0 + 1)), g4) or a[4]
    v = [x for x in s.values() if x is not None]
    if v: s["average of all forecasts above"], s["middle one of all forecasts above"] = st.mean(v), st.median(v)
    # ---------- shorter and side forms of our own formula (they use the count)
    b = {"side: our revenue forecast x last quarter's margin": mul(n, r4, m1),
         "side: our revenue forecast x margin of last 8": mul(n, r4, per(8, G, R)),
         "flats x last quarter's profit per flat": mul(n, per(1)),
         "flats x 8-quarter profit per flat": mul(n, per(8)),
         "year ago x growth in flats": mul(ya, div(n, F(q - 4)))}
    if c == "archicom": b["same formula with the partner's flats left in"] = mul(tot, per(4, G, A))
    return dict(L=L, ours=ours, simple=s, short=b, target=E, profit=B, prices=mul(ours, up(4)), rev=mul(n, r4), m4=m4)

def cases(c, first=False):
    out = []
    for (cc, q), v in sorted(counts.items()):
        if cc != c or (c, q) not in money: continue
        a, rd = money[(c, q)]["g"], money[(c, q)]["d"]
        no = sorted(x for x in v if x[2] == "notice" and x[0] <= rd - dt.timedelta(CUT))
        if not no: continue
        x = no[0] if first else no[-1]
        f = forecasts(c, q, x[0], x[1], x[3])
        if not f or f["ours"] is None: continue
        out.append(dict(c=c, q=q, a=a, on=x[0], lead=(rd - x[0]).days, n=x[1], **f))
    return out

out23 = lambda q: not 2020 <= q // 4 <= 2023
RANK = {"too few": 0, "skip": 1, "caution": 2, "worth building": 3}
def grade(w, n, w8, mo, mr):
    if n < 12: return "too few"
    if w / n >= .7 and w8 >= 5 and mo < mr: return "worth building"
    if mo <= .9 * mr and w / n >= .5: return "caution"
    return "skip"
def held(w, n, w8, mo, mr):
    """A pass that one more lost quarter would undo is held at caution."""
    g = grade(w, n, w8, mo, mr)
    return "caution" if g == "worth building" and grade(w - 1, n, w8 - 1, mo, mr) != g else g
MEAS = {"average": "share of the average quarter", "itself": "share of the quarter itself"}

def table(cs, title, key="simple", fc=lambda r: r["ours"], show=True, quiet=False):
    """Both measures; the lower of the two grades stands. More than one company: the pool, counted in different calendar quarters."""
    say = (lambda *a: None) if quiet else print
    if not cs: say(title, "- no quarters"); return None
    firms = [c for c in CO if any(r["c"] == c for r in cs)]
    scale = {c: st.mean(r["a"] for r in cs if r["c"] == c) for c in firms}
    ql = sorted({r["q"] for r in cs}); last8 = set(ql[-8:])
    say(f"\n### {title}: {len(cs)} company-quarters in {len(ql)} different quarters, {qs(ql[0])} to {qs(ql[-1])}; days before results: middle {st.median(r['lead'] for r in cs)}, {min(r['lead'] for r in cs)} to {max(r['lead'] for r in cs)}")
    verd = []
    for me in MEAS:
        miss = lambda r, f: abs(f - r["a"]) / (r["a"] if me == "itself" else scale[r["c"]])
        def one(use, get):
            o, s = [miss(r, fc(r)) for r in use], [miss(r, get(r)) for r in use]
            w = [x < y for x, y in zip(o, s)]; by = {}
            for r, x, y in zip(use, o, s): by.setdefault(r["q"], []).append((x, y))
            qw = {q: sum(x for x, _ in v) < sum(y for _, y in v) for q, v in by.items()}
            return dict(o=st.mean(o), s=st.mean(s), n=len(use), w=sum(w), w8=sum(x for x, r in zip(w, use) if r["q"] in last8), n8=sum(r["q"] in last8 for r in use),
                        qn=len(qw), qw=sum(qw.values()), q8=sum(v for q, v in qw.items() if q in last8), mo=st.median(o), ms=st.median(s), lost=[(r["c"][:2] + " " if len(firms) > 1 else "") + qs(r["q"]) for r, x in zip(use, w) if not x])
        res, best = [], {}
        for nm in dict.fromkeys(k for r in cs for k in r[key]):
            use = [r for r in cs if r[key].get(nm) is not None and fc(r) is not None]
            for c in firms:
                x, m = [r for r in use if r["c"] == c], sum(r["c"] == c for r in cs)
                if x and len(x) >= .9 * m: best[c] = min(best.get(c, (9e9, "")), (st.mean(miss(r, r[key][nm]) for r in x), nm))
            if len(use) >= .9 * len(cs) and {r["c"] for r in use} == set(firms): res.append((nm, one(use, lambda r: r[key][nm])))
        if len(firms) > 1 and len(best) == len(firms):
            use = [r for r in cs if r[key].get(best[r["c"]][1]) is not None and fc(r) is not None]
            res.append(("each firm's own hardest", one(use, lambda r: r[key][best[r["c"]][1]])))
        if not res: continue
        res.sort(key=lambda x: (x[1]["s"], x[0])); nm, h = res[0]
        if len(firms) > 1:
            g = held(h["qw"], h["qn"], h["q8"], h["o"], h["s"])
            g2 = grade(h["w"], h["n"], 5 if h["w8"] / h["n8"] >= .625 else 0, h["o"], h["s"]); g = min(g, g2, key=RANK.get)
        else: g = held(h["w"], h["n"], h["w8"], h["o"], h["s"])
        verd.append(g)
        say(f"  {MEAS[me]}: hardest = {nm}; our miss {h['o']:.1%}, its miss {h['s']:.1%}; won {h['w']} of {h['n']}; last 8: {h['w8']} of {h['n8']}"
            + (f"; DIFFERENT QUARTERS won {h['qw']} of {h['qn']}, last 8: {h['q8']}" if len(firms) > 1 else "") + f"; middle misses {h['mo']:.1%} / {h['ms']:.1%} -> {g}" + (f"; lost: {', '.join(h['lost'])}" if show else ""))
        if show:
            for nm, h in res: say(f"      {nm:72s} n={h['n']:3d} won {h['w']:3d} last8 {h['w8']}/{h['n8']}" + (f" quarters {h['qw']}/{h['qn']}" if len(firms) > 1 else "") + f" ours {h['o']:7.1%} rival {h['s']:7.1%}")
    if not verd: say("  nothing to compare"); return None
    v = min(verd, key=RANK.get); say("  GRADE (lower of the two):", v)
    return v

if __name__ == "__main__":
    ALL = {c: cases(c) for c in CO}; cnt = {c: [r for r in ALL[c] if out23(r["q"])] for c in CO}; pool = [r for c in CO for r in cnt[c]]
    for c in CO: print(f"{c}: early notice and forecast possible in {len(ALL[c])} quarters, counted (outside 2020 to 2023) {len(cnt[c])}; with a flats or revenue target {sum(r['target'] is not None for r in cnt[c])}, with a profit forecast {sum(r['profit'] is not None for r in cnt[c])}")
    print("\n================ GRADE A, THE VERDICT: against forecasts that do not use the count")
    V = {c: table(cnt[c], c) for c in CO}; V["pool"] = table(pool, "pool of three")
    print("\n================ GRADE B: against shorter and side forms of our own formula")
    for c in CO: table(cnt[c], c, "short")
    table(pool, "pool of three", "short")
    print("\n================ SIDE VIEWS (they never change the verdict)")
    for c in CO + ["pool"]:
        cc, x = (CO if c == "pool" else [c]), (pool if c == "pool" else cnt[c]); side = lambda y, t, **k: table(y, f"{c}, {t}", show=False, **k)
        side([r for r in x if r["q"] not in SEEN[r["c"]]], "without quarters of which revenue or profit had been seen")
        side([r for r in x if r["q"] < 2020 * 4], "before 2020"); side([r for r in x if r["q"] >= 2024 * 4], "2024 on")
        side([r for cx in cc for r in cases(cx, first=True) if out23(r["q"])], "first count printed instead of newest")
        side([r for cx in cc for r in ALL[cx]], "all quarters, 2020 to 2023 too")
        side(x, "with flat prices in our formula", fc=lambda r: r["prices"])
        side([r for r in x if r["target"] or r["profit"]], "only quarters with a company target or forecast")
        if c in ("archicom", "pool"): side([r for r in x if not (r["c"] == "archicom" and qi("2025Q2") <= r["q"] <= qi("2026Q2"))], "without Archicom's land sale of April 2025 and the four quarters after it")
    print("\n================ LEAVE ONE QUARTER OUT: when the grade changes")
    for c in CO + ["pool"]:
        x = pool if c == "pool" else cnt[c]
        print(c, V[c], "| changes without:", [f"{qs(q)} -> {g}" for q in sorted({r["q"] for r in x}) for g in [table([r for r in x if r["q"] != q], "", quiet=True)] if g != V[c]] or "none")
    with open(DATA / "forecasts.csv", "w", newline="", encoding="utf8") as f:                # local only
        w = csv.writer(f); names = list(dict.fromkeys(k for c in CO for r in ALL[c] for k in r["simple"]))
        w.writerow(["company", "quarter", "counted", "notice", "lead", "flats", "actual", "ours", *names])
        for c in CO:
            for r in ALL[c]: w.writerow([c, qs(r["q"]), out23(r["q"]), r["on"], r["lead"], r["n"], r["a"], round(r["ours"], 3), *[r["simple"].get(k) is not None and round(r["simple"][k], 3) for k in names]])
    print("\nVERDICTS:", V)
