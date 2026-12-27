"""Scorer for c_polish_flats. Rules: frozen_choices.json. Reads data/counts.csv, data/revenue.csv, data/targets.csv and
the Polish new-flat price index saved by the Dom Development study. Run: python -I -X utf8 score.py > out_first.txt"""
import csv, datetime as dt, pathlib, statistics as st, sys
H = pathlib.Path(__file__).resolve().parent
HPI = H.parent / "c_dom_tvs_hypoport" / "data" / "hpi_pl_new.csv"
CO = ["lokum", "atal", "develia"]
CUT = 5                                    # days before the results: newest count in print by then is used
D = dt.date.fromisoformat
qi = lambda s: int(s[:4]) * 4 + int(s[-1]) - 1            # "2018Q3" -> number
qs = lambda i: f"{i // 4}Q{i % 4 + 1}"
rows = lambda f: list(csv.DictReader(open(H / "data" / f, encoding="utf8")))
# quarters whose revenue somebody had seen before the freeze (scouts' notes, press lists)
SEEN = {"lokum": "2019Q1 2024Q1 2025Q1 2025Q2 2025Q3 2026Q1 2026Q2 2026Q3", "develia": "2026Q3",
        "atal": "2024Q1 2024Q2 2024Q3 2024Q4 2025Q1 2025Q2 2026Q1 2026Q2"}
SEEN = {c: {qi(x) for x in s.split()} for c, s in SEEN.items()}

counts, rev, targ = {}, {}, {}
for r in rows("counts.csv"):                              # company,quarter,flats,printed,kind(notice|results|later),source
    counts.setdefault((r["company"], qi(r["quarter"])), []).append((D(r["printed"]), float(r["flats"]), r["kind"]))
for r in rows("revenue.csv"):                             # company,quarter,revenue,results_date,source
    rev[(r["company"], qi(r["quarter"]))] = (float(r["revenue"]), D(r["results_date"]))
for r in rows("targets.csv"):                             # company,year,kind(flats|revenue),low,high,printed,source
    targ.setdefault((r["company"], int(r["year"])), []).append((D(r["printed"]), r["kind"], (float(r["low"]) + float(r["high"])) / 2))
def extra(name):                                          # company,quarter,value,printed,source; the file may be missing
    d, p = {}, H / "data" / name
    if p.exists():
        for r in csv.DictReader(open(p, encoding="utf8")):
            d.setdefault((r["company"], qi(r["quarter"])), []).append((D(r["printed"]), float(r["value"])))
    return lambda c, q, on: (lambda v: max(v)[1] if v else 0.0)([x for x in d.get((c, q), []) if x[0] <= on])
jv = extra("jv.csv")                                      # flats in joint ventures the notice itself counts separately
land = extra("land.csv")                                  # price of land whose final sale deed the company itself announced
price = {}
for r in csv.DictReader(open(HPI, encoding="utf8")):
    if r["OBS_VALUE"]: price[qi(r["TIME_PERIOD"].replace("-", ""))] = float(r["OBS_VALUE"])

def flats(c, q, on):
    v = [x for x in counts.get((c, q), []) if x[0] <= on]
    return max(v)[1] if v else None
def known(c, q, on):
    r = rev.get((c, q))
    return r[0] if r and r[1] < on else None
div = lambda a, b: a / b if a is not None and b else None

