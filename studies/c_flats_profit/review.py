"""Independent review of c_flats_profit, 28 December 2026. Own code, written from frozen_choices.json; nothing is imported from score.py.
Prints scores and counts of agreement only, no figure of the firms.
Run in the project folder: .venv/Scripts/python -I -X utf8 studies/c_flats_profit/review.py > studies/c_flats_profit/out_review.txt"""
import csv, datetime as dt, glob, html, itertools, math, pathlib, re, statistics as st
H = pathlib.Path(__file__).resolve().parent; S = H.parent; day = dt.date.fromisoformat
num = lambda s: int(s[:4]) * 4 + int(s[5]) - 1
name = lambda i: f"{i // 4}Q{i % 4 + 1}"
load = lambda p: list(csv.DictReader(open(p, encoding="utf8")))
CO = ("lokum", "atal", "archicom")
clean = lambda t: re.sub(r"\s+", " ", html.unescape(re.sub("<[^>]+>", " ", re.sub(r"(?s)<(script|style).*?</\1>", "", t))))

# ---------- inputs
M = {(r["company"], num(r["quarter"])): (float(r["gross"]), float(r["revenue"]), float(r["net"]), day(r["results_date"])) for r in load(H / "data/money.csv")}
C, T = {}, {}
for r in load(H / "data/counts.csv"): C.setdefault((r["company"], num(r["quarter"])), []).append((day(r["printed"]), float(r["flats"]), r["kind"], float(r["all_flats"])))
for r in load(H / "data/targets.csv"): T.setdefault((r["company"], int(r["year"])), []).append((day(r["printed"]), r["kind"], (float(r["low"]) + float(r["high"])) / 2))
PL, GO, SOLD = {}, {}, {}
for r in load(H / "data/plans.csv"): PL.setdefault((r["company"], num(r["quarter"])), []).append((day(r["printed"]), (float(r["low"]) + float(r["high"])) / 2))
for r in load(H / "data/goals.csv"): GO.setdefault(r["company"], []).append((day(r["printed"]), (float(r["low"]) + float(r["high"])) / 200))
for r in load(H / "data/sold.csv"): SOLD[r["company"], num(r["quarter"])] = float(r["flats"])
HPI = {num(r["TIME_PERIOD"].replace("-", "")): float(r["OBS_VALUE"]) for r in load(S / "c_dom_tvs_hypoport/data/hpi_pl_new.csv") if r["OBS_VALUE"]}
LATE = {("lokum", 2026, day("2026-03-25")), ("atal", 2026, day("2026-03-27"))}                    # the two targets the revenue study lacked
# Lokum's flats sold per quarter, from its own notices and from press list headlines (local pages)
W = {"I": 0, "II": 1, "III": 2, "IV": 3}; LS = {}
for p in glob.glob(str(S / "c_polish_flats/data/notices_lk/*.html")):
    t = clean(open(p, encoding="utf8", errors="replace").read())
    for a in re.finditer(r"w (I{1,3}|IV|pierwszym|drugim|trzecim|czwartym) kwartale (20\d\d) ?r?o?k?u?\.?.{0,140}?odnotowa\w+: 1\. sprzedaż:? (?:w ilości )?(\d+) lokal", t):
        k = W.get(a[1], {"pierwszym": 0, "drugim": 1, "trzecim": 2, "czwartym": 3}.get(a[1])); LS.setdefault(int(a[2]) * 4 + k, set()).add(float(a[3]))
for p in glob.glob(str(S / "c_polish_flats/data/lists/LKD_*.html")):
    for a in re.finditer(r"Lokum Deweloper sprzedał (\d+) lokal\w+(?:, przekazał \d+)? w (I{1,3}|IV) kw\w*\.? (20\d\d)", clean(open(p, encoding="utf8", errors="replace").read())): LS.setdefault(int(a[3]) * 4 + W[a[2]], set()).add(float(a[1]))
for q, v in LS.items(): SOLD["lokum", q] = max(v)

mean = lambda v: None if (v := list(v)) and None in v or not v else sum(v) / len(v)
def times(*a): return None if None in a else math.prod(a)
over = lambda a, b: None if a is None or not b else a / b
mid = lambda *a: None if None in a else sum(a) / len(a)

