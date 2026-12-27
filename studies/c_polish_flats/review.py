"""Independent review of c_polish_flats, 27 December 2026. Own code, written from frozen_choices.json; nothing is imported from score.py.
Prints scores, dates checked and counts of agreement only: no flats per quarter and no publisher table.
Run in the project folder: .venv/Scripts/python -I -X utf8 studies/c_polish_flats/review.py > studies/c_polish_flats/out_review.txt"""
import csv, datetime as dt, glob, html, pathlib, re, statistics as st
H = pathlib.Path(__file__).resolve().parent; DATA = H / "data"
day = dt.date.fromisoformat
num = lambda s: int(s[:4]) * 4 + int(s[5]) - 1
name = lambda i: f"{i // 4}Q{i % 4 + 1}"
load = lambda f: list(csv.DictReader(open(DATA / f, encoding="utf8")))
CO = ("lokum", "atal", "develia")

# ---------- inputs
cnt = {}
for r in load("counts.csv"): cnt.setdefault((r["company"], num(r["quarter"])), []).append((day(r["printed"]), float(r["flats"]), r["kind"], r["source"]))
rev = {(r["company"], num(r["quarter"])): (float(r["revenue"]), day(r["results_date"])) for r in load("revenue.csv")}
tgt = {}
for r in load("targets.csv"): tgt.setdefault((r["company"], int(r["year"])), []).append((day(r["printed"]), r["kind"], (float(r["low"]) + float(r["high"])) / 2, r["source"]))
jv = {(r["company"], num(r["quarter"])): float(r["value"]) for r in load("jv.csv")}
hpi = {num(r["TIME_PERIOD"].replace("-", "")): float(r["OBS_VALUE"]) for r in csv.DictReader(open(H.parent / "c_dom_tvs_hypoport/data/hpi_pl_new.csv", encoding="utf8")) if r["OBS_VALUE"]}

def view(c, on, soft=True):
    """Only what was in print on the day `on`: revenue by quarter, flats by quarter, targets by year."""
    R = {q: v for (cc, q), (v, d) in rev.items() if cc == c and d < on}
    F = {}
    for (cc, q), v in cnt.items():
        x = sorted((d, n) for d, n, *_ in v if d <= on)
        if cc == c and x: F[q] = x[-1][1]
    T = {}
    for (cc, y), v in tgt.items():
        x = sorted(z for z in v if z[0] <= on and (soft or not ("at least" in z[3] or "not weaker" in z[3])))
        if cc == c and x: T[y] = x[-1]
    return R, F, T

def mean(R, qs):
    v = [R.get(q) for q in qs]
    return sum(v) / len(v) if v and None not in v else None
def rate(R, F, qs):
    a, b = [R.get(q) for q in qs], [F.get(q) for q in qs]
    return sum(a) / sum(b) if None not in a and None not in b and sum(b) else None