def forecasts(c, q, on, n, strip=False):
    """Everything an outsider could work out on the day `on`, with n flats handed over in quarter q."""
    L = max((k for (cc, k) in rev if cc == c and k < q and rev[(c, k)][1] < on), default=None)
    if L is None: return None
    R = lambda k: (lambda x: x - land(c, k, on) if x is not None and strip else x)(known(c, k, on))
    F = lambda k: flats(c, k, on)
    def per(m, end=L):
        a, b = [R(end - i) for i in range(m)], [F(end - i) for i in range(m)]
        return sum(a) / sum(b) if None not in a and None not in b and sum(b) else None
    av = lambda ks: (lambda v: sum(v) / len(v) if None not in v else None)([R(k) for k in ks])
    p4, ya = per(4), R(q - 4)
    out = {"ours": n * p4 if p4 else None}
    s = {"last quarter": R(L), "year ago": ya}
    g = div(R(L), R(L - 4))
    s["year ago x latest growth"] = ya * g if ya is not None and g is not None else None
    for m in (3, 4, 6): s[f"average of last {m}"] = av(range(L - m + 1, L + 1))
    s["half last, half year ago"] = av([L, q - 4])
    s["same quarter, last 2 years"] = av([q - 4, q - 8])
    a4, b4 = av(range(L - 3, L + 1)), av(range(L - 7, L - 3))
    s["year ago x yearly growth"] = ya * a4 / b4 if None not in (ya, a4, b4) else None
    s["half year ago, half last 4"] = (ya + a4) / 2 if None not in (ya, a4) else None
    s["year ago x flat prices"] = ya * price[q - 6] / price[q - 10] if ya is not None and q - 10 in price else None
    s["last 4 x flat prices"] = (a4 * price[q - 6] / (sum(price[q - 6 - i] for i in range(1, 5)) / 4)) if a4 is not None and q - 10 in price else None
    # the company's own yearly target, newest in print
    y, k = q // 4, q % 4
    t = sorted(x for x in targ.get((c, y), []) if x[0] <= on)
    G = {}
    if t:
        t = [x for x in t if x[1] == "revenue"][-1:] or t[-1:]
        kind, T = t[0][1], t[0][2]
        val = (lambda j: R(j)) if kind == "revenue" else (lambda j: F(j))
        done = [val(y * 4 + i) for i in range(k)]
        if None not in done:
            rem = max(T - sum(done), 0)
            ly = [val((y - 1) * 4 + i) for i in range(k, 4)]
            for nm, sh in (("even split", 1 / (4 - k)), ("last year's split", ly[0] / sum(ly) if None not in ly and sum(ly) else None)):
                if sh is not None: G[nm] = rem * sh * (1 if kind == "revenue" else (p4 or 0)) or None
    for nm in ("even split", "last year's split"):
        for fb in ("year ago", "average of last 4", "same quarter, last 2 years"):
            s[f"target ({nm}), else {fb}"] = G.get(nm) or s[fb]
    out["simple"], out["target"] = s, G
    lq = div(R(L), F(L))
    p8 = per(8)
    b = {"flats x last quarter's revenue per flat": n * lq if lq else None,
         "year ago x growth in flats": ya * n / F(q - 4) if ya is not None and F(q - 4) else None,
         "flats x 8-quarter revenue per flat": n * p8 if p8 else None}
    out["short"] = b
    out["side"] = {"ours x flat prices": out["ours"] * price[q - 6] / (sum(price[q - 6 - i] for i in range(1, 5)) / 4) if p4 and q - 10 in price else None}
    fj, rj = [(lambda x: None if x is None else x - jv(c, L - i, on))(F(L - i)) for i in range(4)], [R(L - i) for i in range(4)]
    out["side"]["ours without joint-venture flats"] = (n - jv(c, q, on)) * sum(rj) / sum(fj) if None not in fj + rj and sum(fj) else None
    out["L"] = L
    if strip:                                             # land sale of this quarter, if already announced, goes to ours and to every rival
        a = land(c, q, on)
        for d in (out["simple"], out["short"], out["target"]):
            for k2 in d: d[k2] = d[k2] + a if d[k2] is not None else None
        out["ours"] = out["ours"] + a if out["ours"] is not None else None
    return out