def work(c, q, late=True):
    if (c, q) not in M: return None
    act, _, _, res = M[c, q]
    early = sorted(x for x in C.get((c, q), []) if x[2] == "notice" and (res - x[0]).days >= 5)
    if not early: return None
    on, n, _, _ = early[-1]
    G, R, N = ({k: v[i] for (cc, k), v in M.items() if cc == c and v[3] < on} for i in range(3))
    F, A = {}, {}
    for (cc, k), v in C.items():
        x = sorted(z for z in v if z[0] <= on)
        if cc == c and x: F[k], A[k] = x[-1][1], x[-1][3]
    L = max(k for k in G if k < q)
    back = lambda m, e=L: range(e - m + 1, e + 1)
    add = lambda D, ks: None if any(k not in D for k in ks) else sum(D[k] for k in ks)
    avg = lambda D, m, e=L: over(add(D, back(m, e)), m)
    rate = lambda X, Y, m: over(add(X, back(m)), add(Y, back(m)))
    g4 = rate(G, F, 4)
    if g4 is None: return None
    ours = n * g4; g = G.get
    a = {m: avg(G, m) for m in (2, 3, 4, 5, 6, 8, 10, 12, 16)}; ya, lq = g(q - 4), G[L]
    med = lambda m: None if add(G, back(m)) is None else st.median(G[k] for k in back(m))
    s = {"last quarter": lq, "year ago": ya, "year ago x latest growth": times(ya, over(lq, g(L - 4)))}
    for m in (2, 3, 4, 5, 6, 8, 12): s[f"average of last {m}"] = a[m]
    for m in (4, 6, 8): s[f"middle one of last {m}"] = med(m)
    s["same quarter, last 2 years"] = mid(ya, g(q - 8)); s["same quarter, last 3 years"] = mid(ya, g(q - 8), g(q - 12))
    s["year ago x yearly growth"] = times(ya, over(a[4], avg(G, 4, L - 4))); s["half last, half year ago"] = mid(lq, ya)
    for m in (3, 4, 6, 8): s[f"half year ago, half last {m}"] = mid(ya, a[m])
    for m in (4, 8): s[f"half last quarter, half last {m}"] = mid(lq, a[m])
    s["weighted average, half as much weight each quarter back"] = a[4] if add(G, back(6)) is None else sum(G[L - i] * 2 ** (5 - i) for i in range(6)) / 63
    y, k = divmod(q, 4); y0 = 4 * y
    sea = [z for j in (4, 8, 12) if (z := over(g(q - j), over(add(G, range(y0 - j, y0 - j + 4)), 4))) is not None]
    s["average of last 4 x usual season"] = times(a[4], mean(sea)) if len(sea) > 1 else a[4]
    done = all(y0 + i in G for i in range(k)); last = add(G, range(y0 - 4, y0))
    rest = max(last - sum(G[y0 + i] for i in range(k)), 0) / (4 - k) if done and last is not None else None
    s["last year's profit less what is done, split evenly"] = a[4] if rest is None else rest
    p6 = HPI.get(q - 6); lift = lambda m: over(p6, mean(HPI.get(q - 6 - i) for i in range(1, m + 1)))
    s["year ago x flat prices"] = times(ya, over(p6, HPI.get(q - 10)))
    for m in (3, 4, 6, 8): s[f"average of last {m} x flat prices"] = times(a[m], lift(m))
    r = {m: avg(R, m) for m in (2, 3, 4, 5, 6, 8)}; mg = {m: rate(G, R, m) for m in (1, 4, 8)}; r4 = rate(R, F, 4)
    s["average of last 4, flat prices on the revenue only"] = None if None in (a[4], r[4], lift(4)) else a[4] + r[4] * lift(4) - r[4]
    for m in (3, 4, 6, 8): s[f"average revenue of last {m} x last quarter's margin"] = times(r[m], mg[1])
    for m in (3, 6, 8): s[f"average revenue of last {m} x margin of last 4"] = times(r[m], mg[4])
    s["year-ago revenue x margin of last 4"] = times(R.get(q - 4), mg[4]); s["year-ago revenue x last quarter's margin"] = times(R.get(q - 4), mg[1])
    # yearly targets
    now = sorted((z for z in T.get((c, y), []) if z[0] <= on and (late or (c, y, z[0]) not in LATE)), key=lambda z: z[0])
    fl, pr = [z for z in now if z[1] in ("flats", "flats_all", "revenue")], [z for z in now if z[1] in ("net", "as_last_year")]
    own = over(add(F, back(4)), add(A, back(4))); E = LS_ = U = Q = EF = ER = None
    if fl and done:
        z = ([x for x in fl if x[1] == "revenue"] or fl)[-1]; X, unit = (R, mg[4]) if z[1] == "revenue" else (F, g4)
        goal = times(z[2], own) if z[1] == "flats_all" else z[2]
        if goal is not None and all(y0 + i in X for i in range(k)):
            rem = max(goal - sum(X[y0 + i] for i in range(k)), 0); E = rem / (4 - k) * unit or None; Q = goal / 4 * unit
            ER = rem / (4 - k) * (1 if z[1] == "revenue" else r4) or None
            part = lambda j: over(X.get(q - j), add(X, range(q - j, y0 - j + 4)))
            LS_ = times(rem, part(4), unit) or None
            sh = [part(j) for j in (4, 8, 12) if part(j) is not None]; U = (rem * mean(sh) * unit or None) if len(sh) > 1 else None
    B = None
    if pr and done:
        if pr[-1][1] == "as_last_year": B = rest or None
        else:
            gn = rate(G, N, 4); d = add(N, range(y0, q))
            B = (max(pr[-1][2] - d, 0) / (4 - k) * gn or None) if d is not None and gn and gn > 0 else None
    pl = sorted(z for z in PL.get((c, q), []) if z[0] <= on); P = times(pl[-1][1], own, g4) if pl else None
    for f, v in (("last quarter", lq), ("year ago", ya), *((f"average of last {m}", a[m]) for m in (3, 4, 6, 8)), ("same quarter, last 2 years", mid(ya, g(q - 8))), ("half year ago, half last 4", mid(ya, a[4]))): s[f"target (even split), else {f}"] = E or v
    for m in (3, 4, 6, 8):
        f = f"average of last {m}"
        s[f"target (last year's split), else {f}"] = LS_ or a[m]; s[f"target (usual season), else {f}"] = U or a[m]; s[f"a quarter of the whole target, else {f}"] = Q or a[m]
        s[f"profit forecast or target, else {f}"] = B or E or a[m]; s[f"plan for the quarter, else target, else {f}"] = P or E or a[m]
    for m in (2, 3, 4, 5, 6, 8):
        for t, v in (("target", E), ("profit forecast or target", B or E), ("plan or target", P or E)): s[f"half {t}, half average of last {m}"] = mid(v, a[m]) if v else a[m]
    s["half target, half year ago"] = mid(E, ya) if E else mid(ya, a[4])
    s["target at last quarter's profit per flat, else average of last 4"] = times(E, over(over(lq, F.get(L)), g4)) or a[4]
    s["target x flat prices, else average of last 4"] = times(E, lift(4)) or a[4]
    go = [z for z in sorted(GO.get(c, [])) if z[0] <= on]; go = go[-1][1] if go else mg[4]
    s["target or average revenue x margin goal"] = times(ER or r[4], go)
    s["half target, half average revenue of last 8, x margin goal"] = times(mid(ER, r[8]) if ER else r[8], go)
    sold = {m: times(mean(SOLD.get((c, q - i)) for i in range(4, m + 1)), g4) for m in (7, 11)}
    if c == "archicom":
        for m in (7, 11): s[f"flats sold 4 to {m} quarters before x profit per flat"] = sold[m] or a[4]
    v = [x for x in s.values() if x is not None]; s["average of all forecasts above"], s["middle one of all forecasts above"] = mean(v), st.median(v)
    # ---------- added in review, list committed before scoring
    x = {}
    al = {f"average of last {m}": a[m] for m in (2, 3, 4, 5, 6, 8)} | {"last quarter": lq, "year ago": ya, "middle one of last 4": med(4), "middle one of last 8": med(8)}
    for t, v in (("target (last year's split)", LS_), ("target (usual season)", U), ("a quarter of the target", Q), ("target (even split)", E), ("profit forecast or target", B or E)):
        for f, w in al.items(): x[f"half {t}, half {f}"] = mid(v, w) if v else w if "average" in f or "middle" in f else a[4]
    el = {f"middle one of last {m}": med(m) for m in (4, 6, 8)} | {"half last, half year ago": mid(lq, ya), "last year's profit less what is done": rest if rest is not None else a[4]}
    for f, w in el.items(): x[f"target (even split), else {f}"] = E or w; x[f"profit forecast or target, else {f}"] = B or E or w; x[f"target (last year's split), else {f}"] = LS_ or w
    x["profit forecast or target, else last quarter"] = B or E or lq
    for m in r:
        for j in mg: x[f"average revenue of last {m} x margin of last {j}"] = times(r[m], mg[j])
    for j in (1, 8):
        for m in (3, 4, 8): x[f"target in money x margin of last {j}, else average of last {m}"] = times(ER, mg[j]) or a[m]
    x["mean of target, last quarter, year ago"] = mid(*[z for z in (E, lq, ya) if z is not None]); x["mean of average of 3, year ago, last quarter"] = mid(a[3], ya, lq); x["mean of target, average of 3, average of 8"] = mid(E, a[3], a[8]) if E else mid(a[3], a[8])
    for m in (3, 4, 6, 8): x[f"half last year's profit less what is done, half average of last {m}"] = mid(rest, a[m]) if rest is not None else a[m]
    for m in (3, 4, 6, 8): x[f"geometric average of last {m}"] = None if add(G, back(m)) is None else st.geometric_mean(G[i] for i in back(m))
    for m in (2, 3, 4): x[f"lowest of last {m}"] = None if add(G, back(m)) is None else min(G[i] for i in back(m))
    x["half the average of last 4"] = a[4] and a[4] / 2
    for m in (10, 16): x[f"average of last {m}"] = a[m]
    for m in (3, 5, 12): x[f"middle one of last {m}"] = med(m)
    if c != "atal":
        for m in (7, 11):
            z = sold[m] or a[4]; x[f"flats sold 4 to {m} quarters before x profit per flat (own)"] = z; x[f"half flats sold 4 to {m} quarters before, half average of last 3"] = mid(z, a[3]); x[f"half flats sold 4 to {m} quarters before, half target"] = mid(z, E) if E else z
    return dict(c=c, q=q, a=act, o=ours, on=on, lead=(res - on).days, s=s, x={k: v for k, v in x.items() if k not in s}, sold=sold[11] is not None, ar=M[c, q][1], rev=n * r4)