def work(c, q, cut=5, first=False, lag=6, window=4, soft=True):
    actual, res = rev[c, q]
    early = sorted(x for x in cnt[c, q] if x[2] == "notice" and (res - x[0]).days >= cut)
    if not early: return None
    on, n, _, src = early[0] if first else early[-1]
    R, F, T = view(c, on, soft)
    L = max(k for k in R if k < q)
    back = lambda m, e=L: range(e - m + 1, e + 1)
    p4 = rate(R, F, back(4)); p = rate(R, F, back(window))
    if p is None or p4 is None: return None
    ya, a = R.get(q - 4), {m: mean(R, back(m)) for m in (2, 3, 4, 5, 6, 8)}
    up = hpi[q - lag] / hpi[q - lag - 4] if q - lag - 4 in hpi else None
    up4 = hpi[q - lag] / st.mean(hpi[q - lag - i] for i in range(1, 5)) if q - lag - 4 in hpi else None
    mul = lambda *x: None if None in x else x[0] * x[1]
    half = lambda x, y: None if None in (x, y) else (x + y) / 2
    N = {}                                                           # the 18 named rivals
    N["last quarter"] = R[L]; N["year ago"] = ya
    N["year ago x latest growth"] = mul(ya, R[L] / R[L - 4]) if L - 4 in R else None
    for m in (3, 4, 6): N[f"average of last {m}"] = a[m]
    N["half last, half year ago"] = half(R[L], ya)
    N["same quarter, last 2 years"] = half(ya, R.get(q - 8))
    b4 = mean(R, back(4, L - 4)); N["year ago x yearly growth"] = mul(ya, a[4] / b4) if b4 and a[4] else None
    N["half year ago, half last 4"] = half(ya, a[4])
    N["year ago x flat prices"] = mul(ya, up); N["last 4 x flat prices"] = mul(a[4], up4)
    y, k = divmod(q, 4); left = kind = None; G = {}
    if y in T:
        kind, total = T[y][1], T[y][2]; S = R if kind == "revenue" else F
        if all(y * 4 + i in S and y * 4 + i in R for i in range(k)):
            left = max(total - sum(S[y * 4 + i] for i in range(k)), 0)
            z = 1 if kind == "revenue" else p4
            G["even split"] = left / (4 - k) * z or None
            ly = [S.get((y - 1) * 4 + i) for i in range(k, 4)]
            G["last year's split"] = left * ly[0] / sum(ly) * z or None if None not in ly and sum(ly) else None
    for s in ("even split", "last year's split"):
        for f in ("year ago", "average of last 4", "same quarter, last 2 years"): N[f"target ({s}), else {f}"] = G.get(s) or N[f]
    # rivals nobody named (the reviewer's own, added after the scores were known: they can lower a verdict, never raise it)
    E = G.get("even split"); U = {}
    for m in (2, 5, 8): U[f"average of last {m}"] = a[m]
    for f, v in (("last quarter", R[L]), ("average of last 3", a[3]), ("average of last 6", a[6]), ("last 4 x flat prices", N["last 4 x flat prices"]), ("half year ago, half last 4", N["half year ago, half last 4"])):
        U[f"target (even split), else {f}"] = E or v
    U["half target (even split), half average of last 4"] = half(E, a[4]) if E else a[4]
    U["half target (even split), half year ago"] = half(E, ya) if E else half(ya, a[4])
    lq = rate(R, F, [L])
    U["target (even split) at last quarter's revenue per flat, else average of last 4"] = (E if kind == "revenue" else left / (4 - k) * lq) if E and lq else a[4]
    U["target (even split) x flat prices, else average of last 4"] = E * up4 if E and up4 else a[4]
    sh = []                                                          # season: this quarter's share of what was left, last 2 or 3 years
    for j in (1, 2, 3):
        v = [R.get((y - j) * 4 + i) for i in range(k, 4)]
        if None not in v and sum(v): sh.append(v[0] / sum(v))
    share = st.mean(sh) if len(sh) >= 2 else None
    U["target x average seasonal share, else average of last 4"] = (left * share * (1 if kind == "revenue" else p4) or None) if left and share else a[4]
    U["target x average seasonal share, else last 4 x season"] = (left * share * (1 if kind == "revenue" else p4)) if left and share else N["last 4 x flat prices"]
    full = [mean(R, range((y - j) * 4, (y - j) * 4 + 4)) for j in (1, 2, 3)]
    idx = [R[(y - j) * 4 + k] / full[j - 1] for j in (1, 2, 3) if full[j - 1] and (y - j) * 4 + k in R]
    U["average of last 4 x usual season"] = a[4] * st.mean(idx) if a[4] and len(idx) >= 2 else a[4]
    v = [R.get((y - 1) * 4 + i) for i in range(4)]; d = [R.get(y * 4 + i) for i in range(k)]
    U["last year's revenue less what is done, split evenly"] = max(sum(v) - sum(d), 0) / (4 - k) if None not in v + d else a[4]
    U["weighted average, half as much weight each quarter back"] = sum(R[L - i] * .5 ** (i + 1) for i in range(6)) / (1 - .5 ** 6) if all(L - i in R for i in range(6)) else a[4]
    U["average of all named rivals"] = st.mean(x for x in N.values() if x is not None)
    U["middle one of all named rivals"] = st.median(x for x in N.values() if x is not None)
    cj = [F.get(L - i, 0) - jv.get((c, L - i), 0) for i in range(4)]
    return dict(c=c, q=q, a=actual, on=on, res=res, lead=(res - on).days, n=n, src=src, L=L, ours=n * p, named=N, new=U, target=E,
                nojv=(n - jv.get((c, q), 0)) * sum(R[L - i] for i in range(4)) / sum(cj), short={"last quarter's revenue per flat": n * lq if lq else None, "year ago x growth in flats": mul(ya, n / F[q - 4]) if F.get(q - 4) else None},
                used=[(k2, rev[c, k2][1], max(d2 for d2, *_ in cnt[c, k2] if d2 <= on)) for k2 in back(4)])