def cases(c, first=False, strip=False):
    """One row per quarter with an early notice. first=True uses the first count printed instead of the newest."""
    out = []
    for (cc, q), v in sorted(counts.items()):
        if cc != c or (c, q) not in rev: continue
        a, rd = rev[(c, q)]
        no = sorted(x for x in v if x[2] == "notice" and x[0] <= rd - dt.timedelta(CUT))
        if not no: continue
        on, n, _ = no[0] if first else no[-1]
        f = forecasts(c, q, on, n, strip)
        if not f or f["ours"] is None: continue
        out.append(dict(c=c, q=q, a=a, on=on, lead=(rd - on).days, n=n, **f))
    return out

out23 = lambda q: not 2020 <= q // 4 <= 2023
def grade(w, n, w8, mo, mr):
    if n < 12: return "too few"
    if w / n >= .7 and w8 >= 5 and mo < mr: return "worth building"
    if mo <= .9 * mr and w / n >= .5: return "caution"
    return "skip"
RANK = {"too few": 0, "skip": 1, "caution": 2, "worth building": 3}

def miss(r, f, measure, scale): return abs(f - r["a"]) / (r["a"] if measure == "percent" else scale[r["c"]])

def table(cs, title, key="simple", fc=lambda r: r["ours"], show=True):
    """Both ways of measuring the miss; the verdict is the lower of the two."""
    if not cs: print(title, "- no quarters"); return None
    scale = {c: st.mean(r["a"] for r in cs if r["c"] == c) for c in {r["c"] for r in cs}}
    qlist = sorted({r["q"] for r in cs}); last8 = set(qlist[-8:])
    print(f"\n### {title}: {len(cs)} company-quarters, {len(qlist)} quarters {qs(qlist[0])} to {qs(qlist[-1])}, median lead {st.median(r['lead'] for r in cs)} days (min {min(r['lead'] for r in cs)})")
    verd = []
    for me in ("percent", "scaled"):
        res = []
        for nm in dict.fromkeys(k for r in cs for k in r[key]):
            use = [r for r in cs if r[key].get(nm) is not None and fc(r) is not None]
            if len(use) < .9 * len(cs): continue
            o = [miss(r, fc(r), me, scale) for r in use]; s = [miss(r, r[key][nm], me, scale) for r in use]
            win = [x < y for x, y in zip(o, s)]
            byq = {}
            for r, x, y in zip(use, o, s): byq.setdefault(r["q"], []).append((x, y))
            qw = {q: sum(x for x, _ in v) < sum(y for _, y in v) for q, v in byq.items()}
            res.append((st.mean(s), nm, len(use), sum(win), sum(w for w, r in zip(win, use) if r["q"] in last8),
                        sum(r["q"] in last8 for r in use), st.mean(o), sum(qw.values()), len(qw), sum(v for q, v in qw.items() if q in last8), st.median(o), st.median(s)))
        if not res: continue
        res.sort()
        h = res[0]
        multi = len(scale) > 1
        if multi: g = min(grade(h[7], h[8], h[9], h[6], h[0]), grade(h[3], h[8] if h[8] < 12 else h[2], 5 if h[5] and h[4] / h[5] >= .625 else 0, h[6], h[0]), key=RANK.get)
        else: g = grade(h[3], h[2], h[4], h[6], h[0])
        verd.append(g)
        print(f"  miss as {'% of the quarter itself' if me == 'percent' else '% of the average quarter'}: hardest = {h[1]}; ours {h[6]:.1%} / {h[0]:.1%}; won {h[3]} of {h[2]}; last 8: {h[4]} of {h[5]}"
              + (f"; by calendar quarter {h[7]} of {h[8]}, last 8: {h[9]}" if multi else "") + f"; medians {h[10]:.1%} / {h[11]:.1%}  -> {g}")
        if show:
            for r in res: print(f"      {r[1]:45s} n={r[2]:3d} won {r[3]:3d} last8 {r[4]}/{r[5]} ours {r[6]:7.1%} rival {r[0]:7.1%}")
    if not verd: print("  nothing to compare"); return None
    v = min(verd, key=RANK.get)
    print("  GRADE (lower of the two):", v)
    return v