# ---------- grading, from the words of the frozen file
ORDER = ["too few", "skip", "caution", "worth building"]
def bar(w, n, w8, o, r):
    if n < 12: return "too few"
    if w >= .7 * n and w8 >= 5 and o < r: return "worth building"
    return "caution" if o <= .9 * r and 2 * w >= n else "skip"
def word(w, n, w8, o, r):
    z = bar(w, n, w8, o, r); return "caution" if z == "worth building" and bar(w - 1, n, w8 - 1, o, r) != z else z
low = lambda *g: min(g, key=ORDER.index)
def judge(rs, pick, rel):
    """our miss, rival's miss, wins by firm-quarter, wins in different quarters, grade"""
    sc = {c: st.mean(r["a"] for r in rs if r["c"] == c) for c in {r["c"] for r in rs}}
    rows = [(r, abs(r["o"] - r["a"]) / (r["a"] if rel else sc[r["c"]]), abs(f - r["a"]) / (r["a"] if rel else sc[r["c"]])) for r in rs if (f := pick(r)) is not None]
    if not rows: return None
    qs = sorted({r["q"] for r in rs}); l8 = qs[-8:]; o, v = st.mean(z[1] for z in rows), st.mean(z[2] for z in rows)
    w = sum(z[1] < z[2] for z in rows); w8 = sum(z[1] < z[2] for z in rows if z[0]["q"] in l8); n8 = sum(z[0]["q"] in l8 for z in rows)
    D = {}
    for r, m, k in rows: D[r["q"]] = D.get(r["q"], 0) + k - m
    qw, q8 = sum(d > 0 for d in D.values()), sum(d > 0 for q, d in D.items() if q in l8)
    g = word(w, len(rows), w8, o, v) if len(sc) == 1 else low(word(qw, len(D), q8, o, v), bar(w, len(rows), 5 if w8 >= .625 * n8 else 0, o, v))
    return dict(o=o, v=v, w=w, n=len(rows), w8=w8, n8=n8, qw=qw, qn=len(D), q8=q8, g=g)