def run(c, allq=False, **kw):
    out = [work(c, q, **kw) for (cc, q) in sorted(cnt) if cc == c and (c, q) in rev]
    return [r for r in out if r and (allq or not 2020 <= r["q"] // 4 <= 2023)]
BASE = {c: run(c) for c in CO}; POOL = [r for c in CO for r in BASE[c]]

def score(rows, rival, ours=lambda r: r["ours"]):
    use = [r for r in rows if rival(r) is not None]
    sc = {c: st.mean(r["a"] for r in rows if r["c"] == c) for c in {r["c"] for r in rows}}
    qs = sorted({r["q"] for r in rows})[-8:]
    w = [abs(ours(r) - r["a"]) < abs(rival(r) - r["a"]) for r in use]
    o = [abs(ours(r) - r["a"]) for r in use]; v = [abs(rival(r) - r["a"]) for r in use]
    d1, d2 = [r["a"] for r in use], [sc[r["c"]] for r in use]
    m = lambda x, d: st.mean(i / j for i, j in zip(x, d))
    return dict(n=len(use), w=sum(w), w8=sum(x for x, r in zip(w, use) if r["q"] in qs), n8=sum(r["q"] in qs for r in use), ours=(m(o, d1), m(o, d2)), riv=(m(v, d1), m(v, d2)), lost=[r for x, r in zip(w, use) if not x])
def grade(n, w, w8, o, r):
    if n < 12: return "too few"
    if w / n >= .7 and w8 >= 5 and o < r: return "worth building"
    return "caution" if o <= .9 * r and w / n >= .5 else "skip"
RK = ["too few", "skip", "caution", "worth building"]
both = lambda s, dw=0: min((grade(s["n"], s["w"] - dw, (s["w8"] - dw) if s["n8"] <= 8 else 8 * (s["w8"] - dw) / s["n8"], s["ours"][i], s["riv"][i]) for i in (0, 1)), key=RK.index)     # pool: 5 of 8 as a share
def hardest(rows, key="named", i=1):
    s = {k: score(rows, lambda r, k=k: r[key][k]) for k in rows[0][key]}
    s = {k: v for k, v in s.items() if v["n"] >= .9 * len(rows)}
    return min(s, key=lambda k: s[k]["riv"][i]), s
f = lambda s: f"n={s['n']:2d} won {s['w']:2d} last8 {s['w8']}/{s['n8']} ours {s['ours'][0]:6.1%} {s['ours'][1]:6.1%} | rival {s['riv'][0]:7.1%} {s['riv'][1]:6.1%}"

print("1. REBUILT FORECASTS")
old = {(r["company"], num(r["quarter"])): r for r in load("forecasts.csv")}
mine = {(r["c"], r["q"]): r for c in CO for r in run(c, allq=True)}
bad = sum(abs(mine[k]["ours"] - float(old[k]["ours"])) > .02 for k in old if k in mine)
badr = sum(abs(mine[k]["named"][n] - float(old[k][n])) > .02 for k in old if k in mine for n in mine[k]["named"] if old[k].get(n) and mine[k]["named"][n] is not None)
gaps = sum((not old[k][n]) != (mine[k]["named"][n] is None) for k in old if k in mine for n in mine[k]["named"])
print(f"   mine {len(mine)}, tester's {len(old)}, same quarters: {set(mine) == set(old)}; our formula differs in {bad}; named rivals ({len(mine[next(iter(mine))]['named'])} each) differ in {badr}; present in one only: {gaps}")

print("\n2. EVERY RIVAL. Misses: first as % of the quarter itself, then as % of the average quarter. Wins are the same by both measures.")
for c in CO + ("pooled",):
    rows = POOL if c == "pooled" else BASE[c]
    for key, lab in (("named", "NAMED IN ADVANCE"), ("new", "NOT NAMED, added in review")):
        h, s = hardest(rows, key)
        print(f"\n   {c}: {lab}; smallest miss: {h}; fewest wins: {min(v['w'] for v in s.values())} of {len(rows)}")
        for k, v in sorted(s.items(), key=lambda x: x[1]["riv"][1]): print(f"      {k:80s} {f(v)}  {both(v):14s} one win fewer: {both(v, 1)}")
lo = {c: min((v["w"] / v["n"], v["w"], v["n"], k) for key in ("named", "new") for k, v in hardest(BASE[c] if c != "pooled" else POOL, key)[1].items()) for c in CO + ("pooled",)}
print("\n   Lowest win count of all:", {c: f"{v[1]} of {v[2]} ({v[0]:.0%}), {v[3]}" for c, v in lo.items()})

print("\n3. DATES AND LEAKAGE")
clean = lambda p: re.sub(r"\s+", " ", html.unescape(re.sub(r"<[^>]+>", " ", re.sub(r"(?is)<(script|style).*?</\1>", " ", open(p, encoding="utf8", errors="replace").read()))))
art = {}
for p in glob.glob(str(DATA / "lists" / "*.html")):
    for m in re.finditer(r'href="(?:https://www\.biznesradar\.pl)?/a/(\d+),.{0,6000}?(20\d\d-\d\d-\d\d) \d\d:\d\d:\d\d', open(p, encoding="utf8", errors="replace").read(), re.S): art.setdefault(m.group(1), m.group(2))
pages = {pathlib.Path(p).name: p for d in ("notices_lk", "notices_atal", "notices_br", "results_br", "results_atal") for p in glob.glob(str(DATA / d / "*.html"))}
for c in CO:
    ok_d = ok_n = res_page = 0; miss = []
    for r in BASE[c]:
        p = pages[r["src"]]; raw = open(p, encoding="utf8", errors="replace").read(); t = clean(p)
        if c == "lokum":
            m = re.search(r"Data publikacji: (\d\d)\.(\d\d)\.(\d{4})", t); d = f"{m.group(3)}-{m.group(2)}-{m.group(1)}"
        elif "a_" == r["src"][:2]: d = art[re.match(r"a_(\d+)", r["src"]).group(1)]
        else: d = re.search(r'published_time" content="([0-9-]{10})', raw).group(1)
        ok_d += d == str(r["on"])
        t = re.sub(r"(?<=\d)[ .\u00a0\u202f](?=\d{3}(?!\d))", "", t); y = r["q"] // 4 * 4
        R, F, _ = view(c, r["on"]); ytd = sum(F.get(k, 0) for k in range(y, r["q"])) + r["n"]
        hit = any(re.search(rf"(?<!\d){int(x)}(?!\d)", t) for x in (r["n"], ytd)); ok_n += hit
        if not hit: miss.append(name(r["q"]))
        res_page += "results" in p.replace("\\", "/").split("/")[-2]
    late = [name(r["q"]) for r in BASE[c] for k, a, b in r["used"] if a >= r["on"] or b > r["on"]]
    old4 = [name(r["q"]) for r in BASE[c] if r["L"] != r["q"] - 1]
    print(f"   {c}: {len(BASE[c])} counted; page's own date = date used in {ok_d}; count or running total stands on that page in {ok_n} {miss or ''}; taken from a results page {res_page}; "
          f"lead {min(r['lead'] for r in BASE[c])} to {max(r['lead'] for r in BASE[c])}, median {st.median(r['lead'] for r in BASE[c])}; base quarters not yet out: {late or 'none'}; newest results older than the quarter before: {old4 or 'none'}")

print("\n4. REVENUE AGAINST WHAT WAS FIRST PRINTED (own reading of the saved articles and pages)")
seen = {"atal": set(), "develia": set()}; wrong = []
for p in glob.glob(str(DATA / "results_br" / "*.html")):
    t = clean(p); c = "develia" if re.search(r"lc-corp|develi", p) else "atal"
    for m in re.finditer(r"przychody ze sprzedaży sięgnęły (\d+(?: \d{3})?,?\d*) mln zł w (III|II|I|i-III|I-III|IV)?\s*(kw|poł|2\d{3} r)\.? ?(20\d\d)?", t):
        v = float(m.group(1).replace(" ", "").replace(",", ".")); per, unit = m.group(2), m.group(3)
        y = int(unit[:4]) if unit[0] == "2" else int(m.group(4) or 0)
        if not y: continue
        a, b = (0, 3) if unit[0] == "2" else (0, 1) if unit == "poł" else (0, 2) if "-" in (per or "") else ({"I": 0, "II": 1, "III": 2, "IV": 3}[per],) * 2
        x = sum(rev[c, y * 4 + i][0] for i in range(a, b + 1)); seen[c].add((y, a, b))
        if abs(x - v) > .011: wrong.append((c, y, a + 1, b + 1))
    for m in re.finditer(r"(?:przychody ze sprzedaży|przychody ze sprzedaży grupy Develia) (?:wyniosły|osiągnęły) (\d+(?:,\d)?) mln zł", t):   # Develia 2020 on: running totals; the date gives the period
        d = art.get(re.search(r"a_(\d+)_", p).group(1))
        if c == "develia" and d:
            y, mo = int(d[:4]), int(d[5:7]); b = {3: 3, 4: 3, 5: 0, 9: 1, 10: 1, 11: 2}[mo]; y -= b == 3
            x = sum(rev[c, y * 4 + i][0] for i in range(b + 1)); seen[c].add((y, 0, b))
            if abs(x - float(m.group(1).replace(",", "."))) > .06: wrong.append((c, y, 1, b + 1))
            break
print("   sums of first-printed press figures read again:", {c: len(v) for c, v in seen.items()}, "; differ:", wrong or "none")
Q = {("develia", 2025, 3): 1315.658, ("develia", 2024, 3): 1037.594, ("develia", 2026, 1): 892.109, ("atal", 2025, 2): 390.161, ("atal", 2025, 3): 772.887, ("atal", 2024, 4): 1486.898, ("atal", 2022, 4): 1657.823, ("atal", 2026, 1): 314.960}
print("   company reports on Quartr (group totals):", len(Q), "checked; differ:", [k for k, v in Q.items() if abs(sum(rev[k[0], k[1] * 4 + i][0] for i in range(k[2])) - v) > .0015] or "none")
n = b = 0
for p in glob.glob(str(DATA / "periodic_lk" / "*.html")):
    fn = pathlib.Path(p).name
    if re.search(r"roczny", fn) and not re.search("skonsolid", fn): continue
    t = html.unescape(re.sub(r"<[^>]+>", "|", open(p, encoding="utf8", errors="replace").read())); mo = int(fn[5:7])
    x = re.search(r"Przychody ze sprzeda\w*[\s|]+(\d[\d \u00a0]*)", t)      # first figure in the row: this year's running total, thousands
    if not x: continue
    v = int(re.sub(r"\D", "", x.group(1))) / 1000; k = {3: 4, 5: 1, 8: 2, 9: 2, 11: 3}[mo]; y = int(fn[:4]) - (k == 4)
    n += 1; b += abs(sum(rev["lokum", y * 4 + i][0] for i in range(k)) - v) > .002
print(f"   Lokum's own group report pages read again: {n}; differ: {b}")

print("\n5. HOW EASILY WOULD THE GRADE CHANGE (against the hardest named rival)")
for c in CO:
    rows = BASE[c]; h, s = hardest(rows); r0 = s[h]; ch = []
    for x in rows:
        y = [r for r in rows if r is not x]; hh = {both(hardest(y, i=i)[1][hardest(y, i=i)[0]]) for i in (0, 1)}; g = min(hh, key=RK.index)
        if g != both(r0): ch.append(name(x["q"]) + " -> " + g)
    print(f"   {c}: {both(r0)}; one win flipped: {both(r0, 1)}; one quarter left out: {ch or 'no change'}; lost: {[name(r['q']) for r in r0['lost']]}")
    print("      closest wins (points of the quarter's revenue by which we won):", [f"{name(r['q'])} {m:.1%}" for m, r in sorted(((abs(r['named'][h] - r['a']) - abs(r['ours'] - r['a'])) / r['a'], r) for r in rows if r not in r0["lost"])[:3]])
for lab, kw in (("revenue per flat of the last 1, 2, 3, 6, 8 quarters", [dict(window=m) for m in (1, 2, 3, 6, 8)]), ("count at least 0, 10, 14, 21 days before results", [dict(cut=m) for m in (0, 10, 14, 21)]), ("first count", [dict(first=True)]), ("targets worded 'as good as last year' left out", [dict(soft=False)])):
    print("   neighbours,", lab)
    for kw1 in kw:
        o = []
        for c in CO:
            rows = run(c, **kw1); h, s = hardest(rows); o.append(f"{c} {s[h]['w']}/{s[h]['n']} l8 {s[h]['w8']} {both(s[h])}")
        print("     ", kw1, "|", "; ".join(o))
rows = BASE["develia"]; h, s = hardest(rows); x = score(rows, lambda r: r["named"][h], lambda r: r["nojv"]); print("   Develia with joint-venture flats taken off (side view of the tester):", f(x), both(x), "; one win flipped:", both(x, 1))

print("\n6. SAME REASON AS DOM DEVELOPMENT? 'Year ago x flat prices' with every price lag from 2 to 10 quarters")
for c in CO:
    v = []
    for lag in range(2, 11): v += [score(rows, lambda r: r["named"]["year ago x flat prices"]) for rows in [run(c, lag=lag)]]
    print(f"   {c}: won {min(x['w'] for x in v)} to {max(x['w'] for x in v)} of {v[0]['n']}; last 8 at least {min(x['w8'] for x in v)}; grades {sorted({both(x) for x in v})}")

print("\n7. POOL")
def cal(rows, rival, i):
    sc = {c: st.mean(r["a"] for r in rows if r["c"] == c) for c in {r["c"] for r in rows}}; q = {}
    for r in rows:
        if rival(r) is None: continue
        d = r["a"] if i == 0 else sc[r["c"]]; z = q.setdefault(r["q"], [0, 0]); z[0] += abs(r["ours"] - r["a"]) / d; z[1] += abs(rival(r) - r["a"]) / d
    w = {k: a < b for k, (a, b) in q.items()}; return sum(w.values()), len(w), sum(w[k] for k in sorted(w)[-8:])
for lab, rows in (("all three", POOL), ("without Lokum", [r for r in POOL if r["c"] != "lokum"]), ("without Atal", [r for r in POOL if r["c"] != "atal"]), ("without Develia", [r for r in POOL if r["c"] != "develia"])):
    for i in (0, 1):
        al = {(key, k): (cal(rows, lambda r: r[key][k], i), v) for key in ("named", "new") for k, v in hardest(rows, key)[1].items()}
        h = min((z for z in al if z[0] == "named"), key=lambda z: al[z][1]["riv"][i]); m = min(al, key=lambda z: al[z][0][0] / al[z][0][1])
        print(f"   {lab}, miss as % of {'the quarter' if i == 0 else 'the average quarter'}: hardest named = {h[1]}; {al[h][1]['w']} of {al[h][1]['n']}; calendar quarters {al[h][0][0]} of {al[h][0][1]}, last 8: {al[h][0][2]}; fewest calendar quarters won against any rival: {al[m][0][0]} of {al[m][0][1]} ({m[1]}, last 8: {al[m][0][2]})")

print("\n8. HOW MUCH IS THE COUNT, HOW MUCH IS OUR AVERAGING")
for c in CO + ("pooled",):
    rows = POOL if c == "pooled" else BASE[c]
    h, s = hardest(rows, "short"); print(f"   {c}: against flats x last quarter's revenue per flat: {f(s[chr(108) + 'ast quarter' + chr(39) + 's revenue per flat'])}")
    print(f"      average size of the change in revenue from the average of the last 4 quarters {st.mean(abs(r['named']['average of last 4'] / r['a'] - 1) for r in rows):.0%}; left after the count {st.mean(abs(r['ours'] / r['a'] - 1) for r in rows):.0%}")

print("\n9. TARGETS NOBODY FOUND: give the rival a perfect yearly target, the true number of flats of the year, known from January on (2026: nine months x 4/3)")
last = {k: sorted(v)[-1][1] for k, v in cnt.items()}
def perfect(r, only_missing):
    c, q = r["c"], r["q"]; y, k = divmod(q, 4)
    if only_missing and r["target"]: return r["target"]
    v = [last.get((c, y * 4 + i)) for i in range(4)]
    if y == 2026: v[3] = sum(v[:3]) / 3
    if None in v: return r["named"]["average of last 4"]
    return max(sum(v[k:]) / (4 - k) * r["ours"] / r["n"], 1e-9)
for c in CO:
    for lab, o in (("only where we have no company target", True), ("in every quarter", False)): s = score(BASE[c], lambda r: perfect(r, o)); print(f"   {c}, {lab}: {f(s)}  {both(s)}; one win flipped: {both(s, 1)}")
since = [r for r in BASE["develia"] if r["target"]]; s = score(since, lambda r: r["target"]); print(f"   Develia, only the quarters with a real company target (all since 2024): won {s['w']} of {s['n']} ({s['w'] / s['n']:.0%})")

print("\n10. A TARGET THE TESTER MISSED: Develia raised its 2023 target to 2,500-2,600 flats on 2 October 2023 (press copy in data/results_br)")
def pooled():
    rows = [r for c in CO for r in run(c, allq=True)]; h, s = hardest(rows); d = [r for r in rows if r["c"] == "develia"]; k = "target (even split), else average of last 4"
    return f"all 104 quarters: {s[h]['w']} of {s[h]['n']} against {h}; Develia {score(d, lambda r: r['named'][k])['w']} of {len(d)}"
print("   before:", pooled()); tgt["develia", 2023].append((day("2023-10-02"), "flats", 2550.0, "120709")); print("   after: ", pooled(), "(2023 is not a counted year, so the verdicts do not move)")