if __name__ == "__main__":
    ALL = {c: cases(c) for c in CO}
    cnt = {c: [r for r in ALL[c] if out23(r["q"])] for c in CO}
    for c in CO:
        print(f"{c}: early notice and forecast possible in {len(ALL[c])} quarters, counted (outside 2020 to 2023) {len(cnt[c])}")
    print("\n================ GRADE A: against forecasts that do not use the count")
    V = {c: table(cnt[c], c) for c in CO}
    pool = [r for c in CO for r in cnt[c]]
    V["pooled"] = table(pool, "pooled")
    print("\n================ GRADE B: against shorter forms of our own formula")
    for c in CO: table(cnt[c], c, "short")
    table(pool, "pooled", "short")
    print("\n================ SIDE VIEWS (they never change the verdict)")
    for c in CO + ["pooled"]:
        x = pool if c == "pooled" else cnt[c]
        table([r for r in x if r["q"] not in SEEN[r["c"]]], c + ", without quarters seen beforehand", show=False)
        table([r for r in x if r["q"] < 2020 * 4], c + ", before 2020", show=False)
        table([r for r in x if r["q"] >= 2024 * 4], c + ", 2024 on", show=False)
        table(x, c + ", with flat prices in our formula", fc=lambda r: r["side"]["ours x flat prices"], show=False)
        y = [r for cc in (CO if c == "pooled" else [c]) for r in cases(cc, first=True) if out23(r["q"])]
        table(y, c + ", first count printed instead of newest", show=False)
        table(x, c + ", without the joint-venture flats the notices split out", fc=lambda r: r["side"]["ours without joint-venture flats"], show=False)
        y = [r for cc in (CO if c == "pooled" else [c]) for r in cases(cc, strip=True) if out23(r["q"])]
        table(y, c + ", land sales the company had announced taken out of the past and added to ours and every rival", show=False)
        table([r for cc in (CO if c == "pooled" else [c]) for r in ALL[cc]], c + ", all quarters with 2020 to 2023", show=False)
        t = [r for r in x if r["target"]]
        if t: table([dict(r, simple={"target, " + k: v for k, v in r["target"].items()}) for r in t], c + ", only quarters with a company target", show=False)
    print("\n================ LEAVE ONE QUARTER OUT (pooled: one calendar quarter): how often the grade changes")
    import io, contextlib
    for c in CO + ["pooled"]:
        x = pool if c == "pooled" else cnt[c]
        ch = []
        for q in sorted({r["q"] for r in x}):
            with contextlib.redirect_stdout(io.StringIO()): g = table([r for r in x if r["q"] != q], "", show=False)
            if g != V[c]: ch.append(f"{qs(q)} -> {g}")
        print(c, V[c], "| changes when leaving out:", ch or "none")
    with open(H / "data" / "forecasts.csv", "w", newline="", encoding="utf8") as f:   # local only: holds press-copy counts
        w = csv.writer(f); names = list(pool[0]["simple"]) if pool else []
        w.writerow(["company", "quarter", "counted", "notice", "lead", "flats", "actual", "ours", *names])
        for c in CO:
            for r in ALL[c]: w.writerow([c, qs(r["q"]), out23(r["q"]), r["on"], r["lead"], r["n"], r["a"], round(r["ours"], 2), *[r["simple"][k] and round(r["simple"][k], 2) for k in names]])
    print("\n================ NEXT LIVE FORECAST, 2026Q4: millions of zloty per flat, times the flats the January notice gives")
    for c in CO:
        f = forecasts(c, qi("2026Q4"), D("2027-01-15"), 1.0)
        if f and f["ours"]: print(c, f"{f['ours']:.4f} per flat; last results used {qs(f['L'])}; rivals:", {k: round(v, 1) for k, v in f["simple"].items() if v is not None and not k.startswith("target")})
    print("\nVERDICTS:", V)