def ranking(rs, lists, rel):
    nm = dict.fromkeys(k for r in rs for l in lists for k in r[l]); f = lambda n: lambda r: next((r[l][n] for l in lists if r[l].get(n) is not None), None)
    out = [(n, j) for n in nm if (j := judge(rs, f(n), rel)) and j["n"] >= .9 * len(rs)]
    return sorted(out, key=lambda z: z[1]["v"])
def verdict(rs, lists, show=None):
    g = []; firms = [c for c in CO if any(r["c"] == c for r in rs)]
    for rel in (False, True):
        if len(firms) == 1: n, j = (R := ranking(rs, lists, rel))[0]
        else:
            top = {c: ranking([r for r in rs if r["c"] == c], lists, rel)[0][0] for c in firms}
            n, j = "each firm's own hardest", judge(rs, lambda r: next((r[l][top[r["c"]]] for l in lists if r[l].get(top[r["c"]]) is not None), None), rel)
            R = [z for z in ranking(rs, lists, rel) if z[1]["v"] < j["v"]] or [(n, j)]
            if R[0][0] != n: n, j = R[0]
        g.append(j["g"])
        if show: print(f"  {show:34s} {'quarter itself' if rel else 'average quarter':15s} {n}: ours {j['o']:.1%}, its {j['v']:.1%}, won {j['w']}/{j['n']}, last 8 {j['w8']}/{j['n8']}" + (f", different quarters {j['qw']}/{j['qn']}, last 8 {j['q8']}" if len(firms) > 1 else "") + f" -> {j['g']}")
    return low(*g)

out = lambda q: not 2020 <= q // 4 <= 2023
ALL = [r for c in CO for q in sorted(k for cc, k in M if cc == c) if (r := work(c, q))]; OLD = [work(r["c"], r["q"], False) for r in ALL]
K, KO = [r for r in ALL if out(r["q"])], [r for r in OLD if out(r["q"])]
print("1. REBUILD")
F = {(r["company"], num(r["quarter"])): r for r in load(H / "data/forecasts.csv")}; nn = bad = 0
for r in ALL:
    f = F[r["c"], r["q"]]; bad += abs(float(f["ours"]) - r["o"]) > .002 or f["notice"] != str(r["on"])
    for n, v in r["s"].items():
        z = f.get(n, "missing"); z = None if z in ("False", "") else z; nn += 1; d = (z is None) != (v is None) or v is not None and abs(float(z) - v) > .002
        if d: bad += 1; print("   differs:", r["c"], name(r["q"]), n)
print(f"  {len(ALL)} forecasts of ours (study {len(F)}), {len(K)} counted; {nn} simple forecasts compared; different: {bad}")
print("  base quarters printed after the notice day: 0 by construction; notice days all before results, least", min(r["lead"] for r in K), "days")
sis = {(r["company"], num(r["quarter"])): r for r in load(S / "c_polish_flats/data/revenue.csv")} | {("archicom", num(r["quarter"])): r for r in load(S / "c_archicom/data/revenue.csv")}
print("  revenue and results dates equal to the sister studies:", sum(abs(float(sis[k]["revenue"]) - v[1]) < .002 and sis[k]["results_date"] == str(v[3]) for k, v in M.items() if k in sis), "of", len(M))
TAB = {"lokum": "c_polish_flats/data/fin_br/raporty-finansowe-rachunek-zyskow-i-strat_lkd_q_0.html", "atal": "c_polish_flats/data/fin_br/raporty-finansowe-rachunek-zyskow-i-strat_atal_q_0.html", "archicom": "c_archicom/data/fin/fin_arh_q.html"}; ok = 0
for c, p in TAB.items():
    t = (S / p).read_text(encoding="utf8"); hd = [num(x.replace("/", "")) for x in re.findall(r'<th class="thq[^>]*>\s*(20\d\d/Q\d)', t)]
    cell = lambda f: [float(m.replace(" ", "")) / 1000 for m in re.findall(r'<td class="h[^"]*"[^>]*>(?:<span[^>]*>)+(-?[\d ]+)</span>', t.split(f'data-field="{f}"')[1].split("</tr>")[0])]
    a, b = cell("IncomeRevenues"), cell("IncomeCostOfSales"); assert len(hd) == len(a) == len(b), (c, len(hd), len(a), len(b))
    ok += sum(abs(x - y - M[c, q][0]) < .002 for q, x, y in zip(hd, a, b) if (c, q) in M)
print("  gross profit read again from the saved tables:", ok, "of", len(M))

print("\n2. THE FOUR GRADES (list committed first, review_candidates.md)")
V = {}
for who, cs in [(c, (c,)) for c in CO] + [("pool", CO)]:
    print(who); x, z = [r for r in K if r["c"] in cs], [r for r in KO if r["c"] in cs]
    V[who] = [verdict(x, ["s"], "1 frozen"), verdict(z, ["s"], "2 frozen, no 2026 targets"), verdict(x, ["s", "x"], "3 with mine"), verdict(z, ["s", "x"], "4 with mine, no 2026 targets")]
    print("  words:", V[who], "-> lowest:", low(*V[who]))
print("\n3. HOW CLOSE: ten hardest of the full list for each firm, and who would lower the word")
for c in CO:
    x = [r for r in K if r["c"] == c]
    for rel in (False, True):
        R = ranking(x, ["s", "x"], rel); cn = {g: sum(j["g"] == g for _, j in R) for g in ORDER}; print(f"{c}, {'quarter itself' if rel else 'average quarter'}: {len(R)} forecasts {cn}; fewest wins {min(j['w'] for _, j in R)}")
        for n, j in R[:10]: print(f"    {j['v']:7.1%}  won {j['w']}/{j['n']} last 8 {j['w8']}  {j['g']:15s} {n}")
print("\n4. LEAVE ONE QUARTER OUT, frozen list (word without it, where it changes)")
for who, cs in [(c, (c,)) for c in CO] + [("pool", CO)]:
    x = [r for r in K if r["c"] in cs]; b = verdict(x, ["s"]); f = [f"{name(q)} {g}" for q in sorted({r["q"] for r in x}) if (g := verdict([r for r in x if r["q"] != q], ["s"])) != b]; print(" ", who, b, "|", f or "no change")
print("\n5. Lokum quarters with flats sold 4 to 11 quarters earlier on disk:", sum(r["sold"] for r in K if r["c"] == "lokum"), "of", sum(r["c"] == "lokum" for r in K), "; quarters with two different printed sales counts:", sum(len(v) > 1 for v in LS.values()))
R = ranking([r for r in K if r["c"] == "lokum"], ["s", "x"], False)
for n, j in R:
    if "sold" in n: print(f"    {j['v']:7.1%}  won {j['w']}/{j['n']} last 8 {j['w8']}  {j['g']:15s} {n}")
# Lokum: operating profit in its own report pages as first printed against the table (running totals of the year, thousand zloty)
t = (S / TAB["lokum"]).read_text(encoding="utf8"); hd = [num(x.replace("/", "")) for x in re.findall(r'<th class="thq[^>]*>\s*(20\d\d/Q\d)', t)]
EB = dict(zip(hd, [int(m.replace(" ", "")) for m in re.findall(r'<td class="h[^"]*"[^>]*>(?:<span[^>]*>)+(-?[\d ]+)</span>', t.split('data-field="IncomeEBIT"')[1].split("</tr>")[0])])); hit = set(); no = []
for p in sorted(glob.glob(str(S / "c_polish_flats/data/periodic_lk/*.html"))):
    d = pathlib.Path(p).name[:10]; w = [k for (c, k), v in M.items() if c == "lokum" and str(v[3]) == d]; s = clean(open(p, encoding="utf8", errors="replace").read()); m = re.search(r"operacyjnej (\(?-?\d[\d ]*?\d\)?) (?=\(?-?\d{1,3} |\(?\d)", s)
    if not w or "operacyjnej" not in s: continue
    vals = {int(z.replace(" ", "")) for z in re.findall(r"\d{1,3}(?: \d{3})*", s.split("operacyjnej", 1)[1][:16])}; tot = sum(EB[i] for i in range(w[0] - w[0] % 4, w[0] + 1))
    (hit.add(w[0]) if any(abs(abs(tot) - z) <= 2 for z in vals) else no.append(name(w[0]) + " " + d))
print("6. Lokum's operating profit as first printed on its own report pages against the table:", len(hit), "quarters agree,", sum(r["c"] == "lokum" and r["q"] in hit for r in K), "of its 24 counted ones; pages that do not (parent company's own report, same day):", [z for z in no if num(z[:6]) not in hit] or "none without an agreeing group page")
